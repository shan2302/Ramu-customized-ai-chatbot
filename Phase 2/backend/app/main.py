"""Local FastAPI interface for the Phase 2 rule-based chatbot."""
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .inference import backward_chain, forward_chain, resolution
from .intents import recognize_intent
from .knowledge_base import FACTS, RULES

app = FastAPI(title="Ramu Offline Study Chatbot", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

sessions = {}


class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str = Field(min_length=1, max_length=2000)
    strategy: Literal["forward", "backward", "resolution"] = "backward"


@app.get("/api/health")
def health():
    return {"status": "ok", "mode": "offline-rules", "facts": len(FACTS), "rules": len(RULES)}


@app.post("/api/chat")
def chat(body: ChatRequest):
    message = body.message.strip()
    session_id = body.session_id or str(uuid4())
    state = sessions.setdefault(session_id, {"history": [], "last_goal": None, "last_trace": []})
    intent = recognize_intent(message)
    goal = state["last_goal"] if intent == "why" and state["last_goal"] else message
    state["history"].append({"role": "user", "text": message})
    try:
        if intent == "why":
            result = backward_chain(message, FACTS, RULES, dialogue_state=state)
        elif body.strategy == "forward":
            result = forward_chain(FACTS, RULES, query=goal, dialogue_state=state)
        elif body.strategy == "resolution":
            result = resolution(goal, FACTS, RULES, dialogue_state=state)
        else:
            result = backward_chain(goal, FACTS, RULES, dialogue_state=state)
    except NotImplementedError:
        return {
            "session_id": session_id,
            "intent": intent,
            "status": "starter",
            "answer": "The Phase 2 team must implement its own inference engine and verified domain rules.",
            "follow_up": None,
            "explanation": [],
        }
    if not isinstance(result, dict):
        result = {"status": "unknown", "answer": "No verified answer is available.", "follow_up": None, "explanation": []}
    state["last_goal"] = goal
    if result.get("explanation"):
        state["last_trace"] = result.get("explanation", [])
    state["history"].append({"role": "assistant", "text": result.get("answer", "")})
    return {"session_id": session_id, "intent": intent, **result}
