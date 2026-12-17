
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AssignmentCreate(BaseModel):
    issue_id: UUID
    department_id: UUID
    assigned_to: UUID | None = None
    notes: str | None = Field(default=None, max_length=2000)


class AssignmentUpdate(BaseModel):
    assigned_to: UUID | None = None
    notes: str | None = Field(default=None, max_length=2000)
    status: str | None = None


class AssignmentResponse(BaseModel):
    id: UUID
    issue_id: UUID
    department_id: UUID
    assigned_to: UUID | None = None
    assigned_by: UUID
    notes: str | None = None
    status: str
    assigned_at: datetime
    completed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
