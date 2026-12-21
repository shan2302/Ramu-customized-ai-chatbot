import json
import logging
from openai import OpenAI, APIConnectionError, APITimeoutError, AuthenticationError, RateLimitError, APIStatusError

from .. import config

logger = logging.getLogger(__name__)

class AIServiceError(Exception):
    def __init__(self, message, status=502):
        self.status = status
        super().__init__(message)

def _use_huggingface_fallback(provider, provider_override, status):
    return (
        provider_override is None
        and provider == "gemini"
        and config.AI_FALLBACK_PROVIDER == "huggingface"
        and config.HF_TOKEN
        and status in (429, 502, 503)
    )

def _fallback_provider(provider, provider_override):
    available = {
        "groq": bool(config.GROQ_API_KEY),
        "gemini": bool(config.GEMINI_API_KEY),
        "huggingface": bool(config.HF_TOKEN),
    }
    order = ("groq", "gemini", "huggingface")
    try:
        next_provider = order[order.index(provider) + 1]
    except (ValueError, IndexError):
        return None
    if available[next_provider]:
        return next_provider
    return None

def _fallback_generate(provider, provider_override, system_prompt, instruction, history, structured, status):
    next_provider = _fallback_provider(provider, provider_override)
    if not next_provider:
        return None
    logger.warning("%s failed with status %s; retrying with %s", provider, status, next_provider)
    return generate(system_prompt, instruction, history, structured, _provider_override=next_provider)

