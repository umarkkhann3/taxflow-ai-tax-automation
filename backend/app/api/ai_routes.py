from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..ai.exception_analyzer import analyze_exception
from ..ai.log_summarizer import summarize_logs

router = APIRouter(prefix="/ai", tags=["ai"])


class ExceptionAnalysisRequest(BaseModel):
    step_name: str
    error_message: str
    context: str | None = None


class ExceptionAnalysisResponse(BaseModel):
    likely_cause: str
    suggested_action: str
    confidence: str


class LogSummaryRequest(BaseModel):
    logs: list[str]


class LogSummaryResponse(BaseModel):
    summary: str


@router.post("/analyze-exception", response_model=ExceptionAnalysisResponse)
async def analyze_exception_route(payload: ExceptionAnalysisRequest) -> dict:
    try:
        data = await analyze_exception(
            step_name=payload.step_name,
            error_message=payload.error_message,
            context=payload.context,
        )
        return data
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/summarize-logs", response_model=LogSummaryResponse)
async def summarize_logs_route(payload: LogSummaryRequest) -> dict:
    summary = await summarize_logs(payload.logs)
    return {"summary": summary}

