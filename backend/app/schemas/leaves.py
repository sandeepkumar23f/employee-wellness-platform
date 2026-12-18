import uuid
from datetime import date, datetime
from pydantic import BaseModel, Field
from app.models.enums import RequestStatus


class LeaveTypeOut(BaseModel):
    id: uuid.UUID
    name: str
    annual_quota: int

    model_config = {"from_attributes": True}


class LeaveBalanceOut(BaseModel):
    id: uuid.UUID
    leave_type_id: uuid.UUID
    year: int
    remaining_days: float

    model_config = {"from_attributes": True}


class LeaveApplyRequest(BaseModel):
    leave_type_id: uuid.UUID
    start_date: date
    end_date: date
    reason: str = Field(..., min_length=3, max_length=500)


class LeaveReviewRequest(BaseModel):
    status: RequestStatus  # approved or rejected
    approver_note: str | None = None


class LeaveRequestOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    user_id: uuid.UUID
    leave_type_id: uuid.UUID
    start_date: date
    end_date: date
    reason: str
    status: RequestStatus
    approver_id: uuid.UUID | None = None
    approver_note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
