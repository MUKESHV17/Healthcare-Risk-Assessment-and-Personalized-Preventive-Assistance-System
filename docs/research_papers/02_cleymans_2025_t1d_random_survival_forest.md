# Paper 02: Analyzing Random Forest's Predictive Capability for Type 1 Diabetes Progression

## 1. Bibliographic Metadata

- **Title:** Analyzing Random Forest's Predictive Capability for Type 1 Diabetes Progression
- **Authors:** Niels F. Cleymans, Mark Van De Casteele, Julie Vandewalle, Aster K. Desouter, Frans K. Gorus, Kurt Barbé (Vrije Universiteit Brussel / UZ Brussel)
- **Journal:** *IEEE Open Journal of Instrumentation and Measurement*, Vol. 4, Art. 1000211, 2025
- **Timeline:** Received 19 February 2025; Accepted 26 February 2025; Published 17 March 2025
- **DOI:** `10.1109/OJIM.2025.3551837`
- **Source File Uploaded:** `paper_2.pdf` (11 pages)

---

## 2. Problem Statement & Objectives

Predicting **time-to-progression** across preclinical stages of Type 1 Diabetes (T1D)—from single islet autoantibody positivity (pre-stage 1) to multiple autoantibodies (stage 1) and onward to clinical T1D diagnosis (stage 3)—is critical for enrollment in preventive clinical trials. Traditional Cox Proportional Hazards (`Cox PH`) models assume linear additivity and proportional hazards. This study evaluates **Random Survival Forests (RSF)** for:
1. Capturing non-linear risk stratification in right-censored longitudinal data, and
2. Uncovering **genetic + immunological pairwise interactions** driving progression.

---

## 3. Dataset & Clinical Cohort

- **Source:** Pseudonymized longitudinal **Belgian Diabetes Registry (BDR)** cohort (March 1989 – December 2015; Ethics approvals `143201524128` and `143201939922`).
- **Population:** Autoantibody-positive (`AAb+`) first-degree relatives (`< 40` years old at enrollment).
- **Two Progression Sub-Cohorts:**
  - **Model 1 (Pre-Stage 1 single AAb+ → Stage 1 multiple AAb+):** `n = 218` (`162` right-censored, `56` progression events).
  - **Model 2 (Stage 1 multiple AAb+ → Stage 3 clinical T1D):** `n = 228` (`96` right-censored, `132` progression events; `36` participants overlapped with Model 1).
- **Predictors Investigated:**
  - **HLA Class I & II Alleles:** `HLA-DQ2/DQ8`, `HLA-A*24`, `HLA-B*18`, `HLA-B*39`, `HLA-DRB1:15`
  - **Non-HLA Genetic SNPs:** `CTLA4`, `FUT2`, `IL21`, `ERBB3`, `CENPW`, `IL2RA`, `CLEC16A`, `GSDM`, `IFIH1`, `RGS1`, `CD226`, etc.
  - **Immunological Autoantibodies:** `IAA`, `GADA`, `IA-2A`, `ZnT8A`
  - **Demographics / Baseline:** Age at first AAb, sex, diabetic mother indicator.

---

## 4. Methodology & Survival Modeling

1. **Random Survival Forest (`randomForestSRC` in R):**
   - Splitting rule: log-rank survival split.
   - **Model 1 configuration:** `150,000` trees, `nodesize = 1`, `mtry = 3`, `20` retained predictors.
   - **Model 2 configuration:** `50,000` trees, `nodesize = 1`, `mtry = 2`, `18` retained predictors.
2. **Binary Classification Random Forest (Horizon Subsets):**
   - Evaluated discrete time windows for Pre-Stage 1 → Stage 1: **3-year horizon** (`n = 176`) and **9-year horizon** (`n = 124`).
3. **Baseline Comparison:** Classical **Cox Proportional Hazards (`Cox PH`)** regression.
4. **Evaluation & Interpretability:**
   - **Harrell's Concordance Index (`C-index`)** and **Error Rate (`ER = 1 - C`)**, computed both in-bag and Out-of-Bag (`OOB`).
   - **Conditional Permutation Variable Importance (VIMP)** with delete-d jackknife **95% confidence intervals**.
   - **Joint-VIMP (`Avw`)** to systematically detect pairwise feature interactions, subsequently verified via Kaplan-Meier curves and log-rank significance tests (`p < 0.05`).

---

## 5. Experimental Results (Table 2 & Interaction Findings)

| Progression Task | RF In-Bag Error Rate | RF OOB Error Rate | Cox PH Error Rate | Notes |
| --- | ---: | ---: | ---: | --- |
| **Model 1** (Single → Multiple AAb+) | `0.017` | **`0.189`** | `0.192` | Comparable overall OOB discrimination to Cox PH (`C ≈ 0.811`) |
| **Model 2** (Stage 1 → Stage 3 T1D) | `0.062` | `0.348` | **`0.322`** | Cox PH slightly edged RSF (`C ≈ 0.678` vs `0.652`) |

- **Binary Classification RF (Pre-Stage 1 → Stage 1):**
  - 3-year OOB accuracy: **`0.716`**
  - 9-year OOB accuracy: **`0.782`**
- **Novel Genetic/Immunological Interactions Discovered (Joint-VIMP + Log-Rank `p < 0.05`):**
  - **Model 1:** `DQ2/DQ8 * CTLA4`, `ERBB3 * (IAA or GADA)`, `AgeFirstAAb * GSDM`, `AgeFirstAAb * CTLA4`
  - **Model 2:** `CLEC16 * CENPW`, `GSDM * IL21`, `IFIH1 * RGS1`, `CD226 * CENPW`

---

## 6. Limitations & Author Caveats

1. **Relative Stratification vs. Point Timing:** Survival forests rank relative risk reliably (`C-index`), but cannot accurately predict the exact calendar date of disease onset for an individual patient.
2. **Absence of Metabolic Time-Series:** Does not incorporate longitudinal blood glucose, fasting insulin, oral glucose tolerance tests (OGTT), or Continuous Glucose Monitoring (CGM) trends.
3. **Single-Registry Sample Size:** Derived solely from the Belgian Diabetes Registry (`n ≈ 218–228`), requiring external multi-ethnic validation.
4. **Specialized Biomarkers:** Requires HLA genotyping, SNP arrays, and islet autoantibody titers unavailable in routine outpatient biochemistry reports.

---

## 7. Direct Relevance to MedRisk AI

- **Clarifies T1D vs. T2D Screening Boundaries:** MedRisk AI targets general metabolic/Type 2 diabetes screening using accessible markers (`glucose`, `bmi`, `blood_pressure`, `age`, optional `insulin`/`pregnancies`), whereas autoimmune Type 1 diabetes progression depends on HLA/SNP/autoantibody panels. This boundary is crucial to articulate during panel Q&A.
- **Validates Longitudinal Tracking Philosophy:** Reinforces why MedRisk AI stores time-stamped user assessments (`/trends`, `/assessments/compare`) to track progression over time rather than making single-point diagnostic promises.
- **Inspires Future Survival / Longitudinal Extensions:** As longitudinal user histories grow (especially adding HbA1c/glucose trajectories), time-to-event modeling and VIMP-style interaction checks offer a rigorous blueprint for risk-trajectory forecasting in [FUTURE_WORK.md](../FUTURE_WORK.md).
