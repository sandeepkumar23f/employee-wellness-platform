import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.enums import AwardTierType


class AwardTierCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=60)
    tier_type: AwardTierType
    benefit_description: str | None = Field(default=None, max_length=255)


class AwardTierOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    name: str
    tier_type: AwardTierType
    benefit_description: str | None = None

    model_config = {"from_attributes": True}


class AwardRuleCreate(BaseModel):
    tier_id: uuid.UUID
    name: str = Field(..., min_length=2, max_length=120)
    criteria_config: dict = Field(default_factory=dict)
    is_auto: bool = True
    is_active: bool = True


class AwardRuleOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    tier_id: uuid.UUID
    name: str
    criteria_config: dict
    is_auto: bool
    is_active: bool

    model_config = {"from_attributes": True}


class EmployeeAwardCreate(BaseModel):
    user_id: uuid.UUID
    tier_id: uuid.UUID
    rule_id: uuid.UUID | None = None
    period_key: str = Field(..., min_length=2, max_length=30)


class EmployeeAwardOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    user_id: uuid.UUID
    tier_id: uuid.UUID
    rule_id: uuid.UUID | None = None
    period_key: str
    awarded_at: datetime

    model_config = {"from_attributes": True}
