"""StateRevenueSummary model: per-state aggregation for a sales report."""

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.database import Base


class StateRevenueSummary(Base):
    """Per-state revenue summary for a report (orders, gross, taxable, shipping, discounts)."""

    __tablename__ = "state_revenue_summary"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(
        ForeignKey("sales_reports.id", ondelete="CASCADE"), nullable=False, index=True
    )
    state: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    total_orders: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    gross_revenue: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    taxable_revenue: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    shipping_total: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    discount_total: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
