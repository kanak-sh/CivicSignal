import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.report import Report
    from app.models.user import User


class DuplicateSuggestion(Base):
    __tablename__ = "duplicate_suggestions"

    __table_args__ = (
        CheckConstraint(
            "similarity_score >= 0 AND similarity_score <= 1",
            name="ck_duplicate_similarity_score",
        ),
        CheckConstraint(
            "distance_meters >= 0",
            name="ck_duplicate_distance",
        ),
        CheckConstraint(
            "report_id != suggested_report_id",
            name="ck_duplicate_different_reports",
        ),
        CheckConstraint(
            "status IN ('pending', 'accepted', 'rejected')",
            name="ck_duplicate_suggestion_status",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    report_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("reports.id"),
        nullable=False,
        index=True,
    )

    suggested_report_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("reports.id"),
        nullable=False,
        index=True,
    )

    similarity_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 4),
        nullable=False,
    )

    distance_meters: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        server_default="pending",
        nullable=False,
    )

    reviewed_by: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Original report being checked
    report: Mapped["Report"] = relationship(
        back_populates="duplicate_suggestions",
        foreign_keys=[report_id],
    )

    # Report suggested as a possible duplicate
    suggested_report: Mapped["Report"] = relationship(
        back_populates="suggested_as_duplicate",
        foreign_keys=[suggested_report_id],
    )

    # Administrator who reviewed the suggestion
    reviewer: Mapped["User | None"] = relationship(
        back_populates="reviewed_duplicate_suggestions",
        foreign_keys=[reviewed_by],
    )