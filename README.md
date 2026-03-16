# Lectura.ai

> Turn any lecture into a full mini-course using Amazon Nova

Built for the [Amazon Nova AI Hackathon](https://amazon-nova.devpost.com/).

---

## What it does

Upload a YouTube lecture, PDF slides, or audio recording — Lectura.ai uses **Amazon Nova** to automatically generate:

- **Structured lessons** with summaries and key concepts  
- **Quizzes** with explanations for every answer  
- **Flashcards** for spaced repetition  
- **Homework assignments** (project, research, practice)  
- **AI Tutor** — multi-turn Q&A grounded in the lecture content  

## Architecture

```
User Input (YouTube / PDF / Audio / Text)
        │
        ▼
  FastAPI Backend
        │
        ├── Ingest Service
        │     ├── youtube-transcript-api  (captions)
        │     ├── yt-dlp + Whisper        (audio fallback)
        │     └── pdfplumber              (PDF slides)
        │
        └── Amazon Nova (AWS Bedrock)
              ├── nova-lite-v1:0  →  Course generation
              └── nova-lite-v1:0  →  AI Tutor (multi-turn)
```

## Stack

| Layer | Technology |
|-------|-----------|
| LLM | **Amazon Nova Lite** (`amazon.nova-lite-v1:0`) via AWS Bedrock |
| Backend | FastAPI + Python |
| Transcript | youtube-transcript-api, Whisper (fallback) |
| PDF | pdfplumber |
| Frontend | Vanilla HTML/CSS/JS (no build step needed) |

## Hackathon Category

**Multimodal Understanding** — processes video, audio, PDF, and text inputs to generate structured educational content.

---

## Quickstart

### 1. Clone

```bash
git clone https://github.com/YOUR_USERNAME/lectura-ai
cd lectura-ai
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. AWS credentials

```bash
aws configure
# Region: us-east-1
```

Enable **Amazon Nova Lite** in AWS Console → Bedrock → Model access.

### 4. Run

```bash
uvicorn main:app --reload --port 8000
```

### 5. Open frontend

Open `frontend/index.html` in your browser. Set backend URL to `http://localhost:8000` and click "Test connection".

---

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/ingest/` | POST | Extract transcript from YouTube / PDF / audio |
| `/api/course/generate` | POST | Generate full course from transcript |
| `/api/tutor/ask` | POST | Multi-turn AI tutor |
| `/health` | GET | Health check |

Full docs at `http://localhost:8000/docs` (auto-generated Swagger UI).

---

## Project structure

```
lectura-ai/
├── README.md
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── requirements.txt
│   ├── models/
│   │   └── schemas.py       # Pydantic request/response models
│   ├── services/
│   │   ├── nova.py          # All Amazon Nova / Bedrock calls
│   │   └── ingest.py        # YouTube, PDF, audio extraction
│   └── routers/
│       ├── ingest.py        # POST /api/ingest/
│       ├── course.py        # POST /api/course/generate
│       └── tutor.py         # POST /api/tutor/ask
└── frontend/
    └── index.html           # Complete UI — open directly in browser
```

---

## Amazon Nova usage

All LLM calls use `amazon.nova-lite-v1:0` via the Bedrock Converse API (`boto3`).

To switch to a more powerful model:
```python
# backend/services/nova.py
MODEL_ID = "amazon.nova-pro-v1:0"
```

---

## License

MIT
