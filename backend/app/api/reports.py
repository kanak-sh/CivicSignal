from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from uuid import UUID, uuid4
from pathlib import Path
from PIL import Image, UnidentifiedImageError

from io import BytesIO

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.models.report import Report
from app.models.category import Category
from app.models.locality import Locality
from app.schemas.report import ReportCreate, ReportResponse
from app.models.report_image import ReportImage


router = APIRouter(prefix="/reports", tags=["Reports"])

# Directory used to store uploaded report photographs.
UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads" / "reports"

# Maximum allowed image size: 5 MB.
MAX_IMAGE_SIZE = 5 * 1024 * 1024

# Supported image formats.
ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


@router.post(
    "",
    response_model=ReportResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_report(
    report_data: ReportCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Allow an authenticated citizen to submit a community report."""

    # Only citizens can submit reports.
    if current_user.role != "citizen":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only citizens can submit reports.",
        )

    # Verify that the selected category exists and is active.
    category = (
        db.query(Category)
        .filter(
            Category.id == report_data.category_id,
            Category.is_active.is_(True),
        )
        .first()
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found or inactive.",
        )

    # Verify that the selected locality exists and is active.
    locality = (
        db.query(Locality)
        .filter(
            Locality.id == report_data.locality_id,
            Locality.is_active.is_(True),
        )
        .first()
    )

    if locality is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Locality not found or inactive.",
        )

    # Create the report using the authenticated citizen's ID.
    new_report = Report(
        user_id=current_user.id,
        category_id=report_data.category_id,
        locality_id=report_data.locality_id,
        title=report_data.title,
        description=report_data.description,
        latitude=report_data.latitude,
        longitude=report_data.longitude,
        address=report_data.address,
    )

    db.add(new_report)
    db.commit()
    db.refresh(new_report)

    return new_report


@router.get(
    "/my",
    response_model=list[ReportResponse],
)
def get_my_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return all reports submitted by the authenticated citizen."""

    if current_user.role != "citizen":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only citizens can access their reports.",
        )

    reports = (
        db.query(Report)
        .filter(Report.user_id == current_user.id)
        .order_by(Report.created_at.desc())
        .all()
    )

    return reports


@router.get(
    "/{report_id}",
    response_model=ReportResponse,
)
def get_report_details(
    report_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return details of a report owned by the authenticated citizen."""

    if current_user.role != "citizen":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only citizens can access report details.",
        )

    report = (
        db.query(Report)
        .filter(
            Report.id == report_id,
            Report.user_id == current_user.id,
        )
        .first()
    )

    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )

    return report

@router.post(
    "/{report_id}/images",
    status_code=status.HTTP_201_CREATED,
)
async def upload_report_image(
    report_id: UUID,
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a photograph attached to a citizen's report."""

    # Only citizens can upload report photographs.
    if current_user.role != "citizen":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only citizens can upload report images.",
        )

    # Find a report belonging to the authenticated citizen.
    report = (
        db.query(Report)
        .filter(
            Report.id == report_id,
            Report.user_id == current_user.id,
        )
        .first()
    )

    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found.",
        )

    # Validate the image format.
    if image.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only JPEG, PNG, and WebP images are allowed.",
        )

    # Read the uploaded image and enforce the size limit.
    image_data = await image.read(MAX_IMAGE_SIZE + 1)

    if len(image_data) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Image size must not exceed 5 MB.",
        )
    
    # Verify that the uploaded file contains a genuine image.
    try:
        with Image.open(BytesIO(image_data)) as uploaded_image:
            uploaded_image.verify()

    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is not a valid image.",
        )

    # Generate a safe, unique filename.
    extension = ALLOWED_IMAGE_TYPES[image.content_type]
    filename = f"{uuid4()}{extension}"

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    file_path = UPLOAD_DIR / filename

    try:
        file_path.write_bytes(image_data)

        # Save the image URL in the database.
        image_record = ReportImage(
            report_id=report.id,
            image_url=f"/uploads/reports/{filename}",
        )

        db.add(image_record)
        db.commit()
        db.refresh(image_record)

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise

    finally:
        await image.close()

    return {
        "message": "Report image uploaded successfully.",
        "image_id": str(image_record.id),
        "image_url": image_record.image_url,
    }