"""Audit logging service."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.system import AuditLog


def record_audit(
    db: Session,
    *,
    actor_id: int | None,
    action: str,
    resource_type: str = "",
    resource_id: str | int | None = None,
    ip_address: str = "",
    user_agent: str = "",
    metadata: dict | None = None,
    commit: bool = True,
) -> AuditLog:
    log = AuditLog(
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        ip_address=ip_address,
        user_agent=user_agent[:500],
        metadata_json=metadata or {},
    )
    db.add(log)
    if commit:
        db.commit()
    return log
