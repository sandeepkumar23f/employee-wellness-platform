import uuid
from datetime import datetime
from pydantic import BaseModel
from app.models.enums import CompanyStatus


class CompanyCreate(BaseModel):
    name: str
    slug: str
    plan: str = "standard"
    enabled_features: dict = {"wellness": True, "awards": True, "challenges": True}


class CompanyStatusUpdate(BaseModel):
    status: CompanyStatus


class CompanyOut(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    plan: str
    status: CompanyStatus
    enabled_features: dict
    created_at: datetime

    model_config = {"from_attributes": True}
