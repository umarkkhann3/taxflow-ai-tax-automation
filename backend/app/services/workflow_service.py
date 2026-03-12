"""Workflow creation: evaluate tax rules, nexus, and create workflow jobs from state revenue summaries."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import StateRevenueSummary, TaxRule, Workflow


class WorkflowService:
    """
    Create workflow jobs from state_revenue_summary rows for a report:
    fetch tax rules, check nexus threshold on taxable_revenue, calculate tax due, insert workflows.
    """

    @staticmethod
    async def create_workflows(
        db: AsyncSession,
        report_id: int,
    ) -> Sequence[Workflow]:
        """
        For each StateRevenueSummary row for this report: find active tax rule,
        check nexus (taxable_revenue >= threshold), compute tax_due, insert workflow
        with taxable_revenue. Return created workflows.
        """
        result = await db.execute(
            select(StateRevenueSummary).where(
                StateRevenueSummary.report_id == report_id
            )
        )
        summaries = result.scalars().all()
        if not summaries:
            return []

        rules_result = await db.execute(
            select(TaxRule).where(TaxRule.active.is_(True))
        )
        tax_rules = rules_result.scalars().all()
        rules_by_state = {r.state.strip().upper(): r for r in tax_rules}

        created: list[Workflow] = []

        for summary in summaries:
            state_key = summary.state.strip().upper() if summary.state else ""
            if not state_key:
                continue
            rule = rules_by_state.get(state_key)
            if rule is None:
                continue
            taxable = float(summary.taxable_revenue)
            if taxable < float(rule.nexus_threshold):
                continue

            tax_due = taxable * float(rule.tax_rate) / 100
            workflow = Workflow(
                report_id=report_id,
                state=state_key,
                taxable_revenue=taxable,
                tax_due=float(tax_due),
                status="PENDING",
            )
            db.add(workflow)
            created.append(workflow)

        await db.flush()
        await db.commit()
        for w in created:
            await db.refresh(w)
        return created
