# Future Work — Real-World Healthcare & ABDM Integration

> **Disclaimer:** *This is a screening aid, not a diagnosis.*

In this academic prototype, MedRisk AI provides a **clearly labelled DEMO appointment booking flow** (`is_demo = True`, fictional doctors in `/backend/app/data/sample_doctors.json`) and **public OpenStreetMap hospital discovery** (Nominatim + Overpass API). Connecting to live hospital scheduling in production requires verified national digital-health infrastructure, authentication, and regulatory compliance.

---

## Planned Production Integration Architecture

### 1. India ABDM / HFR / HPR / UHI Integration
- **Healthcare Facilities Registry (HFR):** Query verified hospitals, clinics, and diagnostic labs by specialty, accreditation, and geolocation instead of relying solely on crowd-sourced OpenStreetMap tags.
- **Healthcare Professionals Registry (HPR):** Fetch verified medical practitioners (`NMR` / `HPR ID`), qualifications, and verified clinic affiliations.
- **Unified Health Interface (UHI) / End-User Application (EUA):** Discover real-time doctor availability slots via Beckn-protocol UHI gateways (`search`, `select`, `init`, `confirm` transactions) and book confirmed appointments with hospital EHRs.
- **ABHA (Ayushman Bharat Health Account) Consent Flow:** Allow patients to pull verified diagnostic reports directly as structured **FHIR R4 DiagnosticReport / Observation** bundles instead of OCR-parsing PDFs, and push screening summaries with explicit patient consent.

### 2. International & EHR Standards
- **HL7 FHIR R4:** Map `Appointment`, `Schedule`, `Slot`, `Practitioner`, `Location`, and `Observation` resources cleanly using standard FHIR endpoints.
- **Clinical Validation & Governance:** Conduct prospective clinical validation studies, obtain CDSCO/regulatory review, add role-based clinician sign-off workflows, and replace SQLite with managed PostgreSQL + encrypted object storage.
