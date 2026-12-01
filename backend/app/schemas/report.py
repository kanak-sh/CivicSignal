
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

class ReportImageResponse(BaseModel):
    """Image information returned with a report."""

    id: UUID
    image_url: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ReportCreate(BaseModel):
    """Data required to submit a community problem report."""

    category_id: UUID

    locality_id: UUID

    title: str = Field(
        min_length=5,
        max_length=200,
    )

    description: str = Field(
        min_length=10,
    )

    latitude: Decimal = Field(
        ge=-90,
        le=90,
        max_digits=10,
        decimal_places=7,
    )

    longitude: Decimal = Field(
        ge=-180,
        le=180,
        max_digits=10,
        decimal_places=7,
    )

    address: str | None = None


class ReportResponse(BaseModel):
    """Report information returned by the API."""

    id: UUID
    user_id: UUID
    category_id: UUID
    locality_id: UUID
    title: str
    description: str
    latitude: Decimal
    longitude: Decimal
    address: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
    images: list[ReportImageResponse] = Field(default_factory=list)
