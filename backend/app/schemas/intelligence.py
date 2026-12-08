from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DuplicateDetectionResponse(BaseModel):
    total_reports_checked: int
    candidate_pairs_found: int
    suggestions_created: int
    existing_suggestions_skipped: int


class ClusteringRunResponse(BaseModel):
    clustering_run_id: UUID
    reports_processed: int
    clusters_found: int
    noise_reports: int
    status: str


class ClusteringRunListResponse(BaseModel):
    id: UUID
    algorithm: str
    parameters: dict
    reports_processed: int
    clusters_found: int
    status: str

    model_config = ConfigDict(from_attributes=True)


class ClusteringRunDetailResponse(ClusteringRunListResponse):
    results: dict
    started_at: datetime | None = None
    completed_at: datetime | None = None


class DuplicateSuggestionReview(BaseModel):
    status: Literal["accepted", "rejected"]


class DuplicateSuggestionResponse(BaseModel):
    id: UUID
    report_id: UUID
    suggested_report_id: UUID
    similarity_score: Decimal
    distance_meters: Decimal
    status: str
    reviewed_by: UUID | None = None
    reviewed_at: datetime | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
