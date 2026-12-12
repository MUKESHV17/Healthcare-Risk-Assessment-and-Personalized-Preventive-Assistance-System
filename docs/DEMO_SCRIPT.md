# MedRisk AI — 7-Minute Live Demo Script & Panel Q&A

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*

Use this timed walkthrough when presenting **MedRisk AI** to the evaluation panel.

---

## Pre-Demo Checklist (30 seconds before presenting)
1. Confirm backend is running on `http://localhost:8000` (`GET /health` returns `"status": "ok"`).
2. Confirm frontend is running on `http://localhost:5173`.
3. Confirm database is seeded (`python -m scripts.seed` inside `backend/`) with `demo@medrisk.ai` (`Demo@1234`) and `admin@medrisk.ai` (`Admin@1234`).
4. Keep `/sample_reports/sample_1_table_report.pdf` ready on the desktop/file picker.

---

## 7-Minute Demo Walkthrough

### 0:00 – 0:45 | Problem Statement & Login
- Open `http://localhost:5173/` and show the landing page hero, green/amber/red risk previews, `Creatinine` plain-language tooltip, and persistent non-diagnostic disclaimer.
- Click **Sign In**, click **"Fill Demo Patient (demo@medrisk.ai)"**, and sign in (`demo@medrisk.ai` / `Demo@1234`).
- Show the **Dashboard**: 4 latest risk summary cards, mini longitudinal trend chart, and upcoming retest reminders.

### 0:45 – 2:00 | Upload Synthetic Lab Report -> OCR -> Verify
- Navigate to **New Screening** (`/new-assessment`).
- Drag and drop `/sample_reports/sample_1_table_report.pdf` in **Step 1**.
- Explain briefly: selectable PDF text goes via `pdfplumber`, while scanned photos pass through OpenCV (deskew, adaptive threshold) + Tesseract OCR, and the uploaded file is deleted immediately after extraction.
- In **Step 2 (Verify Values)**: point out extracted biomarkers, normal range hints, `MedicalTerm` tooltips (e.g., *Creatinine*, *HbA1c*), and missing-field prompts.
- Advance through **Step 3 (About You)** (prefilled age/gender/height/weight with live BMI) and **Step 4 (Review & Analyze)** -> check the mandatory consent box -> click **Analyze**.

### 2:00 – 3:30 | Results, SHAP Explainability & Preventive Plan
- On **Results (`/assessments/:id`)**, show:
  - Plain-language 2-line summary at top.
  - **4 animated RiskGauge cards** (Diabetes, Heart, Kidney, Liver) with green/amber/red color + text badge.
  - **Plain-language SHAP reasons**: highlight top biomarkers pushing risk up (`+risk`) or down (`-risk`).
- Switch to the **Preventive Plan** tab:
  - Indian-food-friendly **Eat More / Limit / Avoid** lists (millets, ragi, dal, idli/dosa portions) and **Veg / Non-Veg 1-day meal switcher**.
  - Weekly activity goal, retest schedule timeline, highlighted **Warning Signs** red alert box, and recommended specialists.

### 3:30 – 4:15 | Interactive "What-If" Sliders
- Switch to the **What-If** tab.
- Lower **Glucose**, **BMI**, or **Cholesterol** slightly and pause ~400 ms to show the debounced `POST /assessments/whatif` call updating risks **without saving** to the database (`Risk goes from X% to Y%`).

### 4:15 – 5:15 | Longitudinal Trends & Compare Two Reports
- Open **Trends** (`/trends`): show the multi-disease risk line chart and lab value trend with normal reference band + auto-generated insight chips.
- Open **Compare** (`/compare`): select an older baseline report vs the latest report to show **Improved / Worsened / No change** badges and exact biomarker percentage deltas.

### 5:15 – 6:15 | Nearby Hospitals, Demo Booking, Tamil Toggle & PDF Export
- Click **Hospitals** (`/hospitals`): search a city (e.g., `Chennai`) to show live OpenStreetMap results on the Leaflet map + note on OSM completeness.
- Click **Appointments** (`/appointments`): point out the prominent **"DEMO – sample doctors, no real appointment is made"** badge and book a sample slot.
- Click the **தமிழ் (Tamil)** toggle in the top bar -> show UI, tooltips, and preventive plan switch instantaneously.
- Return to **Results** (or **History**) and click **Download PDF** -> open the downloaded Tamil/English multi-page ReportLab PDF showing risk bars, plan, trend chart, and footer disclaimer.

### 6:15 – 7:00 | Model & Method + Admin & Privacy
- Briefly open **Model & Method** (`/model-method`) to show public datasets, held-out Recall/ROC-AUC metrics, and limitations.
- Optionally show **Admin** (`/admin`, logged in as `admin@medrisk.ai` / `Admin@1234`) for aggregate charts and **Profile -> Delete My Account & Data** + **Privacy Notice** (`/privacy`).

---

## 15 Likely Evaluation Panel Questions & Short Answers

