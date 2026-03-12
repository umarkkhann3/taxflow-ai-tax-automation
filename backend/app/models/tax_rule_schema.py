"""Pydantic schemas for TaxRule API request/response."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TaxRuleBase(BaseModel):
    """Shared fields for tax rule."""

    state: str
    tax_rate: float
    nexus_threshold: float
    filing_frequency: str
    portal_url: str
    active: bool = True


class TaxRuleCreate(TaxRuleBase):
    """Schema for creating a tax rule."""

    pass


class TaxRuleResponse(TaxRuleBase):
    """Schema for tax rule response with id and created_at."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
