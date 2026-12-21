"""Environment-backed configuration. API credentials never leave this module."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

AI_PROVIDER = os.getenv("AI_PROVIDER", "auto").strip().lower()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
GEMINI_FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash").strip()
HF_TOKEN = os.getenv("HF_TOKEN", "").strip()
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen3.8-27B:preferred").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b").strip()
AI_FALLBACK_PROVIDER = os.getenv("AI_FALLBACK_PROVIDER", "huggingface").strip().lower()

def active_ai_provider():
    if AI_PROVIDER == "auto":
        if GROQ_API_KEY:
            return "groq"
        if GEMINI_API_KEY:
            return "gemini"
        return "huggingface"
    return AI_PROVIDER
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", str(ROOT / "data" / "study_assistant.db")))
if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = (ROOT / DATABASE_PATH).resolve()
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173").strip()
REQUEST_TIMEOUT_SECONDS = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "15"))
MAX_MESSAGE_CHARS = int(os.getenv("MAX_MESSAGE_CHARS", "4000"))
MAX_SUMMARY_CHARS = int(os.getenv("MAX_SUMMARY_CHARS", "12000"))
MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", "12"))
KNOWLEDGE_PATH = Path(__file__).parent / "knowledge" / "knowledge.md"
SYSTEM_PROMPT_PATH = Path(__file__).parent / "prompts" / "system_prompt.md"
