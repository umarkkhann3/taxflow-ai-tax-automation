"""Workflow execution engine: run workflows step-by-step and record progress."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..automation.portal_automation import PortalAutomation
from ..models import StateRevenueSummary, TaxRule, Workflow, WorkflowLog, WorkflowStep, WorkflowStatus
from ..models.tax_payload import TaxFilingPayload

MAX_RETRIES = 3


async def _append_log(db: AsyncSession, workflow: Workflow, message: str) -> None:
    """Insert a log entry into workflow_logs."""
    log_entry = WorkflowLog(workflow_id=workflow.id, message=message)
    db.add(log_entry)
    await db.flush()


async def log_step_start(
    db: AsyncSession,
    workflow: Workflow,
    step_name: str,
    log_message: str,
) -> WorkflowStep:
    """Create a WorkflowStep record (status PROCESSING) and a workflow_logs entry."""
    step = WorkflowStep(
        workflow_id=workflow.id,
        step_name=step_name,
        status="PROCESSING",
        started_at=datetime.utcnow(),
    )
    db.add(step)
    await db.flush()
    await _append_log(db, workflow, log_message)
    return step


async def log_step_success(
    db: AsyncSession,
    workflow: Workflow,
    step: WorkflowStep,
    message: str,
) -> None:
    """Mark step as COMPLETED, set completed_at, and add a log entry."""
    step.status = "COMPLETED"
    step.completed_at = datetime.utcnow()
    await db.flush()
    await _append_log(db, workflow, message)


async def log_step_failure(
    db: AsyncSession,
    workflow: Workflow,
    step: WorkflowStep,
    error: str,
) -> None:
    """Mark step as FAILED, set error and completed_at, set workflow to FAILED, and log."""
    step.status = "FAILED"
    step.error = error
    step.completed_at = datetime.utcnow()
    workflow.status = WorkflowStatus.FAILED.value
    await db.flush()
    await _append_log(db, workflow, f"Step failed: {step.step_name} - {error}")


class WorkflowRunner:
    """Runs a workflow through load_report → fetch_tax_rule → calculate_tax → submit_portal → mark_completed."""

    @staticmethod
    async def run_workflow(db: AsyncSession, workflow: Workflow) -> Workflow:
        """
        Execute workflow steps in order with up to MAX_RETRIES per step.
        Create WorkflowStep and WorkflowLog for each. On final failure after retries,
        set workflow status to FAILED and log "Workflow failed after maximum retries".
        """
        if workflow.status != WorkflowStatus.PENDING.value:
            return workflow

        workflow.status = WorkflowStatus.PROCESSING.value
        await db.flush()

        step = None
        try:
            # 1. load_report
            step = await log_step_start(
                db, workflow, "load_report", "Loading sales report"
            )
            for attempt in range(MAX_RETRIES):
                try:
                    # Step logic (no-op for load_report)
                    await log_step_success(db, workflow, step, "Loading sales report")
                    break
                except Exception as exc:
                    step.retries = attempt + 1
                    await db.flush()
                    await _append_log(
                        db, workflow,
                        f"Step failed: retry attempt {attempt + 1}",
                    )
                    if attempt == MAX_RETRIES - 1:
                        await log_step_failure(db, workflow, step, str(exc))
                        await _append_log(
                            db, workflow,
                            "Workflow failed after maximum retries",
                        )
                        raise

            # 2. fetch_tax_rule
            step = await log_step_start(
                db, workflow, "fetch_tax_rule", "Fetching tax rule"
            )
            for attempt in range(MAX_RETRIES):
                try:
                    await log_step_success(db, workflow, step, "Fetching tax rule")
                    break
                except Exception as exc:
                    step.retries = attempt + 1
                    await db.flush()
                    await _append_log(
                        db, workflow,
                        f"Step failed: retry attempt {attempt + 1}",
                    )
                    if attempt == MAX_RETRIES - 1:
                        await log_step_failure(db, workflow, step, str(exc))
                        await _append_log(
                            db, workflow,
                            "Workflow failed after maximum retries",
                        )
                        raise

            # 3. calculate_tax
            step = await log_step_start(
                db, workflow, "calculate_tax", "Calculating tax due"
            )
            for attempt in range(MAX_RETRIES):
                try:
                    await log_step_success(db, workflow, step, "Calculating tax due")
                    break
                except Exception as exc:
                    step.retries = attempt + 1
                    await db.flush()
                    await _append_log(
                        db, workflow,
                        f"Step failed: retry attempt {attempt + 1}",
                    )
                    if attempt == MAX_RETRIES - 1:
                        await log_step_failure(db, workflow, step, str(exc))
                        await _append_log(
                            db, workflow,
                            "Workflow failed after maximum retries",
                        )
                        raise

            # 4. submit_portal (Playwright)
            step = await log_step_start(
                db, workflow, "submit_portal", "Submitting to portal"
            )
            for attempt in range(MAX_RETRIES):
                try:
                    tax_rule_result = await db.execute(
                        select(TaxRule).where(
                            TaxRule.state == workflow.state,
                            TaxRule.active.is_(True),
                        )
                    )
                    tax_rule = tax_rule_result.scalars().first()
                    if not tax_rule:
                        raise ValueError(
                            f"No active tax rule for state {workflow.state}"
                        )
                    filing_period = getattr(
                        tax_rule, "filing_frequency", "quarterly"
                    )
                    summary_result = await db.execute(
                        select(StateRevenueSummary).where(
                            StateRevenueSummary.report_id == workflow.report_id,
                            StateRevenueSummary.state == workflow.state,
                        )
                    )
                    summary = summary_result.scalars().first()
                    if summary:
                        payload = TaxFilingPayload(
                            taxpayer_name="TaxFlow Demo",
                            business_id="",
                            filing_period=filing_period,
                            gross_sales=float(summary.gross_revenue),
                            taxable_sales=float(summary.taxable_revenue),
                            exempt_sales=max(0, float(summary.gross_revenue) - float(summary.taxable_revenue)),
                            shipping_total=float(summary.shipping_total),
                            discount_total=float(summary.discount_total),
                            tax_due=float(workflow.tax_due),
                            city="",
                            state=workflow.state or "",
                            zip="",
                        )
                        payload_dict = payload.to_dict()
                    else:
                        revenue = getattr(workflow, "taxable_revenue", None) or (
                            workflow.tax_due / (tax_rule.tax_rate / 100) if tax_rule.tax_rate else 0
                        )
                        payload_dict = {
                            "taxpayer_name": "TaxFlow Demo",
                            "business_id": "",
                            "filing_period": filing_period,
                            "gross_sales": revenue,
                            "taxable_sales": revenue,
                            "exempt_sales": 0,
                            "shipping_total": 0,
                            "discount_total": 0,
                            "tax_due": float(workflow.tax_due),
                            "city": "",
                            "state": workflow.state or "",
                            "zip": "",
                        }
                    result = await PortalAutomation.submit_tax_filing(
                        tax_rule.portal_url,
                        payload=payload_dict,
                    )
                    if not result.get("success"):
                        raise RuntimeError(
                            result.get(
                                "error",
                                "Portal submission did not return success",
                            )
                        )
                    confirmation_id = result.get("confirmation_id", "")
                    await _append_log(
                        db,
                        workflow,
                        f"Portal submission successful. Confirmation ID: {confirmation_id}",
                    )
                    await log_step_success(
                        db, workflow, step, "Portal submission successful"
                    )
                    break
                except Exception as exc:
                    step.retries = attempt + 1
                    await db.flush()
                    await _append_log(
                        db, workflow,
                        f"Step failed: retry attempt {attempt + 1}",
                    )
                    if attempt == MAX_RETRIES - 1:
                        await log_step_failure(db, workflow, step, str(exc))
                        await _append_log(
                            db, workflow,
                            "Workflow failed after maximum retries",
                        )
                        raise

            # 5. mark_completed
            workflow.status = WorkflowStatus.COMPLETED.value
            await db.flush()
            await _append_log(db, workflow, "Workflow completed")

        except Exception as exc:
            if step is not None:
                await log_step_failure(db, workflow, step, str(exc))
                try:
                    from ..ai.exception_analyzer import ExceptionAnalyzer
                    analysis = await ExceptionAnalyzer().analyze(
                        step.step_name, str(exc)
                    )
                    await _append_log(
                        db, workflow, f"AI analysis: {analysis}"
                    )
                except Exception:
                    pass
            else:
                workflow.status = WorkflowStatus.FAILED.value
                await _append_log(db, workflow, f"Workflow failed: {exc}")
                await db.flush()
            await db.commit()
            raise

        await db.commit()
        await db.refresh(workflow)
        return workflow
