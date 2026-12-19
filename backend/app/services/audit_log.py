
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def create_audit_log(
    db: Session,
    user_id: UUID | None,
    action: str,
    entity_type: str,
    entity_id: UUID,
    details: dict | None = None,
) -> AuditLog:
    """Create an audit log entry without committing the transaction."""

    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
    )

    db.add(audit_log)

    return audit_log
