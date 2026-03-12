"""TaxRule model: state tax rules and nexus thresholds."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..db.database import Base


class TaxRule(Base):
    """State tax rule with rate, nexus threshold, and filing frequency."""

    __tablename__ = "tax_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    state: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    tax_rate: Mapped[float] = mapped_column(Float, nullable=False)
    nexus_threshold: Mapped[float] = mapped_column(Float, nullable=False)
    filing_frequency: Mapped[str] = mapped_column(String(64), nullable=False)
    portal_url: Mapped[str] = mapped_column(String(512), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    __table_args__ = (Index("ix_tax_rules_state_active", "state", "active"),)
