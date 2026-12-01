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
    from app.models.user import User
    from app.models.report_image import ReportImage
    from app.models.category import Category
    from app.models.locality import Locality
    from app.models.issue_report import IssueReport
    from app.models.duplicate_suggestion import DuplicateSuggestion


class Report(Base):
    __tablename__ = "reports"

    __table_args__ = (
        CheckConstraint(
            "status IN ('submitted', 'under_review', "
            "'linked_to_issue', 'rejected')",
            name="ck_reports_status",
        ),
        CheckConstraint(
            "latitude >= -90 AND latitude <= 90",
            name="ck_reports_latitude",
        ),
        CheckConstraint(
            "longitude >= -180 AND longitude <= 180",
            name="ck_reports_longitude",
        ),
    )

    # Primary key
    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # Foreign keys
    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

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

    # Report information
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # Geographic coordinates
    latitude: Mapped[Decimal] = mapped_column(
        Numeric(10, 7),
        nullable=False,
    )

    longitude: Mapped[Decimal] = mapped_column(
        Numeric(10, 7),
        nullable=False,
    )

    address: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Report status
    status: Mapped[str] = mapped_column(
        String(30),
        default="submitted",
        server_default="submitted",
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

    # Citizen who submitted this report
    user: Mapped["User"] = relationship(
        back_populates="reports",
    )

    # Category assigned to this report
    category: Mapped["Category"] = relationship(
        back_populates="reports",
    )

    # Locality where this report originated
    locality: Mapped["Locality"] = relationship(
        back_populates="reports",
    ) 

    # Community issues linked to this report
    issue_links: Mapped[list["IssueReport"]] = relationship(
        back_populates="report",
    )

    # Duplicate suggestions originating from this report
    duplicate_suggestions: Mapped[list["DuplicateSuggestion"]] = relationship(
        back_populates="report",
        foreign_keys="DuplicateSuggestion.report_id",
    )

    # Suggestions where this report is the proposed duplicate
    suggested_as_duplicate: Mapped[list["DuplicateSuggestion"]] = relationship(
        back_populates="suggested_report",
        foreign_keys="DuplicateSuggestion.suggested_report_id",
    )

    # Photographs attached to this report
    images: Mapped[list["ReportImage"]] = relationship(
    back_populates="report",
    cascade="all, delete-orphan",
    )