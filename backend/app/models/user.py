import uuid
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.report import Report
    from app.models.issue_report import IssueReport
    from app.models.duplicate_suggestion import DuplicateSuggestion
    from app.models.assignment import Assignment
    from app.models.status_history import StatusHistory
    from app.models.admin_note import AdminNote
    from app.models.notification import Notification
    from app.models.audit_log import AuditLog

class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('citizen', 'admin')",
            name="ck_users_role",
        ),
    )

    # Primary key
    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Personal information
    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    phone: Mapped[str | None] = mapped_column(
        String(15),
        nullable=True,
    )

    # Account permissions
    role: Mapped[str] = mapped_column(
        String(20),
        default="citizen",
        server_default="citizen",
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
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

        # Reports submitted by this user
    reports: Mapped[list["Report"]] = relationship(
        back_populates="user",
    )

    # Reports linked to issues by this user
    linked_issue_reports: Mapped[list["IssueReport"]] = relationship(
        back_populates="linker",
        foreign_keys="IssueReport.linked_by",
    )

    # Duplicate suggestions reviewed by this user
    reviewed_duplicate_suggestions: Mapped[list["DuplicateSuggestion"]] = relationship(
        back_populates="reviewer",
        foreign_keys="DuplicateSuggestion.reviewed_by",
    )

    # Assignments handled by this user
    assigned_tasks: Mapped[list["Assignment"]] = relationship(
        back_populates="assignee",
        foreign_keys="Assignment.assigned_to",
    )

    # Assignments created by this user
    created_assignments: Mapped[list["Assignment"]] = relationship(
        back_populates="assigner",
        foreign_keys="Assignment.assigned_by",
    )

    # Issue status changes made by this user
    status_changes: Mapped[list["StatusHistory"]] = relationship(
        back_populates="changer",
    )

    # Administrative notes written by this user
    admin_notes: Mapped[list["AdminNote"]] = relationship(
        back_populates="admin",
    )

    # Notifications received by this user
    notifications: Mapped[list["Notification"]] = relationship(
        back_populates="user",
    )

    # Audit records created by this user
    audit_logs: Mapped[list["AuditLog"]] = relationship(
        back_populates="user",
    )