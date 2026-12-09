# MedRisk AI — Healthcare Risk Assessment and Personalized Preventive Assistance System

> **Disclaimer:** *This is a screening aid, not a diagnosis.*

MedRisk AI is a full-stack + machine learning web application where users can upload lab reports (PDF/image) or enter biomarkers manually, verify extracted values, receive multi-disease risk estimates (Diabetes, Heart Disease, Kidney Disease, Liver Disease) with plain-language SHAP explanations, get a personalized preventive care plan, track longitudinal health trends, find nearby hospitals via OpenStreetMap, and export a PDF summary report.

---

## Tech Stack

- **Backend:** Python 3.11, FastAPI, SQLAlchemy, SQLite (switchable to PostgreSQL), JWT Auth (`passlib` + `python-jose`), Pydantic v2
- **ML & Explainability:** scikit-learn, XGBoost, SHAP, pandas, joblib
- **OCR & Parsing:** `pytesseract`, `pdf2image`, `pdfplumber`, OpenCV
- **PDF Generation:** ReportLab
- **Frontend:** React, Vite, TypeScript, Tailwind CSS, shadcn/ui, `lucide-react`, Recharts, `framer-motion`, `react-i18next`, `react-router`, `axios`
- **Testing:** `pytest` (backend), Vitest (frontend)

---

## Repository Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI entrypoint, CORS, /health
│   │   ├── core/            # Settings & configuration (.env)
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic v2 schemas
│   │   ├── routers/         # API endpoints
│   │   └── services/        # OCR, ML inference, SHAP, preventive plan, PDF
│   ├── ml/
│   │   ├── data/raw/        # Raw public datasets
│   │   ├── data/processed/  # Cleaned training datasets
│   │   ├── notebooks/       # Exploratory notebooks
│   │   ├── artifacts/       # Saved models, scalers, SHAP explainers
│   │   └── train.py         # Training pipeline
│   ├── tests/               # Pytest test suite
│   └── requirements.txt
├── frontend/                # React + Vite + TypeScript + Tailwind + shadcn/ui
├── docs/                    # PROJECT_BRIEF.md, ARCHITECTURE.md, API.md
├── sample_reports/          # Synthetic-only sample lab reports
├── .env.example
├── .gitignore
└── README.md
```

---

## Local Setup Instructions

### 1. Environment Variables
Copy `.env.example` to `.env` in the repository root:
```bash
cp .env.example .env
```

### 2. Backend Setup (Python 3.11 + FastAPI)
```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- Health check: `http://localhost:8000/health`
- Interactive API docs: `http://localhost:8000/docs`

Run backend tests:
```bash
cd backend
pytest
```

### 3. Frontend Setup (React + Vite + TypeScript)
```bash
cd frontend
npm install
npm run dev
```
- App URL: `http://localhost:5173`

---

## Documentation
- [Project Brief](docs/PROJECT_BRIEF.md)
- [Architecture](docs/ARCHITECTURE.md)
- [API Reference](docs/API.md)
