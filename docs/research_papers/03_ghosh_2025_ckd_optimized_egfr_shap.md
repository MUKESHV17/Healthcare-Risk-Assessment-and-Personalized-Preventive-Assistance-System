# Paper 03: Machine Learning Framework for Early Detection of Chronic Kidney Disease Stages Using Optimized Estimated Glomerular Filtration Rate

## 1. Bibliographic Metadata

- **Title:** Machine Learning Framework for Early Detection of Chronic Kidney Disease Stages Using Optimized Estimated Glomerular Filtration Rate
- **Authors:** Samit Kumar Ghosh, Namareq Widatalla, Ahsan H. Khandoker (Khalifa University, Abu Dhabi, UAE)
- **Journal:** *IEEE Access*, Vol. 13, pp. 78057–78072, 2025
- **Timeline:** Received 26 February 2025; Accepted 23 April 2025; Published 29 April 2025
- **DOI:** `10.1109/ACCESS.2025.3565549`
- **Source File Uploaded:** `paper_3.pdf` (16 pages)

---

## 2. Problem Statement & Objectives

Chronic Kidney Disease (CKD) often progresses silently until advanced renal damage occurs. Clinical diagnosis relies heavily on **eGFR** (*estimated Glomerular Filtration Rate*) derived from Serum Creatinine (`SCr`) and/or Cystatin C (`SCysC`) and mapped to **KDIGO Stages 1–5**. The authors construct an end-to-end framework combining:
1. Bio-inspired hyperparameter optimization (**Grey Wolf Optimizer + Support Vector Regression**, `SVR-GWO`) for continuous eGFR estimation,
2. Leakage-free multi-class ML classification across **KDIGO Stages 1–5**, and
3. **SHAP** global and local patient-level explainability.

---

## 3. Dataset & Feature Engineering

- **Source:** **UK Biobank** (Application `106155`), initial `20,927` CKD participants identified via ICD-10 codes `N18.1–N18.5`; after excluding `5,116` records missing `SCr` or `SCysC`, final cohort **`N = 15,811`** (ages 40–69, mean age `62.22 ± 6.07` years, `51.96%` male).
- **Retained Features (Table 5 — all checked for low multicollinearity, VIF < 10):**
  - **Demographics / Anthropometrics:** `Age` (VIF `1.08`), `Sex` (VIF `1.06`), `BMI` (VIF `1.17`)
  - **Renal & Metabolic Biomarkers:** Serum Creatinine (`SCr`, VIF `3.96`), Cystatin C (`SCysC`, VIF `4.05`), `HbA1c` (VIF `1.09`), C-Reactive Protein (`CRP`, VIF `1.10`), `Albumin` (VIF `1.10`)
  - **Vitals:** Systolic Blood Pressure (`SBP`, VIF `1.34`), Diastolic Blood Pressure (`DBP`, VIF `1.32`)
- **Ground-Truth Target Construction:** Computed 3 CKD-EPI eGFR equations (`CKD-EPISCr`, `CKD-EPISCysC`, `CKD-EPISCr-SCysC`) and discretized eGFR into **KDIGO Stages 1–5**.

---

## 4. Methodology & Anti-Leakage Pipeline

1. **Continuous eGFR Regression:**
   - Benchmarked Linear Regression (`LR`) vs. Support Vector Regression (`SVR`) vs. Grey Wolf Optimizer-tuned SVR (**`SVR-GWO`**, `40` search agents, `3` iterations; optimal RBF kernel: `C = 5.05`, `epsilon = 0.5`, `gamma = 0.06`, `70/30` train-test split).
