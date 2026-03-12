import asyncio

from sqlalchemy import select

from backend.app.core.database import AsyncSessionLocal
from backend.app.logs.logger import get_logger
from backend.app.models import Workflow, WorkflowStatus
from backend.app.workflows.engine import run_workflow


logger = get_logger("taxflow.worker")


async def worker_loop(poll_interval_seconds: int = 5) -> None:
    logger.info("Starting workflow worker...")
    while True:
        async with AsyncSessionLocal() as db:
            stmt = select(Workflow).where(
                Workflow.status.in_(
                    [WorkflowStatus.PENDING.value, WorkflowStatus.RETRYING.value]
                )
            )
            result = await db.execute(stmt)
            workflows = result.scalars().all()

            if not workflows:
                logger.info("No pending workflows found.")
            for wf in workflows:
                logger.info("Running workflow %s for state %s", wf.id, wf.state)
                await run_workflow(db, wf)

        await asyncio.sleep(poll_interval_seconds)


if __name__ == "__main__":
    asyncio.run(worker_loop())

