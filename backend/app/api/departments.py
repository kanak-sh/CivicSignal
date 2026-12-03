
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_db
from app.models.department import Department
from app.models.user import User
from app.schemas.department import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentUpdate,
    DepartmentStatusUpdate,
)


router = APIRouter(
    prefix="/departments",
    tags=["Department Management"],
)


@router.get(
    "",
    response_model=list[DepartmentResponse],
)
def get_departments(
    db: Session = Depends(get_db),
):
    """Return all active departments."""

    departments = (
        db.query(Department)
        .filter(Department.is_active.is_(True))
        .order_by(Department.name.asc())
        .all()
    )

    return departments


@router.post(
    "",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_department(
    department_data: DepartmentCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Create a new department. Admin access required."""

    existing_department = (
        db.query(Department)
        .filter(
            Department.name.ilike(department_data.name.strip())
        )
        .first()
    )

    if existing_department:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A department with this name already exists.",
        )

    department = Department(
        name=department_data.name.strip(),
        description=department_data.description,
        is_active=True,
    )

    db.add(department)
    db.commit()
    db.refresh(department)

    return department

@router.patch(
    "/{department_id}",
    response_model=DepartmentResponse,
)
def update_department(
    department_id: UUID,
    department_data: DepartmentUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Update department information. Admin access required."""

    department = (
        db.query(Department)
        .filter(Department.id == department_id)
        .first()
    )

    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found.",
        )

    update_data = department_data.model_dump(exclude_unset=True)

    if "name" in update_data:
        existing_department = (
            db.query(Department)
            .filter(
                Department.name.ilike(update_data["name"]),
                Department.id != department_id,
            )
            .first()
        )

        if existing_department:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A department with this name already exists.",
            )

    for field, value in update_data.items():
        setattr(department, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A department with this name already exists.",
        )

    db.refresh(department)

    return department

@router.patch(
    "/{department_id}/status",
    response_model=DepartmentResponse,
)
def update_department_status(
    department_id: UUID,
    status_data: DepartmentStatusUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Activate or deactivate a department. Admin access required."""

    department = (
        db.query(Department)
        .filter(Department.id == department_id)
        .first()
    )

    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found.",
        )

    department.is_active = status_data.is_active

    db.commit()
    db.refresh(department)

    return department