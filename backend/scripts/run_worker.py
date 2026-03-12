"""
Run pending workflows.

Usage (from backend directory):
    python scripts/run_worker.py

Or:
    python -m scripts.run_worker

Ensure PostgreSQL is running and DATABASE_URL in .env matches (e.g. port 5433 if using Docker).
"""

import asyncio
import logging
import sys
from pathlib import Path

# Ensure backend app is on path when run as script
_backend_root = Path(__file__).resolve().parent.parent
if str(_backend_root) not in sys.path:
    sys.path.insert(0, str(_backend_root))

# Load .env from project root (taxflow/.env or backend/.env) so DATABASE_URL is set
try:
    from dotenv import load_dotenv
    _env_paths = [
        _backend_root / ".env",          # backend/.env (same as API)
        _backend_root.parent / ".env",   # taxflow/.env
    ]
    for _p in _env_paths:
        if _p.exists():
            load_dotenv(_p)
            break
except ImportError:
    pass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal
from app.models import Workflow
from app.workflows.workflow_runner import WorkflowRunner

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("taxflow.worker")


async def run_pending_workflows() -> None:
    """Connect to the database, fetch PENDING workflows, run each with WorkflowRunner."""
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(Workflow).where(Workflow.status == "PENDING")
            )
            workflows = result.scalars().all()
    except ConnectionRefusedError as e:
        logger.error(
            "Database connection refused. Is PostgreSQL running? "
            "Check DATABASE_URL in .env (e.g. use port 5433 if Docker maps 5433:5432)."
        )
        raise SystemExit(1) from e
    except OSError as e:
        if "refused" in str(e).lower() or "1225" in str(e):
            logger.error(
                "Database connection refused. Is PostgreSQL running? "
                "Check DATABASE_URL in .env (e.g. use port 5433 if Docker maps 5433:5432)."
            )
        raise SystemExit(1) from e

    if not workflows:
        logger.info("No pending workflows found.")
        return

    logger.info("Found %d pending workflow(s).", len(workflows))
    for workflow in workflows:
        async with AsyncSessionLocal() as db:
            # Re-fetch workflow in this session so it is attached
            wf = await db.get(Workflow, workflow.id)
            if wf is None or wf.status != "PENDING":
                continue
            try:
                logger.info(
                    "Running workflow id=%s state=%s report_id=%s",
                    wf.id,
                    wf.state,
                    wf.report_id,
                )
                await WorkflowRunner.run_workflow(db, wf)
                logger.info("Workflow id=%s completed.", wf.id)
            except Exception as exc:
                logger.exception("Workflow id=%s failed: %s", wf.id, exc)
                await db.rollback()


def main() -> None:
    asyncio.run(run_pending_workflows())


if __name__ == "__main__":
    main()
