import uuid
from datetime import date, datetime, time
from pydantic import BaseModel, Field
from app.models.enums import PermissionType, RequestStatus


class PermissionApplyRequest(BaseModel):
    permission_type: PermissionType
    request_date: date
    start_time: time
    end_time: time | None = None
    reason: str = Field(..., min_length=3, max_length=500)


class PermissionReviewRequest(BaseModel):
    status: RequestStatus  # approved or rejected


class PermissionRequestOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    user_id: uuid.UUID
    permission_type: PermissionType
    request_date: date
    start_time: time
    end_time: time | None = None
    reason: str
    status: RequestStatus
    approver_id: uuid.UUID | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
