
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.category import Category
from app.models.locality import Locality
from app.schemas.reference_data import (
    CategoryResponse,
    LocalityResponse,
)


router = APIRouter(
    tags=["Reference Data"],
)


@router.get(
    "/categories",
    response_model=list[CategoryResponse],
)
def get_categories(
    db: Session = Depends(get_db),
):
    """Return all active report categories."""

    categories = (
        db.query(Category)
        .filter(Category.is_active.is_(True))
        .order_by(Category.name.asc())
        .all()
    )

    return categories


@router.get(
    "/localities",
    response_model=list[LocalityResponse],
)
def get_localities(
    db: Session = Depends(get_db),
):
    """Return all active localities."""

    localities = (
        db.query(Locality)
        .filter(Locality.is_active.is_(True))
        .order_by(Locality.name.asc())
        .all()
    )

    return localities
