import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, get_tenant_id
from app.models.core import User
from app.models.wellness import (
    ChallengeParticipant,
    ChallengeTask,
    WellnessChallenge,
    WellnessDailyLog,
    WellnessGoal,
)
from app.schemas.wellness import (
    ChallengeParticipantOut,
    ChallengeTaskOut,
    WellnessChallengeOut,
    WellnessDailyLogCreate,
    WellnessDailyLogOut,
    WellnessGoalOut,
)

router = APIRouter(prefix="/wellness", tags=["Wellness"])


@router.get("/goals", response_model=list[WellnessGoalOut])
def list_wellness_goals(
    db: Session = Depends(get_db),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(WellnessGoal)
        .filter(
            WellnessGoal.company_id == company_id,
            WellnessGoal.is_active == True,
        )
        .all()
    )


@router.post("/logs", response_model=WellnessDailyLogOut, status_code=status.HTTP_201_CREATED)
def log_daily_wellness(
    payload: WellnessDailyLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    log = WellnessDailyLog(
        company_id=company_id,
        user_id=current_user.id,
        log_date=payload.log_date,
        metric=payload.metric,
        value=payload.value,
        source=payload.source,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.get("/logs/me", response_model=list[WellnessDailyLogOut])
def get_my_wellness_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(WellnessDailyLog)
        .filter(
            WellnessDailyLog.company_id == company_id,
            WellnessDailyLog.user_id == current_user.id,
        )
        .order_by(WellnessDailyLog.log_date.desc(), WellnessDailyLog.created_at.desc())
        .all()
    )


@router.get("/challenges", response_model=list[WellnessChallengeOut])
def list_challenges(
    db: Session = Depends(get_db),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(WellnessChallenge)
        .filter(
            WellnessChallenge.company_id == company_id,
            WellnessChallenge.is_active == True,
        )
        .order_by(WellnessChallenge.start_date.desc())
        .all()
    )


@router.get("/challenges/{challenge_id}/tasks", response_model=list[ChallengeTaskOut])
def list_challenge_tasks(
    challenge_id: uuid.UUID,
    db: Session = Depends(get_db),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    challenge = (
        db.query(WellnessChallenge)
        .filter(
            WellnessChallenge.id == challenge_id,
            WellnessChallenge.company_id == company_id,
        )
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found for your company")

    return (
        db.query(ChallengeTask)
        .filter(ChallengeTask.challenge_id == challenge_id)
        .order_by(ChallengeTask.day_number.asc())
        .all()
    )


@router.post(
    "/challenges/{challenge_id}/join",
    response_model=ChallengeParticipantOut,
    status_code=status.HTTP_201_CREATED,
)
def join_challenge(
    challenge_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    challenge = (
        db.query(WellnessChallenge)
        .filter(
            WellnessChallenge.id == challenge_id,
            WellnessChallenge.company_id == company_id,
        )
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found for your company")

    existing = (
        db.query(ChallengeParticipant)
        .filter(
            ChallengeParticipant.challenge_id == challenge_id,
            ChallengeParticipant.user_id == current_user.id,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already joined this challenge",
        )

    participant = ChallengeParticipant(
        challenge_id=challenge_id,
        user_id=current_user.id,
        total_points=0,
        completion_pct=0.0,
    )
    db.add(participant)
    db.commit()
    db.refresh(participant)
    return participant


@router.get("/challenges/{challenge_id}/leaderboard", response_model=list[ChallengeParticipantOut])
def get_challenge_leaderboard(
    challenge_id: uuid.UUID,
    db: Session = Depends(get_db),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    challenge = (
        db.query(WellnessChallenge)
        .filter(
            WellnessChallenge.id == challenge_id,
            WellnessChallenge.company_id == company_id,
        )
        .first()
    )
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found for your company")

    return (
        db.query(ChallengeParticipant)
        .filter(ChallengeParticipant.challenge_id == challenge_id)
        .order_by(ChallengeParticipant.total_points.desc())
        .all()
    )
