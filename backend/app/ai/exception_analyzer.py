"""AI-assisted exception analysis for workflow debugging."""

from .llm_client import LLMClient

PROMPT_TEMPLATE = """You are a system debugging financial workflow automation.

Step that failed:
{step_name}

Error message:
{error_message}

Explain:
1 likely cause
2 suggested fix
3 confidence level."""


class ExceptionAnalyzer:
    """Use a local LLM to analyze workflow step failures."""

    def __init__(self, llm_client: LLMClient | None = None):
        self._client = llm_client or LLMClient()

    async def analyze(self, step_name: str, error_message: str) -> str:
        """Return AI-generated analysis (likely cause, suggested fix, confidence)."""
        prompt = PROMPT_TEMPLATE.format(
            step_name=step_name,
            error_message=error_message,
        )
        return await self._client.generate(prompt)
