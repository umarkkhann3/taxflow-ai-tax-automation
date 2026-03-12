from datetime import datetime
from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession

from ..logs.logger import get_logger
from ..models import Workflow, WorkflowLog, WorkflowStep, WorkflowStatus
from ..services.tax_calculation import calculate_tax_due

logger = get_logger(__name__)

StepName = Literal[
    "Load Sales Report",
    "Aggregate Revenue",
    "Fetch Tax Rule",
    "Evaluate Nexus Threshold",
    "Calculate Tax Due",
    "Create Filing Record",
    "Submit Portal Filing",
    "Validate Confirmation",
    "Update Workflow Status",
    "Write Audit Logs",
]


async def _append_log(db: AsyncSession, workflow: Workflow, message: str) -> None:
    log_entry = WorkflowLog(workflow_id=workflow.id, message=message)
    db.add(log_entry)
    await db.flush()
    logger.info("workflow %s - %s", workflow.id, message)


async def _start_step(db: AsyncSession, workflow: Workflow, step_name: str) -> WorkflowStep:
    step = WorkflowStep(
        workflow_id=workflow.id,
        step_name=step_name,
        status="PROCESSING",
        started_at=datetime.utcnow(),
    )
    db.add(step)
    await db.flush()
    await _append_log(db, workflow, f"Started step: {step_name}")
    return step


async def _complete_step(
    db: AsyncSession, workflow: Workflow, step: WorkflowStep, *, error: str | None = None
) -> None:
    step.completed_at = datetime.utcnow()
    if error:
        step.status = "FAILED"
        step.error = error
        await _append_log(db, workflow, f"Step failed: {step.step_name} - {error}")
    else:
        step.status = "COMPLETED"
        await _append_log(db, workflow, f"Completed step: {step.step_name}")
    await db.flush()


async def run_workflow(db: AsyncSession, workflow: Workflow) -> Workflow:
    """
    Minimal deterministic workflow runner focusing on calculation + logging.
    Browser automation and AI are wired separately.
    """
    if workflow.status not in {WorkflowStatus.PENDING.value, WorkflowStatus.RETRYING.value}:
        return workflow

    workflow.status = WorkflowStatus.PROCESSING.value
    await db.flush()

    try:
        # Calculate Tax Due
        calc_step = await _start_step(db, workflow, "Calculate Tax Due")
        workflow.tax_due = calculate_tax_due(workflow.tax_due, 1.0)  # placeholder
        await _complete_step(db, workflow, calc_step)

        workflow.status = WorkflowStatus.COMPLETED.value
        await _append_log(db, workflow, "Workflow completed successfully")
        await db.commit()
    except Exception as exc:  # noqa: BLE001
        logger.exception("Workflow %s failed", workflow.id)
        workflow.status = WorkflowStatus.FAILED.value
        await _append_log(db, workflow, f"Workflow failed: {exc}")
        await db.commit()

    return workflow

