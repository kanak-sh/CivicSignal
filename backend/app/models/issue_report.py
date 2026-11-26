import uuid
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    DateTime,
    ForeignKey,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.issue import Issue
    from app.models.report import Report
    from app.models.user import User


class IssueReport(Base):
    __tablename__ = "issue_reports"

    __table_args__ = (
        UniqueConstraint(
            "issue_id",
            "report_id",
            name="uq_issue_report",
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

    report_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("reports.id"),
        nullable=False,
        index=True,
    )

    linked_by: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
    )

    linked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Community issue associated with this link
    issue: Mapped["Issue"] = relationship(
        back_populates="issue_reports",
    )

    # Individual citizen report associated with this link
    report: Mapped["Report"] = relationship(
        back_populates="issue_links",
    )

    # Administrator who created this link
    linker: Mapped["User | None"] = relationship(
        back_populates="linked_issue_reports",
        foreign_keys=[linked_by],
    )