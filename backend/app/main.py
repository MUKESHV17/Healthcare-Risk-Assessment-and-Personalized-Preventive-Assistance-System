"""FastAPI application entrypoint for MedRisk AI."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import get_settings
from app.core.database import init_db
from app.routers import (
    admin_router,
    appointments_router,
    assessments_router,
    auth_router,
    health_router,
    hospitals_router,
    ocr_router,
    reference_router,
    trends_router,
    users_router,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize database tables on application startup."""
    init_db()
    yield


def _format_validation_fields(exc: RequestValidationError) -> list[dict[str, str]]:
    fields: list[dict[str, str]] = []
    for err in exc.errors():
        loc_parts = [str(part) for part in err.get("loc", []) if part != "body"]
        fields.append(
            {
                "field": ".".join(loc_parts) if loc_parts else "request",
                "message": str(err.get("msg", "Invalid value")),
            }
        )
    return fields


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()

    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Healthcare Risk Assessment and Personalized Preventive Assistance System. "
            f"{settings.DISCLAIMER}"
        ),
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept", "Accept-Language"],
    )

    @application.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    @application.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        _: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        message = (
            exc.detail
            if isinstance(exc.detail, str)
            else exc.detail.get("message", "Request failed")
            if isinstance(exc.detail, dict)
            else "Request failed"
        )
        return JSONResponse(
            status_code=exc.status_code,
            headers=exc.headers,
            content={
                "detail": exc.detail,
                "error": {
                    "code": f"HTTP_{exc.status_code}",
                    "message": message,
                },
            },
        )

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _: Request, exc: RequestValidationError
    ) -> JSONResponse:
        fields = _format_validation_fields(exc)
        summary = "; ".join(f"{f['field']}: {f['message']}" for f in fields)
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "detail": fields,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": summary or "Validation failed.",
                    "fields": fields,
                },
            },
        )

    application.include_router(health_router)

    api_prefix = settings.API_V1_PREFIX
    application.include_router(auth_router, prefix=api_prefix)
    application.include_router(users_router, prefix=api_prefix)
    application.include_router(assessments_router, prefix=api_prefix)
    application.include_router(trends_router, prefix=api_prefix)
    application.include_router(admin_router, prefix=api_prefix)
    application.include_router(ocr_router, prefix=api_prefix)
    application.include_router(reference_router, prefix=api_prefix)
    application.include_router(hospitals_router, prefix=api_prefix)
    application.include_router(appointments_router, prefix=api_prefix)

    return application


app = create_app()
