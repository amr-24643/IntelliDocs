import json
import logging
from typing import Any

from app.config import get_settings

logger = logging.getLogger(__name__)


class GeminiError(RuntimeError):
    pass


def generate_json(prompt: str) -> Any:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise GeminiError("Gemini API key is not configured")
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                response_mime_type="application/json",
            ),
        )
        text = response.text.strip()
        return json.loads(text)
    except GeminiError:
        raise
    except Exception as exc:
        logger.error("Gemini JSON request failed (%s)", type(exc).__name__)
        raise GeminiError("Gemini request failed; check backend credentials and provider availability") from exc


def generate_text(prompt: str) -> str:
    settings = get_settings()
    if not settings.gemini_api_key:
        raise GeminiError("Gemini API key is not configured")
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.2),
        )
        text = (response.text or "").strip()
        if not text:
            raise GeminiError("Gemini returned an empty response")
        return text
    except GeminiError:
        raise
    except Exception as exc:
        logger.error("Gemini JSON request failed (%s)", type(exc).__name__)
        raise GeminiError("Gemini request failed; check backend credentials and provider availability") from exc
