# Paper 01: Advanced Heart Attack Risk Prediction Using Stacked Hybrid Machine Learning

## 1. Bibliographic Metadata

- **Title:** Advanced Heart Attack Risk Prediction Using Stacked Hybrid Machine Learning
- **Authors:** Rudraksh Singh Bhaduaria, Iqra Javid (Corresponding Author: `iqra.javid@sharda.ac.in`), Anirban Khara
- **Journal:** *Journal of Mobile Multimedia*, Vol. 21 (3&4), pp. 393–406, 2025 (River Publishers)
- **Timeline:** Received 08 January 2025; Accepted 01 May 2025
- **DOI:** `10.13052/jmm1550-4646.21343`
- **Source File Uploaded:** `paper_1.pdf` (14 pages)

---

## 2. Problem Statement & Objectives

Cardiovascular diseases remain a leading global cause of mortality, and conventional risk checks often struggle to capture non-linear relationships across clinical and exercise-test markers. The authors investigate whether **ensemble hybrid architectures**—specifically **stacking** and **voting** ensembles combining complementary classifiers—improve heart attack risk prediction reliability over standalone classical ML algorithms while retaining manageable complexity.

---

## 3. Dataset & Exploratory Findings

- **Source:** Public Kaggle Heart Disease / Heart Attack dataset.
- **Features Studied (11 predictors + binary target `HeartDisease`):**
  - **Demographics / History:** `Age` (range 28–77; quartiles 47 / 54 / 60), `Sex`
  - **Clinical / Lab Measures:** `RestingBP` (0–200 mmHg), `Cholesterol` (173–603 mg/dL in observed distribution), `FastingBS` (binary, ~25% positive)
  - **Symptom & Cardiac Stress-Test Features:** `ChestPainType`, `RestingECG`, `MaxHR` (60–202 bpm, median ~138), `ExerciseAngina` (~40% yes / ~60% no), `Oldpeak` (ST depression), `ST_Slope`
- **Exploratory Correlation Findings:**
  - Most predictor pairs exhibit low multicollinearity (correlations largely within `[-0.4, +0.4]`).
  - Notable inter-feature correlations: `ChestPainType`–`ExerciseAngina` (`0.42`), `MaxHR`–`Age` (`-0.38`).
  - Strongest univariate associations with `HeartDisease`: `ST_Slope` (`0.56`) and `ExerciseAngina` (`0.49`).

---

## 4. Methodology & Experimental Pipeline

1. **Preprocessing:** Numerical standardization using `StandardScaler`.
2. **Data Partitioning & Cross-Validation:** `80/20` train-test split with `random_state=42` and **5-fold cross-validation**.
3. **Models Compared:**
   - **Proposed Stacking Hybrid:** Random Forest (`RF`) base learner feeding into `XGBoost` meta-learner.
   - **Voting Hybrids:** `RF + SVM` Voting Hybrid and `Gradient Boosting (GB) + RF + SVM` Hybrid Voting.
   - **Standalone Baselines:** Random Forest (`n_estimators=100`), Support Vector Machine (`SVM`), Logistic Regression (`LR`, `max_iter=1000`), K-Nearest Neighbors (`KNN`), Gaussian Naive Bayes (`GNB`), Decision Tree (`DT`).

---

## 5. Experimental Results (Table 1 & ROC Analysis)

| Model | Accuracy | Precision (Class 0 / 1) | Recall (Class 0 / 1) | F1 (Class 0 / 1) | Macro / Weighted F1 | ROC-AUC |
| --- | ---: | :---: | :---: | :---: | :---: | ---: |
| **Stacking Hybrid (RF + XGBoost)** | **89.13%** | 0.85 / **0.92** | **0.90 / 0.89** | **0.87 / 0.90** | **0.89 / 0.89** | **0.95** |
| **Voting Hybrid (GB + RF + SVM)** | 88.59% | 0.85 / 0.91 | 0.88 / 0.89 | 0.87 / 0.90 | — | 0.95 |
| **Random Forest (RF)** | 88.04% | — | — | — | — | 0.95 |
| **Support Vector Machine (SVM)** | 86.96% | — | — | — | — | 0.95 |
| **K-Nearest Neighbors (KNN)** | 84.78% | — | — | — | — | 0.93 |
| **Logistic Regression (LR)** | 84.24% | — | — | — | — | 0.91 |
| **Gaussian Naive Bayes (GNB)** | 83.70% | — | — | — | — | 0.91 |
| **Decision Tree (DT)** | 79.35% | — | — | — | — | 0.80 |

- **Key Takeaway:** Stacking (`RF + XGBoost`) achieved the best overall accuracy (**89.13%**) and balanced class sensitivity/precision (0.92 precision and 0.89 recall on heart-disease cases), outperforming single trees (`79.35%`) by nearly 10 percentage points.

---

## 6. Limitations & Critical Observations

1. **Dependence on Cardiac Stress-Test / ECG Inputs:** The strongest predictors (`ST_Slope` `0.56`, `Oldpeak`, `RestingECG`) come from clinical ECG/treadmill stress testing, which routine preventive blood-panel users do not typically possess at home.
2. **Data Anomalies Noted:** `RestingBP` minimum reaches `0` in the raw Kaggle dataset summary, indicating uncleaned missing-value placeholders if not filtered/imputed explicitly.
3. **Lack of Local Patient Explainability & Calibration:** Uses correlation heatmaps for global exploration rather than SHAP/LIME per-patient feature attributions or probability calibration checks.
4. **No External Multi-Center Validation:** Evaluated on a single Kaggle benchmark split.

---

## 7. Direct Relevance to MedRisk AI

- **Algorithmic Alignment:** Validates MedRisk AI's candidate pool (`Logistic Regression`, `Random Forest`, `XGBoost`), `StandardScaler` preprocessing, and `80/20` split with `5-fold` cross-validation.
- **Justifies MedRisk AI's Feature Reduction Trade-off:** Explains why MedRisk AI excludes ECG stress variables (`Oldpeak`, `ST_Slope`, `RestingECG`) in favor of routine lab + symptom inputs (`age`, `sex`, `resting_bp`, `cholesterol`, `fasting_blood_sugar`, `chest_pain_type`, `exercise_angina`, optional `max_heart_rate`), achieving `0.914` ROC-AUC on held-out routine features without requiring an ECG report.
- **Future Improvement Opportunity:** In a clinical-grade v2 with ECG upload support, stacked `RF + XGBoost` ensembles could be benchmarked alongside MedRisk AI's calibrated single-estimator pipelines.
