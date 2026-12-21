from enum import Enum
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from .config import MAX_MESSAGE_CHARS, MAX_SUMMARY_CHARS

class Difficulty(str, Enum):
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"

class ChatRequest(BaseModel):
    session_id: Optional[UUID] = None
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)
    difficulty: Difficulty = Difficulty.BEGINNER

    @field_validator("message")
    @classmethod
    def no_whitespace(cls, value):
        if not value.strip():
            raise ValueError("Message cannot be empty or whitespace only.")
        return value.strip()

class StudyRequest(BaseModel):
    session_id: Optional[UUID] = None
    topic: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)
    difficulty: Difficulty = Difficulty.BEGINNER

    @field_validator("topic")
    @classmethod
    def topic_not_blank(cls, value):
        if not value.strip():
            raise ValueError("Topic cannot be empty.")
        return value.strip()

class MCQRequest(StudyRequest):
    count: int = Field(default=5, ge=1, le=10)

class VivaRequest(StudyRequest):
    count: int = Field(default=5, ge=1, le=10)

class SummaryRequest(BaseModel):
    session_id: Optional[UUID] = None
    text: str = Field(min_length=1, max_length=MAX_SUMMARY_CHARS)
    difficulty: Difficulty = Difficulty.BEGINNER

    @field_validator("text")
    @classmethod
    def text_not_blank(cls, value):
        if not value.strip():
            raise ValueError("Text cannot be empty.")
        return value.strip()

class FeedbackRequest(BaseModel):
    message_id: int = Field(gt=0)
    rating: int

    @field_validator("rating")
    @classmethod
    def valid_rating(cls, value):
        if value not in (-1, 1):
            raise ValueError("Rating must be +1 or -1.")
        return value


class StudyToolRequest(BaseModel):
    tool: Literal["exam", "step", "flashcards", "code", "simplify", "compare", "diagram"]
    question: Optional[str] = Field(default=None, max_length=MAX_MESSAGE_CHARS)
    topic: Optional[str] = Field(default=None, max_length=MAX_MESSAGE_CHARS)
    subject: Optional[str] = Field(default=None, max_length=200)
    material: Optional[str] = Field(default=None, max_length=MAX_SUMMARY_CHARS)
    answer_format: Optional[Literal["2-mark", "5-mark", "10-mark", "long-form", "quick-revision"]] = None
    diagram_type: Literal["flowchart", "concept-map", "mind-map", "architecture", "weighted-graph"] = "flowchart"
    count: int = Field(default=5, ge=1, le=20)
    topic_a: Optional[str] = Field(default=None, max_length=MAX_MESSAGE_CHARS)
    topic_b: Optional[str] = Field(default=None, max_length=MAX_MESSAGE_CHARS)
    code: Optional[str] = Field(default=None, max_length=MAX_SUMMARY_CHARS)
    language: Optional[Literal["Java", "Python", "C", "C++", "JavaScript"]] = None
    code_action: Optional[Literal["explain", "simple", "bugs", "io"]] = None
    source_answer: Optional[str] = Field(default=None, max_length=MAX_SUMMARY_CHARS)
    simplify_level: Optional[Literal["very-simple", "beginner", "intermediate", "advanced"]] = None
    difficulty: Difficulty = Difficulty.BEGINNER

    @field_validator("question", "topic", "subject", "material", "topic_a", "topic_b", "code", "source_answer")
    @classmethod
    def optional_text_not_blank(cls, value):
        return value.strip() if value and value.strip() else value


class PracticeRequest(BaseModel):
    subject: Optional[str] = Field(default=None, max_length=200)
    topics: list[str] = Field(min_length=1, max_length=10)
    count: int = Field(default=5, ge=1, le=10)
    difficulty: Difficulty = Difficulty.BEGINNER

    @field_validator("topics")
    @classmethod
    def clean_topics(cls, values):
        cleaned = [value.strip() for value in values if value.strip()]
        if not cleaned:
            raise ValueError("Enter at least one topic.")
        if any(len(value) > MAX_MESSAGE_CHARS for value in cleaned):
            raise ValueError("Each topic is too long.")
        return cleaned


class PracticeAnswerRequest(BaseModel):
    choice: str = Field(min_length=1, max_length=1000)

    @field_validator("choice")
    @classmethod
    def choice_not_blank(cls, value):
        return value.strip()


class BookmarkRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=MAX_SUMMARY_CHARS)
    source: str = Field(default="answer", max_length=40)

    @field_validator("title", "content", "source")
    @classmethod
    def bookmark_fields_not_blank(cls, value):
        return value.strip()


class FlashcardSetRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    topic: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)
    cards: list[dict[str, str]] = Field(min_length=1, max_length=20)

    @field_validator("cards")
    @classmethod
    def valid_cards(cls, values):
        for card in values:
            if not card.get("question", "").strip() or not card.get("answer", "").strip():
                raise ValueError("Each flashcard needs a question and answer.")
        return values


class RenameSessionRequest(BaseModel):
    title: str = Field(min_length=1, max_length=120)

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value):
        return value.strip()


class VideoSearchRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=200)
    language: Literal["en", "hi", "bn", "ta", "te", "kn", "ml", "mr", "gu", "ur", "es", "fr"] = "en"

    @field_validator("topic")
    @classmethod
    def topic_not_blank(cls, value):
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Enter a topic with at least two characters.")
        return value
