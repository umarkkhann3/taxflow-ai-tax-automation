"""Tax rule CRUD service using async SQLAlchemy."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import TaxRule
from ..models.tax_rule_schema import TaxRuleCreate


class TaxRuleService:
    """Service for tax rule database operations."""

    @staticmethod
    async def get_all_rules(db: AsyncSession) -> Sequence[TaxRule]:
        """Return all tax rules ordered by state."""
        result = await db.execute(select(TaxRule).order_by(TaxRule.state))
        return result.scalars().all()

    @staticmethod
    async def get_rule(db: AsyncSession, rule_id: int) -> TaxRule | None:
        """Return a single tax rule by id."""
        return await db.get(TaxRule, rule_id)

    @staticmethod
    async def create_rule(db: AsyncSession, rule_data: TaxRuleCreate) -> TaxRule:
        """Create a new tax rule and return it."""
        rule = TaxRule(
            state=rule_data.state.strip().upper(),
            tax_rate=rule_data.tax_rate,
            nexus_threshold=rule_data.nexus_threshold,
            filing_frequency=rule_data.filing_frequency,
            portal_url=rule_data.portal_url,
            active=rule_data.active,
        )
        db.add(rule)
        await db.commit()
        await db.refresh(rule)
        return rule

    @staticmethod
    async def update_rule(
        db: AsyncSession,
        rule_id: int,
        rule_data: TaxRuleCreate,
    ) -> TaxRule | None:
        """Update an existing tax rule by id. Returns None if not found."""
        rule = await db.get(TaxRule, rule_id)
        if rule is None:
            return None
        rule.state = rule_data.state.strip().upper()
        rule.tax_rate = rule_data.tax_rate
        rule.nexus_threshold = rule_data.nexus_threshold
        rule.filing_frequency = rule_data.filing_frequency
        rule.portal_url = rule_data.portal_url
        rule.active = rule_data.active
        await db.commit()
        await db.refresh(rule)
        return rule

    @staticmethod
    async def delete_rule(db: AsyncSession, rule_id: int) -> bool:
        """Delete a tax rule by id. Returns True if deleted, False if not found."""
        rule = await db.get(TaxRule, rule_id)
        if rule is None:
            return False
        await db.delete(rule)
        await db.commit()
        return True
