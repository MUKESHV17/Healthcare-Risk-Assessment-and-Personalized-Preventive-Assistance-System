"""Pydantic v2 request and response schemas package."""

from app.schemas.admin import AdminStatsResponse, AdminUserSummary
from app.schemas.assessment import (
    AssessmentOut,
    BiomarkerValues,
    CompareResponse,
    DeleteResponse,
    LifestyleInput,
    PredictRequest,
    TrendsResponse,
    WhatIfRequest,
    WhatIfResponse,
)
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserOut,
    UserProfileUpdate,
)
from app.schemas.ocr import (
    ExtractedFieldOut,
    LabReferenceResponse,
    OcrExtractResponse,
)

__all__ = [
    "RegisterRequest",
    "LoginRequest",
    "UserProfileUpdate",
    "UserOut",
    "TokenResponse",
    "BiomarkerValues",
    "LifestyleInput",
    "PredictRequest",
    "WhatIfRequest",
    "AssessmentOut",
    "WhatIfResponse",
    "CompareResponse",
    "TrendsResponse",
    "DeleteResponse",
    "AdminUserSummary",
    "AdminStatsResponse",
    "ExtractedFieldOut",
    "OcrExtractResponse",
    "LabReferenceResponse",
]
