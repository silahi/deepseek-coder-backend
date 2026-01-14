# File: backend/app/api.py
"""API router and endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from requests import RequestException
import logging

from .schemas import ChatRequest, ChatResponse
from .security import require_api_key
from .llm import generate_from_ollama, OllamaError
from .prompt import build_prompt
from .config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(body: ChatRequest, api_key: str = Depends(require_api_key)) -> ChatResponse:
    """Accepts a code-related message and returns an assistant response."""
    # Build system + user prompt
    system_prompt, user_prompt = build_prompt(body.message, body.context, body.language)

    try:
        response_text = generate_from_ollama(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=settings.MODEL_NAME,
            timeout=settings.OLLAMA_TIMEOUT,
        )
    except OllamaError as e:
        logger.error("Ollama call failed: %s", str(e))
        if e.kind == "timeout":
            raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="Ollama request timed out")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Ollama service unavailable")
    except RequestException as e:
        logger.exception("Network error calling Ollama")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    return ChatResponse(response=response_text)
