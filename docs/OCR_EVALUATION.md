# MedRisk AI — OCR Extraction Accuracy Evaluation

> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*

Generated automatically by `python -m scripts.test_ocr_samples` across all synthetic reports in `/sample_reports/` (`Sample Diagnostics Lab`, 100% synthetic data).

## 8-Case Suite & 4 Longitudinal Trend Reports (299/302 fields matched — **99.0% overall**)

| Sample File | Layout | Method | Matched | Accuracy | Verification Notes |
| --- | --- | --- | ---: | ---: | --- |
| `case_1_healthy_baseline.pdf` | table | `pdfplumber_text` | 21/21 | **100.0%** | All fields exact |
| `case_1_healthy_baseline_scan.png` | table_scan | `opencv_tesseract` | 20/21 | **95.2%** | misses: albumin (exp=4.4, got=44.0) |
| `case_2_diabetes_high.pdf` | table | `pdfplumber_text` | 21/21 | **100.0%** | All fields exact |
| `case_2_diabetes_high_scan.png` | table_scan | `opencv_tesseract` | 21/21 | **100.0%** | All fields exact |
| `case_3_prediabetes.pdf` | table | `pdfplumber_text` | 21/21 | **100.0%** | All fields exact |
| `case_3_prediabetes_scan.png` | table_scan | `opencv_tesseract` | 20/21 | **95.2%** | misses: total_proteins (exp=7.1, got=71.0) |
| `case_4_heart_high.pdf` | table | `pdfplumber_text` | 20/20 | **100.0%** | All fields exact |
| `case_4_heart_high_scan.png` | table_scan | `opencv_tesseract` | 19/20 | **95.0%** | misses: albumin (exp=4.1, got=44.0) |
| `case_5_kidney_high.pdf` | two_column | `pdfplumber_text` | 9/9 | **100.0%** | missing=diabetes,heart,liver |
| `case_5_kidney_high_scan.png` | two_column_scan | `opencv_tesseract` | 9/9 | **100.0%** | missing=diabetes,heart,liver |
| `case_6_liver_high.pdf` | plain_list | `pdfplumber_text` | 8/8 | **100.0%** | missing=diabetes,heart,kidney |
| `case_6_liver_high_scan.png` | plain_list_scan | `opencv_tesseract` | 8/8 | **100.0%** | missing=diabetes,heart,kidney |
| `case_7_multi_risk.pdf` | table | `pdfplumber_text` | 12/12 | **100.0%** | All fields exact |
| `case_7_multi_risk_scan.png` | table_scan | `opencv_tesseract` | 12/12 | **100.0%** | All fields exact |
| `case_8a_partial_report.pdf` | table | `pdfplumber_text` | 2/2 | **100.0%** | missing=diabetes,heart,kidney,liver |
| `case_8a_partial_report_scan.png` | table_scan | `opencv_tesseract` | 2/2 | **100.0%** | missing=diabetes,heart,kidney,liver |
| `case_8b_wrong_creatinine.pdf` | table | `pdfplumber_text` | 3/3 | **100.0%** | `serum_creatinine` flagged needs_review=True | missing=diabetes,heart,kidney,liver |
| `case_8b_wrong_creatinine_scan.png` | table_scan | `opencv_tesseract` | 3/3 | **100.0%** | `serum_creatinine` flagged needs_review=True | missing=diabetes,heart,kidney,liver |
| `trend_1_jun_2026.pdf` | table | `pdfplumber_text` | 17/17 | **100.0%** | All fields exact |
| `trend_2_aug_2026.pdf` | table | `pdfplumber_text` | 17/17 | **100.0%** | All fields exact |
| `trend_3_oct_2026.pdf` | table | `pdfplumber_text` | 17/17 | **100.0%** | All fields exact |
| `trend_4_dec_2026.pdf` | table | `pdfplumber_text` | 17/17 | **100.0%** | All fields exact |

## Baseline 5-Layout Stress Suite (99/100 fields matched — **99.0% overall**)

| Sample File | Method | Matched | Accuracy | Verification Notes |
| --- | --- | ---: | ---: | --- |
| `sample_1_table_report.pdf` | `pdfplumber_text` | 20/20 | **100.0%** | All fields exact |
| `sample_2_plain_list.pdf` | `pdfplumber_text` | 20/20 | **100.0%** | All fields exact |
| `sample_3_scanned_pdf.pdf` | `pdf2image_tesseract` | 20/20 | **100.0%** | All fields exact |
| `sample_4_rotated_scan.png` | `opencv_tesseract` | 20/20 | **100.0%** | All fields exact |
| `sample_5_low_quality.jpg` | `opencv_tesseract` | 19/20 | **95.0%** | misses: hba1c (missing) |
