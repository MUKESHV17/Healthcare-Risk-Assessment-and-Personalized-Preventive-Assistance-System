# MedRisk AI — OCR & Lab Parsing Evaluation

> **Disclaimer:** *This is a screening aid, not a diagnosis.*

All evaluations below were executed on **100% synthetic sample reports** located in `/sample_reports/`.

## Summary Accuracy Across 5 Sample Reports

| Sample Report | Extraction Method | Matched / Expected | Accuracy |
| --- | --- | ---: | ---: |
| `sample_1_table_report.pdf` | `pdfplumber_text` | 20 / 20 | **100.0%** |
| `sample_2_plain_list.pdf` | `pdfplumber_text` | 20 / 20 | **100.0%** |
| `sample_3_scanned_pdf.pdf` | `pdf2image_tesseract` | 19 / 20 | **95.0%** |
| `sample_4_rotated_scan.png` | `opencv_tesseract` | 19 / 20 | **95.0%** |
| `sample_5_low_quality.jpg` | `opencv_tesseract` | 20 / 20 | **100.0%** |
| **Overall** | Combined Pipeline | **98 / 100** | **98.0%** |

## Detailed Field-by-Field Comparison

### `sample_1_table_report.pdf`
- **Method:** `pdfplumber_text`
- **Accuracy:** 20/20 (100.0%)
- **Missing Required ML Features (outside lab sheet):** age, bmi, chest_pain_type, exercise_angina, hypertension, sex

| Field | Expected | Extracted | Unit | Confidence | Needs Review | Match |
| --- | ---: | ---: | --- | ---: | --- | --- |
| `glucose` | 154.0 | 154.0 | mg/dL | 0.96 | False | PASS |
| `hba1c` | 7.4 | 7.4 | % | 0.96 | False | PASS |
| `cholesterol` | 238.0 | 238.0 | mg/dL | 0.96 | False | PASS |
| `hdl` | 38.0 | 38.0 | mg/dL | 0.96 | False | PASS |
| `ldl` | 152.0 | 152.0 | mg/dL | 0.96 | False | PASS |
| `triglycerides` | 210.0 | 210.0 | mg/dL | 0.96 | False | PASS |
| `serum_creatinine` | 1.6 | 1.6 | mg/dL | 0.96 | False | PASS |
| `blood_urea` | 48.0 | 48.0 | mg/dL | 0.96 | False | PASS |
| `sodium` | 138.0 | 138.0 | mEq/L | 0.96 | False | PASS |
| `potassium` | 4.6 | 4.6 | mEq/L | 0.96 | False | PASS |
| `hemoglobin` | 12.2 | 12.2 | g/dL | 0.96 | False | PASS |
| `sgpt` | 68.0 | 68.0 | U/L | 0.96 | False | PASS |
| `sgot` | 62.0 | 62.0 | U/L | 0.96 | False | PASS |
| `total_bilirubin` | 1.8 | 1.8 | mg/dL | 0.96 | False | PASS |
| `direct_bilirubin` | 0.7 | 0.7 | mg/dL | 0.96 | False | PASS |
| `alkaline_phosphatase` | 176.0 | 176.0 | U/L | 0.96 | False | PASS |
| `total_proteins` | 6.8 | 6.8 | g/dL | 0.96 | False | PASS |
| `albumin` | 3.7 | 3.7 | g/dL | 0.96 | False | PASS |
| `resting_bp` | 142.0 | 142.0 | mmHg | 0.96 | False | PASS |
| `blood_pressure` | 88.0 | 88.0 | mmHg | 0.96 | False | PASS |

### `sample_2_plain_list.pdf`
- **Method:** `pdfplumber_text`
- **Accuracy:** 20/20 (100.0%)
- **Missing Required ML Features (outside lab sheet):** age, bmi, chest_pain_type, exercise_angina, hypertension, sex

