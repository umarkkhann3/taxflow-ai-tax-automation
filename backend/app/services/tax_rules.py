from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import TaxRule


async def list_tax_rules(db: AsyncSession) -> Sequence[TaxRule]:
    result = await db.execute(select(TaxRule).order_by(TaxRule.state))
    return result.scalars().all()


async def get_tax_rule_by_id(db: AsyncSession, rule_id: int) -> TaxRule | None:
    return await db.get(TaxRule, rule_id)


async def get_active_tax_rule_by_state(db: AsyncSession, state: str) -> TaxRule | None:
    stmt = select(TaxRule).where(TaxRule.state == state, TaxRule.active.is_(True))
    result = await db.execute(stmt)
    return result.scalars().first()


async def create_tax_rule(
    db: AsyncSession,
    *,
    state: str,
    tax_rate: float,
    nexus_threshold: float,
    filing_frequency: str,
    portal_url: str,
    active: bool = True,
) -> TaxRule:
    rule = TaxRule(
        state=state.upper(),
        tax_rate=tax_rate,
        nexus_threshold=nexus_threshold,
        filing_frequency=filing_frequency,
        portal_url=portal_url,
        active=active,
    )
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


async def update_tax_rule(
    db: AsyncSession,
    rule: TaxRule,
    *,
    state: str | None = None,
    tax_rate: float | None = None,
    nexus_threshold: float | None = None,
    filing_frequency: str | None = None,
    portal_url: str | None = None,
    active: bool | None = None,
) -> TaxRule:
    if state is not None:
        rule.state = state.upper()
    if tax_rate is not None:
        rule.tax_rate = tax_rate
    if nexus_threshold is not None:
        rule.nexus_threshold = nexus_threshold
    if filing_frequency is not None:
        rule.filing_frequency = filing_frequency
    if portal_url is not None:
        rule.portal_url = portal_url
    if active is not None:
        rule.active = active

    await db.commit()
    await db.refresh(rule)
    return rule


async def delete_tax_rule(db: AsyncSession, rule: TaxRule) -> None:
    await db.delete(rule)
    await db.commit()

