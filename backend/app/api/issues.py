
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_db
from app.models.issue import Issue
from app.models.issue_report import IssueReport
from app.models.report import Report
from app.models.user import User
from app.models.status_history import StatusHistory
from app.models.admin_note import AdminNote
from app.models.category import Category
from app.models.locality import Locality
from app.models.notification import Notification
from app.schemas.issue import IssueCreate, IssueResponse, IssueReportsResponse, IssueStatusUpdate, IssueStatusHistoryResponse, AdminNoteCreate, AdminNoteResponse
from app.services.audit_log import create_audit_log

ISSUE_STATUS_TRANSITIONS = {
    "detected": {"pending_verification"},
    "pending_verification": {"verified", "rejected"},
    "verified": {"assigned"},
    "assigned": {"in_progress"},
    "in_progress": {"resolved"},
    "resolved": {"verified"},
    "rejected": set(),
}

router = APIRouter(
    prefix="/issues",
    tags=["Issue Management"],
)


@router.post(
    "",
    response_model=IssueResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_issue(
    issue_data: IssueCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Create a community issue and link its citizen reports."""

    # 1. Validate category.
    category = (
        db.query(Category)
        .filter(Category.id == issue_data.category_id)
        .first()
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found.",
        )

    # 2. Validate locality.
    locality = (
        db.query(Locality)
        .filter(Locality.id == issue_data.locality_id)
        .first()
    )

    if locality is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Locality not found.",
        )

    # 3. Retrieve all requested reports.
    reports = (
        db.query(Report)
        .filter(Report.id.in_(issue_data.report_ids))
        .all()
    )

    if len(reports) != len(issue_data.report_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or more reports were not found.",
        )

    # 4. Validate every report before creating the issue.
    for report in reports:

        if report.category_id != issue_data.category_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All reports must belong to the selected category.",
            )

        if report.locality_id != issue_data.locality_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All reports must belong to the selected locality.",
            )

        if report.status not in {"submitted", "under_review"}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Report {report.id} cannot be linked "
                    f"because its status is '{report.status}'."
                ),
            )

        existing_link = (
            db.query(IssueReport)
            .filter(IssueReport.report_id == report.id)
            .first()
        )

        if existing_link is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Report {report.id} is already linked to an issue.",
            )

    # 5. Create the community issue.
    issue = Issue(
        category_id=issue_data.category_id,
        locality_id=issue_data.locality_id,
        title=issue_data.title,
        description=issue_data.description,
        priority_score=0,
        status="pending_verification",
    )

    try:
        db.add(issue)
        db.flush()

        # 6. Link reports and update their statuses.
        for report in reports:
            link = IssueReport(
                issue_id=issue.id,
                report_id=report.id,
                linked_by=current_admin.id,
            )

            report.status = "linked_to_issue"
            db.add(link)

        # 7. Record initial issue status history.
        history = StatusHistory(
            issue_id=issue.id,
            changed_by=current_admin.id,
            previous_status=None,
            new_status="pending_verification",
            remarks="Community issue created from citizen reports.",
        )

        db.add(history)

        # 8. Record issue creation in the audit log.
        create_audit_log(
            db=db,
            user_id=current_admin.id,
            action="issue_created",
            entity_type="issue",
            entity_id=issue.id,
            details={
                "title": issue.title,
                "category_id": str(issue.category_id),
                "locality_id": str(issue.locality_id),
                "linked_report_count": len(reports),
            },
        )

        # 9. Save everything in one transaction.
        db.commit()
        db.refresh(issue)

    except Exception:
        db.rollback()
        raise

    return issue


@router.get(
    "",
    response_model=list[IssueResponse],
)
def get_issues(
    issue_status: str | None = Query(default=None, alias="status"),
    category_id: UUID | None = None,
    locality_id: UUID | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return paginated community issues with optional filters. Admin access required."""

    query = db.query(Issue)

    if issue_status is not None:
        query = query.filter(Issue.status == issue_status)

    if category_id is not None:
        query = query.filter(Issue.category_id == category_id)

    if locality_id is not None:
        query = query.filter(Issue.locality_id == locality_id)

    issues = (
        query
        .order_by(Issue.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return issues


@router.get(
    "/{issue_id}",
    response_model=IssueResponse,
)
def get_issue_details(
    issue_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return details of a community issue. Admin access required."""

    issue = (
        db.query(Issue)
        .filter(Issue.id == issue_id)
        .first()
    )

    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found.",
        )

    return issue

@router.get(
    "/{issue_id}/reports",
    response_model=IssueReportsResponse,
)
def get_issue_reports(
    issue_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return all citizen reports linked to a community issue. Admin access required."""

    issue = (
        db.query(Issue)
        .filter(Issue.id == issue_id)
        .first()
    )

    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found.",
        )

    linked_reports = (
        db.query(IssueReport)
        .filter(IssueReport.issue_id == issue_id)
        .order_by(IssueReport.linked_at.asc())
        .all()
    )

    return IssueReportsResponse(
        issue_id=issue.id,
        reports=[link.report for link in linked_reports],
    )

@router.patch(
    "/{issue_id}/status",
    response_model=IssueResponse,
)
def update_issue_status(
    issue_id: UUID,
    status_data: IssueStatusUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Update issue status and record the change. Admin access required."""

    issue = (
        db.query(Issue)
        .filter(Issue.id == issue_id)
        .first()
    )

    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found.",
        )

    recipient_user_ids = (
        db.query(Report.user_id)
        .join(IssueReport, IssueReport.report_id == Report.id)
        .filter(IssueReport.issue_id == issue.id)
        .distinct()
        .all()
    )

    recipient_user_ids = [row[0] for row in recipient_user_ids]

    new_status = status_data.status
    previous_status = issue.status

    allowed_transitions = ISSUE_STATUS_TRANSITIONS.get(
        previous_status,
        set(),
    )

    if new_status not in allowed_transitions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Status transition from '{previous_status}' to '{new_status}' is not allowed.",
        )

    try:
        issue.status = new_status

        history_entry = StatusHistory(
            issue_id=issue.id,
            changed_by=current_admin.id,
            previous_status=previous_status,
            new_status=new_status,
            remarks=status_data.remarks,
        )

        db.add(history_entry)

        create_audit_log(
            db=db,
            user_id=current_admin.id,
            action="issue_status_updated",
            entity_type="issue",
            entity_id=issue.id,
            details={
                "previous_status": previous_status,
                "new_status": new_status,
                "remarks": status_data.remarks,
            },
        )

        for recipient_user_id in recipient_user_ids:
            notification = Notification(
                user_id=recipient_user_id,
                title="Community Issue Status Updated",
                message=(
                    f"The status of '{issue.title}' has changed "
                    f"from '{previous_status}' to '{new_status}'."
                ),
            )

            db.add(notification)

        db.commit()
        db.refresh(issue)

    except Exception:
        db.rollback()
        raise

    return issue

@router.get(
    "/{issue_id}/history",
    response_model=list[IssueStatusHistoryResponse],
)
def get_issue_status_history(
    issue_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return the status history of a community issue. Admin access required."""

    issue = (
        db.query(Issue)
        .filter(Issue.id == issue_id)
        .first()
    )

    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found.",
        )

    history = (
        db.query(StatusHistory)
        .filter(StatusHistory.issue_id == issue_id)
        .order_by(StatusHistory.changed_at.asc())
        .all()
    )

    return history

@router.post(
    "/{issue_id}/notes",
    response_model=AdminNoteResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_issue_note(
    issue_id: UUID,
    note_data: AdminNoteCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Add an internal administrator note to a community issue."""

    issue = (
        db.query(Issue)
        .filter(Issue.id == issue_id)
        .first()
    )

    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found.",
        )

    note = AdminNote(
        issue_id=issue.id,
        admin_id=current_admin.id,
        note=note_data.note,
    )

    try:
        db.add(note)
        db.flush()

        create_audit_log(
            db=db,
            user_id=current_admin.id,
            action="issue_note_created",
            entity_type="issue",
            entity_id=issue.id,
            details={
                "note_id": str(note.id),
            },
        )

        db.commit()
        db.refresh(note)

    except Exception:
        db.rollback()
        raise

    return note

@router.get(
    "/{issue_id}/notes",
    response_model=list[AdminNoteResponse],
)
def get_issue_notes(
    issue_id: UUID,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Return all internal administrator notes for a community issue."""

    issue = (
        db.query(Issue)
        .filter(Issue.id == issue_id)
        .first()
    )

    if issue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue not found.",
        )

    notes = (
        db.query(AdminNote)
        .filter(AdminNote.issue_id == issue_id)
        .order_by(AdminNote.created_at.asc())
        .all()
    )

    return notes