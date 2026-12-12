# MedRisk AI vs. Existing Digital Health Platforms

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*

This table compares **MedRisk AI** (an academic open-source preventive screening prototype) against well-known consumer healthcare apps available in India. Because commercial platforms change features frequently across regions and subscription tiers, competitor capabilities that were not directly audited in source code are marked **To be verified**.

| Capability / Dimension | MedRisk AI (This Project) | Practo | Apollo 24\|7 | CureCheck / Similar Lab Checkers |
| --- | --- | --- | --- | --- |
| **Primary Purpose** | Educational multi-disease preventive risk screening from routine lab reports | Teleconsultation, doctor discovery, clinic booking, medicine/lab ordering | Telemedicine, diagnostics booking, pharmacy delivery, Apollo ecosystem care | Lab report digitization and wellness score summaries *(exact scope varies — to be verified)* |
| **4-Disease ML Screening** (Diabetes, Heart, Kidney, Liver) | Yes — calibrated LR/RF/XGBoost models trained on public datasets | To be verified *(focused on symptom/doctor consultations; multi-disease ML risk details not publicly disclosed)* | ProHealth / risk tools exist commercially *(underlying ML architecture & calibration not public — to be verified)* | Focused mostly on lab ranges/wellness scores *(4-disease calibrated ML — to be verified)* |
| **Explainable AI ("Why" via SHAP)** | Yes — per-biomarker `+risk` / `-risk` contributions translated into plain words | To be verified | To be verified | To be verified |
| **Interactive "What-If" Sliders** | Yes — live slider re-scoring without altering saved history | No public interactive ML slider tool observed *(to be verified)* | To be verified | To be verified |
| **Indian-Food Preventive Plan** | Transparent deterministic JSON rules (ICMR-NIN, WHO, ADA, AHA, KDIGO) covering veg/non-veg/eggetarian meals | Paid consult / wellness programs *(to be verified)* | Paid Apollo ProHealth coaching *(to be verified)* | Generic diet tips *(to be verified)* |
| **English + Tamil Bilingual UI & PDF** | Full English + Tamil UI toggle, medical term tooltips, and ReportLab Noto Sans Tamil PDF | Multi-language availability varies by module *(to be verified)* | Multi-language availability varies *(to be verified)* | Primarily English *(to be verified)* |
| **OCR Upload + Mandatory User Verification** | Hybrid `pdfplumber` + OpenCV + Tesseract with confidence flags & mandatory manual confirmation | Lab PDF storage / booking records *(OCR extraction flow to be verified)* | Health record locker *(auto-parsing scope to be verified)* | Lab report parsing *(verification UI to be verified)* |
| **Doctor Appointment Booking** | **DEMO only** (`is_demo = True`, sample doctors; real clinic APIs require ABDM/UHI onboarding) | **Real production bookings** across verified clinics and doctors | **Real production bookings** across Apollo network | Varies / partner booking *(to be verified)* |
| **Cost & API Dependencies** | Free & open-source stack; uses zero-cost OpenStreetMap Nominatim/Overpass APIs | Commercial marketplace | Commercial healthcare network | Commercial / freemium |
| **Clinical Validation & Regulatory Approval** | **Not clinically validated** — academic screening prototype | Regulated telehealth marketplace connecting licensed physicians | Enterprise healthcare group with licensed clinicians | Commercial wellness product *(status to be verified)* |

## Honest Takeaways for the Evaluation Panel
- **Where existing apps lead cleanly:** Practo and Apollo 24\|7 operate real hospital networks, licensed teleconsultations, verified doctor schedules, payment gateways, and diagnostic logistics — MedRisk AI intentionally labels appointment booking as **DEMO** and hospital data as crowd-sourced OpenStreetMap.
- **Where MedRisk AI differentiates technically:** Transparent **calibrated probability estimates**, **SHAP explainability** in everyday words, **interactive What-If risk simulation**, **deterministic guideline-backed Indian diet plans**, **English + Tamil accessibility (UI + PDF)**, and **immediate OCR temp-file deletion + one-click account erasure**.
