# MedRisk AI — System Architecture

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*

MedRisk AI is designed as a modular full-stack web application separating presentation (React + Vite), REST API orchestration (FastAPI + SQLAlchemy), OCR extraction (pdfplumber + OpenCV + Tesseract), ML inference & SHAP explainability (scikit-learn + XGBoost + SHAP), rule-based preventive planning, OpenStreetMap facility lookup, and ReportLab bilingual PDF export.

---

## 1. High-Level System Architecture

```mermaid
flowchart TB
    User["Patient / Admin Browser\nReact + TypeScript + Tailwind + Recharts + Leaflet"]
    Proxy["HTTP REST JSON / JWT Bearer\nAxios API Client"]
    API["FastAPI Backend (/api/v1)\nCORS + Security Headers + Rate Limiter + Pydantic v2"]

    subgraph Services["Backend Domain Services"]
        Auth["Auth & Profile Service\nbcrypt + HS256 JWT"]
        OCR["OCR Service\npdfplumber + OpenCV + pytesseract"]
        ML["ML & SHAP Service\nCalibrated LR / RF / XGBoost + SHAP"]
        Rec["Rule-Based Preventive Engine\nWHO / ICMR-NIN / ADA / AHA / KDIGO JSON Rules"]
        PDF["PDF Generator\nReportLab + Noto Sans / Noto Sans Tamil + Matplotlib"]
        Hosp["Hospital Locator Service\nCached Nominatim + Overpass API"]
    end

    DB[("SQLite / PostgreSQL\nusers, assessments, appointments, audit_logs")]
    Artifacts[("ML Artifacts\n*_model.joblib + *_meta.json")]

    User --> Proxy --> API
    API --> Auth --> DB
    API --> OCR
    API --> ML --> Artifacts
    API --> Rec
    API --> PDF
    API --> Hosp
    API --> DB
```

---

## 2. End-to-End Data Flow

```mermaid
flowchart LR
    In["PDF / Image Lab Report\nor Manual Biomarker Entry"] --> Valid{"Format, Size <=10MB,\nMagic Bytes & Bounds Check"}
    Valid --> Extract["OCR / Unit Normalization\n& Missing-Field Check"]
    Extract --> Verify["Human Verification Screen\nEditable Values + Medical Tooltips"]
    Verify --> Predict["4-Disease Calibrated ML\n(Diabetes, Heart, Kidney, Liver)"]
    Predict --> Shap["SHAP Local Feature Impact\n(+risk / -risk Plain Language)"]
    Shap --> Plan["Deterministic Preventive Rules\nDiet, Activity, Retest, Specialists (EN & TA)"]
    Plan --> Persist[("Saved Assessment\nin SQLite / PostgreSQL")]
    Persist --> Views["Trends, Compare, What-If,\nAdmin Analytics & Bilingual PDF"]
```

---

## 3. Database Entity-Relationship Diagram

```mermaid
erDiagram
    USER ||--o{ ASSESSMENT : owns
    USER ||--o{ APPOINTMENT : books_demo
    USER ||--o{ AUDIT_LOG : triggers

    USER {
        int id PK
        string name
        string email UK
        string hashed_password
        string role
        int age
        string gender
        float height_cm
        float weight_kg
        string language
        datetime created_at
    }

    ASSESSMENT {
        int id PK
        int user_id FK
        datetime created_at
        string source
        json raw_values
        json verified_values
        json lifestyle
        json results
        json plan
        string report_filename
    }

    APPOINTMENT {
        int id PK
        int user_id FK
        string doctor_name
        string specialty
        string hospital
        datetime datetime
        string status
        bool is_demo
    }

    AUDIT_LOG {
        int id PK
        int user_id FK
        string action
        string resource_type
        int resource_id
        json details
        datetime created_at
    }
```

---

## 4. Upload -> OCR -> Verify -> Predict -> Plan Sequence

```mermaid
sequenceDiagram
    actor Patient
    participant UI as React Frontend
    participant API as FastAPI Backend
    participant OCR as OCR Service
    participant ML as ML + SHAP Service
    participant Rules as Recommendation Engine
    participant DB as SQLAlchemy DB

    Patient->>UI: Upload lab report (PDF/PNG/JPG)
    UI->>API: POST /api/v1/ocr/extract (Bearer JWT)
    API->>API: Validate extension, MIME, size <=10MB, magic bytes
    API->>OCR: extract_lab_report(temp_file)
    OCR-->>API: extracted fields, confidence, missing required list
    API->>API: Delete temporary uploaded file immediately
    API-->>UI: Return extracted values + needs_review flags

    Patient->>UI: Review/edit values, check tooltips, add lifestyle & consent
    UI->>API: POST /api/v1/assessments/predict
    API->>ML: predict_all(verified_values)
    ML-->>API: Per-disease calibrated % + Low/Moderate/High + SHAP top_factors
    API->>Rules: generate_preventive_plan(predictions, profile, lifestyle, labs)
    Rules-->>API: Bilingual EN/TA diet, activity, retest, warning signs, specialists
    API->>DB: Save Assessment + scrubbed AuditLog
    API-->>UI: 201 Created (full results + plan)
```

---

## 5. Directory Responsibilities

| Directory | Responsibility |
| --- | --- |
| `backend/app/core/` | Environment settings (`.env`), SQLAlchemy session/init, JWT + bcrypt security, rate limiter |
| `backend/app/models/` | ORM models (`User`, `Assessment`, `Appointment`, `AuditLog`) |
| `backend/app/schemas/` | Pydantic v2 validation schemas with physiological biomarker bounds |
| `backend/app/routers/` | Domain REST routes (`auth`, `users`, `assessments`, `trends`, `ocr`, `reference`, `hospitals`, `appointments`, `admin`, `health`) |
| `backend/app/services/` | OCR parser, ML + SHAP inference, rule-based preventive engine, bilingual PDF generator, OpenStreetMap hospital locator, audit scrubbing |
| `backend/ml/` | Raw & processed public datasets, `train.py`, calibrated `.joblib` bundles, `_meta.json`, evaluation plots |
| `frontend/src/` | Code-split React routes, bilingual i18n (`en.json`, `ta.json`), lazy Recharts visualizations, Leaflet hospital map, UI kit |
| `sample_reports/` | 5 synthetic test reports (table PDF, list PDF, scanned PDF, rotated PNG, degraded JPG) + `ground_truth.json` |
