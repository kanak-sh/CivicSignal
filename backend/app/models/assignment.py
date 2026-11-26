import uuid
from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.issue import Issue
    from app.models.department import Department
    from app.models.user import User


class Assignment(Base):
    __tablename__ = "assignments"

    __table_args__ = (
        CheckConstraint(
            "status IN ('assigned', 'accepted', "
            "'in_progress', 'completed', 'cancelled')",
            name="ck_assignments_status",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    issue_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("issues.id"),
        nullable=False,
        index=True,
    )

    department_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("departments.id"),
        nullable=False,
        index=True,
    )

    assigned_to: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
    )

    assigned_by: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="assigned",
        server_default="assigned",
        nullable=False,
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

        # Issue being handled
    issue: Mapped["Issue"] = relationship(
        back_populates="assignments",
    )

    # Department responsible for the assignment
    department: Mapped["Department"] = relationship(
        back_populates="assignments",
    )

    # Person handling the assignment
    assignee: Mapped["User | None"] = relationship(
        back_populates="assigned_tasks",
        foreign_keys=[assigned_to],
    )

    # Administrator who created the assignment
    assigner: Mapped["User"] = relationship(
        back_populates="created_assignments",
        foreign_keys=[assigned_by],
    )