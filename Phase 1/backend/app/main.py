from contextlib import asynccontextmanager
import asyncio
from concurrent.futures import TimeoutError as FutureTimeoutError
from time import perf_counter
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import sqlite3
import logging
import yt_dlp

from . import database
from . import config
from .config import MAX_HISTORY_MESSAGES
from .schemas import (BookmarkRequest, ChatRequest, FeedbackRequest, FlashcardSetRequest,
                      MCQRequest, PracticeAnswerRequest, PracticeRequest, RenameSessionRequest,
                      StudyRequest, StudyToolRequest, SummaryRequest, VideoSearchRequest, VivaRequest)
from .services.ai_service import AIServiceError, generate, parse_mcqs
from .services.knowledge_service import KnowledgeUnavailable, OUT_OF_SCOPE_REPLY, is_in_scope, retrieve
from .services.prompt_service import (assemble_prompt, exam_answer_instruction,
                                      exam_question_instruction, function_instruction, tool_instruction)
from .services.document_service import DocumentExtractionError, MAX_FILE_BYTES, extract_text

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app):
    database.initialize_database()
    yield

app = FastAPI(title="Ramu AI Study Assistant", version="2.0.0", lifespan=lifespan)
origins = list({config.FRONTEND_ORIGIN, "http://localhost:5173", "http://127.0.0.1:5173"})
app.add_middleware(CORSMiddleware, allow_origins=origins,
                   allow_credentials=False, allow_methods=["GET", "POST", "PATCH", "DELETE"], allow_headers=["Content-Type"])

@app.exception_handler(sqlite3.Error)
async def database_error_handler(request, exc):
    return JSONResponse(status_code=503, content={"detail": "The local study database is temporarily unavailable. Please retry."})

def get_or_create_session(session_id):
    if session_id is None:
        new_id = uuid4()
        database.create_session(new_id)
        return new_id
    if not database.session_exists(session_id):
        raise HTTPException(404, "This study session was not found. Start a new chat.")
    return session_id

def _ai_error(exc):
    raise HTTPException(status_code=exc.status, detail=str(exc))

def process(session_id, user_text, difficulty, function, *, count=None, summary_text=None):
    sid = get_or_create_session(session_id)
    history = database.recent_messages(sid, MAX_HISTORY_MESSAGES)
    database.save_message(sid, "user", user_text)
    database.update_session_title_from_message(sid, user_text)
    start = perf_counter()
    try:
        # Summarization is scoped by the requested function and faithfully uses supplied text.
        if function != "summarize" and not is_in_scope(user_text, history):
            reply, usage = OUT_OF_SCOPE_REPLY, None
        else:
            # A matching local section grounds syllabus-specific answers. In-domain
            # questions without a match are still answered from the model's CS knowledge.
            prompt, _ = assemble_prompt(user_text, difficulty, function, history, summary_text)
            instruction = function_instruction(function, user_text, count)
            reply, usage = generate(prompt, instruction, history, structured=(function == "mcqs"))
            if function == "mcqs":
                reply = parse_mcqs(reply, count)
    except KnowledgeUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIServiceError as exc:
        _ai_error(exc)
    latency = round((perf_counter() - start) * 1000)
    stored_reply = reply if isinstance(reply, str) else __import__("json").dumps(reply, ensure_ascii=False)
    assistant_message_id = database.save_message(sid, "assistant", stored_reply, latency, usage)
    return {"session_id": str(sid), "reply": reply, "message_id": assistant_message_id,
            "latency_ms": latency, "usage": {"total_tokens": usage} if usage is not None else None}

@app.get("/api/health")
async def health():
    provider = config.active_ai_provider()
    key_configured = bool(config.GROQ_API_KEY) if provider == "groq" else bool(config.GEMINI_API_KEY) if provider == "gemini" else bool(config.HF_TOKEN) if provider == "huggingface" else False
    return {"status": "ok", "service": "Ramu AI Study Assistant", "ai_configured": key_configured,
            "ai_provider": provider}

