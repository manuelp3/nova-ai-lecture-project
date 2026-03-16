"""
Data models for Lectura.ai
"""

from pydantic import BaseModel
from typing import Optional
from enum import Enum


class InputType(str, Enum):
    youtube = "youtube"
    pdf = "pdf"
    audio = "audio"
    text = "text"


# ── Ingest ──────────────────────────────────────────────────────────────────

class IngestRequest(BaseModel):
    input_type: InputType
    # For YouTube
    youtube_url: Optional[str] = None
    # For text/notes pasted directly
    raw_text: Optional[str] = None
    # For file uploads: pass base64 content + filename
    file_content_b64: Optional[str] = None
    filename: Optional[str] = None


class TranscriptResponse(BaseModel):
    transcript: str
    source_title: str
    duration_seconds: Optional[int] = None
    word_count: int


# ── Course generation ────────────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    transcript: str
    source_title: str
    generate_lessons: bool = True
    generate_quiz: bool = True
    generate_flashcards: bool = True
    generate_homework: bool = True


class Lesson(BaseModel):
    number: int
    title: str
    summary: str
    key_concepts: list[str]
    estimated_minutes: int


class QuizQuestion(BaseModel):
    question: str
    options: list[str]
    correct_index: int
    explanation: str


class Flashcard(BaseModel):
    term: str
    definition: str


class HomeworkAssignment(BaseModel):
    type: str          # "project" | "research" | "practice"
    title: str
    description: str
    estimated_hours: float


class CourseResponse(BaseModel):
    course_title: str
    course_summary: str
    lessons: list[Lesson]
    quiz: list[QuizQuestion]
    flashcards: list[Flashcard]
    homework: list[HomeworkAssignment]


# ── AI Tutor ─────────────────────────────────────────────────────────────────

class TutorMessage(BaseModel):
    role: str   # "user" | "assistant"
    content: str


class TutorRequest(BaseModel):
    question: str
    course_title: str
    transcript_excerpt: str        # first ~2000 chars of transcript for context
    history: list[TutorMessage] = []
