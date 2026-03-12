"""Tax rules admin API router."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db
from ..models.tax_rule_schema import TaxRuleCreate, TaxRuleResponse
from ..services.tax_rule_service import TaxRuleService

router = APIRouter()


@router.get("/", response_model=list[TaxRuleResponse])
async def list_rules(db: AsyncSession = Depends(get_db)):
    """Return all tax rules."""
    return await TaxRuleService.get_all_rules(db)


@router.get("/{rule_id}", response_model=TaxRuleResponse)
async def get_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    """Return a single tax rule by id."""
    rule = await TaxRuleService.get_rule(db, rule_id)
    if rule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule not found",
        )
    return rule


@router.post("/", response_model=TaxRuleResponse, status_code=status.HTTP_201_CREATED)
async def create_rule(
    payload: TaxRuleCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new tax rule."""
    return await TaxRuleService.create_rule(db, payload)


@router.put("/{rule_id}", response_model=TaxRuleResponse)
async def update_rule(
    rule_id: int,
    payload: TaxRuleCreate,
    db: AsyncSession = Depends(get_db),
):
    """Update an existing tax rule."""
    rule = await TaxRuleService.update_rule(db, rule_id, payload)
    if rule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule not found",
        )
    return rule


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a tax rule."""
    deleted = await TaxRuleService.delete_rule(db, rule_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule not found",
        )
