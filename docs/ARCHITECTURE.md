# Architecture Overview

> Status: Phase 1 Skeleton — to be expanded as ML, OCR, Auth, and UI modules are implemented.

## High-Level System Architecture

```text
[React + Vite + TypeScript Frontend]
   |  (HTTPS / REST JSON via Axios)
   v
[FastAPI Backend (/api/v1)]
   |-- Auth & User Service (JWT, SQLAlchemy + SQLite/PostgreSQL)
   |-- OCR & Lab Report Parser (pdfplumber, pdf2image, pytesseract, OpenCV)
   |-- ML Inference & Explainability (scikit-learn, XGBoost, SHAP, joblib)
   |-- Preventive Care & Hospital Locator (OSM Overpass + Nominatim)
   |-- PDF Report Generator (ReportLab)
```

## Directory Responsibilities
- `backend/app/core`: Application configuration, security/JWT helpers, database session setup.
- `backend/app/models`: SQLAlchemy ORM models.
- `backend/app/schemas`: Pydantic v2 request/response schemas.
- `backend/app/routers`: FastAPI route handlers grouped by domain.
- `backend/app/services`: Business logic (OCR, ML inference, SHAP plain-language mapping, preventive plans, PDF export, OSM hospital lookup).
- `backend/ml`: Datasets (`data/raw`, `data/processed`), training scripts (`train.py`), notebooks, and saved model/explainer artifacts (`artifacts/`).
- `frontend/src`: React UI, bilingual (`en` / `ta`) i18n resources, API client, and shadcn/ui components.
