import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_roles
from app.models.core import AuditLog, Company, User
from app.models.enums import UserRole
from app.schemas.super_admin import CompanyCreate, CompanyOut, CompanyStatusUpdate

router = APIRouter(prefix="/super-admin", tags=["Super Admin"])


@router.get("/companies", response_model=list[CompanyOut])
def list_companies(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.SUPER_ADMIN)),
):
    return db.query(Company).order_by(Company.created_at.desc()).all()


@router.post("/companies", response_model=CompanyOut, status_code=status.HTTP_201_CREATED)
def create_company(
    payload: CompanyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.SUPER_ADMIN)),
):
    existing = db.query(Company).filter(Company.slug == payload.slug).first()
    if existing:
        raise HTTPException(status_code=400, detail="Company slug already exists")

    company = Company(
        name=payload.name,
        slug=payload.slug,
        plan=payload.plan,
        enabled_features=payload.enabled_features,
    )
    db.add(company)
    db.flush()

    db.add(
        AuditLog(
            company_id=company.id,
            actor_id=current_user.id,
            action="CREATE_COMPANY",
            resource="companies",
            details={"name": company.name, "slug": company.slug},
        )
    )
    db.commit()
    db.refresh(company)
    return company


@router.patch("/companies/{company_id}/status", response_model=CompanyOut)
def update_company_status(
    company_id: uuid.UUID,
    payload: CompanyStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.SUPER_ADMIN)),
):
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    company.status = payload.status
    db.add(
        AuditLog(
            company_id=company.id,
            actor_id=current_user.id,
            action="UPDATE_COMPANY_STATUS",
            resource="companies",
            details={"new_status": payload.status.value},
        )
    )
    db.commit()
    db.refresh(company)
    return company
