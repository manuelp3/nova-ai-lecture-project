"""
Amazon Nova service — all LLM calls go through here.
Model: amazon.nova-lite-v1:0 via AWS Bedrock converse API.

To switch to a more powerful model (e.g. for complex lectures), change MODEL_ID
to "amazon.nova-pro-v1:0". Nova Lite is fast + cheap for hackathon demos.
"""

import json
import boto3
from botocore.exceptions import ClientError

MODEL_ID = "amazon.nova-lite-v1:0"

# boto3 picks up credentials from:
#   1. Environment: AWS_ACCESS_KEY_ID + AWS_SECRET_ACCESS_KEY + AWS_DEFAULT_REGION
#   2. ~/.aws/credentials  (aws configure)
#   3. IAM role (if on EC2/Lambda)
_client = None


def get_client():
    global _client
    if _client is None:
        _client = boto3.client("bedrock-runtime", region_name="us-east-1")
    return _client


def _invoke(system_prompt: str, user_message: str, max_tokens: int = 4096) -> str:
    """
    Single-turn call to Nova via the Bedrock Converse API.
    Returns the text of the first content block.
    """
    body = {
        "system": [{"text": system_prompt}],
        "messages": [{"role": "user", "content": [{"text": user_message}]}],
        "inferenceConfig": {
            "maxTokens": max_tokens,
            "temperature": 0.4,
            "topP": 0.9,
        },
    }
    try:
        resp = get_client().converse(modelId=MODEL_ID, **body)
        return resp["output"]["message"]["content"][0]["text"]
    except ClientError as e:
        raise RuntimeError(f"Bedrock error: {e.response['Error']['Message']}") from e


def _invoke_multi_turn(
    system_prompt: str,
    messages: list[dict],
    max_tokens: int = 1024,
) -> str:
    """Multi-turn call for the AI tutor."""
    body = {
        "system": [{"text": system_prompt}],
        "messages": messages,
        "inferenceConfig": {"maxTokens": max_tokens, "temperature": 0.5},
    }
    try:
        resp = get_client().converse(modelId=MODEL_ID, **body)
        return resp["output"]["message"]["content"][0]["text"]
    except ClientError as e:
        raise RuntimeError(f"Bedrock error: {e.response['Error']['Message']}") from e


# ── Course generation calls ───────────────────────────────────────────────────

SYSTEM_COURSE = """You are an expert instructional designer and educator.
You receive lecture transcripts and produce structured educational content.
Always respond with valid JSON only — no markdown fences, no preamble."""


def generate_course_structure(transcript: str) -> dict:
    """
    One big Nova call that returns the full course JSON.
    We do it in one shot to stay within hackathon time constraints.
    For production, split into parallel calls per section.
    """
    prompt = f"""
Analyze this lecture transcript and generate a complete mini-course.

TRANSCRIPT:
{transcript[:12000]}

Return a single JSON object exactly matching this schema (no extra keys):
{{
  "course_title": "string — concise title for the course",
  "course_summary": "string — 2-3 sentence overview",
  "lessons": [
    {{
      "number": 1,
      "title": "string",
      "summary": "string — 3-5 sentences explaining the lesson",
      "key_concepts": ["list", "of", "4-6", "terms"],
      "estimated_minutes": 10
    }}
  ],
  "quiz": [
    {{
      "question": "string",
      "options": ["A option", "B option", "C option", "D option"],
      "correct_index": 0,
      "explanation": "string — why this answer is correct"
    }}
  ],
  "flashcards": [
    {{
      "term": "string",
      "definition": "string — clear, concise definition"
    }}
  ],
  "homework": [
    {{
      "type": "project|research|practice",
      "title": "string",
      "description": "string — specific, actionable assignment",
      "estimated_hours": 1.5
    }}
  ]
}}

Rules:
- Generate 4-6 lessons covering the full lecture chronologically
- Generate 8-10 quiz questions testing real comprehension (not trivia)
- Generate 12-16 flashcards for key terms and concepts
- Generate 3 homework assignments (one of each type)
- Make everything specific to THIS lecture's content
- Return ONLY the JSON object, nothing else
"""
    raw = _invoke(SYSTEM_COURSE, prompt, max_tokens=6000)

    # Strip accidental markdown fences if Nova adds them
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip().rstrip("```").strip()

    return json.loads(raw)


# ── AI Tutor call ─────────────────────────────────────────────────────────────

def tutor_answer(
    question: str,
    course_title: str,
    transcript_excerpt: str,
    history: list[dict],
) -> str:
    system = f"""You are an expert AI tutor helping a student understand the course: "{course_title}".
You have access to this excerpt from the lecture transcript:

---
{transcript_excerpt[:2000]}
---

Guidelines:
- Be clear, direct, and encouraging
- Use concrete examples and analogies
- Keep answers concise (3-6 sentences) unless the student asks for more detail
- If asked for a practice problem, generate one relevant to the course content
- If you don't know something, say so rather than guessing
"""
    bedrock_messages = []
    for msg in history[-6:]:  # last 6 turns for context window efficiency
        bedrock_messages.append({
            "role": msg["role"],
            "content": [{"text": msg["content"]}],
        })
    bedrock_messages.append({"role": "user", "content": [{"text": question}]})

    return _invoke_multi_turn(system, bedrock_messages, max_tokens=800)