@app.post("/api/sessions")
async def create_session():
    session_id = uuid4()
    database.create_session(session_id)
    return {"session_id": str(session_id), "title": "New chat"}

@app.get("/api/sessions")
async def list_sessions(search: str = Query(default="", max_length=200)):
    return {"sessions": database.list_sessions(search, 100)}

@app.get("/api/knowledge")
async def list_shared_knowledge():
    return {"documents": database.list_shared_documents()}

@app.post("/api/knowledge")
async def upload_shared_knowledge(request: Request, filename: str = Query(min_length=1, max_length=255)):
    media_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if request.headers.get("content-length", "").isdigit() and int(request.headers["content-length"]) > MAX_FILE_BYTES:
        raise HTTPException(413, "Files must be 8 MB or smaller.")
    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > MAX_FILE_BYTES:
            raise HTTPException(413, "Files must be 8 MB or smaller.")
    try:
        extracted = extract_text(filename, media_type, bytes(body))
    except DocumentExtractionError as exc:
        raise HTTPException(422, str(exc)) from exc
    safe_name = filename.replace("\\", "/").rsplit("/", 1)[-1].strip()[:255]
    document_id = database.add_shared_document(safe_name, media_type, extracted)
    return {"document_id": document_id, "filename": safe_name, "character_count": len(extracted)}

@app.delete("/api/knowledge/{document_id}")
async def delete_shared_knowledge(document_id: int):
    if document_id <= 0 or not database.delete_shared_document(document_id):
        raise HTTPException(404, "Shared study file not found.")
    return {"deleted": True}

@app.patch("/api/sessions/{session_id}")
async def rename_session(session_id: UUID, body: RenameSessionRequest):
    if not database.rename_session(session_id, body.title):
        raise HTTPException(404, "Chat not found.")
    return {"session_id": str(session_id), "title": body.title}

@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: UUID):
    if not database.delete_session(session_id):
        raise HTTPException(404, "Chat not found.")
    return {"deleted": True}

@app.post("/api/chat")
async def chat(body: ChatRequest):
    return process(body.session_id, body.message, body.difficulty.value, "chat")

@app.get("/api/history/{session_id}")
async def get_history(session_id: UUID):
    if not database.session_exists(session_id):
        raise HTTPException(404, "This study session was not found.")
    return {"session_id": str(session_id), "messages": database.history(session_id)}

@app.post("/api/reset/{session_id}")
async def reset(session_id: UUID):
    if not database.session_exists(session_id):
        raise HTTPException(404, "This study session was not found.")
    new_id = uuid4()
    database.create_session(new_id)
    return {"session_id": str(new_id)}

@app.post("/api/feedback")
async def feedback(body: FeedbackRequest):
    if not database.add_feedback(body.message_id, body.rating):
        raise HTTPException(404, "Assistant message not found.")
    return {"status": "recorded"}

@app.post("/api/study/explain")
async def explain(body: StudyRequest):
    return process(body.session_id, body.topic, body.difficulty.value, "explain")

@app.post("/api/study/notes")
async def notes(body: StudyRequest):
    return process(body.session_id, body.topic, body.difficulty.value, "notes")

@app.post("/api/study/mcqs")
async def mcqs(body: MCQRequest):
    return process(body.session_id, body.topic, body.difficulty.value, "mcqs", count=body.count)

@app.post("/api/study/viva")
async def viva(body: VivaRequest):
    return process(body.session_id, body.topic, body.difficulty.value, "viva", count=body.count)

@app.post("/api/study/summarize")
async def summarize(body: SummaryRequest):
    return process(body.session_id, body.text[:500], body.difficulty.value, "summarize", summary_text=body.text)


