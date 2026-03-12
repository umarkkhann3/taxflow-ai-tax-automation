"""Sales report upload and aggregation API (e-commerce schema)."""

import logging

from fastapi import APIRouter, Depends, File, HTTPException, status, UploadFile
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db
from ..models import StateRevenueSummary
from ..services.report_service import REPORTS_DIR, ReportService
from ..services.revenue_aggregation import (
    RevenueAggregationError,
    aggregate_by_state,
    get_report_totals,
    load_and_validate_csv,
)
from ..services.workflow_service import WorkflowService

logger = logging.getLogger(__name__)
router = APIRouter()


def _safe_detail(exc: Exception) -> str:
    try:
        s = str(exc)
        return s[:2000] if s and s.strip() else "Internal server error"
    except Exception:
        return "Internal server error"


@router.post("/upload")
async def upload_report(
    file: UploadFile = File(
        ...,
        description="CSV with e-commerce columns: order_id, destination_state, quantity, unit_price, discount, shipping_amount, taxable_amount, etc.",
    ),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload a sales report CSV (e-commerce schema), validate, aggregate by destination_state,
    store state_revenue_summary rows, create workflows per state (nexus threshold).
    Returns report_id, state summaries, report totals, and workflows_created.
    """
    try:
        if not file or not file.filename or not file.filename.lower().endswith(".csv"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be a CSV.",
            )

        report = await ReportService.create_report(db, file)
        save_path = REPORTS_DIR / report.file_name

        try:
            dataframe = load_and_validate_csv(str(save_path))
        except RevenueAggregationError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e),
            ) from e

        state_aggregates = aggregate_by_state(dataframe)
        report_totals = get_report_totals(dataframe)

        # Persist state_revenue_summary rows
        for row in state_aggregates:
            summary = StateRevenueSummary(
                report_id=report.id,
                state=row["state"],
                total_orders=row["total_orders"],
                gross_revenue=row["gross_revenue"],
                taxable_revenue=row["taxable_revenue"],
                shipping_total=row["shipping_total"],
                discount_total=row["discount_total"],
            )
            db.add(summary)
        await db.commit()

        # Build response payload for state_revenue (legacy-shaped) and new fields
        state_revenue_serializable = {
            row["state"]: {
                "total_orders": row["total_orders"],
                "gross_revenue": float(row["gross_revenue"]),
                "taxable_revenue": float(row["taxable_revenue"]),
                "shipping_total": float(row["shipping_total"]),
                "discount_total": float(row["discount_total"]),
            }
            for row in state_aggregates
        }

        workflows = await WorkflowService.create_workflows(db, int(report.id))
        workflows_created = [
            {
                "state": str(w.state),
                "taxable_revenue": float(w.taxable_revenue),
                "tax_due": float(w.tax_due),
                "status": str(w.status),
            }
            for w in workflows
        ]

        return {
            "report_id": int(report.id),
            "state_revenue": state_revenue_serializable,
            "total_orders": report_totals["total_orders"],
            "total_taxable_revenue": report_totals["total_taxable_revenue"],
            "total_shipping": report_totals["total_shipping"],
            "total_discounts": report_totals["total_discounts"],
            "workflows_created": workflows_created,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Upload failed: %s", e)
        return JSONResponse(
            status_code=500,
            content={"detail": _safe_detail(e)},
            media_type="application/json",
        )
