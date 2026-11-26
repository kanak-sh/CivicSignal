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
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.locality import Locality
    from app.models.issue_report import IssueReport
    from app.models.assignment import Assignment
    from app.models.status_history import StatusHistory
    from app.models.admin_note import AdminNote


class Issue(Base):
    __tablename__ = "issues"

    __table_args__ = (
        CheckConstraint(
            "status IN ('detected', 'pending_verification', "
            "'verified', 'assigned', 'in_progress', "
            "'resolved', 'rejected')",
            name="ck_issues_status",
        ),
        CheckConstraint(
            "priority_score >= 0",
            name="ck_issues_priority_score",
        ),
    )

    # Primary key
    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Foreign keys
    category_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("categories.id"),
        nullable=False,
        index=True,
    )

    locality_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("localities.id"),
        nullable=False,
        index=True,
    )

    # Issue information
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Priority score
    priority_score: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        default=0,
        server_default="0",
        nullable=False,
    )

    # Issue status
    status: Mapped[str] = mapped_column(
        String(30),
        default="detected",
        server_default="detected",
        nullable=False,
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Category associated with this issue
    category: Mapped["Category"] = relationship(
        back_populates="issues",
    )

    # Locality where this issue was identified
    locality: Mapped["Locality"] = relationship(
        back_populates="issues",
    )

    # Citizen reports linked to this issue
    issue_reports: Mapped[list["IssueReport"]] = relationship(
        back_populates="issue",
    )

    # Department assignments for this issue
    assignments: Mapped[list["Assignment"]] = relationship(
        back_populates="issue",
    )

    # Status change history for this issue
    status_history: Mapped[list["StatusHistory"]] = relationship(
        back_populates="issue",
    )

    # Administrative notes for this issue
    admin_notes: Mapped[list["AdminNote"]] = relationship(
        back_populates="issue",
    )