def _json_payload(text):
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        cleaned = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    import json
    try:
        return json.loads(cleaned)
    except (ValueError, TypeError):
        # Some providers wrap valid JSON in a short preface or append a note.
        # Find the first complete JSON object/array instead of rejecting it.
        start = next((i for i, char in enumerate(cleaned) if char in "{["), -1)
        if start >= 0:
            opening = cleaned[start]
            closing = "}" if opening == "{" else "]"
            depth = 0
            in_string = False
            escaped = False
            for index in range(start, len(cleaned)):
                char = cleaned[index]
                if in_string:
                    if escaped:
                        escaped = False
                    elif char == "\\":
                        escaped = True
                    elif char == '"':
                        in_string = False
                    continue
                if char == '"':
                    in_string = True
                elif char == opening:
                    depth += 1
                elif char == closing:
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(cleaned[start:index + 1])
                        except (ValueError, TypeError):
                            break
        raise HTTPException(502, "Ramu could not format the generated questions correctly. Please try again.")


def _parse_exam_items(text):
    try:
        payload = _json_payload(text)
    except HTTPException:
        payload = None
    questions = payload.get("questions") if isinstance(payload, dict) else None
    if not isinstance(questions, list):
        # Accept the common Markdown/plain-text format too; provider models
        # sometimes ignore the JSON-only instruction.
        import re
        heading = re.compile(r"(?im)^\s*(?:#{1,6}\s*)?(?:question|q)\s*#?\s*(\d+)\s*[.):\-]\s*(.*?)\s*$")
        matches = list(heading.finditer(text or ""))
        markdown_questions = []
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            block = text[match.end():end].strip()
            answer_marker = re.search(r"(?im)^\s*(?:\*\*)?answer(?:\*\*)?\s*:?\s*", block)
            if not answer_marker:
                continue
            answer = block[answer_marker.end():].strip()
            answer = re.sub(r"\n\s*[-*]{3,}\s*$", "", answer).strip()
            markdown_questions.append({"question": match.group(2).strip(), "answer": answer})
        questions = markdown_questions or None
    if not isinstance(questions, list) or not questions:
        raise HTTPException(502, "Ramu could not provide readable exam questions. Please try again.")
    if any(not isinstance(item, dict)
           or not isinstance(item.get("question"), str) or not item["question"].strip() or len(item["question"]) > 1000
           or not isinstance(item.get("answer"), str) or not item["answer"].strip() or len(item["answer"]) > 8000
           for item in questions):
        raise HTTPException(502, "Ramu returned an invalid exam question or answer. Please generate them again.")
    return [{"question": item["question"].strip(), "answer": item["answer"].strip()} for item in questions]


def _parse_exam_questions(text, expected_count):
    questions = _parse_exam_items(text)
    if len(questions) != expected_count:
        raise HTTPException(502, "Ramu returned an unexpected number of exam questions. Please generate them again.")
    return "\n\n".join(
        f"### Question {index}. {item['question'].strip()}\n\n**Answer**\n\n{item['answer'].strip()}"
        for index, item in enumerate(questions, 1)
    )


def _parse_exam_question_items(text):
    try:
        payload = _json_payload(text)
    except HTTPException:
        payload = None
    source = payload.get("questions") if isinstance(payload, dict) else None
    questions = []
    if isinstance(source, list):
        for item in source:
            value = item.get("question") if isinstance(item, dict) else item
            if isinstance(value, str) and value.strip() and len(value) <= 1000:
                questions.append(value.strip())
    if not questions:
        import re
        pattern = re.compile(r"(?im)^\s*(?:#{1,6}\s*)?(?:question|q)\s*#?\s*\d+\s*[.):\-]\s*(.*?)\s*$")
        questions = [match.group(1).strip() for match in pattern.finditer(text or "") if match.group(1).strip()]
    if not questions:
        raise HTTPException(502, "Ramu could not format the generated questions. Please try again.")
    return questions


def _parse_exam_answers(text, expected_count):
    try:
        payload = _json_payload(text)
    except HTTPException:
        payload = None
    source = payload.get("answers") if isinstance(payload, dict) else None
    answers = []
    if isinstance(source, list):
        for item in source:
            value = item.get("answer") if isinstance(item, dict) else item
            if isinstance(value, str) and value.strip() and len(value) <= 8000:
                answers.append(value.strip())
    if not answers:
        try:
            answers = [item["answer"] for item in _parse_exam_items(text)]
        except HTTPException:
            pass
    if len(answers) != expected_count:
        raise HTTPException(502, "Ramu could not provide all the requested answers. Please try again.")
    return answers


