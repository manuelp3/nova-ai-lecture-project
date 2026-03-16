"""
/api/ingest — accepts YouTube URL, PDF, audio, or raw text.
Returns a transcript ready for course generation.
"""

from fastapi import APIRouter, HTTPException
from models.schemas import IngestRequest, InputType, TranscriptResponse
from services import ingest as ingest_svc

router = APIRouter()


@router.post("/", response_model=TranscriptResponse)
async def ingest(req: IngestRequest):
    try:
        if req.input_type == InputType.youtube:
            if not req.youtube_url:
                raise HTTPException(400, "youtube_url is required")
            transcript, title = ingest_svc.extract_youtube_transcript(req.youtube_url)

        elif req.input_type == InputType.pdf:
            if not req.file_content_b64 or not req.filename:
                raise HTTPException(400, "file_content_b64 and filename are required for PDF")
            transcript, title = ingest_svc.extract_pdf_text(req.file_content_b64, req.filename)

        elif req.input_type == InputType.audio:
            if not req.file_content_b64 or not req.filename:
                raise HTTPException(400, "file_content_b64 and filename are required for audio")
            transcript, title = ingest_svc.transcribe_audio_file(req.file_content_b64, req.filename)

        elif req.input_type == InputType.text:
            if not req.raw_text:
                raise HTTPException(400, "raw_text is required")
            transcript, title = ingest_svc.process_raw_text(req.raw_text)

        else:
            raise HTTPException(400, f"Unsupported input type: {req.input_type}")

        return TranscriptResponse(
            transcript=transcript,
            source_title=title,
            word_count=len(transcript.split()),
        )

    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception as e:
        raise HTTPException(500, f"Ingestion failed: {str(e)}")
