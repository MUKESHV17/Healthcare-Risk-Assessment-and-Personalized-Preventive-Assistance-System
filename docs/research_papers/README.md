# Research Base Papers — Literature Study & Comparative Synthesis

This directory contains structured, in-depth analyses of the **5 core research base papers** supporting **MedRisk AI** (*Healthcare Risk Assessment and Personalized Preventive Assistance System*). Each paper has been studied for its dataset design, preprocessing & leakage controls, modeling algorithms, explainability methods, evaluation metrics, limitations, and direct relevance to MedRisk AI's design decisions and future roadmap.

> **Disclaimer:** *MedRisk AI is a screening aid, not a diagnosis.*

---

## 1. Master Comparison Matrix

| # | Citation | Venue & Year | DOI | Disease / Scope | Dataset(s) & Sample Size | Primary Models / Methods | Best Reported Performance | Explainability | Direct Relevance to MedRisk AI |
| :-: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **01** | [Bhaduaria, Javid, & Khara](01_bhaduaria_2025_heart_stacked_hybrid_ml.md) | *Journal of Mobile Multimedia*, Vol. 21 (3&4), pp. 393–406 (2025) | `10.13052/jmm1550-4646.21343` | Heart Attack Risk Prediction | Kaggle Heart Dataset (age 28–77; Cholesterol, BP, MaxHR, ECG, `Oldpeak`, `ST_Slope`, etc.) | Stacking Hybrid (`RF + XGBoost` meta-learner), Voting Hybrids, RF, SVM, KNN, LR, GNB, DT | **Stacking Hybrid:** Acc **89.13%**, Macro/Weighted F1 **0.89**, ROC-AUC **0.95** | Correlation heatmap (no SHAP/LIME) | Benchmarks RF/XGBoost/LR, `StandardScaler`, 80/20 split + 5-fold CV; illustrates ECG feature (`ST_Slope`, `Oldpeak`) reliance vs. MedRisk AI's accessible routine-lab design |
| **02** | [Cleymans et al.](02_cleymans_2025_t1d_random_survival_forest.md) | *IEEE Open Journal of Instrumentation and Measurement*, Vol. 4, Art. 1000211 (2025) | `10.1109/OJIM.2025.3551837` | Type 1 Diabetes (T1D) Progression (Pre-Stage 1 & Stage 1 → Stage 3) | Belgian Diabetes Registry (BDR, 1989–2015), AAb+ relatives (<40 yrs); Model 1 `n=218`, Model 2 `n=228` | Random Survival Forests (`randomForestSRC`, 150k / 50k trees), Binary RF (3-yr & 9-yr), Cox PH | **Model 1:** OOB Error Rate `0.189` (vs. Cox `0.192`); **Model 2:** OOB ER `0.348` (vs. Cox `0.322`); 9-yr Binary RF Acc `0.782` | Conditional VIMP (with 95% jackknife CIs) & Joint-VIMP (`Avw`) | Highlights longitudinal risk stratification, non-linear interaction discovery, and why genetic/HLA/autoantibody features are out of reach for general preventive lab screening |
| **03** | [Ghosh, Widatalla, & Khandoker](03_ghosh_2025_ckd_optimized_egfr_shap.md) | *IEEE Access*, Vol. 13, pp. 78057–78072 (2025) | `10.1109/ACCESS.2025.3565549` | Early CKD Stage Detection (Stages 1–5) & eGFR Estimation | UK Biobank CKD subset (`N=15,811`, ages 40–69, ICD-10 N18.1–N18.5) | Regression: SVR-GWO, LR; Classification: XGBoost, RF, DT, SVM with **in-fold SMOTE** + Stratified 5-fold CV | **SVR-GWO eGFR:** RMSE `1.90`, R² `0.99`; **XGBoost Stages:** Acc **97.76%**, Recall **97.64%**, F1 **97.45%** | **SHAP** (global stacked stage importance + local force & waterfall plots) | Strongest methodological alignment with MedRisk AI: **in-fold SMOTE without leakage**, `StandardScaler`, **XGBoost + SHAP**, KDIGO framing, and routine markers (SCr, Albumin, SBP/DBP, HbA1c, BMI) |
| **04** | [El-Sofany](04_elsofany_2024_heart_ml_smote_shap.md) | *IEEE Access*, Vol. 12, pp. 106146–106160 (2024) | `10.1109/ACCESS.2024.3437181` | Heart Disease Prediction + Mobile App Prototype | Combined UCI Cleveland (`303`) + Private Egyptian Hospital cohort (`200`) = `503` records (45.9% positive) | XGBoost, RF, Bagging, AdaBoost, Voting, SVM, LR, KNN, DT, NB + SMOTE + ANOVA/Chi2/MI selection (`SF-1/2/3`) | **XGBoost + SMOTE (`SF-2`):** Acc **97.57%**, Sens **96.61%**, Prec **95.00%**, F1 **92.68%**, AUC **0.98** | **SHAP** (`ca`, `thal`, `cp`, `oldpeak`, `thalach`, `chol`, `age`, `slope`, `sex`, `exang`) | Shares UCI Cleveland cohort with MedRisk AI; validates **SMOTE + XGBoost/RF/LR + SHAP** and starkly contrasts MedRisk AI's decision to drop invasive `ca`/`thal`/`oldpeak` and avoid diagnostic phrasing |
| **05** | [Nazirun et al.](05_nazirun_2024_t2d_systematic_review.md) | *IEEE Access*, Vol. 12, pp. 161595–161619 (2024) | `10.1109/ACCESS.2024.3432118` | Type 2 Diabetes (T2D) Progression Systematic Literature Review (2018–2022) | 40 primary studies across 41 datasets (22 EHR, 7 RCT, 7 repository incl. 5 using Pima Indians) | Meta-analysis: 72% ML, 15% Mathematical, 13% DL; Top algos: RF (52.5%), SVM (40%), LR (27.5%), XGBoost (27.5%) | Synthesizes 126 evaluation metric uses (Accuracy 26, AUC-ROC 20, Sensitivity 19); notes calibration rarely evaluated (~0.8% each for MCE/Brier) | Surveys black-box interpretability barrier in clinical adoption | Directly validates MedRisk AI's core architectural bets: **LR/RF/XGBoost benchmarking**, **SHAP + plain-language UI**, **`CalibratedClassifierCV`** (addressing a major gap in the literature), and **Recall-first** screening |

