# File: backend/app/config.py
"""Application configuration using Pydantic BaseSettings."""
from typing import Optional
from pydantic import BaseSettings, Field, AnyHttpUrl
import logging


class Settings(BaseSettings):
    OLLAMA_URL: AnyHttpUrl = Field(default="http://localhost:11434", description="Base URL for local Ollama server")
    MODEL_NAME: str = Field(default="deepseek-coder:6.7b", description="Default model name to use")
    API_KEY: str = Field(..., description="API key required by clients in x-api-key header")
    OLLAMA_API_KEY: Optional[str] = Field(None, description="Optional Ollama cloud API key (Bearer) if used")
    MAX_CONTEXT_SIZE: int = Field(default=4000, description="Max context size in characters")


    OLLAMA_TIMEOUT: int = Field(default=30, description="Timeout seconds for Ollama HTTP requests")
    LOG_LEVEL: int = Field(default=logging.INFO)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
