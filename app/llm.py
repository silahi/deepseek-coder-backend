# File: backend/app/llm.py
"""Ollama integration helper functions."""
from typing import Optional, Tuple
import requests
import logging

from .config import settings

logger = logging.getLogger(__name__)


class OllamaError(Exception):
    def __init__(self, message: str, kind: str = "error"):
        super().__init__(message)
        self.kind = kind


def _build_messages(system_prompt: str, user_prompt: str) -> list:
    # Ollama chat API expects messages like [{"role":"system","content":...}, ...]
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def generate_from_ollama(system_prompt: str, user_prompt: str, model: str, timeout: int = 30) -> str:
    """Synchronous call to local Ollama REST API (/api/chat).

    Raises OllamaError on network or service problems.
    Returns the assistant content string on success.
    """
    url = f"{settings.OLLAMA_URL.rstrip('/')}/api/chat"

    payload = {
        "model": model,
        "messages": _build_messages(system_prompt, user_prompt),
        "options": {"max_tokens": 2048},
    }

    headers = {"Content-Type": "application/json"}
    # If a cloud-style API key is configured for Ollama, provide it
    if settings.OLLAMA_API_KEY:
        headers["Authorization"] = f"Bearer {settings.OLLAMA_API_KEY}"

    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=timeout)
    except requests.Timeout as exc:  # pragma: no cover - network timeout path
        logger.exception("Ollama request timed out")
        raise OllamaError("Ollama timeout", kind="timeout") from exc
    except requests.RequestException as exc:  # pragma: no cover - network error path
        logger.exception("Ollama request error")
        raise OllamaError("Ollama request failed", kind="network") from exc

    # Check HTTP status codes
    if not resp.ok:
        logger.error("Ollama returned non-200 status: %s - %s", resp.status_code, resp.text)
        raise OllamaError("Ollama service returned error", kind="service")

    data = resp.json()

    # Ollama /api/chat responds with `message` field in many variants; attempt to read known shapes
    # Common shapes: {"message": {"content": "..."}} or {"choices": [{"message": {"content":"..."}}]}
    content = None
    if isinstance(data, dict):
        if "message" in data and isinstance(data["message"], dict):
            content = data["message"].get("content")
        elif "choices" in data and isinstance(data["choices"], list) and data["choices"]:
            first = data["choices"][0]
            if isinstance(first, dict):
                msg = first.get("message") or first.get("text")
                if isinstance(msg, dict):
                    content = msg.get("content")
                elif isinstance(msg, str):
                    content = msg
        elif "result" in data and isinstance(data["result"], str):
            content = data["result"]

    if content is None:
        logger.error("Unexpected Ollama response shape: %s", data)
        raise OllamaError("Unexpected Ollama response", kind="service")

    return content.strip()
