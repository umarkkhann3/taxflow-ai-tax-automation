"""AI endpoints: exception analysis and log summarization (Ollama)."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..ai.exception_analyzer import ExceptionAnalyzer
from ..ai.log_summarizer import LogSummarizer

router = APIRouter()

_analyzer = ExceptionAnalyzer()
_summarizer = LogSummarizer()


class AnalyzeExceptionRequest(BaseModel):
    step_name: str
    error_message: str


class AnalyzeExceptionResponse(BaseModel):
    analysis: str


class SummarizeLogsRequest(BaseModel):
    logs: list[str]


class SummarizeLogsResponse(BaseModel):
    summary: str


@router.post("/analyze-exception", response_model=AnalyzeExceptionResponse)
async def analyze_exception(payload: AnalyzeExceptionRequest) -> AnalyzeExceptionResponse:
    """Return AI analysis (likely cause, suggested fix, confidence) for a failed step."""
    try:
        analysis = await _analyzer.analyze(
            step_name=payload.step_name,
            error_message=payload.error_message,
        )
        return AnalyzeExceptionResponse(analysis=analysis)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/summarize-logs", response_model=SummarizeLogsResponse)
async def summarize_logs(payload: SummarizeLogsRequest) -> SummarizeLogsResponse:
    """Return a short plain-English summary of the given workflow logs."""
    try:
        summary = await _summarizer.summarize(payload.logs)
        return SummarizeLogsResponse(summary=summary)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