def _parse_diagram(text, diagram_type="flowchart"):
    payload = _json_payload(text)
    title = payload.get("title") if isinstance(payload, dict) else None
    nodes = payload.get("nodes") if isinstance(payload, dict) else None
    edges = payload.get("edges") if isinstance(payload, dict) else None
    if not isinstance(title, str) or not title.strip() or len(title) > 140:
        raise HTTPException(502, "Ramu returned an invalid diagram title. Please try again.")
    if not isinstance(nodes, list) or not 2 <= len(nodes) <= 8:
        raise HTTPException(502, "Ramu returned an invalid diagram. Please try again.")
    ids = []
    for node in nodes:
        if (not isinstance(node, dict) or not isinstance(node.get("id"), str)
                or not isinstance(node.get("label"), str) or not node["label"].strip()
                or len(node["label"]) > 100):
            raise HTTPException(502, "Ramu returned an invalid diagram node. Please try again.")
        if node.get("heuristic") is not None and (not isinstance(node["heuristic"], (str, int, float)) or len(str(node["heuristic"])) > 24):
            raise HTTPException(502, "Ramu returned an invalid node heuristic. Please try again.")
        ids.append(node["id"])
    if len(set(ids)) != len(ids):
        raise HTTPException(502, "Ramu returned duplicate diagram nodes. Please try again.")
    if not isinstance(edges, list) or not 1 <= len(edges) <= 20:
        raise HTTPException(502, "Ramu returned invalid diagram connections. Please try again.")
    for edge in edges:
        if (not isinstance(edge, dict) or edge.get("from") not in ids or edge.get("to") not in ids
                or edge.get("from") == edge.get("to")
                or (edge.get("label") is not None and (not isinstance(edge["label"], str) or len(edge["label"]) > 60))):
            raise HTTPException(502, "Ramu returned an invalid diagram connection. Please try again.")
    return {"title": title.strip(), "type": diagram_type, "nodes": nodes, "edges": edges}


