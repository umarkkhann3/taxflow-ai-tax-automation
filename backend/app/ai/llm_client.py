"""Ollama LLM client for local inference."""

import httpx

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3"


class LLMClient:
    """Async client for Ollama generate API."""

    def __init__(
        self,
        base_url: str = OLLAMA_BASE_URL,
        model: str = OLLAMA_MODEL,
        timeout: float = 60.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    async def generate(self, prompt: str) -> str:
        """
        Send prompt to Ollama API and return generated text.
        POST http://localhost:11434/api/generate
        """
        async with httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout) as client:
            response = await client.post(
                "/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                },
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
