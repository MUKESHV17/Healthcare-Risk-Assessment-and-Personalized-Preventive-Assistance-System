"""User profile and privacy account deletion routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import api_rate_limiter
from app.core.security import get_current_user
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.auth import UserOut, UserProfileUpdate
from app.services.audit import log_audit_event

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(api_rate_limiter)],
)


class DeleteAccountResponse(BaseModel):
    deleted: bool
    message: str


@router.put("/me", response_model=UserOut, summary="Update logged-in user profile")
def update_my_profile(
    payload: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserOut:
    """Update demographic, anthropometric, or language preferences for the current user."""
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(current_user, field, value)

    db.add(current_user)
    db.commit()
    db.refresh(current_user)

    log_audit_event(
        db,
        user_id=current_user.id,
        action="user.profile_update",
        resource_type="user",
        resource_id=current_user.id,
        details={"updated_fields": sorted(updates.keys())},
    )

    return UserOut.model_validate(current_user)


@router.delete(
    "/me",
    response_model=DeleteAccountResponse,
    summary="Permanently delete the authenticated user's account and all associated health data",
)
def delete_my_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DeleteAccountResponse:
    """Delete the user account, assessments, appointments, and anonymize audit references."""
    db.query(AuditLog).filter(AuditLog.user_id == current_user.id).update(
        {AuditLog.user_id: None}, synchronize_session=False
    )
    db.delete(current_user)
    db.commit()

    log_audit_event(
        db,
        user_id=None,
        action="user.account_deleted",
        resource_type="user",
        resource_id=None,
        details={"status": "erased"},
    )

    return DeleteAccountResponse(
        deleted=True,
        message="Your account and all health assessments have been permanently deleted.",
    )
