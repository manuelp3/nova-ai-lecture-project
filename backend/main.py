"""
Lectura.ai — Backend API
Turns any lecture into a full course using Amazon Nova on AWS Bedrock.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import ingest, course, tutor

app = FastAPI(
    title="Lectura.ai API",
    description="Transform lectures into structured courses using Amazon Nova",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest.router, prefix="/api/ingest", tags=["ingest"])
app.include_router(course.router, prefix="/api/course", tags=["course"])
app.include_router(tutor.router, prefix="/api/tutor", tags=["tutor"])


@app.get("/health")
def health():
    return {"status": "ok", "model": "amazon.nova-lite-v1:0"}
