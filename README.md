# MedRisk AI — Healthcare Risk Assessment and Personalized Preventive Assistance System

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis. Always consult a qualified doctor before making medical decisions.*

**MedRisk AI** is an explainable, bilingual (English + Tamil) preventive health screening platform designed for everyday patients with zero medical background. Users upload a lab report (PDF or image) or enter biomarkers manually, verify every extracted value, and receive calibrated screening risk estimates for **4 chronic conditions** (**Diabetes**, **Heart Disease**, **Kidney Disease**, and **Liver Disease**) backed by **SHAP plain-language explanations**, an **Indian-food-friendly preventive care plan**, **longitudinal tracking**, **What-If risk simulation**, **nearby hospital discovery**, and a **branded bilingual PDF report**.

---

## Problem Statement

Routine laboratory reports present dense abbreviations (`SGPT`, `HbA1c`, `Serum Creatinine`, `ALP`) and reference numbers without telling non-expert patients **what matters**, **why their numbers point to risk**, or **what practical lifestyle and retest steps to take next**. MedRisk AI bridges that gap responsibly by pairing routine lab OCR and calibrated machine learning with plain-language explainability and guideline-grounded preventive education—without diagnosing or prescribing.

---

## Key Features

### Core Screening & Preventive Workflow
- **Hybrid OCR Upload + Mandatory Verification:** Parses selectable PDFs via `pdfplumber` and scanned/rotated images via OpenCV preprocessing + `pytesseract` OCR, automatically converts SI units (`mmol/L`, `µmol/L`), flags low-confidence values (`needs_review`), deletes uploaded temp files immediately, and requires human confirmation before scoring.
- **4-Disease Calibrated Screening Models:** Estimates calibrated `Low` (`<33%`), `Moderate` (`33%–66%`), and `High` (`>66%`) probabilities for Diabetes, Heart Disease, Kidney Disease, and Liver Disease using reduced routine-lab feature sets.
- **Plain-Language SHAP Explanations:** Converts per-feature SHAP contributions (`+risk` / `-risk`) into everyday English and Tamil sentences plus visual factor impact bar charts.
- **Rule-Based Indian Preventive Care Plan:** Deterministic recommendations grounded in WHO, ICMR-NIN, ADA, AHA, and KDIGO guidelines: Indian Eat-More / Limit / Avoid food lists (veg, non-veg, eggetarian meal plans), weekly activity targets, retest schedule, emergency warning signs, and specialist referrals.
- **Longitudinal Trends & Report Comparison:** Multi-report time-series charts with normal reference bands, auto-generated progress insights, and side-by-side `"Improved / Worsened / No change"` comparisons.
- **Bilingual PDF Export:** Multi-page ReportLab PDF report in English (`en`) and Tamil (`ta`, bundled Noto Sans Tamil TTF) featuring risk bars, preventive plan, trend chart, and per-page disclaimers.

### Panel & Accessibility Highlights
- **English + Tamil (`தமிழ்`) Language Toggle:** Switches UI strings, tooltips, preventive guidance, charts, and PDF exports cleanly.
- **Medical Term Tooltips:** Plain-language biomarker definitions loaded from `lab_reference.json` (e.g., *Creatinine = a waste product your kidneys filter*).
- **Interactive "What-If" Sliders:** Simulates how improving glucose, BMI, cholesterol, or blood pressure shifts risk in real time without saving dummy records.
- **Nearby Real Hospitals (No Paid Key):** Queries public OpenStreetMap Nominatim + Overpass APIs with caching and interactive Leaflet maps.
- **Demo Appointment Booking:** Explicitly badged **`DEMO – sample doctors, no real appointment is made`** scheduling workflow with fictional sample clinicians.
- **Model Transparency, Admin Analytics & Privacy:** Public `/model-method` & `/privacy` pages, admin analytics dashboard (`/admin`), magic-byte upload checks, security headers, and one-click `"Delete My Account & Data"`.

---

## Screenshots

| Landing & Risk Preview | Model & Method Transparency |
| :---: | :---: |
| ![Landing Page](docs/screenshots/01_landing.png) | ![Model & Method Page](docs/screenshots/02_model_method.png) |

| Patient Dashboard & Trends Overview | Screening Results & SHAP Explainability |
| :---: | :---: |
| ![Patient Dashboard](docs/screenshots/03_dashboard.png) | ![Screening Results](docs/screenshots/04_results.png) |