| Field | Expected | Extracted | Unit | Confidence | Needs Review | Match |
| --- | ---: | ---: | --- | ---: | --- | --- |
| `glucose` | 117.12 | 117.12 | mg/dL | 0.96 | False | PASS |
| `hba1c` | 6.1 | 6.1 | % | 0.96 | False | PASS |
| `cholesterol` | 192.0 | 192.0 | mg/dL | 0.96 | False | PASS |
| `hdl` | 48.0 | 48.0 | mg/dL | 0.96 | False | PASS |
| `ldl` | 114.0 | 114.0 | mg/dL | 0.96 | False | PASS |
| `triglycerides` | 138.0 | 138.0 | mg/dL | 0.96 | False | PASS |
| `serum_creatinine` | 1.1 | 1.1 | mg/dL | 0.96 | False | PASS |
| `blood_urea` | 29.0 | 29.0 | mg/dL | 0.96 | False | PASS |
| `sodium` | 141.0 | 141.0 | mEq/L | 0.96 | False | PASS |
| `potassium` | 4.2 | 4.2 | mEq/L | 0.96 | False | PASS |
| `hemoglobin` | 14.3 | 14.3 | g/dL | 0.96 | False | PASS |
| `sgpt` | 36.0 | 36.0 | U/L | 0.96 | False | PASS |
| `sgot` | 31.0 | 31.0 | U/L | 0.96 | False | PASS |
| `total_bilirubin` | 0.9 | 0.9 | mg/dL | 0.96 | False | PASS |
| `direct_bilirubin` | 0.2 | 0.2 | mg/dL | 0.96 | False | PASS |
| `alkaline_phosphatase` | 108.0 | 108.0 | U/L | 0.96 | False | PASS |
| `total_proteins` | 7.2 | 7.2 | g/dL | 0.96 | False | PASS |
| `albumin` | 4.3 | 4.3 | g/dL | 0.96 | False | PASS |
| `resting_bp` | 124.0 | 124.0 | mmHg | 0.96 | False | PASS |
| `blood_pressure` | 78.0 | 78.0 | mmHg | 0.96 | False | PASS |

### `sample_3_scanned_pdf.pdf`
- **Method:** `pdf2image_tesseract`
- **Accuracy:** 19/20 (95.0%)
- **Missing Required ML Features (outside lab sheet):** age, bmi, chest_pain_type, exercise_angina, hypertension, sex

| Field | Expected | Extracted | Unit | Confidence | Needs Review | Match |
| --- | ---: | ---: | --- | ---: | --- | --- |
| `glucose` | 132.0 | 132.0 | mg/dL | 0.95 | False | PASS |
| `hba1c` | 6.6 | *MISSING* | - | - | - | FAIL |
| `cholesterol` | 218.0 | 218.0 | mg/dL | 0.94 | False | PASS |
| `hdl` | 42.0 | 42.0 | mg/dL | 0.88 | False | PASS |
| `ldl` | 138.0 | 138.0 | mg/dL | 0.95 | False | PASS |
| `triglycerides` | 185.0 | 185.0 | mg/dL | 0.94 | False | PASS |
| `serum_creatinine` | 1.3 | 1.3 | mg/dL | 0.93 | False | PASS |
| `blood_urea` | 38.0 | 38.0 | mg/dL | 0.95 | False | PASS |
| `sodium` | 139.0 | 139.0 | mEq/L | 0.94 | False | PASS |
| `potassium` | 4.5 | 4.5 | mEq/L | 0.92 | False | PASS |
| `hemoglobin` | 13.1 | 13.1 | g/dL | 0.95 | False | PASS |
| `sgpt` | 52.0 | 52.0 | U/L | 0.95 | False | PASS |
| `sgot` | 48.0 | 48.0 | U/L | 0.85 | False | PASS |
| `total_bilirubin` | 1.4 | 1.4 | mg/dL | 0.96 | False | PASS |
| `direct_bilirubin` | 0.5 | 0.5 | mg/dL | 0.95 | False | PASS |
| `alkaline_phosphatase` | 154.0 | 154.0 | U/L | 0.91 | False | PASS |
| `total_proteins` | 6.9 | 6.9 | g/dL | 0.96 | False | PASS |
| `albumin` | 3.8 | 3.8 | g/dL | 0.94 | False | PASS |
| `resting_bp` | 134.0 | 134.0 | mmHg | 0.96 | False | PASS |
| `blood_pressure` | 84.0 | 84.0 | mmHg | 0.96 | False | PASS |

### `sample_4_rotated_scan.png`
- **Method:** `opencv_tesseract`
- **Accuracy:** 19/20 (95.0%)
- **Missing Required ML Features (outside lab sheet):** age, bmi, chest_pain_type, exercise_angina, hypertension, sex

