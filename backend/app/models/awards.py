import uuid
from datetime import datetime
from sqlalchemy import (
    Boolean, DateTime, Enum, ForeignKey, JSON, String, UniqueConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
from app.models.enums import AwardTierType


class AwardTier(Base):
    __tablename__ = "award_tiers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(60), nullable=False)  # Silver, Gold, Diamond, or Custom
    tier_type: Mapped[AwardTierType] = mapped_column(Enum(AwardTierType), nullable=False)
    benefit_description: Mapped[str | None] = mapped_column(String(255), nullable=True)


class AwardRule(Base):
    __tablename__ = "award_rules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    tier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("award_tiers.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    criteria_config: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)  # e.g. {"min_points": 100, "period": "monthly"}
    is_auto: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class EmployeeAward(Base):
    __tablename__ = "employee_awards"
    __table_args__ = (
        UniqueConstraint("user_id", "rule_id", "period_key", name="uq_user_rule_period"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    tier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("award_tiers.id", ondelete="CASCADE"), nullable=False)
    rule_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("award_rules.id", ondelete="SET NULL"), nullable=True)
    period_key: Mapped[str] = mapped_column(String(30), nullable=False)  # e.g., "2026-12" or "challenge-14d"
    awarded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