| Longitudinal Lab & Risk Trends | Side-by-Side Report Comparison |
| :---: | :---: |
| ![Longitudinal Trends](docs/screenshots/05_trends.png) | ![Compare Reports](docs/screenshots/06_compare.png) |

| Admin Analytics Dashboard |
| :---: |
| ![Admin Analytics](docs/screenshots/07_admin.png) |

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Backend API** | Python 3.11, FastAPI, SQLAlchemy 2, SQLite (switchable to PostgreSQL), Pydantic v2, JWT (`python-jose`), `passlib[bcrypt]` |
| **ML & XAI** | `scikit-learn`, `xgboost`, `shap`, `imbalanced-learn` (SMOTE), `pandas`, `joblib`, `CalibratedClassifierCV` |
| **OCR & PDF** | `pdfplumber`, `pdf2image`, `pytesseract`, OpenCV (`opencv-python-headless`), ReportLab, `matplotlib` |
| **Frontend** | React 19, Vite 6, TypeScript, Tailwind CSS v4, shadcn/ui patterns, `lucide-react`, Recharts, Leaflet, `framer-motion`, `react-i18next`, `react-router-dom`, `axios` |
| **Testing** | `pytest` + `httpx`/`TestClient` (backend), Vitest (frontend) |

---

## High-Level Architecture

```mermaid
flowchart LR
    UI["React + Vite Frontend\n(Code-split routes, Recharts, Leaflet, i18n)"] -->|"REST JSON / JWT"| API["FastAPI Backend (/api/v1)\nCORS + Security Headers + Pydantic v2"]
    API --> OCR["OCR Pipeline\npdfplumber + OpenCV + Tesseract\n(temp file deleted after parse)"]
    API --> ML["ML + SHAP Service\nCalibrated LR/RF/XGBoost + SHAP"]
    API --> REC["Rule-Based Preventive Engine\nICMR-NIN / WHO / ADA / AHA / KDIGO JSON"]
    API --> PDF["ReportLab PDF Export\nNoto Sans & Noto Sans Tamil + Matplotlib"]
    API --> OSM["OpenStreetMap Lookup\nCached Nominatim + Overpass"]
    API --> DB[("SQLite / PostgreSQL\nusers, assessments, appointments, audit_logs")]
```

Detailed diagrams (ER diagram, data flow, and sequence diagrams) are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Setup Instructions

### Prerequisites
- **Python 3.11** (recommended)
- **Node.js 20+** and **npm**
- **Tesseract OCR** & **Poppler** (required only for image/scanned-PDF OCR)

#### Installing Tesseract OCR & Poppler

<details>
<summary><strong>Windows 10 / 11 Setup (Recommended Guide)</strong></summary>

