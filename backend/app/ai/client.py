from collections.abc import Sequence

import httpx

from ..core.config import get_settings


settings = get_settings()


async def call_ai_model(messages: Sequence[dict[str, str]]) -> str:
    """
    Very small abstraction over either OpenAI or Ollama.
    Returns the model's response content as plain text.
    """
    if not settings.ai_provider:
        # AI disabled; return a placeholder explanation.
        return "AI provider not configured; no analysis available."

    if settings.ai_provider == "openai":
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.openai_api_key)
        resp = await client.chat.completions.create(
            model=settings.openai_model,
            messages=list(messages),
        )
        return resp.choices[0].message.content or ""

    if settings.ai_provider == "ollama":
        async with httpx.AsyncClient(base_url=settings.ollama_base_url, timeout=60) as client:
            resp = await client.post(
                "/v1/chat/completions",
                json={"model": settings.ollama_model, "messages": list(messages)},
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    return "Unsupported AI provider configured."