---

## 2. How the Literature Maps to MedRisk AI

For cross-reference, MedRisk AI's trained models (documented in [MODEL_REPORT.md](../MODEL_REPORT.md)) achieve the following held-out test metrics using **strictly routine, patient-accessible features**:

| MedRisk AI Disease | Selected Calibrated Model | Held-Out Accuracy | Held-Out Precision | Held-Out Recall | Held-Out F1 | Held-Out ROC-AUC |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Diabetes** (`diabetes`) | `xgboost` (Platt calibrated) | `0.786` | `0.698` | `0.685` | `0.692` | `0.831` |
| **Heart Disease** (`heart`) | `logistic_regression` (Platt calibrated) | `0.836` | `0.846` | `0.786` | `0.815` | `0.914` |
| **Kidney Disease** (`kidney`) | `xgboost` (Platt calibrated) | `0.938` | `0.979` | `0.920` | `0.949` | `0.991` |
| **Liver Disease** (`liver`) | `random_forest` (Platt calibrated) | `0.709` | `0.721` | `0.964` | `0.825` | `0.818` |

### Key Architectural Validations from the 5 Base Papers

1. **Routine Lab Accessibility vs. Benchmark Ceiling Accuracy (Papers 01 & 04 vs. MedRisk AI):**
   - Both Bhaduaria et al. (2025) and El-Sofany (2024) achieve ~89%–97.6% accuracy on heart disease cohorts, heavily driven by stress-ECG and angiographic features (`ST_Slope`, `Oldpeak`, `ca` fluoroscopy vessels, `thal` thalassemia defect scan).
   - MedRisk AI intentionally drops `ca`, `thal`, `oldpeak`, and `slope` (see [ML_FEATURES.md](../ML_FEATURES.md)) so an everyday patient uploading a standard lipid/glucose lab report can complete screening, accepting a modest ceiling trade-off (`0.914` ROC-AUC, `0.836` accuracy) in exchange for real-world usability.
2. **Leakage-Free Preprocessing & In-Fold SMOTE (Papers 03 & 04):**
   - Ghosh et al. (2025) explicitly apply `StandardScaler` and SMOTE **only inside the training folds** of Stratified 5-fold CV after a 70/30 hold-out split.
   - MedRisk AI follows the exact same anti-leakage discipline (`80/20` hold-out split before fitting `SimpleImputer`, `StandardScaler`, and conditional `SMOTE` strictly inside each 5-fold Stratified CV training fold).