1. **Install Tesseract OCR:**
   - Download the Windows installer from [UB Mannheim Tesseract releases](https://github.com/UB-Mannheim/tesseract/wiki).
   - Install to default path `C:\Program Files\Tesseract-OCR\`.
   - Add `C:\Program Files\Tesseract-OCR` to your Windows **Environment Variables -> System PATH**.
   - Verify in PowerShell: `tesseract --version`
2. **Install Poppler (for `pdf2image`):**
   - Download the latest release zip from [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases).
   - Extract to `C:\poppler\` (so `C:\poppler\Library\bin\pdftoppm.exe` exists).
   - Add `C:\poppler\Library\bin` to System **PATH**.
   - Verify in PowerShell: `pdftoppm -v`

</details>

<details>
<summary><strong>macOS / Ubuntu Linux Setup</strong></summary>

- **macOS (Homebrew):**
  ```bash
  brew install python@3.11 node tesseract poppler
  ```
- **Ubuntu / Debian:**
  ```bash
  sudo apt-get update && sudo apt-get install -y python3.11 python3.11-venv tesseract-ocr poppler-utils nodejs npm
  ```

</details>

---

### 1. Clone & Configure Environment Variables

```bash
git clone https://github.com/MUKESHV17/Healthcare-Risk-Assessment-and-Personalized-Preventive-Assistance-System.git
cd Healthcare-Risk-Assessment-and-Personalized-Preventive-Assistance-System
cp .env.example .env
```

> **Windows PowerShell:** use `Copy-Item .env.example .env`.

#### Environment Variables (`.env.example`)
| Variable | Default | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | dev placeholder | JWT signing key (generate with `openssl rand -hex 32` in production) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT session expiry window |
| `DATABASE_URL` | `sqlite:///./medrisk.db` | SQLAlchemy DB URL (swap to `postgresql+psycopg://...` for Postgres) |
| `CORS_ORIGINS` | `["http://localhost:5173","http://127.0.0.1:5173"]` | Allowed frontend origins |
| `ML_ARTIFACTS_DIR` | `./ml/artifacts` | Path to calibrated `.joblib` & `_meta.json` files |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Backend base URL used by the Vite frontend |

---

### 2. Backend Setup, Training & Demo Seeding

**macOS / Linux:**
```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Seed demo patient (4 historical assessments over 6 months) and admin account
python -m scripts.seed

# Start FastAPI server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Windows PowerShell:**
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m scripts.seed
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Health check: `http://localhost:8000/health`
- Interactive OpenAPI Swagger Docs: `http://localhost:8000/docs`

#### (Optional) Re-train ML Models from Raw Datasets
Trained artifacts and plots are already included under `backend/ml/artifacts/`. To re-run training, 5-fold cross-validation, probability calibration, and evaluation plots:
```bash
cd backend
python -m ml.train
```

---

### 3. Frontend Setup

In a second terminal:
```bash
cd frontend
npm install
npm run dev
```
- Open **`http://localhost:5173`** in your browser.

---

## Demo Credentials

After running `python -m scripts.seed`:

| Role | Email | Password | What to Explore |
| --- | --- | --- | --- |
| **Demo Patient** | `demo@medrisk.ai` | `Demo@1234` | 4 historical improving assessments over 6 months, trends, compare, OCR flow, What-If sliders, Tamil toggle, PDF download, hospitals, demo appointments |
| **Admin** | `admin@medrisk.ai` | `Admin@1234` | Everything above + `/admin` analytics dashboard, user search, weekly volume chart, and model benchmark table |

Synthetic test reports for OCR demos are located in [`sample_reports/`](sample_reports/).

---

## Running Tests

### Backend (`pytest`)
```bash
cd backend
pytest -v
```
Covers health/CORS/security headers, auth/JWT/RBAC, Pydantic validation, ML + SHAP inference, all 5 synthetic OCR reports + magic-byte checks, recommendation rules, bilingual ReportLab PDF rendering, hospital/demo appointments, E2E flow, and full user account deletion.

### Frontend (`Vitest` & Production Build)
```bash
cd frontend
npm test
npm run build
```

---

## Honest Limitations

1. **Screening Aid Only:** MedRisk AI is **not** a diagnostic tool or medical device. High or low scores must never replace evaluation by a licensed doctor.
2. **Small Public Benchmark Datasets:** Models were trained on Pima Diabetes (768 rows), UCI Heart Cleveland (303 rows), UCI CKD variant (400 rows), and ILPD Liver (583 rows), which have modest sample sizes and demographic skews.
3. **Reduced Feature Set Trade-off:** Invasive or hospital-exclusive attributes (e.g., coronary fluoroscopy, `thal` scans) were excluded so normal users can supply values from standard blood reports.
4. **Demo Bookings & Crowd-Sourced Hospital Maps:** Doctor appointments run strictly in **DEMO** mode (`is_demo=true`), and nearby hospitals depend on OpenStreetMap tag completeness.
5. **Bilingual Translations:** Tamil UI, tooltips, diet plans, and PDF output should undergo native clinician review before production healthcare rollout (see [docs/TRANSLATION_NOTES.md](docs/TRANSLATION_NOTES.md)).

---

## Additional Documentation
- [Architecture Diagrams](docs/ARCHITECTURE.md)
- [REST API Reference](docs/API.md)
- [ML Feature Selection](docs/ML_FEATURES.md), [Model Evaluation Report](docs/MODEL_REPORT.md) & [ML Pipeline Viva Guide (PDF)](docs/MedRisk_AI_ML_Pipeline_Viva_Guide.pdf)
- [Research Base Papers & Literature Study](docs/research_papers/README.md)
- [OCR Accuracy Evaluation](docs/OCR_EVALUATION.md)
- [Preventive Guideline Sources](docs/RECOMMENDATION_SOURCES.md)
- [Competitor Comparison](docs/COMPARISON.md)
- [7-Minute Demo Script & Panel Q&A](docs/DEMO_SCRIPT.md)
- [Future Work & ABDM Roadmap](docs/FUTURE_WORK.md)
