# MedRisk AI — ML Feature Selection & Clinical Justification

> **Disclaimer:** *This is a screening aid, not a diagnosis.*

## Core Feature Selection Principle
Every model in MedRisk AI is trained **strictly on biomarkers and simple intake questions** that a regular user can obtain from a standard Indian diagnostic lab report (CBC, Fasting Blood Sugar, Lipid Profile, Kidney Function Test / RFT, Liver Function Test / LFT, or routine urinalysis) or a basic health form. Features requiring specialized hospital diagnostics (e.g., triceps skinfold calipers, nuclear thalassemia scans, coronary fluoroscopy, ST-segment ECG slope, or urine microscopy) are deliberately excluded.

---

## Raw Dataset Inspection & Data Quality Findings

| Disease | Raw File | Rows | Target Mapping | Key Cleaning & Schema Notes |
| --- | --- | --- | --- | --- |
| Diabetes | `diabetes (1).csv` | 768 | `Outcome` (`1` = positive: 268, `0` = negative: 500) | Physiological zeros in `Glucose` (5), `BloodPressure` (35), `Insulin` (374), `BMI` (11) converted to `NaN`. |
| Heart Disease | `Heart_disease_cleveland_new 2.csv` | 303 | `target` (`1` = positive: 139, `0` = negative: 164) | Raw header starts with UTF-8 BOM (`\ufeffage`); parsed with `utf-8-sig`. |
| Kidney Disease (CKD) | `kidney_model.csv` | 400 | `Class` (`1` = CKD: 250, `0` = non-CKD: 150) | Pre-processed UCI CKD variant; `Htn` contains 2 non-binary values (`0.37`) treated as `NaN` for clean pipeline imputation. |
| Liver Disease | `Indian Liver Patient Dataset (ILPD).csv` | 583 | `is_patient` (`1` = liver patient: 416, `2` -> `0` non-patient: 167) | **Header shift fix:** Raw CSV headers `tot_proteins`, `albumin`, `ag_ratio`, `sgpt`, `sgot`, `alkphos` are shifted relative to the actual UCI ILPD data columns (`alkphos`, `sgpt`, `sgot`, `tot_proteins`, `albumin`, `ag_ratio`). `train.py` corrects this positional mapping and converts `gender` (`Male=1, Female=0`). 4 missing values in `ag_ratio`. |

---

## 1. Diabetes (`diabetes`)
- **Dataset:** Pima Indians Diabetes (`diabetes (1).csv`)
- **Selected Features (6):**
  - `glucose` *(Required)* — Plasma Glucose Concentration (`mg/dL`, normal fasting: `70–99 mg/dL`)
  - `bmi` *(Required)* — Body Mass Index (`kg/m²`, normal: `18.5–24.9 kg/m²`)
  - `blood_pressure` *(Required)* — Diastolic Blood Pressure (`mmHg`, normal: `60–80 mmHg`)
  - `age` *(Required)* — Age (`years`)
  - `insulin` *(Optional)* — 2-Hour Serum Insulin (`µU/mL`, normal fasting: `2–25 µU/mL`)
  - `pregnancies` *(Optional)* — Number of pregnancies (`count`; `0` or omitted for males / unknown)
- **Excluded Features:**
  - `SkinThickness`: Requires triceps skinfold caliper measurement; unavailable on lab reports.
  - `DiabetesPedigreeFunction`: Research-derived genetic pedigree score; users cannot compute or supply it.

---

## 2. Heart Disease (`heart`)
- **Dataset:** UCI Cleveland Heart Disease (`Heart_disease_cleveland_new 2.csv`)
- **Selected Features (8):**
  - `age` *(Required)* — Age (`years`)
  - `sex` *(Required)* — Biological Sex (`1` = Male, `0` = Female)
  - `resting_bp` *(Required)* — Resting Systolic Blood Pressure (`trestbps`, `mmHg`, normal: `90–120 mmHg`)
  - `cholesterol` *(Required)* — Serum Total Cholesterol (`chol`, `mg/dL`, normal: `< 200 mg/dL`)
  - `fasting_blood_sugar` *(Required)* — Fasting Blood Sugar > 120 mg/dL (`fbs`, `1` = Yes, `0` = No; auto-derived from `glucose` if provided)
  - `chest_pain_type` *(Required, form)* — Chest Pain Type (`cp`, `0` = Typical angina, `1` = Atypical angina, `2` = Non-anginal pain, `3` = Asymptomatic / none)
  - `exercise_angina` *(Required, form)* — Exercise-induced chest pain (`exang`, `1` = Yes, `0` = No)
  - `max_heart_rate` *(Optional)* — Maximum Heart Rate Achieved (`thalach`, `bpm`, normal resting/peak varies by age)