def generate(system_prompt, instruction, history=None, structured=False, _provider_override=None):
    provider = _provider_override or config.active_ai_provider()
    if provider == "gemini":
        api_key = config.GEMINI_API_KEY
        model = config.GEMINI_MODEL
        base_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
        provider_name = "Gemini"
        key_name = "GEMINI_API_KEY"
    elif provider == "huggingface":
        api_key = config.HF_TOKEN
        model = config.HF_MODEL
        base_url = "https://router.huggingface.co/v1"
        provider_name = "Hugging Face"
        key_name = "HF_TOKEN"
    elif provider == "groq":
        api_key = config.GROQ_API_KEY
        model = config.GROQ_MODEL
        base_url = "https://api.groq.com/openai/v1"
        provider_name = "Groq"
        key_name = "GROQ_API_KEY"
    else:
        raise AIServiceError("AI_PROVIDER must be set to auto, groq, gemini, or huggingface.", 503)
    if not api_key:
        raise AIServiceError(f"{provider_name} is not configured. Add {key_name} to backend/.env, then restart the backend.", 503)
    try:
        messages = [{"role": "system", "content": system_prompt}]
        for item in history or []:
            messages.append({"role": item["role"], "content": item["content"]})
        messages.append({"role": "user", "content": instruction})
        # Keep Router requests to the model/messages shape used by HF's
        # OpenAI-compatible examples; provider-specific parameter support varies.
        models = [model]
        if provider == "gemini" and config.GEMINI_FALLBACK_MODEL and config.GEMINI_FALLBACK_MODEL != model:
            models.append(config.GEMINI_FALLBACK_MODEL)
        response = None
        for candidate in models:
            timeout = config.REQUEST_TIMEOUT_SECONDS
            if candidate != models[0]:
                timeout = min(timeout, 8)
            client = OpenAI(
                base_url=base_url,
                api_key=api_key,
                timeout=timeout,
                max_retries=0,
            )
            try:
                response = client.chat.completions.create(model=candidate, messages=messages)
                break
            except APIStatusError as exc:
                status = getattr(exc, "status_code", None)
                if status in (429, 503) and candidate != models[-1]:
                    logger.warning("%s model %s returned %s; retrying with fallback model %s",
                                   provider_name, candidate, status, models[-1])
                    continue
                raise
            except (APITimeoutError, APIConnectionError):
                if candidate != models[-1]:
                    logger.warning("%s model %s timed out or could not connect; retrying with fallback model %s",
                                   provider_name, candidate, models[-1])
                    continue
                raise
        content = response.choices[0].message.content if response.choices else None
        output = (content if isinstance(content, str) else "").strip()
        if not output:
            raise AIServiceError("The AI returned an empty response. Please try again.", 502)
        usage = getattr(response, "usage", None)
        total = getattr(usage, "total_tokens", None) if usage else None
        return output, total
    except AIServiceError as exc:
        fallback = _fallback_generate(provider, _provider_override, system_prompt, instruction, history, structured, exc.status)
        if fallback is not None:
            return fallback
        raise
    except AuthenticationError as exc:
        # A rejected credential should not take the study app down when an
        # alternate provider is configured. Never log or return the key itself.
        fallback = _fallback_generate(provider, _provider_override, system_prompt, instruction, history, structured, 401)
        if fallback is not None:
            return fallback
        request_id = getattr(exc, "request_id", None)
        logger.error("%s rejected configured credentials (status=401 request_id=%s)", provider_name, request_id)
        if provider == "gemini":
            raise AIServiceError(
                "Gemini rejected the configured API key (HTTP 401). Create a fresh Gemini API key in Google AI Studio, replace GEMINI_API_KEY in backend/.env, and restart the backend. Check that the key is complete and authorized for the Gemini API.",
                503,
            ) from exc
        raise AIServiceError(f"{provider_name} rejected the configured API key (HTTP 401). Check its value and permissions in backend/.env.", 503) from exc
    except RateLimitError as exc:
        fallback = _fallback_generate(provider, _provider_override, system_prompt, instruction, history, structured, 429)
        if fallback is not None:
            return fallback
        raise AIServiceError(f"{provider_name} is rate-limiting requests or has reached its usage limit. Please wait and try again.", 429) from exc
    except APITimeoutError as exc:
        fallback = _fallback_generate(provider, _provider_override, system_prompt, instruction, history, structured, 502)
        if fallback is not None:
            return fallback
        raise AIServiceError(f"The request to {provider_name} took too long. Please retry.", 502) from exc
    except APIConnectionError as exc:
        fallback = _fallback_generate(provider, _provider_override, system_prompt, instruction, history, structured, 502)
        if fallback is not None:
            return fallback
        raise AIServiceError(f"Could not connect to {provider_name}. Check the network and try again.", 502) from exc
    except APIStatusError as exc:
        status = getattr(exc, "status_code", None)
        request_id = getattr(exc, "request_id", None)
        body = getattr(exc, "body", None)
        detail = body.get("error", {}) if isinstance(body, dict) else {}
        code = detail.get("code") if isinstance(detail, dict) else None
        param = detail.get("param") if isinstance(detail, dict) else None
        logger.error("%s API returned an error (status=%s code=%s param=%s request_id=%s type=%s)",
                     provider_name, status, code, param, request_id, type(exc).__name__)
        if status == 402 and provider == "huggingface":
            # HF credit exhaustion is account state, so try another already
            # configured provider rather than retrying the same paid route.
            for alternative in ("groq", "gemini"):
                if alternative == provider or not {
                    "groq": config.GROQ_API_KEY,
                    "gemini": config.GEMINI_API_KEY,
                }.get(alternative):
                    continue
                logger.warning("Hugging Face credits are unavailable; trying configured %s provider", alternative)
                try:
                    return generate(system_prompt, instruction, history, structured, _provider_override=alternative)
                except AIServiceError as fallback_exc:
                    logger.warning("Configured %s fallback failed: %s", alternative, fallback_exc)
        fallback = _fallback_generate(provider, _provider_override, system_prompt, instruction, history, structured, status)
        if fallback is not None:
            return fallback
        if status == 400 and provider == "huggingface" and code == "model_not_found":
            raise AIServiceError(f"The Hugging Face model '{model}' is not available through Inference Providers. Use a hosted model or run this GGUF model locally with llama.cpp/Ollama.", 503) from exc
        if status == 400:
            rejected = f" (parameter: {param})" if param else ""
            raise AIServiceError(f"{provider_name} rejected the request{rejected}. Check model and request compatibility.", 502) from exc
        if status == 402 and provider == "huggingface":
            raise AIServiceError("Hugging Face reports no available Inference Provider credits for this request. Check your account balance.", 503) from exc
        if status == 403 and provider == "huggingface":
            raise AIServiceError("The Hugging Face token does not have permission to call Inference Providers.", 503) from exc
        if status == 404:
            model_setting = {
                "gemini": "GEMINI_MODEL",
                "huggingface": "HF_MODEL",
                "groq": "GROQ_MODEL",
            }[provider]
            raise AIServiceError(f"The selected {provider_name} model was not found. Check {model_setting}.", 503) from exc
        raise AIServiceError(f"{provider_name} could not complete this request. Please try again later.", 502) from exc
    except Exception as exc:
        raise AIServiceError("The AI service request failed. Please try again.", 502) from exc

def parse_mcqs(text, expected_count):
    # Strip markdown code fences some models still emit despite instructions.
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        lines = lines[1:] if lines[0].startswith("```") else lines
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()
    try:
        payload = json.loads(stripped)
        questions = payload["questions"]
        if not isinstance(questions, list) or len(questions) != expected_count:
            raise ValueError("Wrong number of questions")
        for item in questions:
            options = item["options"]
            if not isinstance(options, list) or len(options) != 4:
                raise ValueError("Expected exactly 4 options")
            if not all(isinstance(o, str) and o.strip() for o in options):
                raise ValueError("All options must be non-empty strings")
            if item["answer"] not in options:
                raise ValueError("Answer must be one of the option strings verbatim")
            if not all(isinstance(item[k], str) for k in ("question", "answer", "explanation")):
                raise ValueError("question/answer/explanation must be strings")
        return questions
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        raise AIServiceError("The AI returned malformed MCQ data. Please try again.", 502) from exc
