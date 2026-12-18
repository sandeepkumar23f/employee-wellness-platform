import uuid
from datetime import date, datetime
from pydantic import BaseModel
from app.models.enums import AttendanceStatus


class AttendanceOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    user_id: uuid.UUID
    work_date: date
    check_in: datetime | None
    check_out: datetime | None
    status: AttendanceStatus
    notes: str | None = None

    model_config = {"from_attributes": True}


class CheckInRequest(BaseModel):
    notes: str | None = None
