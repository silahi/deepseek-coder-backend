# File: backend/app/security.py
"""API key authentication dependency."""
from fastapi import Header, HTTPException, status
from typing import Optional
from .config import settings


async def require_api_key(x_api_key: Optional[str] = Header(None)) -> str:
    if not x_api_key or x_api_key != settings.API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")
    return x_api_key
