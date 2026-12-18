import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, get_tenant_id, require_roles
from app.models.awards import AwardRule, AwardTier, EmployeeAward
from app.models.core import User
from app.models.enums import UserRole
from app.schemas.awards import (
    AwardRuleCreate,
    AwardRuleOut,
    AwardTierCreate,
    AwardTierOut,
    EmployeeAwardCreate,
    EmployeeAwardOut,
)

router = APIRouter(prefix="/awards", tags=["Awards & Recognition"])


@router.get("/tiers", response_model=list[AwardTierOut])
def list_award_tiers(
    db: Session = Depends(get_db),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return db.query(AwardTier).filter(AwardTier.company_id == company_id).all()


@router.post("/tiers", response_model=AwardTierOut, status_code=status.HTTP_201_CREATED)
def create_award_tier(
    payload: AwardTierCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COMPANY_ADMIN, UserRole.HR)),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    tier = AwardTier(
        company_id=company_id,
        name=payload.name,
        tier_type=payload.tier_type,
        benefit_description=payload.benefit_description,
    )
    db.add(tier)
    db.commit()
    db.refresh(tier)
    return tier


@router.get("/rules", response_model=list[AwardRuleOut])
def list_award_rules(
    db: Session = Depends(get_db),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(AwardRule)
        .filter(AwardRule.company_id == company_id, AwardRule.is_active == True)
        .all()
    )


@router.post("/rules", response_model=AwardRuleOut, status_code=status.HTTP_201_CREATED)
def create_award_rule(
    payload: AwardRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.COMPANY_ADMIN, UserRole.HR)),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    tier = (
        db.query(AwardTier)
        .filter(AwardTier.id == payload.tier_id, AwardTier.company_id == company_id)
        .first()
    )
    if not tier:
        raise HTTPException(status_code=404, detail="Award tier not found for your company")

    rule = AwardRule(
        company_id=company_id,
        tier_id=payload.tier_id,
        name=payload.name,
        criteria_config=payload.criteria_config,
        is_auto=payload.is_auto,
        is_active=payload.is_active,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.get("/me", response_model=list[EmployeeAwardOut])
def get_my_awards(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(EmployeeAward)
        .filter(
            EmployeeAward.company_id == company_id,
            EmployeeAward.user_id == current_user.id,
        )
        .order_by(EmployeeAward.awarded_at.desc())
        .all()
    )


@router.get("/company", response_model=list[EmployeeAwardOut])
def list_company_awards(
    db: Session = Depends(get_db),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(EmployeeAward)
        .filter(EmployeeAward.company_id == company_id)
        .order_by(EmployeeAward.awarded_at.desc())
        .all()
    )


@router.post("/grant", response_model=EmployeeAwardOut, status_code=status.HTTP_201_CREATED)
def grant_award(
    payload: EmployeeAwardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.COMPANY_ADMIN, UserRole.HR, UserRole.MANAGER)
    ),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    target_user = (
        db.query(User)
        .filter(User.id == payload.user_id, User.company_id == company_id)
        .first()
    )
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found in your company")

    tier = (
        db.query(AwardTier)
        .filter(AwardTier.id == payload.tier_id, AwardTier.company_id == company_id)
        .first()
    )
    if not tier:
        raise HTTPException(status_code=404, detail="Award tier not found in your company")

    if payload.rule_id is not None:
        rule = (
            db.query(AwardRule)
            .filter(AwardRule.id == payload.rule_id, AwardRule.company_id == company_id)
            .first()
        )
        if not rule:
            raise HTTPException(status_code=404, detail="Award rule not found in your company")

        duplicate = (
            db.query(EmployeeAward)
            .filter(
                EmployeeAward.user_id == payload.user_id,
                EmployeeAward.rule_id == payload.rule_id,
                EmployeeAward.period_key == payload.period_key,
            )
            .first()
        )
        if duplicate:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Employee already received this rule award for this period",
            )

    award = EmployeeAward(
        company_id=company_id,
        user_id=payload.user_id,
        tier_id=payload.tier_id,
        rule_id=payload.rule_id,
        period_key=payload.period_key,
    )
    db.add(award)
    db.commit()
    db.refresh(award)
    return award
