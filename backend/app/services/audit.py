"""Audit log helper service."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


SENSITIVE_AUDIT_KEYS = {
    "password",
    "hashed_password",
    "token",
    "access_token",
    "secret",
    "authorization",
    "raw_values",
    "verified_values",
}


def _sanitize_details(details: dict[str, Any] | None) -> dict[str, Any] | None:
    if details is None:
        return None
    return {
        k: ("[REDACTED]" if k.lower() in SENSITIVE_AUDIT_KEYS else v)
        for k, v in details.items()
    }


def log_audit_event(
    db: Session,
    *,
    user_id: int | None,
    action: str,
    resource_type: str | None = None,
    resource_id: int | None = None,
    details: dict[str, Any] | None = None,
) -> AuditLog:
    """Persist a scrubbed audit log record without storing sensitive credentials or labs."""
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=_sanitize_details(details),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
