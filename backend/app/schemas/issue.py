
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from app.schemas.report import ReportResponse

class IssueCreate(BaseModel):
    """Data required to create a community issue."""

    category_id: UUID
    locality_id: UUID
    title: str = Field(min_length=5, max_length=200)
    description: str | None = Field(
        default=None,
        max_length=5000,
    )
    report_ids: list[UUID] = Field(min_length=1)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()

        if len(value) < 5:
            raise ValueError("Title must contain at least 5 characters.")

        return value

    @field_validator("report_ids")
    @classmethod
    def validate_report_ids(cls, value: list[UUID]) -> list[UUID]:
        if len(value) != len(set(value)):
            raise ValueError("Duplicate report IDs are not allowed.")

        return value
    
class IssueResponse(BaseModel):
    """Community issue information returned by the API."""

    id: UUID
    category_id: UUID
    locality_id: UUID
    title: str
    description: str | None
    priority_score: Decimal
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IssueStatusUpdate(BaseModel):
    """Request to change the status of a community issue."""

    status: str
    remarks: str | None = Field(
        default=None,
        max_length=1000,
    )

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        allowed_statuses = {
            "detected",
            "pending_verification",
            "verified",
            "assigned",
            "in_progress",
            "resolved",
            "rejected",
        }

        if value not in allowed_statuses:
            raise ValueError("Invalid issue status.")

        return value


class AdminNoteCreate(BaseModel):
    """Data required to add an internal administrator note."""

    note: str = Field(
        min_length=3,
        max_length=5000,
    )

    @field_validator("note")
    @classmethod
    def validate_note(cls, value: str) -> str:
        value = value.strip()

        if len(value) < 3:
            raise ValueError("Note must contain at least 3 characters.")

        return value


class AdminNoteResponse(BaseModel):
    """Internal administrator note returned by the API."""

    id: UUID
    issue_id: UUID
    admin_id: UUID
    note: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IssueStatusHistoryResponse(BaseModel):
    """A recorded status change for a community issue."""

    id: UUID
    issue_id: UUID
    changed_by: UUID
    previous_status: str | None
    new_status: str
    remarks: str | None
    changed_at: datetime

    model_config = ConfigDict(from_attributes=True)

class IssueReportsResponse(BaseModel):
    """Community issue and its linked citizen reports."""

    issue_id: UUID
    reports: list[ReportResponse] = Field(default_factory=list)