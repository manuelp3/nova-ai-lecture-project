"""
/api/tutor — AI tutor powered by Amazon Nova (multi-turn).
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from models.schemas import TutorRequest
from services import nova

router = APIRouter()


class TutorResponse(BaseModel):
    answer: str


@router.post("/ask", response_model=TutorResponse)
async def ask_tutor(req: TutorRequest):
    if not req.question.strip():
        raise HTTPException(400, "Question cannot be empty")

    history = [{"role": m.role, "content": m.content} for m in req.history]

    try:
        answer = nova.tutor_answer(
            question=req.question,
            course_title=req.course_title,
            transcript_excerpt=req.transcript_excerpt,
            history=history,
        )
        return TutorResponse(answer=answer)
    except Exception as e:
        raise HTTPException(500, f"Tutor error: {str(e)}")
