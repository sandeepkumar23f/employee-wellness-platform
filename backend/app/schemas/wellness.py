import uuid
from datetime import date, datetime
from pydantic import BaseModel, Field
from app.models.enums import DataSource, WellnessMetric


class WellnessGoalOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    department_id: uuid.UUID | None = None
    user_id: uuid.UUID | None = None
    metric: WellnessMetric
    target_value: float
    unit: str
    window_start: str | None = None
    window_end: str | None = None
    is_active: bool

    model_config = {"from_attributes": True}


class WellnessDailyLogCreate(BaseModel):
    log_date: date
    metric: WellnessMetric
    value: float = Field(..., gt=0)
    source: DataSource = DataSource.MANUAL


class WellnessDailyLogOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    user_id: uuid.UUID
    log_date: date
    metric: WellnessMetric
    value: float
    source: DataSource
    created_at: datetime

    model_config = {"from_attributes": True}


class ChallengeTaskOut(BaseModel):
    id: uuid.UUID
    challenge_id: uuid.UUID
    day_number: int
    title: str
    instructions: str
    points: int

    model_config = {"from_attributes": True}


class WellnessChallengeOut(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    title: str
    description: str | None = None
    start_date: date
    end_date: date
    is_active: bool

    model_config = {"from_attributes": True}


class ChallengeParticipantOut(BaseModel):
    id: uuid.UUID
    challenge_id: uuid.UUID
    user_id: uuid.UUID
    total_points: int
    completion_pct: float
    joined_at: datetime

    model_config = {"from_attributes": True}