| Field | Expected | Extracted | Unit | Confidence | Needs Review | Match |
| --- | ---: | ---: | --- | ---: | --- | --- |
| `glucose` | 108.0 | 108.0 | mg/dL | 0.95 | False | PASS |
| `hba1c` | 5.8 | *MISSING* | - | - | - | FAIL |
| `cholesterol` | 184.0 | 184.0 | mg/dL | 0.96 | False | PASS |
| `hdl` | 52.0 | 52.0 | mg/dL | 0.94 | False | PASS |
| `ldl` | 102.0 | 102.0 | mg/dL | 0.93 | False | PASS |
| `triglycerides` | 128.0 | 128.0 | mg/dL | 0.94 | False | PASS |
| `serum_creatinine` | 0.9 | 0.9 | mg/dL | 0.94 | False | PASS |
| `blood_urea` | 26.0 | 26.0 | mg/dL | 0.95 | False | PASS |
| `sodium` | 140.0 | 140.0 | mEq/L | 0.94 | False | PASS |
| `potassium` | 4.1 | 4.1 | mEq/L | 0.93 | False | PASS |
| `hemoglobin` | 14.8 | 14.8 | g/dL | 0.94 | False | PASS |
| `sgpt` | 28.0 | 28.0 | U/L | 0.83 | False | PASS |
| `sgot` | 25.0 | 25.0 | U/L | 0.95 | False | PASS |
| `total_bilirubin` | 0.8 | 0.8 | mg/dL | 0.95 | False | PASS |
| `direct_bilirubin` | 0.2 | 0.2 | mg/dL | 0.96 | False | PASS |
| `alkaline_phosphatase` | 94.0 | 94.0 | U/L | 0.95 | False | PASS |
| `total_proteins` | 7.4 | 7.4 | g/dL | 0.81 | False | PASS |
| `albumin` | 4.4 | 4.4 | g/dL | 0.94 | False | PASS |
| `resting_bp` | 118.0 | 118.0 | mmHg | 0.96 | False | PASS |
| `blood_pressure` | 76.0 | 76.0 | mmHg | 0.96 | False | PASS |

### `sample_5_low_quality.jpg`
- **Method:** `opencv_tesseract`
- **Accuracy:** 20/20 (100.0%)
- **Missing Required ML Features (outside lab sheet):** age, bmi, chest_pain_type, exercise_angina, hypertension, sex

| Field | Expected | Extracted | Unit | Confidence | Needs Review | Match |
| --- | ---: | ---: | --- | ---: | --- | --- |
| `glucose` | 186.0 | 186.0 | mg/dL | 0.95 | False | PASS |
| `hba1c` | 8.2 | 8.2 | % | 0.72 | True | PASS |
| `cholesterol` | 264.0 | 264.0 | mg/dL | 0.92 | False | PASS |
| `hdl` | 34.0 | 34.0 | mg/dL | 0.90 | False | PASS |
| `ldl` | 172.0 | 172.0 | mg/dL | 0.95 | False | PASS |
| `triglycerides` | 254.0 | 254.0 | mg/dL | 0.89 | False | PASS |
| `serum_creatinine` | 2.2 | 2.2 | mg/dL | 0.89 | False | PASS |
| `blood_urea` | 62.0 | 62.0 | mg/dL | 0.95 | False | PASS |
| `sodium` | 135.0 | 135.0 | mEq/L | 0.93 | False | PASS |
| `potassium` | 5.1 | 5.1 | mEq/L | 0.95 | False | PASS |
| `hemoglobin` | 10.9 | 10.9 | g/dL | 0.95 | False | PASS |
| `sgpt` | 84.0 | 84.0 | U/L | 0.80 | False | PASS |
| `sgot` | 79.0 | 79.0 | U/L | 0.88 | False | PASS |
| `total_bilirubin` | 2.3 | 2.3 | mg/dL | 0.93 | False | PASS |
| `direct_bilirubin` | 1.0 | 1.0 | mg/dL | 0.95 | False | PASS |
| `alkaline_phosphatase` | 218.0 | 218.0 | U/L | 0.95 | False | PASS |
| `total_proteins` | 6.2 | 6.2 | g/dL | 0.96 | False | PASS |
| `albumin` | 3.2 | 3.2 | g/dL | 0.95 | False | PASS |
| `resting_bp` | 156.0 | 156.0 | mmHg | 0.96 | False | PASS |
| `blood_pressure` | 94.0 | 94.0 | mmHg | 0.96 | False | PASS |