1. **Why is this called a "screening aid" and not a diagnosis?**  
   Models trained on small public datasets estimate statistical similarity, not clinical causality. A doctor must synthesize history, physical exams, and confirmatory tests before diagnosing any condition.

2. **Which datasets did you train on, and how large are they?**  
   Four public datasets: Pima Indians Diabetes (768 rows), UCI Heart Cleveland (303 rows), UCI Chronic Kidney Disease (400 rows), and Indian Liver Patient Dataset / ILPD (583 rows).

3. **What are your model accuracies and why did you emphasize Recall?**  
   Held-out test Recall / ROC-AUC: Diabetes (`xgboost`) **68.5% / 0.831**, Heart (`logistic_regression`) **78.6% / 0.914**, Kidney (`xgboost`) **92.0% / 0.991**, Liver (`random_forest`) **96.4% / 0.818**. In health screening, missing a high-risk patient (false negative) is costlier than an extra follow-up test, so model selection weighted `0.6 × CV_ROC_AUC + 0.4 × CV_Recall`.

4. **Why did you drop certain features from the original UCI datasets?**  
   Features like `thal` nuclear stress scans, coronary fluoroscopy (`ca`), or triceps skinfold thickness are unavailable in routine lab PDFs. Restricting inputs to routine blood/urine biomarkers and simple questions makes the tool usable by everyday patients.

5. **How did you prevent data leakage during ML training?**  
   Stratified 80/20 splitting happens first; `SimpleImputer(median)`, `StandardScaler`, and `SMOTE` (when minority ratio < 42%) fit strictly inside each training fold inside `sklearn`/`imblearn` pipelines.

6. **How do you make predicted percentages reliable (`Low < 33%`, `Moderate 33–66%`, `High > 66%`)?**  
   Every selected model is wrapped in 5-fold `CalibratedClassifierCV(method="sigmoid")` (Platt scaling) so predicted probabilities better reflect empirical class frequencies.

7. **How does OCR handle noisy scans, rotated images, or varying units?**  
   Selectable PDFs use `pdfplumber`; image/scanned PDFs run through OpenCV preprocessing (upscaling, grayscale, denoising, deskewing, adaptive thresholding) before `pytesseract`. Our synonym/unit parser converts SI units (e.g., `mmol/L` glucose -> `mg/dL`, `µmol/L` creatinine -> `mg/dL`), flags low-confidence values as `needs_review`, and **requires human verification** before scoring.

8. **What happens if OCR misses a biomarker or misreads a number?**  
   Step 2 displays every extracted value side-by-side with normal range hints and flags missing required features as mandatory manual inputs. No prediction runs automatically without user confirmation.

9. **Why use a rule-based preventive engine instead of an LLM?**  
   Rule-based JSON rules grounded in WHO, ICMR-NIN, ADA, AHA, and KDIGO guidelines are 100% deterministic, auditable, bilingual, free of API cost/latency, and guaranteed never to hallucinate medication dosages.

10. **How does SHAP work when models are wrapped in `CalibratedClassifierCV`?**  
    At inference, SHAP (`TreeExplainer` / `LinearExplainer`) explains the underlying calibrated base estimator's transformed feature pipeline, returning the top 3 biomarkers and whether each increases or lowers risk, mapped into plain English/Tamil templates.

11. **What are the biggest technical limitations of the ML models?**  
    Small sample sizes (303–768 rows), demographic skew (e.g., Pima women only, 1980s US heart cohort), pre-imputed missing entries in the CKD CSV inflating benchmark metrics, and lack of prospective Indian hospital clinical validation.

12. **How do you protect user privacy and uploaded lab reports?**  
    Uploaded files undergo extension, MIME, 10 MB size, and magic-byte signature validation, are parsed in temp storage, and are **deleted immediately** after OCR. Auth uses bcrypt + expiring JWTs, strict per-user DB scoping, scrubbed audit logs, tight CORS origins, and a one-click **"Delete My Account & Data"** action.

13. **How did you render Tamil accurately in downloadable PDFs?**  
    We bundled open-licensed `Noto Sans` and `Noto Sans Tamil` TTF fonts and implemented a Tamil pre-base/split vowel-sign reordering helper (`shape_tamil_for_reportlab`) so ReportLab renders Tamil alongside Latin numbers and medical units without tofu boxes. Native speaker review is still noted in `/docs/TRANSLATION_NOTES.md`.

14. **Why is doctor appointment booking a demo, and how does hospital search work without paid keys?**  
    Real appointment booking requires clinic/hospital APIs (like India's ABDM/UHI), so booking uses seeded fictional doctors with persistent `"DEMO"` badges. Hospital search uses public OpenStreetMap Nominatim + Overpass APIs with caching and graceful timeout fallbacks.

15. **How would you deploy or scale this beyond SQLite in production?**  
    Switch `DATABASE_URL` in `.env` from SQLite to PostgreSQL (`psycopg`), run behind HTTPS/Gunicorn workers, swap in-memory rate limits for Redis, and integrate ABDM HFR/HPR/UHI after clinical validation.
