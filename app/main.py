# File: backend/app/main.py
"""FastAPI application entrypoint."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
import logging

from .api import router
from .config import settings

logger = logging.getLogger("uvicorn.access")

app = FastAPI(title="DeepSeek Coder - Backend", version="1.0.0")

# Security: allow only localhost origins by default
origins = [
    "http://localhost",
    "http://127.0.0.1",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# Small optimization for response payloads
app.add_middleware(GZipMiddleware, minimum_size=1000)

app.include_router(router, prefix="")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    try:
        response = await call_next(request)
        return response
    except Exception as exc:  # pragma: no cover - top-level error handling
        logger.exception("Unhandled exception during request")
        raise


@app.on_event("startup")
async def on_startup():
    logger.setLevel(settings.LOG_LEVEL)
    logger.info("Starting DeepSeek Coder backend")
    logger.info(f"Ollama URL: {settings.OLLAMA_URL}")


# Expose for uvicorn to discover
__all__ = ["app"]
