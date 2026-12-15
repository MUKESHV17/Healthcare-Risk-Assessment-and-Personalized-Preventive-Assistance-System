# Paper 05: Prediction Models for Type 2 Diabetes Progression: A Systematic Review

## 1. Bibliographic Metadata

- **Title:** Prediction Models for Type 2 Diabetes Progression: A Systematic Review
- **Authors:** Nor Nisha Nadhira Nazirun, Asnida Abdul Wahab, Ali Selamat, Hamido Fujita, Ondrej Krejcar, Kamil Kuca, Gan Hong Seng (Universiti Teknologi Malaysia; University of Hradec Králové; Iwate Prefectural University; Xi'an Jiaotong-Liverpool University)
- **Journal:** *IEEE Access*, Vol. 12, pp. 161595–161619, 2024
- **Timeline:** Received 21 March 2024; Accepted 19 June 2024; Published 22 July 2024
- **DOI:** `10.1109/ACCESS.2024.3432118`
- **Source File Uploaded:** `paper_5.pdf` (25 pages)

---

## 2. Problem Statement & Review Scope

Unlike static cross-sectional screening, predicting **Type 2 Diabetes (T2D) progression** (from normoglycemia or prediabetes to clinical T2D or complications) involves heterogeneous EHR, clinical trial, and public datasets with inconsistent preprocessing and reporting. Following **PRISMA** and **Kitchenham Systematic Literature Review (SLR)** protocols, the authors systematically review T2D progression prediction models published between **2018 and 2022** to synthesize algorithms, datasets, preprocessing workflows, evaluation gaps, and open challenges.

---

## 3. Search Strategy & Study Selection (PRISMA Flow)

- **Databases Searched:** ScienceDirect, ProQuest, PubMed, IEEE Xplore, Web of Science (WOS).
- **Screening Funnel:**
  - `1,379` initial records identified (`2018–2022`)
  - `117` refined candidates + `4` hand-searched studies
  - `118` unique records after deduplication
  - **`40` primary studies** included (`37` journal articles, `3` conference papers)
- **Datasets Across the 40 Studies (`41` datasets total):**
  - Electronic Health Records (**EHR**): `22` datasets
  - Randomized Controlled Trials (**RCT**): `7` datasets
  - Public Repositories: `7` datasets (**Pima Indians Diabetes** used in `5` studies)
  - Clinical observational studies: `3` datasets
  - Surveys: `2` datasets

---

## 4. Quantitative Taxonomy & Methodology Findings

### A. Modeling Paradigm Distribution (`n = 40` studies)
- **Machine Learning (ML):** **`72%`** (`29 / 40`)
- **Mathematical / Statistical Models:** **`15%`** (`6 / 40` — Cox PH, Hidden Markov Models, GLMM, Bayesian Networks, Topological Data Analysis / Personalized Trajectory Space)
- **Deep Learning (DL):** **`13%`** (DNN, MLP, CNN, RNN, LSTM, GRU)

### B. Most Frequently Applied Algorithms (Fig. 6)
| Algorithm | Adoption Share (`n = 40`) | Study Count |
| --- | ---: | ---: |
| **Random Forest (`RF`)** | **52.5%** | `21 / 40` |
| **Support Vector Machine (`SVM`)** | **40.0%** | `16 / 40` |
| **Logistic Regression (`LR`)** | **27.5%** | `11 / 40` |
| **XGBoost** | **27.5%** | `11 / 40` |
| **Decision Tree (`DT`)** | **20.0%** | `8 / 40` |
| **Gradient Boosting Machine (`GBM`)** | **12.5%** | `5 / 40` |
| **AdaBoost** | **12.5%** | `5 / 40` |

### C. Preprocessing Practices Audited
- **Missing data handling:** `52.5%` (`21 / 40`) — deletion or median/mean/MICE/k-NN imputation
- **Train/test splitting reported:** `37.5%`
- **Feature scaling / normalization:** `32.5%`
- **Feature selection:** `25.0%`
- **Class imbalance handling (SMOTE, resampling, cost-sensitive):** `22.5%`
- **Outlier handling:** `22.5%`
- **Multicollinearity checks:** `5.0%`

### D. Evaluation Metrics Used (`126` total metric instances)
- **Top Metrics:** Accuracy (`26`), AUC-ROC (`20`), Sensitivity / Recall (`19`), Specificity (`14`), Precision (`11`), F1-Score (`7`).
- **Critical Gap — Probability Calibration:** Calibration metrics such as **Mean Calibration Error (MCE)** and **Brier Score** appeared in only **~0.8% (`1 / 126`) each** across the entire literature!

---

## 5. Core Research Gaps Identified (Table 12)

1. **Small & Non-Diverse Datasets:** Heavy reliance on small public benchmarks (including Pima Indians' single-population female cohort) limits real-world generalization.
2. **Lack of External Multi-Cohort Validation:** Most models are evaluated only via internal splits without external testing.
3. **Black-Box Opacity:** Tree ensembles (`RF`, `XGBoost`) and DL models often lack transparent feature attribution understandable to clinicians and patients.
4. **Neglected Probability Calibration & Clinical Usability:** Reporting raw uncalibrated scores makes risk percentages misleading in preventive screening workflows.
5. **Inconsistent Imbalance & Missing-Value Pipelines:** Only `22.5%` address class imbalance and only `52.5%` explicitly document missing-value handling.

---

## 6. Direct Relevance to MedRisk AI

Paper 05 reads like an empirical checklist validating almost every engineering decision made in **MedRisk AI**:

| Research Gap Identified by Nazirun et al. (2024) | How MedRisk AI Directly Addresses It |
| --- | --- |
| **Top benchmark algorithms:** RF (52.5%), LR (27.5%), XGBoost (27.5%) | MedRisk AI systematically trains, cross-validates, and compares **LR + RF + XGBoost** per disease (`backend/ml/train.py`). |
| **Calibration ignored (~0.8% of metrics)** | MedRisk AI calibrates every selected model using 5-fold **`CalibratedClassifierCV(method="sigmoid")`** so risk bands (`Low <33%`, `Moderate 33%–66%`, `High >66%`) correspond to calibrated probabilities. |
| **Black-box opacity hurts trust** | MedRisk AI computes per-prediction **SHAP** attributions and renders them in plain English and Tamil with `MedicalTerm` tooltips. |
| **Screening prioritizes Sensitivity/Recall + AUC-ROC** | MedRisk AI selects models using `0.6 × CV_ROC_AUC + 0.4 × CV_Recall` to avoid missed positive screenings (`0.685–0.964` test recall across the 4 diseases). |
| **Inconsistent missing-data & imbalance handling** | MedRisk AI fits `SimpleImputer(strategy="median")`, `StandardScaler`, and conditional `SMOTE` strictly inside CV training folds. |
| **Pima Indians limitations must be disclosed** | Documented transparently in [MODEL_REPORT.md](../MODEL_REPORT.md) and the in-app **Model & Method** page. |
