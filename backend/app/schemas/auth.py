import uuid
from pydantic import BaseModel, EmailStr
from app.models.enums import UserRole


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID | None
    email: EmailStr
    full_name: str
    designation: str | None
    role: UserRole

    model_config = {"from_attributes": True}
