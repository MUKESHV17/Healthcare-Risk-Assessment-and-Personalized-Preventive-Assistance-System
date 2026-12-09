# MedRisk AI — Model Evaluation & Explainability Report

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*

## Methodology
- **Leakage Prevention:** Stratified 80/20 train-test split performed before any imputation, scaling, or resampling. Inside each 5-fold Stratified CV loop, `SimpleImputer(strategy="median")`, `StandardScaler()`, and (when class minority ratio < 42%) `SMOTE` are fitted strictly on training folds.
- **Candidate Models:** Logistic Regression (`class_weight="balanced"`), Random Forest (`class_weight="balanced"`), and XGBoost (`scale_pos_weight`).
- **Probability Calibration:** Best and candidate models are calibrated using 5-fold `CalibratedClassifierCV(method="sigmoid")` so predicted risk percentages align with observed probabilities.
- **Model Selection Criterion:** Selected via 5-fold cross-validation using `0.6 × CV_ROC_AUC + 0.4 × CV_Recall` to prioritize high screening recall alongside discrimination.
- **Risk Bands:** Low (`< 33%`), Moderate (`33% – 66%`), High (`> 66%`), configurable in each `{disease}_meta.json`.

## Best Model Summary (Held-Out Test Set)

| Disease | Best Model | Rows (Pos %) | Accuracy | Precision | **Recall** | F1 | ROC-AUC | CV ROC-AUC |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Diabetes | `xgboost` | 768 (34.9%) | 0.786 | 0.698 | **0.685** | 0.692 | 0.831 | 0.816 |
| Heart Disease | `logistic_regression` | 303 (45.9%) | 0.836 | 0.846 | **0.786** | 0.815 | 0.914 | 0.834 |
| Kidney Disease | `xgboost` | 400 (62.5%) | 0.938 | 0.979 | **0.920** | 0.949 | 0.991 | 0.995 |
| Liver Disease | `random_forest` | 583 (71.4%) | 0.709 | 0.721 | **0.964** | 0.825 | 0.818 | 0.716 |

## Per-Disease Model Comparison

### Diabetes (`diabetes`)
- **Selected Model:** `xgboost` (calibrated with Platt scaling)
- **Required Features:** `glucose`, `bmi`, `blood_pressure`, `age`
- **Optional Features:** `insulin`, `pregnancies`
- **Plots:** `backend/ml/artifacts/plots/diabetes_confusion_matrix.png`, `diabetes_roc_curve.png`, `diabetes_shap_summary.png`

| Model | CV ROC-AUC | CV Recall | Test Accuracy | Test Precision | Test Recall | Test F1 | Test ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `logistic_regression` | 0.840 | 0.711 | 0.701 | 0.580 | 0.537 | 0.558 | 0.802 |
| `random_forest` | 0.829 | 0.748 | 0.766 | 0.661 | 0.685 | 0.673 | 0.826 |
| `xgboost` | 0.816 | 0.785 | 0.786 | 0.698 | 0.685 | 0.692 | 0.831 |

### Heart Disease (`heart`)
- **Selected Model:** `logistic_regression` (calibrated with Platt scaling)
- **Required Features:** `age`, `sex`, `resting_bp`, `cholesterol`, `fasting_blood_sugar`, `chest_pain_type`, `exercise_angina`
- **Optional Features:** `max_heart_rate`
- **Plots:** `backend/ml/artifacts/plots/heart_confusion_matrix.png`, `heart_roc_curve.png`, `heart_shap_summary.png`

| Model | CV ROC-AUC | CV Recall | Test Accuracy | Test Precision | Test Recall | Test F1 | Test ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `logistic_regression` | 0.834 | 0.756 | 0.836 | 0.846 | 0.786 | 0.815 | 0.914 |
| `random_forest` | 0.834 | 0.747 | 0.869 | 0.833 | 0.893 | 0.862 | 0.932 |
| `xgboost` | 0.798 | 0.720 | 0.836 | 0.800 | 0.857 | 0.828 | 0.898 |

### Kidney Disease (`kidney`)
- **Selected Model:** `xgboost` (calibrated with Platt scaling)
- **Required Features:** `blood_pressure`, `blood_urea`, `serum_creatinine`, `sodium`, `potassium`, `hemoglobin`, `hypertension`
- **Optional Features:** `urine_albumin`, `wbc_count`, `rbc_count`
- **Plots:** `backend/ml/artifacts/plots/kidney_confusion_matrix.png`, `kidney_roc_curve.png`, `kidney_shap_summary.png`

| Model | CV ROC-AUC | CV Recall | Test Accuracy | Test Precision | Test Recall | Test F1 | Test ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `logistic_regression` | 0.994 | 0.970 | 0.963 | 1.000 | 0.940 | 0.969 | 0.987 |
| `random_forest` | 0.994 | 0.975 | 0.938 | 0.979 | 0.920 | 0.949 | 0.989 |
| `xgboost` | 0.995 | 0.980 | 0.938 | 0.979 | 0.920 | 0.949 | 0.991 |

### Liver Disease (`liver`)
- **Selected Model:** `random_forest` (calibrated with Platt scaling)
- **Required Features:** `age`, `sex`, `total_bilirubin`, `direct_bilirubin`, `alkaline_phosphatase`, `sgpt`, `sgot`, `total_proteins`, `albumin`
- **Optional Features:** `ag_ratio`
- **Plots:** `backend/ml/artifacts/plots/liver_confusion_matrix.png`, `liver_roc_curve.png`, `liver_shap_summary.png`

| Model | CV ROC-AUC | CV Recall | Test Accuracy | Test Precision | Test Recall | Test F1 | Test ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `logistic_regression` | 0.716 | 0.568 | 0.701 | 0.714 | 0.964 | 0.821 | 0.829 |
| `random_forest` | 0.716 | 0.610 | 0.709 | 0.721 | 0.964 | 0.825 | 0.818 |
| `xgboost` | 0.719 | 0.562 | 0.718 | 0.723 | 0.976 | 0.831 | 0.801 |

## Honest Limitations & Ethical Considerations
1. **Small Public Benchmark Datasets:** Pima Diabetes (768 rows), UCI Heart Cleveland (303 rows), UCI CKD variant (400 rows), and ILPD Liver (583 rows) are small academic datasets with demographic and geographic biases (e.g., Pima women only, 1980s Cleveland cohort).
2. **Pre-imputed CKD Variant:** `kidney_model.csv` contains previously mean-imputed values for missing electrolytes/blood counts in the source CSV, which can inflate apparent separation on benchmark splits compared to messy real-world lab PDFs.
3. **Reduced Feature Set Trade-off:** Excluding invasive or specialized tests (e.g., coronary fluoroscopy, thalassemia scans, skinfold thickness) ensures real users can actually use the app, at the cost of slightly lower theoretical ceiling accuracy.
4. **Not Clinically Validated:** None of these models have undergone prospective hospital validation or regulatory clearance. Output risk percentages are **screening estimates only** to encourage timely physician follow-up.
