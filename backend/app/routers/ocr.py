"""OCR lab report upload and extraction endpoint router."""

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.core.rate_limit import api_rate_limiter
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.ocr import OcrExtractResponse
from app.services.ocr_service import extract_lab_report

router = APIRouter(
    prefix="/ocr",
    tags=["OCR"],
    dependencies=[Depends(api_rate_limiter)],
)

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}
ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
    "application/octet-stream",
}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


def _matches_magic_bytes(content: bytes, suffix: str) -> bool:
    """Verify file header magic bytes match the claimed extension to block spoofed MIME types."""
    if suffix == ".pdf":
        return content.lstrip()[:5] == b"%PDF-"
    if suffix == ".png":
        return content.startswith(b"\x89PNG\r\n\x1a\n")
    if suffix in {".jpg", ".jpeg"}:
        return content.startswith(b"\xff\xd8\xff")
    return False


@router.post(
    "/extract",
    response_model=OcrExtractResponse,
    summary="Upload a PDF or image lab report and extract biomarkers via OCR",
)
async def extract_report_endpoint(
    file: UploadFile = File(..., description="Lab report file (.pdf, .png, .jpg, max 10 MB)"),
    current_user: User = Depends(get_current_user),
) -> OcrExtractResponse:
    """Validate uploaded report, extract biomarkers, and delete the temporary file."""
    _ = current_user
    filename = Path(file.filename or "report").name
    suffix = Path(filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Please upload a PDF, PNG, or JPG file.",
        )

    if file.content_type and file.content_type.lower() not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported content type '{file.content_type}'. Allowed: PDF, PNG, JPG.",
        )

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size exceeds the 10 MB limit.",
        )

    if not _matches_magic_bytes(content, suffix):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File signature does not match PDF, PNG, or JPG format.",
        )

    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(content)
            temp_path = Path(tmp.name)

        result = extract_lab_report(temp_path)
        result["filename"] = filename
        return OcrExtractResponse(**result)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink(missing_ok=True)
