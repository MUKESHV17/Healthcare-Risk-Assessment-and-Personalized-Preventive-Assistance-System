# Future Work & Production Roadmap

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*

MedRisk AI is currently an academic prototype validated on public benchmark datasets and synthetic lab reports. Below is the roadmap for evolving it into a clinically validated, production-grade preventive health platform.

---

## 1. Expanded Clinical Screening Models
- **Stroke Risk Screening:** Add a 5th model incorporating systolic/diastolic blood pressure trajectories, atrial fibrillation indicators, fasting glucose, smoking status, and age.
- **Metabolic & Obesity Risk Stratification:** Add waist-to-height ratio, triglycerides/HDL ratio, and HbA1c-based prediabetes progression modeling tailored to South Asian BMI cutoffs (`>= 23 kg/m²` overweight, `>= 25 kg/m²` obesity per ICMR-NIN).

## 2. Real Hospital & India ABDM / UHI Integration
Currently, hospital discovery uses crowd-sourced **OpenStreetMap** (Nominatim + Overpass API) and appointment booking runs strictly in **DEMO mode** (`is_demo = True`, fictional doctors in `backend/app/data/sample_doctors.json`). Production integration requires:
- **Healthcare Facilities Registry (HFR):** Query verified hospitals, clinics, and NABL-accredited diagnostic labs by specialty instead of crowd-sourced OSM tags.
- **Healthcare Professionals Registry (HPR):** Fetch verified medical practitioners (`NMR` / `HPR ID`), credentials, and clinic schedules.
- **Unified Health Interface (UHI) / End-User Application (EUA):** Discover real doctor slots and book confirmed appointments via Beckn-protocol UHI transactions (`search`, `select`, `init`, `confirm`).
- **ABHA Consent Flow & HL7 FHIR R4:** Pull structured `DiagnosticReport` and `Observation` bundles directly from participating labs with explicit patient consent—eliminating OCR errors—and represent bookings/referrals as standard FHIR `Appointment`, `Schedule`, `Slot`, and `Location` resources.

## 3. Wearables & Continuous Biomarker Streams
- Connect via Apple HealthKit, Health Connect (Android), or Fitbit/Garmin APIs to ingest resting heart rate, daily step counts, active minutes, sleep consistency, and continuous glucose monitor (CGM) summaries directly into Longitudinal Trends and What-If simulations.

## 4. Native Mobile App & Vernacular Voice Assistance
- Build an offline-friendly React Native / PWA experience with guided document camera framing (auto-crop/glare detection before upload) and Tamil + regional-language text-to-speech playback for low-literacy patients.

## 5. Clinician Review Portal
- Add a verified **Doctor Portal** (`role="clinician"`) where physicians can review patient-shared screening summaries, inspect SHAP factor breakdowns alongside raw lab values, adjust preventive targets, and record diagnostic notes.

## 6. Prospective Clinical Validation & Regulatory Governance
- Partner with teaching hospitals to evaluate model calibration, false-negative rates, and subgroup fairness across multi-center Indian patient cohorts.
- Complete CDSCO Software as a Medical Device (SaMD) regulatory review before any clinical deployment, migrate SQLite to managed PostgreSQL with encrypted storage, add Redis-backed distributed rate limiting, and obtain native-speaker medical review of all Tamil translations (see `docs/TRANSLATION_NOTES.md`).
