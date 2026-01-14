# File: backend/app/prompt.py
"""Prompt engineering utilities and system prompt text."""
from typing import Tuple, Optional
from .config import settings


SYSTEM_PROMPT = """
You are DeepSeek-Coder, a precise, conservative, and security-minded coding assistant.
Follow these strict rules:
1. Always produce clean, well-formatted code that follows common best practices for the requested language.
2. Do NOT hallucinate — if you do not have enough information, say you don't know or request clarification.
3. Respect the provided context and do not invent files or facts not present in the context.
4. Keep responses focused on code or clear, concise explanations related to the request.
5. When returning code, include only the code block unless the user explicitly asked for explanations.
6. Use safe defaults; avoid risky operations or secret leakage.
7. If asked to modify or create code, include a short summary (1-2 lines) and the code itself.
""".strip()


def _truncate_context(context: Optional[str], max_chars: int) -> Optional[str]:
    if context is None:
        return None
    if len(context) <= max_chars:
        return context
    # Keep the end of context (often where recent edits are) but include a header note
    truncated = context[-max_chars:]
    return "...[TRUNCATED CONTEXT]...\n" + truncated


def build_prompt(message: str, context: Optional[str], language: Optional[str] = None) -> Tuple[str, str]:
    """Return (system_prompt, user_prompt)."""
    ctx = _truncate_context(context, settings.MAX_CONTEXT_SIZE)

    # Build the user prompt combining message, language hint, and optional context
    user_parts = [f"User request: {message}"]
    if language:
        user_parts.append(f"Language: {language}")
    if ctx:
        user_parts.append("Context:\n" + ctx)

    user_prompt = "\n\n".join(user_parts)

    return (SYSTEM_PROMPT, user_prompt)
