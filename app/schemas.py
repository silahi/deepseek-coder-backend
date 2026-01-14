# File: backend/app/schemas.py
"""Pydantic request and response schemas."""
from typing import Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message or instruction")
    context: Optional[str] = Field(None, description="Optional context or file snippets")
    language: Optional[str] = Field(None, description="Programming language hint, e.g., 'python'")


class ChatResponse(BaseModel):
    response: str
