# Project Brief: MedRisk AI

**Project Title:** Healthcare Risk Assessment and Personalized Preventive Assistance System  
**Brand Name:** MedRisk AI

## Core Idea
A web app where a user uploads a lab report (PDF/image) or enters values manually, verifies the extracted values, and gets:
1. A risk level (`Low` / `Moderate` / `High` + percentage) for **diabetes**, **heart disease**, **kidney disease**, and **liver disease**.
2. A plain-language explanation of **WHY** using SHAP.
3. A personalized preventive plan (Indian-food-friendly diet, activity, retest schedule, warning signs, which specialist to consult).
4. Longitudinal health tracking with trend charts and "improved/worsened" comparison.
5. A PDF report download.

Target users have **NO medical knowledge**, so the UI must be simple, visual, trustworthy, accessible, and clear.

> **Mandatory Disclaimer (everywhere relevant):**  
> *"This is a screening aid, not a diagnosis."*

## Must-Have Features
- Report upload with OCR + a verification/edit screen
- Risk prediction for 4 diseases (diabetes, heart disease, kidney disease, liver disease)
- Plain-language explanation with green/yellow/red color coding
- Personalized preventive plan
- Health history and trend charts per user
- PDF report download
- Disclaimer everywhere relevant: `"This is a screening aid, not a diagnosis."`

## Impress-the-Panel Features
- English + Tamil language toggle
- Nearby real hospitals by specialty (OpenStreetMap Overpass/Nominatim, no paid key)
- Compare two reports: risk improved or worsened
- Medical term tooltips (e.g., *Creatinine = a waste product your kidneys filter*)
- "What-if" sliders that re-run the model with changed inputs
- Doctor appointment booking: real booking is not possible, so implement a clearly labelled **DEMO** booking flow with sample doctors and a `"Demo – no real appointment is made"` badge.

## Tech Stack
- **Backend:** Python 3.11, FastAPI, SQLAlchemy, SQLite (easy to switch to PostgreSQL), JWT auth (`passlib` + `python-jose`), Pydantic v2
- **ML:** scikit-learn, XGBoost, SHAP, pandas, joblib
- **OCR:** `pytesseract`, `pdf2image`, `pdfplumber`, OpenCV preprocessing
- **PDF:** ReportLab
- **Frontend:** React + Vite + TypeScript, Tailwind CSS, shadcn/ui, `lucide-react`, Recharts, `framer-motion`, `react-i18next`, `react-router`, `axios`
- **Tests:** `pytest` (backend), Vitest (frontend, basic)

## Repository Structure
```text
/backend/app (main.py, core/, models/, schemas/, routers/, services/)
/backend/ml (data/raw, data/processed, train.py, artifacts/, notebooks/)
/backend/tests
/frontend
/docs (PROJECT_BRIEF.md, ARCHITECTURE.md, API.md)
/sample_reports (synthetic only)
README.md, .gitignore, .env.example
```

## Project Rules
1. Save a copy of this brief to `/docs/PROJECT_BRIEF.md` and re-read it at the start of every task.
2. Never commit secrets, `.env`, `node_modules`, `venv`, `__pycache__`, uploaded user files, or real patient data. Maintain a proper `.gitignore`.
3. Use only synthetic sample reports.
4. Write clean, commented, typed code with a clear folder structure.
5. Git workflow: after each completed phase, run `git add .`, commit with a clear conventional message, and `git push origin main`.
6. After each phase, provide a short summary: what was built, how to run it, how to test it, and what's next.
