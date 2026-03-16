"""
Content ingestion service.
Handles: YouTube URLs, PDFs, audio files, plain text.
"""

import base64
import io
import re
import tempfile
import os
from pathlib import Path


# ── YouTube ───────────────────────────────────────────────────────────────────

def extract_youtube_transcript(url: str) -> tuple[str, str]:
    """
    Returns (transcript_text, video_title).
    Uses youtube-transcript-api (no API key needed for public videos).
    Falls back to yt-dlp + Whisper if captions unavailable.
    """
    from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound
    from youtube_transcript_api.formatters import TextFormatter

    video_id = _parse_youtube_id(url)
    if not video_id:
        raise ValueError(f"Could not parse YouTube video ID from: {url}")

    # Try to get existing captions first (fast, free)
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        formatter = TextFormatter()
        text = formatter.format_transcript(transcript_list)
        title = _get_youtube_title(url)
        return text, title
    except NoTranscriptFound:
        pass

    # Fallback: download audio + run Whisper locally
    return _whisper_transcribe_youtube(url)


def _parse_youtube_id(url: str) -> str | None:
    patterns = [
        r"(?:youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{11})",
        r"youtube\.com/embed/([A-Za-z0-9_-]{11})",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return None


def _get_youtube_title(url: str) -> str:
    try:
        import yt_dlp
        with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(url, download=False)
            return info.get("title", "Untitled Lecture")
    except Exception:
        return "YouTube Lecture"


def _whisper_transcribe_youtube(url: str) -> tuple[str, str]:
    """Download audio with yt-dlp, transcribe with OpenAI Whisper."""
    import yt_dlp
    import whisper

    with tempfile.TemporaryDirectory() as tmpdir:
        audio_path = os.path.join(tmpdir, "audio.mp3")
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": audio_path,
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "64",
            }],
            "quiet": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url)
            title = info.get("title", "Untitled Lecture")

        model = whisper.load_model("base")  # use "small" for better accuracy
        result = model.transcribe(audio_path)
        return result["text"], title


# ── PDF ───────────────────────────────────────────────────────────────────────

def extract_pdf_text(file_content_b64: str, filename: str) -> tuple[str, str]:
    """
    Extract text from a PDF (slides or notes).
    Returns (text, title).
    """
    import pdfplumber

    raw_bytes = base64.b64decode(file_content_b64)
    text_parts = []

    with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"[Slide/Page {i+1}]\n{page_text.strip()}")

    full_text = "\n\n".join(text_parts)
    title = Path(filename).stem.replace("-", " ").replace("_", " ").title()
    return full_text, title


# ── Audio file ────────────────────────────────────────────────────────────────

def transcribe_audio_file(file_content_b64: str, filename: str) -> tuple[str, str]:
    """
    Transcribe an uploaded audio file using Whisper.
    Supports: mp3, mp4, wav, m4a, ogg, webm.
    """
    import whisper

    raw_bytes = base64.b64decode(file_content_b64)
    suffix = Path(filename).suffix or ".mp3"

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(raw_bytes)
        tmp_path = tmp.name

    try:
        model = whisper.load_model("base")
        result = model.transcribe(tmp_path)
        title = Path(filename).stem.replace("-", " ").replace("_", " ").title()
        return result["text"], title
    finally:
        os.unlink(tmp_path)


# ── Plain text ────────────────────────────────────────────────────────────────

def process_raw_text(text: str) -> tuple[str, str]:
    """Pass-through for pasted notes or transcript text."""
    # Try to infer a title from the first line
    first_line = text.strip().split("\n")[0][:80]
    title = first_line if len(first_line) > 5 else "Lecture Notes"
    return text, title
