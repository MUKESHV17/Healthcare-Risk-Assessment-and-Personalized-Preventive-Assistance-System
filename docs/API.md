# MedRisk AI — Backend API Reference

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*

## Base URL & Interactive Docs
- **Local Base URL:** `http://localhost:8000`
- **API Prefix:** `/api/v1`
- **Swagger UI:** `http://localhost:8000/docs`
- **OpenAPI JSON:** `http://localhost:8000/openapi.json`

## Authentication
All `/api/v1/*` endpoints (except `/auth/register` and `/auth/login`) require a Bearer JWT token in the `Authorization` header:
```http
Authorization: Bearer <access_token>
```

## Error Format
All errors return a consistent JSON structure:
```json
{
  "detail": "Error details...",
  "error": {
    "code": "HTTP_401 | VALIDATION_ERROR | ...",
    "message": "Human-readable error summary"
  }
}
```

---

## Health Check

### `GET /health`
Returns service status, environment, version, and screening disclaimer.

---

## Authentication & Profile

### `POST /api/v1/auth/register`
Registers a new `patient` account and returns a JWT token + user profile.
- **Body:** `name`, `email`, `password` (8–72 chars), optional `age`, `gender`, `height_cm`, `weight_kg`, `language` (`en`|`ta`).
- **Responses:** `201 Created`, `409 Conflict` (duplicate email), `422 Unprocessable Entity`.

### `POST /api/v1/auth/login`
Authenticates email & password and returns a JWT token + user profile.
- **Body:** `email`, `password`.
- **Responses:** `200 OK`, `401 Unauthorized`.

### `GET /api/v1/auth/me`
Returns the authenticated user's profile.

### `PUT /api/v1/users/me`
Updates the authenticated user's `name`, `age`, `gender`, `height_cm`, `weight_kg`, or `language`.

### `DELETE /api/v1/users/me`
Permanently deletes the authenticated user account, cascades all saved assessments and demo appointments, anonymizes audit references, and returns `{deleted: true}`.

---

## Screening Assessments & What-If

### `POST /api/v1/assessments/predict`
Validates biomarker inputs with realistic physiological ranges, hydrates missing `age`/`sex`/`bmi` from user profile if available, runs `ml_service.predict_all` + `recommendation.generate_preventive_plan`, saves an `Assessment`, logs an `AuditLog` entry, and returns the saved record (`201 Created`).
- **Body:**
  - `source`: `"manual"` | `"ocr"`
  - `raw_values`: optional raw extracted key-value dictionary
  - `verified_values`: validated biomarkers (`glucose`, `bmi`, `blood_pressure`, `age`, `sex`, `resting_bp`, `cholesterol`, `blood_urea`, `serum_creatinine`, `sodium`, `potassium`, `hemoglobin`, `total_bilirubin`, `direct_bilirubin`, `alkaline_phosphatase`, `sgpt`, `sgot`, `total_proteins`, `albumin`, etc.)
  - `lifestyle`: `smoking`, `activity`, `diet_type` (`veg`|`non_veg`|`eggetarian`), `alcohol`, `family_history`
  - `report_filename`: optional string

### `POST /api/v1/assessments/whatif`
Re-runs ML predictions using a stored `assessment_id` overlaid with `modified_values` **without saving** to the database (`saved: false`). Returns baseline vs new probability, percentage, risk level, delta, and `status` (`improved` | `worsened` | `same` | `new`).

### `GET /api/v1/assessments`
Lists assessments belonging exclusively to the logged-in user (newest first, supports `skip` and `limit`).

### `GET /api/v1/assessments/{id}`
Returns a single assessment owned by the logged-in user (`404` if missing or owned by another user).

### `GET /api/v1/assessments/compare?a=ID&b=ID`
Compares two user-owned assessments (`a` -> `b`), returning:
- `disease_changes`: per-disease before/after probability, percentage, level, delta, and `status` (`improved` | `worsened` | `same`)
- `lab_changes`: per-biomarker before/after value, numeric delta, percentage change, and `direction`

### `GET /api/v1/assessments/{id}/report?lang=en|ta`
Generates and downloads a branded, multi-page ReportLab PDF screening report (`application/pdf`) in English (`en`) or Tamil (`ta`, rendered with Noto Sans Tamil). Includes header metadata, plain-language summary, 4-disease color-coded risk table with horizontal bars, plain-language "Why" + SHAP contributing factors, lab values with normal ranges/statuses, personalized preventive plan, longitudinal risk trend chart + comparison table (when prior assessments exist), and the screening disclaimer + page numbers in every footer.

### `DELETE /api/v1/assessments/{id}`
Deletes a user-owned assessment (`404` if missing or owned by another user).

---

## Longitudinal Trends

### `GET /api/v1/trends`
Returns chronological time series for the logged-in user:
- `assessments_count`
- `risk_series`: per disease (`diabetes`, `heart`, `kidney`, `liver`) list of `{assessment_id, date, probability, percentage, level}`
- `lab_series`: per biomarker list of `{assessment_id, date, value}`
- `overall_summary`: earliest vs latest risk delta per disease

---

## Admin Endpoints (`role == "admin"` required)

### `GET /api/v1/admin/stats`
Returns `user_count`, `patient_count`, `admin_count`, `assessment_count`, `high_risk_count`, `risk_distribution` (counts of Low/Moderate/High per disease), `assessments_per_week`, and `audit_log_count`.

### `GET /api/v1/admin/users`
Returns all registered users (without `hashed_password`) and their `assessment_count`.

---

## OCR Extraction & Lab Reference

### `POST /api/v1/ocr/extract` (JWT required)
Accepts a multipart `file` upload (`.pdf`, `.png`, `.jpg`, `.jpeg`, max `10 MB`). Extracts selectable PDF text via `pdfplumber` or falls back to `pdf2image` + OpenCV preprocessing + `pytesseract`, parses biomarkers with synonym matching and SI unit conversion, deletes the temp file, and returns:
- `fields`: `[{name, display_name, value, unit, confidence, source_text, needs_review, is_abnormal, normal_range}]`
- `extracted_values`: flat key-value map ready for verification
- `missing_required_by_disease` & `all_missing_required_features`

### `GET /api/v1/reference/labs`
Returns `/backend/app/data/lab_reference.json` with biomarker synonyms, normal ranges, valid physiological bounds, and plain-language descriptions in English and Tamil (`description_en`, `description_ta`).

### `GET /api/v1/reference/models`
Returns live model metadata (`{disease}_meta.json`) including dataset sources, selected algorithms, held-out benchmark metrics (Accuracy, Precision, Recall, F1, ROC-AUC), risk thresholds, and honest limitations.

---

## Nearby Hospitals & Demo Appointments

### `GET /api/v1/hospitals?lat=&lng=&city=&radius=&specialty=` (JWT required)
Searches OpenStreetMap Nominatim (when `city` is provided) and Overpass API (`amenity=hospital|clinic|doctors`) with caching, polite `User-Agent`, rate-limiting, and graceful timeout fallback. Returns facility name, address, phone, Haversine distance (`distance_km`), coordinates, and Google Maps / OpenStreetMap direction links.

### `GET /api/v1/appointments/doctors?specialty=` (JWT required)
Returns the fictional sample doctors directory with the `"DEMO – sample doctors, no real appointment is made"` badge.

### `GET /api/v1/appointments` & `POST /api/v1/appointments` (JWT required)
Lists or books demo appointments (`is_demo=true` enforced) for the logged-in user.

### `PATCH /api/v1/appointments/{id}` (JWT required)
Reschedules (`datetime`) or cancels (`status="cancelled"`) a user-owned demo appointment.


