"""Workflows API: list workflows, get details, and timeline."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..db.session import get_db
from ..models import Workflow, WorkflowLog, WorkflowStep

router = APIRouter()


def _step_status_for_timeline(status: str) -> str:
    """Map step status to timeline display (e.g. COMPLETED -> SUCCESS)."""
    if status == "COMPLETED":
        return "SUCCESS"
    return status or "PENDING"


@router.get("")
async def list_workflows(db: AsyncSession = Depends(get_db)):
    """Return all workflows (id, report_id, state, tax_due, status, created_at)."""
    result = await db.execute(
        select(Workflow).order_by(Workflow.created_at.desc())
    )
    workflows = result.scalars().all()
    return [
        {
            "id": int(w.id),
            "report_id": int(w.report_id),
            "state": str(w.state),
            "taxable_revenue": float(getattr(w, "taxable_revenue", 0)),
            "tax_due": float(w.tax_due),
            "status": str(w.status),
            "created_at": w.created_at.isoformat() if w.created_at else None,
        }
        for w in workflows
    ]


@router.get("/{workflow_id}")
async def get_workflow(workflow_id: int, db: AsyncSession = Depends(get_db)):
    """Return a single workflow with steps and logs."""
    result = await db.execute(
        select(Workflow)
        .options(
            selectinload(Workflow.steps),
            selectinload(Workflow.logs),
        )
        .where(Workflow.id == workflow_id)
    )
    w = result.scalars().first()
    if not w:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )
    return {
        "id": int(w.id),
        "report_id": int(w.report_id),
        "state": str(w.state),
        "taxable_revenue": float(getattr(w, "taxable_revenue", 0)),
        "tax_due": float(w.tax_due),
        "status": str(w.status),
        "created_at": w.created_at.isoformat() if w.created_at else None,
        "steps": [
            {
                "id": int(s.id),
                "step_name": str(s.step_name or ""),
                "status": str(s.status or ""),
                "retries": int(s.retries or 0),
                "error": str(s.error) if s.error else None,
                "started_at": s.started_at.isoformat() if s.started_at else None,
                "completed_at": s.completed_at.isoformat() if s.completed_at else None,
            }
            for s in w.steps
        ],
        "logs": [
            {
                "id": int(lg.id),
                "message": str(lg.message or ""),
                "timestamp": lg.timestamp.isoformat() if lg.timestamp else None,
            }
            for lg in w.logs
        ],
    }


@router.get("/{workflow_id}/timeline")
async def get_workflow_timeline(
    workflow_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Return workflow steps in chronological order (by started_at) for timeline display."""
    workflow_result = await db.execute(
        select(Workflow).where(Workflow.id == workflow_id)
    )
    w = workflow_result.scalars().first()
    if not w:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    steps_result = await db.execute(
        select(WorkflowStep)
        .where(WorkflowStep.workflow_id == workflow_id)
        .order_by(WorkflowStep.started_at)
    )
    steps = steps_result.scalars().all()

    timeline = [
        {
            "step": s.step_name,
            "status": _step_status_for_timeline(s.status),
            "retries": s.retries,
            "started_at": s.started_at.isoformat() if s.started_at else None,
            "completed_at": s.completed_at.isoformat() if s.completed_at else None,
        }
        for s in steps
    ]

    return {
        "workflow_id": workflow_id,
        "timeline": timeline,
    }
