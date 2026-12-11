"""SQLAlchemy database engine, session factory, and initialization helpers."""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import BACKEND_DIR, get_settings


def _normalize_database_url(database_url: str) -> str:
    """Resolve relative SQLite paths relative to the backend directory."""
    prefix = "sqlite:///"
    if database_url.startswith(prefix) and not database_url.startswith("sqlite:////"):
        raw_path = database_url[len(prefix) :]
        if raw_path != ":memory:":
            resolved = (BACKEND_DIR / raw_path).resolve()
            resolved.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{resolved}"
    return database_url


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


settings = get_settings()
SQLALCHEMY_DATABASE_URL = _normalize_database_url(settings.DATABASE_URL)

engine_kwargs: dict[str, object] = {"pool_pre_ping": True}
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(SQLALCHEMY_DATABASE_URL, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Yield a database session per request and close it afterward."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create database tables for all registered ORM models."""
    import app.models  # noqa: F401  # Ensure all models are imported before create_all

    Base.metadata.create_all(bind=engine)
