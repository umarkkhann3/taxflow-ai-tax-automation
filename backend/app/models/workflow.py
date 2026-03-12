"""Workflow model: tax filing workflow linked to a sales report."""

from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.database import Base


class WorkflowStatus(str, Enum):
    """Workflow execution status."""

    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"


class Workflow(Base):
    """Workflow instance for a report and state with tax due and status."""

    __tablename__ = "workflows"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(
        ForeignKey("sales_reports.id", ondelete="CASCADE"), nullable=False, index=True
    )
    state: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    taxable_revenue: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    tax_due: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    steps: Mapped[list["WorkflowStep"]] = relationship(
        "WorkflowStep",
        back_populates="workflow",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    logs: Mapped[list["WorkflowLog"]] = relationship(
        "WorkflowLog",
        back_populates="workflow",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