3. **Addressing the Calibration & Interpretability Gap Identified in the Literature (Paper 05):**
   - Nazirun et al. (2024) audited 40 recent T2D progression studies and found that **probability calibration** (Brier score, MCE) appeared in only ~0.8% of total metric instances, and black-box ensemble opacity remained a top barrier to clinical adoption.
   - MedRisk AI explicitly tackles both gaps: every model passes through 5-fold **`CalibratedClassifierCV(method="sigmoid")`** so `Low (<33%) / Moderate (33%–66%) / High (>66%)` percentages are meaningful, and **SHAP** explanations (mirroring Papers 03 and 04) are translated into plain English and Tamil alongside rule-based preventive guidance.
4. **Multi-Disease Preventive Scope & Longitudinal Trajectory (Papers 02, 03 & 05):**
   - While each paper tackles a single disease (Heart in 01/04, T1D in 02, CKD in 03, T2D review in 05), MedRisk AI unifies **4 cardiometabolic/organ risks** (Diabetes, Heart, Kidney, Liver), extracts labs via **OCR**, adds **longitudinal comparison/trends**, and links risk outputs to **ICMR-NIN / WHO / ADA / AHA / KDIGO** lifestyle guidance—while strictly framing outputs as screening rather than diagnosis (avoiding diagnostic claims like El-Sofany's mobile UI message *"you have a serious heart problem"*).

---

## 3. Individual Paper Study Files

1. [01 — Bhaduaria, Javid, & Khara (2025): Advanced Heart Attack Risk Prediction Using Stacked Hybrid Machine Learning](01_bhaduaria_2025_heart_stacked_hybrid_ml.md)
2. [02 — Cleymans et al. (2025): Analyzing Random Forest's Predictive Capability for Type 1 Diabetes Progression](02_cleymans_2025_t1d_random_survival_forest.md)
3. [03 — Ghosh, Widatalla, & Khandoker (2025): ML Framework for Early Detection of CKD Stages Using Optimized eGFR & SHAP](03_ghosh_2025_ckd_optimized_egfr_shap.md)
4. [04 — El-Sofany (2024): Predicting Heart Diseases Using ML, SMOTE, Feature Selection & SHAP](04_elsofany_2024_heart_ml_smote_shap.md)
5. [05 — Nazirun et al. (2024): Prediction Models for Type 2 Diabetes Progression — A Systematic Review](05_nazirun_2024_t2d_systematic_review.md)

---

## 4. BibTeX Reference Entries

```bibtex
@article{bhaduaria2025heart,
  author  = {Bhaduaria, Rudraksh Singh and Javid, Iqra and Khara, Anirban},
  title   = {Advanced Heart Attack Risk Prediction Using Stacked Hybrid Machine Learning},
  journal = {Journal of Mobile Multimedia},
  year    = {2025},
  volume  = {21},
  number  = {3\&4},
  pages   = {393--406},
  publisher = {River Publishers},
  doi     = {10.13052/jmm1550-4646.21343}
}

@article{cleymans2025t1d,
  author  = {Cleymans, Niels F. and Van De Casteele, Mark and Vandewalle, Julie and Desouter, Aster K. and Gorus, Frans K. and Barb{\'e}, Kurt},
  title   = {Analyzing Random Forest's Predictive Capability for Type 1 Diabetes Progression},
  journal = {IEEE Open Journal of Instrumentation and Measurement},
  year    = {2025},
  volume  = {4},
  pages   = {1000211},
  doi     = {10.1109/OJIM.2025.3551837}
}

@article{ghosh2025ckd,
  author  = {Ghosh, Samit Kumar and Widatalla, Namareq and Khandoker, Ahsan H.},
  title   = {Machine Learning Framework for Early Detection of Chronic Kidney Disease Stages Using Optimized Estimated Glomerular Filtration Rate},
  journal = {IEEE Access},
  year    = {2025},
  volume  = {13},
  pages   = {78057--78072},
  doi     = {10.1109/ACCESS.2025.3565549}
}

@article{elsofany2024heart,
  author  = {El-Sofany, Hosam F.},
  title   = {Predicting Heart Diseases Using Machine Learning and Different Data Classification Techniques},
  journal = {IEEE Access},
  year    = {2024},
  volume  = {12},
  pages   = {106146--106160},
  doi     = {10.1109/ACCESS.2024.3437181}
}

@article{nazirun2024t2d,
  author  = {Nazirun, Nor Nisha Nadhira and Wahab, Asnida Abdul and Selamat, Ali and Fujita, Hamido and Krejcar, Ondrej and Kuca, Kamil and Seng, Gan Hong},
  title   = {Prediction Models for Type 2 Diabetes Progression: A Systematic Review},
  journal = {IEEE Access},
  year    = {2024},
  volume  = {12},
  pages   = {161595--161619},
  doi     = {10.1109/ACCESS.2024.3432118}
}
```
