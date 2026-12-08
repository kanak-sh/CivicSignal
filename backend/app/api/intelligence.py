from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_db
from app.models.clustering_run import ClusteringRun
from app.models.duplicate_suggestion import DuplicateSuggestion
from app.models.user import User
from app.schemas.intelligence import (
    ClusteringRunDetailResponse,
    ClusteringRunListResponse,
    ClusteringRunResponse,
    DuplicateDetectionResponse,
    DuplicateSuggestionResponse,
    DuplicateSuggestionReview,
)
from app.services.duplicate_detection import run_duplicate_detection
from app.services.geographic_clustering import run_geographic_clustering


router = APIRouter(
    prefix="/intelligence",
    tags=["Intelligence"],
)


@router.post(
    "/duplicates/run",
    response_model=DuplicateDetectionResponse,
)
def execute_duplicate_detection(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Run duplicate detection. Admin access required."""

    result = run_duplicate_detection(db)

    return result


@router.post(
    "/clustering/run",
    response_model=ClusteringRunResponse,
)
def execute_geographic_clustering(
    cluster_radius_meters: float = Query(
        default=500,
        gt=0,
    ),
    min_samples: int = Query(
        default=3,
        ge=1,
    ),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Run geographic clustering. Admin access required."""

    result = run_geographic_clustering(
        db,
        cluster_radius_meters=cluster_radius_meters,
        min_samples=min_samples,
    )

    return result


@router.get(
    "/clustering/runs",
    response_model=list[ClusteringRunListResponse],
)
def get_clustering_runs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return previous clustering runs. Admin access required."""

    runs = (
        db.query(ClusteringRun)
        .order_by(ClusteringRun.started_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return runs


@router.get(
    "/clustering/runs/{run_id}",
    response_model=ClusteringRunDetailResponse,
)
def get_clustering_run_details(
    run_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return details of one clustering run. Admin access required."""

    clustering_run = db.get(ClusteringRun, run_id)

    if clustering_run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clustering run not found.",
        )

    return clustering_run


@router.get(
    "/duplicates",
    response_model=list[DuplicateSuggestionResponse],
)
def get_duplicate_suggestions(
    suggestion_status: str = Query(default="pending", alias="status"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return duplicate suggestions for admin review."""

    if suggestion_status not in ["pending", "accepted", "rejected"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid suggestion status.",
        )

    suggestions = (
        db.query(DuplicateSuggestion)
        .filter(DuplicateSuggestion.status == suggestion_status)
        .order_by(DuplicateSuggestion.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return suggestions


@router.get(
    "/duplicates/{suggestion_id}",
    response_model=DuplicateSuggestionResponse,
)
def get_duplicate_suggestion(
    suggestion_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return details of one duplicate suggestion."""

    suggestion = db.get(DuplicateSuggestion, suggestion_id)

    if suggestion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Duplicate suggestion not found.",
        )

    return suggestion


@router.patch(
    "/duplicates/{suggestion_id}",
    response_model=DuplicateSuggestionResponse,
)
def review_duplicate_suggestion(
    suggestion_id: UUID,
    payload: DuplicateSuggestionReview,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Accept or reject a duplicate suggestion."""

    suggestion = db.get(DuplicateSuggestion, suggestion_id)

    if suggestion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Duplicate suggestion not found.",
        )

    if suggestion.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This suggestion has already been reviewed.",
        )

    suggestion.status = payload.status
    suggestion.reviewed_by = current_admin.id
    suggestion.reviewed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(suggestion)

    return suggestion