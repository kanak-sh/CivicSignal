
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_db
from app.services.audit_log import create_audit_log
from app.models.assignment import Assignment
from app.models.department import Department
from app.models.issue import Issue
from app.models.issue_report import IssueReport
from app.models.report import Report
from app.models.notification import Notification
from app.models.status_history import StatusHistory
from app.models.user import User
from app.schemas.assignment import (
    AssignmentCreate,
    AssignmentUpdate,
    AssignmentResponse,
)


router = APIRouter(
    prefix="/assignments",
    tags=["Assignment Management"],
)


ASSIGNMENT_STATUS_TRANSITIONS = {
    "assigned": ["accepted", "cancelled"],
    "accepted": ["in_progress", "cancelled"],
    "in_progress": ["completed", "cancelled"],
    "completed": [],
    "cancelled": [],
}


@router.post(
    "",
    response_model=AssignmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_assignment(
    assignment_data: AssignmentCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Assign a verified issue to an active department."""

    issue = (
        db.query(Issue)
        .filter(Issue.id == assignment_data.issue_id)
        .first()
    )

    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found.",
        )

    if issue.status != "verified":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only verified issues can receive a new assignment.",
        )

    recipient_user_ids = (
        db.query(Report.user_id)
        .join(IssueReport, IssueReport.report_id == Report.id)
        .filter(IssueReport.issue_id == issue.id)
        .distinct()
        .all()
    )

    recipient_user_ids = [row[0] for row in recipient_user_ids]

    department = (
        db.query(Department)
        .filter(
            Department.id == assignment_data.department_id,
            Department.is_active.is_(True),
        )
        .first()
    )

    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active department not found.",
        )

    if assignment_data.assigned_to is not None:
        assignee = (
            db.query(User)
            .filter(
                User.id == assignment_data.assigned_to,
                User.is_active.is_(True),
                User.role == "admin",
            )
            .first()
        )

        if assignee is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee must be an active administrator.",
            )

    assignment = Assignment(
        issue_id=issue.id,
        department_id=department.id,
        assigned_to=assignment_data.assigned_to,
        assigned_by=current_admin.id,
        notes=assignment_data.notes,
        status="assigned",
    )

    previous_status = issue.status
    issue.status = "assigned"

    history = StatusHistory(
        issue_id=issue.id,
        changed_by=current_admin.id,
        previous_status=previous_status,
        new_status="assigned",
        remarks=f"Assigned to {department.name}.",
    )

    db.add(assignment)
    db.add(history)

    try:
        db.flush()

        create_audit_log(
            db=db,
            user_id=current_admin.id,
            action="assignment_created",
            entity_type="assignment",
            entity_id=assignment.id,
            details={
                "issue_id": str(issue.id),
                "department_id": str(department.id),
                "assigned_to": (
                    str(assignment_data.assigned_to)
                    if assignment_data.assigned_to
                    else None
                ),
                "department_name": department.name,
            },
        )

        for recipient_user_id in recipient_user_ids:
            notification = Notification(
                user_id=recipient_user_id,
                title="Community Issue Assigned",
                message=(
                    f"Your reported community issue '{issue.title}' "
                    f"has been assigned to {department.name}."
                ),
            )

            db.add(notification)

        db.commit()
        db.refresh(assignment)
    except Exception:
        db.rollback()
        raise

    return assignment


@router.get(
    "",
    response_model=list[AssignmentResponse],
)
def get_assignments(
    issue_id: UUID | None = None,
    department_id: UUID | None = None,
    assignment_status: str | None = None,
    skip: int = 0,
    limit: int = 50,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return assignments with optional filters."""

    query = db.query(Assignment)

    if issue_id is not None:
        query = query.filter(Assignment.issue_id == issue_id)

    if department_id is not None:
        query = query.filter(
            Assignment.department_id == department_id
        )

    if assignment_status is not None:
        if assignment_status not in ASSIGNMENT_STATUS_TRANSITIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid assignment status.",
            )

        query = query.filter(
            Assignment.status == assignment_status
        )

    return (
        query.order_by(Assignment.assigned_at.desc())
        .offset(skip)
        .limit(min(limit, 100))
        .all()
    )


@router.get(
    "/{assignment_id}",
    response_model=AssignmentResponse,
)
def get_assignment(
    assignment_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return a single assignment."""

    assignment = (
        db.query(Assignment)
        .filter(Assignment.id == assignment_id)
        .first()
    )

    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found.",
        )

    return assignment



@router.patch(
    "/{assignment_id}",
    response_model=AssignmentResponse,
)
def update_assignment(
    assignment_id: UUID,
    assignment_data: AssignmentUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Update assignment details or progress."""

    assignment = (
        db.query(Assignment)
        .filter(Assignment.id == assignment_id)
        .first()
    )

    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found.",
        )

    community_issue = (
        db.query(Issue)
        .filter(Issue.id == assignment.issue_id)
        .first()
    )

    if community_issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Related issue not found.",
        )

    recipient_user_ids = (
        db.query(Report.user_id)
        .join(IssueReport, IssueReport.report_id == Report.id)
        .filter(IssueReport.issue_id == community_issue.id)
        .distinct()
        .all()
    )

    recipient_user_ids = [row[0] for row in recipient_user_ids]

    update_data = assignment_data.model_dump(exclude_unset=True)

    if "assigned_to" in update_data:
        assignee_id = update_data["assigned_to"]

        if assignee_id is not None:
            assignee = (
                db.query(User)
                .filter(
                    User.id == assignee_id,
                    User.is_active.is_(True),
                    User.role == "admin",
                )
                .first()
            )

            if assignee is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Assignee must be an active administrator.",
                )

    issue = None
    new_status = None

    if "status" in update_data:
        new_status = update_data.pop("status")
        current_status = assignment.status

        if new_status not in ASSIGNMENT_STATUS_TRANSITIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid assignment status.",
            )

        allowed_statuses = ASSIGNMENT_STATUS_TRANSITIONS[
            current_status
        ]

        if new_status not in allowed_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Cannot change assignment status "
                    f"from '{current_status}' to '{new_status}'."
                ),
            )

        assignment.status = new_status

        if new_status == "completed":
            assignment.completed_at = datetime.now(timezone.utc)

        elif new_status == "cancelled":
            assignment.completed_at = None

        # Synchronize the related community issue.
        if new_status in {"in_progress", "completed", "cancelled"}:
            issue = (
                db.query(Issue)
                .filter(Issue.id == assignment.issue_id)
                .first()
            )

            if issue is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Related issue not found.",
                )

            previous_issue_status = issue.status

            if new_status == "in_progress":
                if issue.status == "assigned":
                    issue.status = "in_progress"

            elif new_status == "completed":
                if issue.status == "in_progress":
                    issue.status = "resolved"

            elif new_status == "cancelled":
                if issue.status in {"assigned", "in_progress"}:
                    issue.status = "verified"

            # Record issue status changes in history.
            if issue.status != previous_issue_status:
                history = StatusHistory(
                    issue_id=issue.id,
                    changed_by=current_admin.id,
                    previous_status=previous_issue_status,
                    new_status=issue.status,
                    remarks=(
                        f"Issue status updated automatically "
                        f"because its assignment changed to '{new_status}'."
                    ),
                )
                db.add(history)

    for field, value in update_data.items():
        setattr(assignment, field, value)

    try:
        create_audit_log(
            db=db,
            user_id=current_admin.id,
            action="assignment_updated",
            entity_type="assignment",
            entity_id=assignment.id,
            details={
                "updated_fields": list(assignment_data.model_dump(
                    exclude_unset=True
                ).keys()),
                "current_status": assignment.status,
                "issue_id": str(assignment.issue_id),
            },
        )

        if new_status is not None:
            notification_messages = {
                "accepted": (
                    f"The assignment for your reported community issue "
                    f"'{community_issue.title}' has been accepted."
                ),
                "in_progress": (
                    f"Work has started on your reported community issue "
                    f"'{community_issue.title}'."
                ),
                "completed": (
                    f"The assignment for your reported community issue "
                    f"'{community_issue.title}' has been completed."
                ),
                "cancelled": (
                    f"The assignment for your reported community issue "
                    f"'{community_issue.title}' has been cancelled."
                ),
            }

            for recipient_user_id in recipient_user_ids:
                notification = Notification(
                    user_id=recipient_user_id,
                    title="Community Issue Assignment Updated",
                    message=notification_messages[new_status],
                )

                db.add(notification)
        db.commit()
        db.refresh(assignment)

    except Exception:
        db.rollback()
        raise

    return assignment
