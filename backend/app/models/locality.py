import uuid
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Boolean, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base

if TYPE_CHECKING:
    from app.models.report import Report
    from app.models.issue import Issue


class Locality(Base):
    __tablename__ = "localities"

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        nullable=False,
    )

    # Reports submitted from this locality
    reports: Mapped[list["Report"]] = relationship(
        back_populates="locality",
    )

    # Community issues identified in this locality
    issues: Mapped[list["Issue"]] = relationship(
        back_populates="locality",
    )
