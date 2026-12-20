
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AuditLogResponse(BaseModel):
    """A recorded administrative action returned by the API."""

    id: UUID
    user_id: UUID | None
    action: str
    entity_type: str
    entity_id: UUID
    details: dict | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuditLogListResponse(BaseModel):
    """Paginated list of audit log records."""

    items: list[AuditLogResponse] = Field(default_factory=list)
    total: int
    skip: int
    limit: int