@app.post("/api/study/tools")
async def study_tool(body: StudyToolRequest):
    scope_text = " ".join(filter(None, [body.subject, body.question, body.topic, body.topic_a, body.topic_b, body.language]))
    if body.tool == "simplify":
        scope_text += " " + (body.source_answer or "")[:3000]
    if body.tool == "code":
        scope_text += " programming code"
    if not is_in_scope(scope_text):
        return {"reply": OUT_OF_SCOPE_REPLY}
    required = {
        "exam": body.question or body.topic,
        "step": body.topic,
        "flashcards": body.topic,
        "code": body.code,
        "simplify": body.source_answer,
        "compare": body.topic_a and body.topic_b,
        "diagram": body.topic,
    }
    if not required[body.tool]:
        raise HTTPException(422, f"A required field is missing for the {body.tool} study tool.")
    query = " ".join(filter(None, [body.subject, body.question, body.topic, body.topic_a, body.topic_b, body.language]))
    instruction = tool_instruction(body)
    try:
        prompt, _ = assemble_prompt(query, body.difficulty.value, body.tool)
        if body.tool == "exam":
            # Keep question generation separate from answer writing. Smaller
            # batches reduce truncation and let each group use a different model.
            question_provider = config.active_ai_provider()
            questions = []
            seen = set()
            attempts_without_progress = 0
            while len(questions) < body.count and attempts_without_progress < 3:
                batch_count = min(5, body.count - len(questions))
                batch_instruction = exam_question_instruction(
                    body, batch_count, [item["question"] for item in questions]
                )
                generated_text, _usage = generate(prompt, batch_instruction, structured=True, _provider_override=question_provider)
                try:
                    generated = _parse_exam_question_items(generated_text)
                except HTTPException:
                    repair = batch_instruction + "\n\nFORMAT CORRECTION: Return exactly the requested number as raw JSON with a questions array. Each object must have a question string. No answers, fences, or prose."
                    generated_text, _usage = generate(prompt, repair, structured=True, _provider_override=question_provider)
                    generated = _parse_exam_question_items(generated_text)
                added = 0
                for question in generated:
                    key = " ".join(question.casefold().split())
                    if key in seen:
                        continue
                    seen.add(key)
                    questions.append({"question": question})
                    added += 1
                    if len(questions) >= body.count:
                        break
                attempts_without_progress = 0 if added else attempts_without_progress + 1
            if len(questions) < body.count:
                raise HTTPException(502, f"Ramu could prepare {len(questions)} of {body.count} questions. Please retry; the requested question list was incomplete.")

            configured = {
                "groq": bool(config.GROQ_API_KEY),
                "gemini": bool(config.GEMINI_API_KEY),
                "huggingface": bool(config.HF_TOKEN),
            }
            alternatives = [name for name in ("groq", "gemini", "huggingface") if configured[name] and name != question_provider]
            answer_providers = ([question_provider] + alternatives) if alternatives else [question_provider]
            group_size = max(1, (len(questions) + 1) // 2)
            for start in range(0, len(questions), group_size):
                group = questions[start:start + group_size]
                answer_instruction = exam_answer_instruction(body, [item["question"] for item in group])
                provider_order = answer_providers[start // group_size % len(answer_providers):] + answer_providers[:start // group_size % len(answer_providers)]
                answers = None
                last_error = None
                for provider in provider_order:
                    try:
                        answer_text, _usage = generate(prompt, answer_instruction, structured=True, _provider_override=provider)
                        try:
                            answers = _parse_exam_answers(answer_text, len(group))
                        except HTTPException:
                            repair = answer_instruction + "\n\nFORMAT CORRECTION: Return exactly one answer for each listed question as raw JSON in an answers array. Do not include prose or omit items."
                            answer_text, _usage = generate(prompt, repair, structured=True, _provider_override=provider)
                            answers = _parse_exam_answers(answer_text, len(group))
                        break
                    except (AIServiceError, HTTPException) as exc:
                        last_error = exc
                        logger.warning("Exam answer batch failed with %s; trying the next configured model", provider)
                if answers is None:
                    if isinstance(last_error, AIServiceError):
                        raise last_error
                    raise HTTPException(502, "Ramu could not prepare every answer. Please try again.")
                for item, answer_text in zip(group, answers):
                    item["answer"] = answer_text
            return {"reply": "\n\n".join(
                f"### Question {index}. {item['question']}\n\n**Answer**\n\n{item['answer']}"
                for index, item in enumerate(questions, 1)
            )}
        answer, _usage = generate(prompt, instruction, structured=(body.tool in {"flashcards", "diagram"}))
        if body.tool == "flashcards":
            payload = _json_payload(answer)
            cards = payload.get("cards") if isinstance(payload, dict) else None
            if not isinstance(cards, list) or len(cards) != body.count or any(
                not isinstance(card, dict) or not isinstance(card.get("question"), str) or not card["question"].strip()
                or not isinstance(card.get("answer"), str) or not card["answer"].strip() for card in cards
            ):
                raise HTTPException(502, "Ramu returned invalid flashcards. Please generate them again.")
            return {"cards": cards}
        if body.tool == "diagram":
            return {"diagram": _parse_diagram(answer, body.diagram_type)}
        return {"reply": answer}
    except KnowledgeUnavailable as exc:
        raise HTTPException(503, "Study knowledge is temporarily unavailable.") from exc
    except AIServiceError as exc:
        _ai_error(exc)


_VIDEO_LANGUAGES = {"en": "English", "hi": "Hindi", "bn": "Bengali", "ta": "Tamil", "te": "Telugu", "kn": "Kannada", "ml": "Malayalam", "mr": "Marathi", "gu": "Gujarati", "ur": "Urdu", "es": "Spanish", "fr": "French"}


def _topic_relevance(title: str, topic: str) -> int:
    """Return 0–3 relevance score: how well the video title matches the topic.

    Special characters like '*' in 'A*' are normalised so that
    'A* algorithm' matches 'A star algorithm' in titles too.
    """
    def normalise(text):
        # Replace common CS shorthands before lowercasing
        text = text.lower()
        # A* -> a star,  B* -> b star, etc.
        import re
        text = re.sub(r'\b([a-z])\*', r'\1 star', text)
        # strip punctuation except spaces
        text = re.sub(r'[^a-z0-9 ]', ' ', text)
        return text

    t_norm = normalise(title)
    q_norm = normalise(topic)
    keywords = [w for w in q_norm.split() if len(w) >= 2]

    if not keywords:
        return 1

    if q_norm.strip() in t_norm:
        return 3  # exact phrase match

    matched = sum(1 for kw in keywords if kw in t_norm)
    if matched == len(keywords):
        return 2  # all keywords present
    if matched > 0:
        return 1  # partial match
    return 0      # no relevant keywords at all


def _fetch_youtube_videos(topic: str, language: str):
    language_name = _VIDEO_LANGUAGES[language]
    # Build a focused query: quoted topic phrase + language.
    # Avoid broad filler words ("educational tutorial") that dilute specificity.
    # Use a plain string — yt_dlp passes it to YouTube's search API as-is.
    query = f"{topic} {language_name} tutorial"
    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "socket_timeout": 15,
        "retries": 1,
        "extractor_retries": 1,
        "ignoreerrors": True,
    }
    with yt_dlp.YoutubeDL(options) as downloader:
        result = downloader.extract_info(f"ytsearch20:{query}", download=False)
    entries = [entry for entry in (result or {}).get("entries", []) if isinstance(entry, dict) and entry.get("id")]

    # Score each entry: relevance (0-3) is the primary sort key so that
    # genuinely on-topic videos surface above massive-view generic ones.
    has_likes = any(isinstance(entry.get("like_count"), (int, float)) for entry in entries)
    for entry in entries:
        entry["_relevance"] = _topic_relevance(str(entry.get("title") or ""), topic)

    entries.sort(key=lambda e: (
        e["_relevance"],
        isinstance(e.get("like_count"), (int, float)),
        e.get("like_count") or 0,
        e.get("view_count") or 0,
    ), reverse=True)

    # Drop completely irrelevant results (score 0) only when we have enough good ones
    relevant = [e for e in entries if e["_relevance"] > 0]
    pool = relevant if len(relevant) >= 5 else entries

    videos = []
    for entry in pool[:10]:
        video_id = str(entry["id"])
        videos.append({
            "video_id": video_id,
            "title": str(entry.get("title") or "YouTube video")[:300],
            "channel": str(entry.get("uploader") or entry.get("channel") or "")[:200],
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "thumbnail": entry.get("thumbnail"),
            "view_count": entry.get("view_count") if isinstance(entry.get("view_count"), int) else None,
            "like_count": entry.get("like_count") if isinstance(entry.get("like_count"), int) else None,
            "duration": entry.get("duration") if isinstance(entry.get("duration"), int) else None,
        })
    return {"videos": videos, "sort_by": "likes" if has_likes else "views"}


@app.post("/api/videos/search")
async def search_learning_videos(request_data: VideoSearchRequest):
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(_fetch_youtube_videos, request_data.topic, request_data.language),
            timeout=35,
        )
    except (asyncio.TimeoutError, FutureTimeoutError) as exc:
        raise HTTPException(504, "YouTube search took too long. Please try again.") from exc
    except Exception as exc:
        logger.warning("YouTube video search failed (%s)", type(exc).__name__)
        raise HTTPException(502, "Ramu could not retrieve YouTube results right now. Please try again shortly.") from exc


