"""Assessment SQLAlchemy ORM model."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Assessment(Base):
    """Stored lab screening assessment, risk predictions, and preventive plan."""

    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, index=True, nullable=False
    )
    source: Mapped[str] = mapped_column(String(20), default="manual", nullable=False)

    raw_values: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    verified_values: Mapped[dict[str, Any]] = mapped_column(
        JSON, default=dict, nullable=False
    )
    lifestyle: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    results: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    plan: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    report_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)

    user = relationship("User", back_populates="assessments")
