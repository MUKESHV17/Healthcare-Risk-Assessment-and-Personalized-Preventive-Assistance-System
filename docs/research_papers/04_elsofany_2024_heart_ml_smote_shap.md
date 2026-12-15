# Paper 04: Predicting Heart Diseases Using Machine Learning and Different Data Classification Techniques

## 1. Bibliographic Metadata

- **Title:** Predicting Heart Diseases Using Machine Learning and Different Data Classification Techniques
- **Authors:** Hosam F. El-Sofany (King Khalid University, Saudi Arabia & Cairo Higher Institute, Egypt)
- **Journal:** *IEEE Access*, Vol. 12, pp. 106146–106160, 2024
- **Timeline:** Received 01 July 2024; Accepted 29 July 2024; Published 01 August 2024
- **DOI:** `10.1109/ACCESS.2024.3437181`
- **Source File Uploaded:** `paper_4.pdf` (15 pages)

---

## 2. Problem Statement & Objectives

Early identification of heart disease in accessible software tools requires combining reliable tabular classification with clear feature-level justification. The author evaluates 10 ML algorithms across merged public and hospital datasets alongside:
1. **SMOTE** resampling for class balance,
2. Multi-method statistical feature selection (**ANOVA**, **Chi-square**, **Mutual Information**),
3. **SHAP** explainability, and
4. End-to-end prototype deployment (Android client + PHP/MySQL/Heroku backend).

---

## 3. Dataset & Feature Subsets

- **Combined Cohort (`N = 503` records; `45.9%` HD positive, `54.1%` HD negative):**
  - **UCI Cleveland Heart Disease Dataset:** `303` samples (manually cleaned `4` inaccurate `ca` and `2` erroneous `thal` records).
  - **Private Egyptian Specialized Hospitals Dataset:** `200` patient samples collected `2022–2024`.
- **Base 13 Features (`SF-1`):**
  `age`, `sex`, `chol` (serum cholesterol), `trestbps` (resting BP), `cp` (chest pain type), `fbs` (fasting blood sugar), `thalach` (max heart rate), `restecg` (resting ECG), `oldpeak` (ST depression), `exang` (exercise-induced angina), `ca` (major vessels via fluoroscopy), `slope` (ST slope), `thal` (thalassemia scan).
- **Feature Selection Methods & Resulting Subsets:**
  - Applied **ANOVA (`FSM1`)**, **Chi-square (`FSM2`)**, and **Mutual Information (`FSM3`)**.
  - **`SF-1` (All 13 features):** Full CHDD feature set.
  - **`SF-2` (10 selected features):** `age`, `gen` (sex), `chol`, `cpt` (chest pain type), `mhr` (max heart rate), `op` (oldpeak), `eia` (exercise angina), `cmv` (fluoroscopy `ca`), `pes` (slope), `ts` (`thal`) — dropped `trestbps`, `fbs`, `restecg`.
  - **`SF-3` (9 selected features):** Same as `SF-2` minus `chol`.

---

## 4. Methodology & Experimental Setup

1. **Preprocessing:** `StandardScaler`, `75/25` train-test split, and **SMOTE** oversampling.
2. **Evaluated 10 Classifiers (`A1–A10`):**
   - `A1` Naive Bayes (`NB`), `A2` Support Vector Machine (`SVM`), `A3` Voting ensemble, `A4` **XGBoost**, `A5` AdaBoost, `A6` Bagging, `A7` Decision Tree (`DT`), `A8` KNN, `A9` **Random Forest (`RF`)**, `A10` **Logistic Regression (`LR`)**.
3. **Explainability & Deployment:**
   - **SHAP** global feature ranking: `ca`, `thal`, `cp`, `oldpeak`, `thalach`, `chol`, `age`, `slope`, `sex`, `exang`.
   - Domain adaptation experiment + Android mobile prototype backed by PHP/MySQL/Heroku displaying binary prediction prompts.

---

## 5. Experimental Results (Tables 6 & 7)

| Classifier | Feature Subset | Accuracy | Sensitivity | Specificity | Precision | F1-Score | AUC |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost (`A4`) + SMOTE** | **`SF-2` (10 feat.)** | **97.57%** *(1)* | **96.61%** | **90.48%** | **95.00%** | **92.68%** | **0.98** |
| **Random Forest (`A9`)** | `SF-1 / SF-2 / SF-3` | 93.07% | 94.92% | 90.48% | — | 91.57% | — |
| **Bagging (`A6`)** | `SF-2` | 92.08% | — | — | — | — | — |
| **SVM (`A2`)** | — | 89.11% | — | — | — | — | — |
| **Logistic Regression (`A10`)** | `SF-3` | 88.12% | — | — | — | — | — |
| **Logistic Regression (`A10`)** | `SF-1 / SF-2` | 86.14% | — | — | — | — | — |

*(1) Note: Abstract, Table 6, and Table 7 consistently report `97.57%` for XGBoost on `SF-2` (while minor narrative text mentions `97.64%` / `97.75%`).*

- **Top SHAP Drivers:** Coronary fluoroscopy (`ca`), thalassemia stress defect (`thal`), chest pain type (`cp`), and ST depression (`oldpeak`) dominated model attributions.

---

## 6. Limitations & Critical Comparison Points

1. **Reliance on Invasive / Hospital-Exclusive Diagnostic Tests:** The top SHAP predictors (`ca` fluoroscopy, `thal` nuclear/stress defect, `oldpeak`, `slope`) are obtained *after* a patient is already in cardiology evaluation—not from a general preventive blood test.
2. **Diagnostic Framing Risk in Mobile UI:** El-Sofany's prototype displays assertive diagnostic phrasing (*"you have a serious heart problem"*), which poses clinical/ethical safety issues for an unvalidated ML classifier.
3. **Lack of Probability Calibration & Multi-Disease Coverage:** Focuses exclusively on binary heart disease output without calibrated probability bands or cardiometabolic comorbidities (diabetes, CKD, liver).
4. **SMOTE Placement Ambiguity:** Applying SMOTE cleanly inside training folds is critical to prevent optimistic validation metrics on small datasets (`n = 503`).

---

## 7. Direct Relevance to MedRisk AI

- **Shared UCI Cleveland Lineage & Key Design Contrast:** MedRisk AI uses the same UCI Cleveland (`303`-row) dataset as Paper 04's foundation, but intentionally **removes `ca`, `thal`, `oldpeak`, and `slope`** (see [ML_FEATURES.md](../ML_FEATURES.md)) so any user with standard cholesterol, BP, fasting glucose, and symptom inputs can be screened—still achieving **`0.914` ROC-AUC** (`0.836` accuracy, `0.786` recall) with calibrated Logistic Regression.
- **Validates SHAP + SMOTE Stack:** Confirms **XGBoost / RF / LR** and **SHAP** as high-value choices for tabular heart screening.
- **Safety & Ethics Differentiation:** Unlike Paper 04's diagnostic app copy, MedRisk AI enforces calibrated risk bands (`Low < 33%`, `Moderate 33%–66%`, `High > 66%`), plain-language SHAP reasoning, Indian preventive lifestyle plans, and the mandatory disclaimer *"This is a screening aid, not a diagnosis."*