@app.post("/api/study/practice")
async def create_practice(body: PracticeRequest):
    if not is_in_scope(" ".join([body.subject or "", *body.topics])):
        return {"reply": OUT_OF_SCOPE_REPLY}
    topic_text = ", ".join(body.topics)
    instruction = (
        f"Create exactly {body.count} multiple-choice practice questions for subject {body.subject or 'not specified'} "
        f"on these topics: {topic_text}. "
        "Return only a JSON object: {\"questions\":[{\"question\":\"...\",\"options\":[\"A\",\"B\",\"C\",\"D\"],\"answer\":\"exact option text\",\"explanation\":\"...\"}]}. "
        "Provide four distinct non-empty options, and copy the correct option verbatim into answer."
    )
    try:
        prompt, _ = assemble_prompt(f"{body.subject or ''} {topic_text}", body.difficulty.value, "topic-based practice MCQ quiz")
        raw, _usage = generate(prompt, instruction, structured=True)
        parsed = parse_mcqs(raw, body.count)
        quiz_id = database.create_practice_quiz(body.topics, body.difficulty.value, parsed, body.subject or "")
        # Correct answers remain in SQLite and are only returned after an answer is submitted.
        safe_questions = [{"question_id": row["question_id"], "question": row["question"], "options": row["options"]}
                          for row in database.get_practice_quiz(quiz_id)["questions"]]
        return {"quiz_id": quiz_id, "subject": body.subject or "", "topics": body.topics, "questions": safe_questions}
    except KnowledgeUnavailable as exc:
        raise HTTPException(503, "Study knowledge is temporarily unavailable.") from exc
    except AIServiceError as exc:
        _ai_error(exc)


