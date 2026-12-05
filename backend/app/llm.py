"""Thin client for Groq's OpenAI-compatible chat completions API."""
import logging

import httpx
from fastapi import HTTPException

from .config import settings

URL = "https://api.groq.com/openai/v1/chat/completions"
log = logging.getLogger(__name__)


def complete(system: str, prompt: str) -> str:
    if not settings.groq_api_key:
        raise HTTPException(503, "AI features are off. Set GROQ_API_KEY in backend/.env and restart.")
    body = {
        "model": settings.groq_model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        "temperature": 0.6,
        "max_completion_tokens": 2500,
    }
    if settings.groq_model.startswith("openai/gpt-oss"):
        # Reasoning models: keep reasoning short so it leaves room for the answer.
        body["reasoning_effort"] = "low"
    try:
        res = httpx.post(
            URL, json=body, timeout=60,
            headers={"Authorization": f"Bearer {settings.groq_api_key}"},
        )
        res.raise_for_status()
        choice = res.json()["choices"][0]
        text = choice["message"]["content"]
    except httpx.HTTPStatusError as e:
        code = e.response.status_code
        log.warning("Groq returned %s: %s", code, e.response.text[:300])
        if code == 429:
            raise HTTPException(429, "Groq rate limit reached. Try again shortly.")
        if code == 401:
            raise HTTPException(502, "Groq rejected the API key.")
        raise HTTPException(502, f"Groq request failed ({code}). Check GROQ_MODEL.")
    except (httpx.HTTPError, KeyError, IndexError, ValueError):
        raise HTTPException(502, "Could not get a response from Groq.")
    if not text or not text.strip():
        raise HTTPException(502, "Groq returned an empty response. Try again.")
    if choice.get("finish_reason") == "length":
        return text.strip() + "\n\n[Cut off: the reply reached the length limit.]"
    return text.strip()
