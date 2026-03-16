"""
/api/course — takes a transcript, returns a full structured course.
"""

from fastapi import APIRouter, HTTPException
from models.schemas import GenerateRequest, CourseResponse
from services import nova

router = APIRouter()


@router.post("/generate", response_model=CourseResponse)
async def generate_course(req: GenerateRequest):
    if not req.transcript or len(req.transcript.strip()) < 100:
        raise HTTPException(400, "Transcript is too short to generate a course")

    try:
        raw = nova.generate_course_structure(req.transcript)
    except Exception as e:
        raise HTTPException(500, f"Course generation failed: {str(e)}")

    # Validate and return — Pydantic will catch schema mismatches
    try:
        return CourseResponse(**raw)
    except Exception as e:
        raise HTTPException(500, f"Nova returned unexpected format: {str(e)}\n\nRaw: {str(raw)[:500]}")