- **Excluded Features:**
  - `restecg`, `oldpeak`, `slope`: Require 12-lead ECG / treadmill stress-test interpretation.
  - `ca`: Requires invasive coronary fluoroscopy (number of major vessels colored).
  - `thal`: Requires nuclear thalassemia stress imaging.

---

## 3. Chronic Kidney Disease (`kidney`)
- **Dataset:** UCI CKD Curated Variant (`kidney_model.csv`)
- **Selected Features (10):**
  - `blood_pressure` *(Required)* — Diastolic Blood Pressure (`Bp`, `mmHg`, normal: `60–80 mmHg`)
  - `blood_urea` *(Required)* — Blood Urea (`Bu`, `mg/dL`, normal: `7–20 mg/dL` BUN / `15–45 mg/dL` urea)
  - `serum_creatinine` *(Required)* — Serum Creatinine (`Sc`, `mg/dL`, normal: `0.6–1.3 mg/dL`)
  - `sodium` *(Required)* — Serum Sodium (`Sod`, `mEq/L`, normal: `135–145 mEq/L`)
  - `potassium` *(Required)* — Serum Potassium (`Pot`, `mEq/L`, normal: `3.5–5.1 mEq/L`)
  - `hemoglobin` *(Required)* — Hemoglobin (`Hemo`, `g/dL`, normal: `12.0–17.5 g/dL`)
  - `hypertension` *(Required, form)* — Diagnosed Hypertension (`Htn`, `1` = Yes, `0` = No)
  - `urine_albumin` *(Optional)* — Urine Albumin dipstick level (`Al`, `0–5` scale, normal: `0`)
  - `wbc_count` *(Optional)* — White Blood Cell Count (`Wbcc`, `cells/µL`, normal: `4000–11000 cells/µL`)
  - `rbc_count` *(Optional)* — Red Blood Cell Count (`Rbcc`, `million/µL`, normal: `4.2–5.9 million/µL`)
- **Excluded Features:**
  - `Rbc` (urine microscopy RBC): Requires microscopic urinalysis by a pathologist.
  - `Sg` (urine specific gravity) & `Su` (urine sugar): Less commonly entered in basic blood-panel workflows and less specific than serum creatinine/urea/hemoglobin.

---

## 4. Liver Disease (`liver`)
- **Dataset:** Indian Liver Patient Dataset (`Indian Liver Patient Dataset (ILPD).csv`)
- **Selected Features (10):**
  - `age` *(Required)* — Age (`years`)
  - `sex` *(Required)* — Biological Sex (`1` = Male, `0` = Female)
  - `total_bilirubin` *(Required)* — Total Bilirubin (`mg/dL`, normal: `0.2–1.2 mg/dL`)
  - `direct_bilirubin` *(Required)* — Direct (Conjugated) Bilirubin (`mg/dL`, normal: `0.0–0.3 mg/dL`)
  - `alkaline_phosphatase` *(Required)* — Alkaline Phosphatase (`U/L`, normal: `44–147 U/L`)
  - `sgpt` *(Required)* — SGPT / ALT (`U/L`, normal: `7–56 U/L`)
  - `sgot` *(Required)* — SGOT / AST (`U/L`, normal: `10–40 U/L`)
  - `total_proteins` *(Required)* — Total Serum Proteins (`g/dL`, normal: `6.0–8.3 g/dL`)
  - `albumin` *(Required)* — Serum Albumin (`g/dL`, normal: `3.5–5.0 g/dL`)
  - `ag_ratio` *(Optional)* — Albumin / Globulin Ratio (`ratio`, normal: `1.0–2.1`; auto-computed from `albumin` & `total_proteins` if omitted)
- **Excluded Features:** None — all 10 ILPD features are standard components of an LFT panel plus age and sex.
