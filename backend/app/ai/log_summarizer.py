"""AI-assisted summarization of workflow logs."""

from .llm_client import LLMClient

PROMPT_TEMPLATE = """Summarize the following workflow logs in plain English.

Logs:
{logs}

Return short explanation of what happened."""


class LogSummarizer:
    """Use a local LLM to summarize a list of log messages."""

    def __init__(self, llm_client: LLMClient | None = None):
        self._client = llm_client or LLMClient()

    async def summarize(self, logs: list[str]) -> str:
        """Return a short plain-English summary of the logs."""
        logs_text = "\n".join(logs) if logs else "(no logs)"
        prompt = PROMPT_TEMPLATE.format(logs=logs_text)
        return await self._client.generate(prompt)