2. **Multi-Class CKD Stage Classification (Stages 1–5):**
   - `70:30` stratified train-test split performed up front.
   - `StandardScaler` scaling.
   - **In-Fold SMOTE Without Data Leakage:** Applied `SMOTE` strictly **inside the training folds** during **Stratified 5-Fold Cross-Validation**.
   - **GridSearch-Tuned Candidate Classifiers:**
     - `SVM`: polynomial kernel, `C = 1`
     - `Decision Tree`: entropy criterion, `max_depth = 20`
     - `Random Forest`: entropy criterion, `n_estimators = 100`, `max_depth = 20`
     - `XGBoost`: `n_estimators = 200`, `max_depth = 10`, `learning_rate = 0.2`, `subsample = 0.8`, `colsample_bytree = 0.9`, `gamma = 0.2`
3. **Explainability:** Global SHAP stacked bar plot across Stages 1–5 alongside individual **SHAP force plots** and **waterfall plots**.

---

## 5. Experimental Results (Tables 6 & 8)

### A. Continuous eGFR Regression (`CKD-EPISCr-SCysC`)
| Model | RMSE | MAPE | R² | WIA |
| --- | ---: | ---: | ---: | ---: |
| Baseline `SVR` | `3.03` | `2.97%` | `0.97` | — |
| **`SVR-GWO`** | **`1.90`** (-37.3%) | **`1.86%`** (-37.4%) | **`0.99`** (+2.06%) | **`0.99`** |

### B. Multi-Class KDIGO Stage Classification (Table 8 Test Set)
| Model | Accuracy | Precision | Recall | F1-Score |
| --- | ---: | ---: | ---: | ---: |
| **XGBoost** | **97.76%** | **97.68%** | **97.64%** | **97.45%** |
| Random Forest (`RF`) | 96.19% | — | — | 96.12% |
| Decision Tree (`DT`) | 95.15% | — | — | 95.14% |
| Support Vector Machine (`SVM`) | 93.66% | — | — | 93.68% |

- **SHAP Interpretability Findings:** `Cystatin C` and `Serum Creatinine` emerged as the primary global and local drivers separating CKD stages, with `BMI`, `CRP`, `Albumin`, and blood pressure acting as meaningful secondary modulators.

---

## 6. Limitations & Critical Observations

1. **Cystatin C Availability:** Serum Cystatin C (`SCysC`) is a high-accuracy renal biomarker but is rarely included in standard Indian preventive health packages (unlike `Serum Creatinine`, `Blood Urea`, `Electrolytes`, `Hemoglobin`, and `Urine Albumin`).
2. **Formula-Derived Stage Labels:** Target KDIGO stages were derived from CKD-EPI eGFR equations calculated from inputs (`SCr`, `SCysC`, `Age`, `Sex`) rather than independent measured iohexol clearance (`mGFR`), partly explaining very high regression `R² = 0.99`.
3. **Demographic Window:** UK Biobank cohort spans adults aged `40–69` (mean `62.22`), limiting generalizability to younger populations or South Asian clinical baselines without local recalibration.

---

## 7. Direct Relevance to MedRisk AI

- **Methodological Blueprint for MedRisk AI's Kidney Pipeline:** MedRisk AI directly echoes Ghosh et al.'s best practices:
  - Leakage-free **hold-out split + in-fold SMOTE inside Stratified 5-Fold CV** (`backend/ml/train.py`),
  - **`XGBoost`** emerging as MedRisk AI's top Kidney model (`0.991` test ROC-AUC, `0.920` recall, `0.979` precision),
  - **SHAP** per-prediction attribution turned into plain-language explanations, and
  - **KDIGO** evidence alignment in [RECOMMENDATION_SOURCES.md](../RECOMMENDATION_SOURCES.md).
- **Justifies Accessible Feature Choice:** Explains why MedRisk AI relies on routine `serum_creatinine`, `blood_urea`, `sodium`, `potassium`, `hemoglobin`, `blood_pressure`, and `hypertension` (with optional `urine_albumin`, `wbc_count`, `rbc_count`) instead of requiring `Cystatin C`.
- **Future Work Integration:** Supports adding optional `eGFR` calculation / Cystatin C support and CKD Stage 1–5 estimation when users upload specialized renal panels.
