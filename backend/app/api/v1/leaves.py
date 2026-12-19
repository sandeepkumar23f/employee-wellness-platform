import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, get_tenant_id, require_roles
from app.models.core import User
from app.models.enums import RequestStatus, UserRole
from app.models.hr import LeaveBalance, LeaveRequest, LeaveType
from app.schemas.leaves import (
    LeaveApplyRequest,
    LeaveBalanceOut,
    LeaveRequestOut,
    LeaveReviewRequest,
    LeaveTypeOut,
)

router = APIRouter(prefix="/leaves", tags=["HR - Leaves"])


@router.get("/types", response_model=list[LeaveTypeOut])
def list_leave_types(
    db: Session = Depends(get_db),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return db.query(LeaveType).filter(LeaveType.company_id == company_id).all()


@router.get("/balances/me", response_model=list[LeaveBalanceOut])
def get_my_leave_balances(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(LeaveBalance)
        .filter(
            LeaveBalance.company_id == company_id,
            LeaveBalance.user_id == current_user.id,
        )
        .all()
    )


@router.post("/apply", response_model=LeaveRequestOut, status_code=status.HTTP_201_CREATED)
def apply_leave(
    payload: LeaveApplyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    if payload.end_date < payload.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end_date cannot be before start_date",
        )

    leave_type = (
        db.query(LeaveType)
        .filter(
            LeaveType.id == payload.leave_type_id,
            LeaveType.company_id == company_id,
        )
        .first()
    )
    if not leave_type:
        raise HTTPException(status_code=404, detail="Leave type not found for your company")

    req = LeaveRequest(
        company_id=company_id,
        user_id=current_user.id,
        leave_type_id=payload.leave_type_id,
        start_date=payload.start_date,
        end_date=payload.end_date,
        reason=payload.reason,
        status=RequestStatus.PENDING,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


@router.get("/me", response_model=list[LeaveRequestOut])
def get_my_leaves(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(LeaveRequest)
        .filter(
            LeaveRequest.company_id == company_id,
            LeaveRequest.user_id == current_user.id,
        )
        .order_by(LeaveRequest.created_at.desc())
        .all()
    )


@router.get("/company", response_model=list[LeaveRequestOut])
def get_company_leaves(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.COMPANY_ADMIN, UserRole.HR, UserRole.MANAGER)
    ),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(LeaveRequest)
        .filter(LeaveRequest.company_id == company_id)
        .order_by(LeaveRequest.created_at.desc())
        .all()
    )


@router.patch("/{request_id}/review", response_model=LeaveRequestOut)
def review_leave(
    request_id: uuid.UUID,
    payload: LeaveReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.COMPANY_ADMIN, UserRole.HR, UserRole.MANAGER)
    ),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    if payload.status not in (RequestStatus.APPROVED, RequestStatus.REJECTED):
        raise HTTPException(status_code=400, detail="Status must be approved or rejected")

    req = (
        db.query(LeaveRequest)
        .filter(
            LeaveRequest.id == request_id,
            LeaveRequest.company_id == company_id,
        )
        .first()
    )
    if not req:
        raise HTTPException(status_code=404, detail="Leave request not found")
    if req.status != RequestStatus.PENDING:
        raise HTTPException(status_code=400, detail="Leave request already reviewed")

    if payload.status == RequestStatus.APPROVED:
        days_requested = float((req.end_date - req.start_date).days + 1)
        balance = (
            db.query(LeaveBalance)
            .filter(
                LeaveBalance.company_id == company_id,
                LeaveBalance.user_id == req.user_id,
                LeaveBalance.leave_type_id == req.leave_type_id,
                LeaveBalance.year == req.start_date.year,
            )
            .first()
        )
        if not balance or balance.remaining_days < days_requested:
            raise HTTPException(
                status_code=400,
                detail="Insufficient leave balance to approve this request",
            )
        balance.remaining_days -= days_requested

    req.status = payload.status
    req.approver_id = current_user.id
    req.approver_note = payload.approver_note
    db.commit()
    db.refresh(req)
    return req
