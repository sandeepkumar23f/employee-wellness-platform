import uuid
from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, get_tenant_id, require_roles
from app.models.core import User
from app.models.enums import AttendanceStatus, UserRole
from app.models.hr import AttendanceLog
from app.schemas.attendance import AttendanceOut, CheckInRequest

router = APIRouter(prefix="/attendance", tags=["HR - Attendance"])


@router.post("/check-in", response_model=AttendanceOut, status_code=status.HTTP_201_CREATED)
def check_in(
    payload: CheckInRequest = CheckInRequest(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    today = date.today()
    existing = (
        db.query(AttendanceLog)
        .filter(
            AttendanceLog.company_id == company_id,
            AttendanceLog.user_id == current_user.id,
            AttendanceLog.work_date == today,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already checked in for today",
        )

    log = AttendanceLog(
        company_id=company_id,
        user_id=current_user.id,
        work_date=today,
        check_in=datetime.now(timezone.utc),
        status=AttendanceStatus.PRESENT,
        notes=payload.notes,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.post("/check-out", response_model=AttendanceOut)
def check_out(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    today = date.today()
    log = (
        db.query(AttendanceLog)
        .filter(
            AttendanceLog.company_id == company_id,
            AttendanceLog.user_id == current_user.id,
            AttendanceLog.work_date == today,
        )
        .first()
    )
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No check-in found for today",
        )
    if log.check_out is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already checked out for today",
        )

    log.check_out = datetime.now(timezone.utc)
    db.commit()
    db.refresh(log)
    return log


@router.get("/me", response_model=list[AttendanceOut])
def get_my_attendance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(AttendanceLog)
        .filter(
            AttendanceLog.company_id == company_id,
            AttendanceLog.user_id == current_user.id,
        )
        .order_by(AttendanceLog.work_date.desc())
        .all()
    )


@router.get("/company", response_model=list[AttendanceOut])
def get_company_attendance(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.COMPANY_ADMIN, UserRole.HR, UserRole.MANAGER)
    ),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(AttendanceLog)
        .filter(AttendanceLog.company_id == company_id)
        .order_by(AttendanceLog.work_date.desc())
        .all()
    )