@app.get("/api/study/practice/{quiz_id}")
async def get_practice(quiz_id: UUID):
    quiz = database.get_practice_quiz(str(quiz_id))
    if not quiz:
        raise HTTPException(404, "Practice quiz not found.")
    for question in quiz["questions"]:
        if question["is_correct"] is not None:
            question["is_correct"] = bool(question["is_correct"])
    return quiz


@app.post("/api/study/practice/{quiz_id}/questions/{question_id}/answer")
async def answer_practice(quiz_id: UUID, question_id: int, body: PracticeAnswerRequest):
    result = database.submit_practice_answer(str(quiz_id), question_id, body.choice)
    if result is None:
        raise HTTPException(404, "Question not found in this quiz.")
    if result.get("invalid_choice"):
        raise HTTPException(422, "Choose one of the listed answer options.")
    return result


@app.get("/api/progress")
async def get_progress():
    return database.practice_progress()


@app.get("/api/bookmarks")
async def get_bookmarks(search: str = Query(default="", max_length=200)):
    return {"items": database.list_bookmarks(search, 100)}


@app.post("/api/bookmarks")
async def create_bookmark(body: BookmarkRequest):
    return database.create_bookmark(body.title, body.content, body.source)


@app.delete("/api/bookmarks/{bookmark_id}")
async def remove_bookmark(bookmark_id: int):
    if not database.delete_bookmark(bookmark_id):
        raise HTTPException(404, "Saved item not found.")
    return {"deleted": True}


@app.get("/api/flashcards")
async def get_flashcard_sets(search: str = Query(default="", max_length=200)):
    return {"sets": database.list_flashcard_sets(search, 100)}


@app.post("/api/flashcards")
async def create_flashcard_set(body: FlashcardSetRequest):
    set_id = database.save_flashcard_set(body.title, body.topic, body.cards)
    return database.get_flashcard_set(set_id)


@app.get("/api/flashcards/{set_id}")
async def get_flashcard_set(set_id: UUID):
    result = database.get_flashcard_set(str(set_id))
    if not result:
        raise HTTPException(404, "Flashcard set not found.")
    return result


@app.delete("/api/flashcards/{set_id}")
async def remove_flashcard_set(set_id: UUID):
    if not database.delete_flashcard_set(str(set_id)):
        raise HTTPException(404, "Flashcard set not found.")
    return {"deleted": True}
