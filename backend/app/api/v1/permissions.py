import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user, get_tenant_id, require_roles
from app.models.core import User
from app.models.enums import RequestStatus, UserRole
from app.models.hr import PermissionRequest
from app.schemas.permissions import (
    PermissionApplyRequest,
    PermissionRequestOut,
    PermissionReviewRequest,
)

router = APIRouter(prefix="/permissions", tags=["HR - Permissions"])


@router.post("/apply", response_model=PermissionRequestOut, status_code=status.HTTP_201_CREATED)
def apply_permission(
    payload: PermissionApplyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    if payload.end_time is not None and payload.end_time <= payload.start_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end_time must be after start_time",
        )

    req = PermissionRequest(
        company_id=company_id,
        user_id=current_user.id,
        permission_type=payload.permission_type,
        request_date=payload.request_date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        reason=payload.reason,
        status=RequestStatus.PENDING,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


@router.get("/me", response_model=list[PermissionRequestOut])
def get_my_permissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(PermissionRequest)
        .filter(
            PermissionRequest.company_id == company_id,
            PermissionRequest.user_id == current_user.id,
        )
        .order_by(PermissionRequest.created_at.desc())
        .all()
    )


@router.get("/company", response_model=list[PermissionRequestOut])
def get_company_permissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.COMPANY_ADMIN, UserRole.HR, UserRole.MANAGER)
    ),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    return (
        db.query(PermissionRequest)
        .filter(PermissionRequest.company_id == company_id)
        .order_by(PermissionRequest.created_at.desc())
        .all()
    )


@router.patch("/{request_id}/review", response_model=PermissionRequestOut)
def review_permission(
    request_id: uuid.UUID,
    payload: PermissionReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.COMPANY_ADMIN, UserRole.HR, UserRole.MANAGER)
    ),
    company_id: uuid.UUID = Depends(get_tenant_id),
):
    if payload.status not in (RequestStatus.APPROVED, RequestStatus.REJECTED):
        raise HTTPException(status_code=400, detail="Status must be approved or rejected")

    req = (
        db.query(PermissionRequest)
        .filter(
            PermissionRequest.id == request_id,
            PermissionRequest.company_id == company_id,
        )
        .first()
    )
    if not req:
        raise HTTPException(status_code=404, detail="Permission request not found")
    if req.status != RequestStatus.PENDING:
        raise HTTPException(status_code=400, detail="Permission request already reviewed")

    req.status = payload.status
    req.approver_id = current_user.id
    db.commit()
    db.refresh(req)
    return req
