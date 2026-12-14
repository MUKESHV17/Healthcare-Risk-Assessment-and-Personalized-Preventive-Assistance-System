"""Generate synthetic 8-case & 4-trend OCR test reports in /sample_reports/.

Creates:
- Cases 1..7 + Case 8a (partial: glucose & cholesterol only) + Case 8b (wrong creatinine = 18.0)
  each as BOTH:
    (a) selectable text PDF (.pdf) via ReportLab
    (b) realistic scanned-look PNG (_scan.png) with slight rotation, noise, and mild blur
- Varied layouts:
    * Standard Test / Result / Unit / Reference Range table (Cases 1..4, 7, 8a, 8b)
    * Two-column layout (Case 5)
    * Plain list layout (Case 6)
- 4 longitudinal Trend PDFs (Jun / Aug / Oct / Dec 2026) matching synthetic demo history
- /sample_reports/EXPECTED_VALUES.json
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from pdf2image import convert_from_path
from PIL import Image, ImageFilter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT_DIR = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT_DIR / "sample_reports"

LAB_NAME = "Sample Diagnostics Lab"


@dataclass(frozen=True)
class LabRow:
    key: str
    label: str
    value_str: str
    unit: str
    ref_range: str
    expected: float | dict[str, float]


@dataclass(frozen=True)
class CaseSpec:
    stem: str
    patient_name: str
    patient_meta: str
    report_date: str
    layout: str  # "table" | "two_column" | "plain_list"
    rows: list[LabRow]
    notes: str
    expected_review_fields: list[str]
    expected_missing_diseases: list[str]
    make_scan: bool = True


CASE_SPECS: list[CaseSpec] = [
    CaseSpec(
        stem="case_1_healthy_baseline",
        patient_name="Ananya Sundaram",
        patient_meta="Age: 28 | Gender: Female | Diet: Vegetarian | BMI: 22.0 kg/m²",
        report_date="10 Dec 2026",
        layout="table",
        notes="Healthy baseline (expected all Low)",
        expected_review_fields=[],
        expected_missing_diseases=[],
        rows=[
            LabRow("glucose", "Fasting Glucose", "86", "mg/dL", "70 - 99 mg/dL", 86.0),
            LabRow("hba1c", "HbA1c", "5.2", "%", "4.0 - 5.6 %", 5.2),
            LabRow("cholesterol", "Total Cholesterol", "168", "mg/dL", "< 200 mg/dL", 168.0),
            LabRow("ldl", "LDL Cholesterol", "92", "mg/dL", "< 100 mg/dL", 92.0),
            LabRow("hdl", "HDL Cholesterol", "56", "mg/dL", ">= 50 mg/dL", 56.0),
            LabRow("triglycerides", "Triglycerides", "98", "mg/dL", "< 150 mg/dL", 98.0),
            LabRow("serum_creatinine", "Serum Creatinine", "0.7", "mg/dL", "0.6 - 1.3 mg/dL", 0.7),
            LabRow("blood_urea", "Blood Urea", "22", "mg/dL", "15 - 45 mg/dL", 22.0),
            LabRow("sodium", "Serum Sodium", "140", "mmol/L", "135 - 145 mmol/L", 140.0),
            LabRow("potassium", "Serum Potassium", "4.2", "mmol/L", "3.5 - 5.1 mmol/L", 4.2),
            LabRow("hemoglobin", "Hemoglobin", "13.2", "g/dL", "12.0 - 15.5 g/dL", 13.2),
            LabRow("sgpt", "SGPT (ALT)", "22", "U/L", "7 - 56 U/L", 22.0),
            LabRow("sgot", "SGOT (AST)", "24", "U/L", "10 - 40 U/L", 24.0),
            LabRow("alkaline_phosphatase", "Alkaline Phosphatase (ALP)", "78", "U/L", "44 - 147 U/L", 78.0),
            LabRow("total_bilirubin", "Total Bilirubin", "0.7", "mg/dL", "0.2 - 1.2 mg/dL", 0.7),
            LabRow("direct_bilirubin", "Direct Bilirubin", "0.2", "mg/dL", "0.0 - 0.3 mg/dL", 0.2),
            LabRow("total_proteins", "Total Protein", "7.2", "g/dL", "6.0 - 8.3 g/dL", 7.2),
            LabRow("albumin", "Serum Albumin", "4.4", "g/dL", "3.5 - 5.0 g/dL", 4.4),
            LabRow("bp", "Blood Pressure", "112/74", "mmHg", "< 120/80 mmHg", {"resting_bp": 112.0, "blood_pressure": 74.0}),
            LabRow("bmi", "Body Mass Index (BMI)", "22", "kg/m²", "18.5 - 24.9 kg/m²", 22.0),
        ],
    ),
    CaseSpec(
        stem="case_2_diabetes_high",
        patient_name="Ramesh Krishnan",
        patient_meta="Age: 52 | Gender: Male | BMI: 31.0 kg/m²",
        report_date="10 Dec 2026",
        layout="table",
        notes="Diabetes High, Heart Moderate, Kidney & Liver baseline normal",
        expected_review_fields=[],
        expected_missing_diseases=[],
        rows=[
            LabRow("glucose", "Fasting Glucose", "168", "mg/dL", "70 - 99 mg/dL", 168.0),
            LabRow("hba1c", "HbA1c", "8.4", "%", "4.0 - 5.6 %", 8.4),
            LabRow("cholesterol", "Total Cholesterol", "232", "mg/dL", "< 200 mg/dL", 232.0),
            LabRow("ldl", "LDL Cholesterol", "148", "mg/dL", "< 100 mg/dL", 148.0),
            LabRow("hdl", "HDL Cholesterol", "38", "mg/dL", ">= 40 mg/dL", 38.0),
            LabRow("triglycerides", "Triglycerides", "240", "mg/dL", "< 150 mg/dL", 240.0),
            LabRow("serum_creatinine", "Serum Creatinine", "1.0", "mg/dL", "0.6 - 1.3 mg/dL", 1.0),
            LabRow("blood_urea", "Blood Urea", "30", "mg/dL", "15 - 45 mg/dL", 30.0),
            LabRow("sodium", "Serum Sodium", "140", "mmol/L", "135 - 145 mmol/L", 140.0),
            LabRow("potassium", "Serum Potassium", "4.2", "mmol/L", "3.5 - 5.1 mmol/L", 4.2),
            LabRow("hemoglobin", "Hemoglobin", "14.2", "g/dL", "13.0 - 17.5 g/dL", 14.2),
            LabRow("sgpt", "SGPT (ALT)", "28", "U/L", "7 - 56 U/L", 28.0),
            LabRow("sgot", "SGOT (AST)", "26", "U/L", "10 - 40 U/L", 26.0),
            LabRow("alkaline_phosphatase", "Alkaline Phosphatase (ALP)", "92", "U/L", "44 - 147 U/L", 92.0),
            LabRow("total_bilirubin", "Total Bilirubin", "0.8", "mg/dL", "0.2 - 1.2 mg/dL", 0.8),
            LabRow("direct_bilirubin", "Direct Bilirubin", "0.2", "mg/dL", "0.0 - 0.3 mg/dL", 0.2),
            LabRow("total_proteins", "Total Protein", "7.1", "g/dL", "6.0 - 8.3 g/dL", 7.1),
            LabRow("albumin", "Serum Albumin", "4.2", "g/dL", "3.5 - 5.0 g/dL", 4.2),
            LabRow("bp", "Blood Pressure", "138/88", "mmHg", "< 120/80 mmHg", {"resting_bp": 138.0, "blood_pressure": 88.0}),
            LabRow("bmi", "Body Mass Index (BMI)", "31", "kg/m²", "18.5 - 24.9 kg/m²", 31.0),
        ],
    ),
    CaseSpec(
        stem="case_3_prediabetes",
        patient_name="Meena Narayanan",
        patient_meta="Age: 45 | Gender: Female | BMI: 27.0 kg/m²",
        report_date="10 Dec 2026",
        layout="table",
        notes="Prediabetes Moderate, other markers normal",
        expected_review_fields=[],
        expected_missing_diseases=[],
        rows=[
            LabRow("glucose", "Fasting Glucose", "112", "mg/dL", "70 - 99 mg/dL", 112.0),
            LabRow("hba1c", "HbA1c", "6.0", "%", "4.0 - 5.6 %", 6.0),
            LabRow("cholesterol", "Total Cholesterol", "205", "mg/dL", "< 200 mg/dL", 205.0),
            LabRow("ldl", "LDL Cholesterol", "128", "mg/dL", "< 100 mg/dL", 128.0),
            LabRow("hdl", "HDL Cholesterol", "46", "mg/dL", ">= 50 mg/dL", 46.0),
            LabRow("triglycerides", "Triglycerides", "170", "mg/dL", "< 150 mg/dL", 170.0),
            LabRow("serum_creatinine", "Serum Creatinine", "0.85", "mg/dL", "0.6 - 1.3 mg/dL", 0.85),
            LabRow("blood_urea", "Blood Urea", "24", "mg/dL", "15 - 45 mg/dL", 24.0),
            LabRow("sodium", "Serum Sodium", "140", "mmol/L", "135 - 145 mmol/L", 140.0),
            LabRow("potassium", "Serum Potassium", "4.2", "mmol/L", "3.5 - 5.1 mmol/L", 4.2),
            LabRow("hemoglobin", "Hemoglobin", "13.0", "g/dL", "12.0 - 15.5 g/dL", 13.0),
            LabRow("sgpt", "SGPT (ALT)", "26", "U/L", "7 - 56 U/L", 26.0),
            LabRow("sgot", "SGOT (AST)", "24", "U/L", "10 - 40 U/L", 24.0),
            LabRow("alkaline_phosphatase", "Alkaline Phosphatase (ALP)", "84", "U/L", "44 - 147 U/L", 84.0),
            LabRow("total_bilirubin", "Total Bilirubin", "0.7", "mg/dL", "0.2 - 1.2 mg/dL", 0.7),
            LabRow("direct_bilirubin", "Direct Bilirubin", "0.2", "mg/dL", "0.0 - 0.3 mg/dL", 0.2),
            LabRow("total_proteins", "Total Protein", "7.1", "g/dL", "6.0 - 8.3 g/dL", 7.1),
            LabRow("albumin", "Serum Albumin", "4.2", "g/dL", "3.5 - 5.0 g/dL", 4.2),
            LabRow("bp", "Blood Pressure", "124/80", "mmHg", "< 120/80 mmHg", {"resting_bp": 124.0, "blood_pressure": 80.0}),
            LabRow("bmi", "Body Mass Index (BMI)", "27", "kg/m²", "18.5 - 24.9 kg/m²", 27.0),
        ],
    ),
    CaseSpec(
        stem="case_4_heart_high",
        patient_name="Suresh Babu",
        patient_meta="Age: 58 | Gender: Male | Smoker: Yes | Chest Pain: Yes | Family History: Heart",
        report_date="10 Dec 2026",
        layout="table",
        notes="Heart High-risk lipids/BP profile + Diabetes Moderate glucose",
        expected_review_fields=[],
        expected_missing_diseases=[],
        rows=[
            LabRow("cholesterol", "Total Cholesterol", "285", "mg/dL", "< 200 mg/dL", 285.0),
            LabRow("ldl", "LDL Cholesterol", "190", "mg/dL", "< 100 mg/dL", 190.0),
            LabRow("hdl", "HDL Cholesterol", "33", "mg/dL", ">= 40 mg/dL", 33.0),
            LabRow("triglycerides", "Triglycerides", "310", "mg/dL", "< 150 mg/dL", 310.0),
            LabRow("bp", "Blood Pressure", "156/98", "mmHg", "< 120/80 mmHg", {"resting_bp": 156.0, "blood_pressure": 98.0}),
            LabRow("glucose", "Fasting Glucose", "118", "mg/dL", "70 - 99 mg/dL", 118.0),
            LabRow("resting_heart_rate", "Resting Heart Rate", "88", "bpm", "60 - 100 bpm", 88.0),
            LabRow("serum_creatinine", "Serum Creatinine", "1.0", "mg/dL", "0.6 - 1.3 mg/dL", 1.0),
            LabRow("blood_urea", "Blood Urea", "32", "mg/dL", "15 - 45 mg/dL", 32.0),
            LabRow("sodium", "Serum Sodium", "140", "mmol/L", "135 - 145 mmol/L", 140.0),
            LabRow("potassium", "Serum Potassium", "4.3", "mmol/L", "3.5 - 5.1 mmol/L", 4.3),
            LabRow("hemoglobin", "Hemoglobin", "14.1", "g/dL", "13.0 - 17.5 g/dL", 14.1),
            LabRow("sgpt", "SGPT (ALT)", "32", "U/L", "7 - 56 U/L", 32.0),
            LabRow("sgot", "SGOT (AST)", "30", "U/L", "10 - 40 U/L", 30.0),
            LabRow("alkaline_phosphatase", "Alkaline Phosphatase (ALP)", "96", "U/L", "44 - 147 U/L", 96.0),
            LabRow("total_bilirubin", "Total Bilirubin", "0.9", "mg/dL", "0.2 - 1.2 mg/dL", 0.9),
            LabRow("direct_bilirubin", "Direct Bilirubin", "0.2", "mg/dL", "0.0 - 0.3 mg/dL", 0.2),
            LabRow("total_proteins", "Total Protein", "7.0", "g/dL", "6.0 - 8.3 g/dL", 7.0),
            LabRow("albumin", "Serum Albumin", "4.1", "g/dL", "3.5 - 5.0 g/dL", 4.1),
        ],
    ),
    CaseSpec(
        stem="case_5_kidney_high",
        patient_name="Venkatesh Iyer",
        patient_meta="Age: 60 | Gender: Male",
        report_date="10 Dec 2026",
        layout="two_column",
        notes="Kidney High (two-column layout; elevated potassium & low Hb; partial heart/liver)",
        expected_review_fields=[],
        expected_missing_diseases=["diabetes", "heart", "liver"],
        rows=[
            LabRow("serum_creatinine", "Serum Creatinine", "3.2", "mg/dL", "0.6 - 1.3", 3.2),
            LabRow("sodium", "Serum Sodium", "134", "mmol/L", "135 - 145", 134.0),
            LabRow("blood_urea", "Blood Urea", "98", "mg/dL", "15 - 45", 98.0),
            LabRow("potassium", "Serum Potassium", "5.6", "mmol/L", "3.5 - 5.1", 5.6),
            LabRow("hemoglobin", "Hemoglobin", "9.1", "g/dL", "13.0 - 17.5", 9.1),
            LabRow("albumin", "Serum Albumin", "3.1", "g/dL", "3.5 - 5.0", 3.1),
            LabRow("bp", "Blood Pressure", "160/100", "mmHg", "< 120/80", {"resting_bp": 160.0, "blood_pressure": 100.0}),
            LabRow("glucose", "Random Blood Glucose", "140", "mg/dL", "70 - 140", 140.0),
        ],
    ),
    CaseSpec(
        stem="case_6_liver_high",
        patient_name="Prakash Nair",
        patient_meta="Age: 48 | Gender: Male",
        report_date="10 Dec 2026",
        layout="plain_list",
        notes="Liver High (plain list layout)",
        expected_review_fields=[],
        expected_missing_diseases=["diabetes", "heart", "kidney"],
        rows=[
            LabRow("total_bilirubin", "Total Bilirubin", "3.4", "mg/dL", "0.2 - 1.2 mg/dL", 3.4),
            LabRow("direct_bilirubin", "Direct Bilirubin", "1.6", "mg/dL", "0.0 - 0.3 mg/dL", 1.6),
            LabRow("alkaline_phosphatase", "Alkaline Phosphatase (ALP)", "310", "U/L", "44 - 147 U/L", 310.0),
            LabRow("sgpt", "SGPT (ALT)", "118", "U/L", "7 - 56 U/L", 118.0),
            LabRow("sgot", "SGOT (AST)", "142", "U/L", "10 - 40 U/L", 142.0),
            LabRow("total_proteins", "Total Protein", "5.9", "g/dL", "6.0 - 8.3 g/dL", 5.9),
            LabRow("albumin", "Serum Albumin", "2.7", "g/dL", "3.5 - 5.0 g/dL", 2.7),
            LabRow("ag_ratio", "A/G Ratio", "0.8", "ratio", "1.1 - 2.5", 0.8),
        ],
    ),
    CaseSpec(
        stem="case_7_multi_risk",
        patient_name="Subramanian Rao",
        patient_meta="Age: 55 | Gender: Male | BMI: 30.0 kg/m²",
        report_date="10 Dec 2026",
        layout="table",
        notes="Multi-risk: Diabetes, Heart, and Kidney Moderate-to-High",
        expected_review_fields=[],
        expected_missing_diseases=[],
        rows=[
            LabRow("glucose", "Fasting Glucose", "138", "mg/dL", "70 - 99 mg/dL", 138.0),
            LabRow("hba1c", "HbA1c", "7.0", "%", "4.0 - 5.6 %", 7.0),
            LabRow("cholesterol", "Total Cholesterol", "245", "mg/dL", "< 200 mg/dL", 245.0),
            LabRow("ldl", "LDL Cholesterol", "165", "mg/dL", "< 100 mg/dL", 165.0),
            LabRow("triglycerides", "Triglycerides", "220", "mg/dL", "< 150 mg/dL", 220.0),
            LabRow("serum_creatinine", "Serum Creatinine", "1.6", "mg/dL", "0.6 - 1.3 mg/dL", 1.6),
            LabRow("blood_urea", "Blood Urea", "52", "mg/dL", "15 - 45 mg/dL", 52.0),
            LabRow("bp", "Blood Pressure", "148/94", "mmHg", "< 120/80 mmHg", {"resting_bp": 148.0, "blood_pressure": 94.0}),
            LabRow("sgpt", "SGPT (ALT)", "58", "U/L", "7 - 56 U/L", 58.0),
            LabRow("sgot", "SGOT (AST)", "52", "U/L", "10 - 40 U/L", 52.0),
            LabRow("bmi", "Body Mass Index (BMI)", "30", "kg/m²", "18.5 - 24.9 kg/m²", 30.0),
        ],
    ),
    CaseSpec(
        stem="case_8a_partial_report",
        patient_name="Kavitha Devi",
        patient_meta="Age: 42 | Gender: Female",
        report_date="10 Dec 2026",
        layout="table",
        notes="Bad input test A: partial report with ONLY glucose and cholesterol",
        expected_review_fields=[],
        expected_missing_diseases=["diabetes", "heart", "kidney", "liver"],
        rows=[
            LabRow("glucose", "Fasting Glucose", "126", "mg/dL", "70 - 99 mg/dL", 126.0),
            LabRow("cholesterol", "Total Cholesterol", "215", "mg/dL", "< 200 mg/dL", 215.0),
        ],
    ),
    CaseSpec(
        stem="case_8b_wrong_creatinine",
        patient_name="Arjun Verma",
        patient_meta="Age: 50 | Gender: Male",
        report_date="10 Dec 2026",
        layout="table",
        notes="Bad input test B: deliberate impossible value Creatinine = 18.0 mg/dL",
        expected_review_fields=["serum_creatinine"],
        expected_missing_diseases=["diabetes", "heart", "kidney", "liver"],
        rows=[
            LabRow("glucose", "Fasting Glucose", "118", "mg/dL", "70 - 99 mg/dL", 118.0),
            LabRow("cholesterol", "Total Cholesterol", "210", "mg/dL", "< 200 mg/dL", 210.0),
            LabRow("serum_creatinine", "Serum Creatinine", "18.0", "mg/dL", "0.6 - 1.3 mg/dL", 18.0),
        ],
    ),
]


TREND_SPECS: list[tuple[str, str, dict[str, float]]] = [
    (
        "trend_1_jun_2026",
        "15 Jun 2026",
        {
            "glucose": 172.0,
            "bmi": 31.8,
            "cholesterol": 258.0,
            "resting_bp": 152.0,
            "blood_pressure": 90.0,
            "blood_urea": 64.0,
            "serum_creatinine": 2.1,
            "sodium": 135.0,
            "potassium": 5.1,
            "hemoglobin": 11.2,
            "total_bilirubin": 2.6,
            "direct_bilirubin": 1.2,
            "alkaline_phosphatase": 235.0,
            "sgpt": 88.0,
            "sgot": 92.0,
            "total_proteins": 6.3,
            "albumin": 3.2,
        },
    ),
    (
        "trend_2_aug_2026",
        "14 Aug 2026",
        {
            "glucose": 146.0,
            "bmi": 29.6,
            "cholesterol": 230.0,
            "resting_bp": 140.0,
            "blood_pressure": 84.0,
            "blood_urea": 48.0,
            "serum_creatinine": 1.6,
            "sodium": 137.0,
            "potassium": 4.7,
            "hemoglobin": 12.1,
            "total_bilirubin": 1.9,
            "direct_bilirubin": 0.8,
            "alkaline_phosphatase": 185.0,
            "sgpt": 64.0,
            "sgot": 66.0,
            "total_proteins": 6.6,
            "albumin": 3.5,
        },
    ),
    (
        "trend_3_oct_2026",
        "13 Oct 2026",
        {
            "glucose": 122.0,
            "bmi": 27.8,
            "cholesterol": 204.0,
            "resting_bp": 128.0,
            "blood_pressure": 78.0,
            "blood_urea": 36.0,
            "serum_creatinine": 1.25,
            "sodium": 139.0,
            "potassium": 4.4,
            "hemoglobin": 13.4,
            "total_bilirubin": 1.3,
            "direct_bilirubin": 0.4,
            "alkaline_phosphatase": 138.0,
            "sgpt": 44.0,
            "sgot": 42.0,
            "total_proteins": 6.9,
            "albumin": 3.9,
        },
    ),
    (
        "trend_4_dec_2026",
        "05 Dec 2026",
        {
            "glucose": 98.0,
            "bmi": 25.4,
            "cholesterol": 178.0,
            "resting_bp": 118.0,
            "blood_pressure": 74.0,
            "blood_urea": 26.0,
            "serum_creatinine": 0.95,
            "sodium": 141.0,
            "potassium": 4.2,
            "hemoglobin": 14.4,
            "total_bilirubin": 0.8,
            "direct_bilirubin": 0.2,
            "alkaline_phosphatase": 96.0,
            "sgpt": 28.0,
            "sgot": 26.0,
            "total_proteins": 7.2,
            "albumin": 4.3,
        },
    ),
]


def _build_pdf(spec: CaseSpec, out_pdf: Path) -> None:
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "LabTitle", parent=styles["Heading1"], fontSize=15, textColor=colors.HexColor("#0F766E")
    )
    sub_style = ParagraphStyle(
        "LabSub", parent=styles["Normal"], fontSize=9.5, leading=13, textColor=colors.HexColor("#334155")
    )
    line_style = ParagraphStyle(
        "ListLine", parent=styles["Normal"], fontName="Courier", fontSize=10, leading=15
    )

    story: list[Any] = [
        Paragraph(f"{LAB_NAME} — Synthetic Screening Test Report", title_style),
        Spacer(1, 2 * mm),
        Paragraph(
            f"<b>Patient:</b> {spec.patient_name} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Report Date:</b> {spec.report_date}<br/>{spec.patient_meta}",
            sub_style,
        ),
        Spacer(1, 5 * mm),
    ]

    if spec.layout == "table":
        table_data = [["Test Name", "Result", "Unit", "Reference Range"]]
        for r in spec.rows:
            table_data.append([r.label, r.value_str, r.unit, r.ref_range])
        tbl = Table(table_data, colWidths=[68 * mm, 26 * mm, 28 * mm, 54 * mm])
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F766E")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("PADDING", (0, 0), (-1, -1), 5.5),
                ]
            )
        )
        story.append(tbl)

    elif spec.layout == "two_column":
        half = (len(spec.rows) + 1) // 2
        left_rows = spec.rows[:half]
        right_rows = spec.rows[half:]
        table_data = [
            ["Test", "Result", "Unit", "Ref", "Test", "Result", "Unit", "Ref"]
        ]
        for i in range(half):
            lr = left_rows[i]
            if i < len(right_rows):
                rr = right_rows[i]
                right_cells = [rr.label, rr.value_str, rr.unit, rr.ref_range]
            else:
                right_cells = ["", "", "", ""]
            table_data.append([lr.label, lr.value_str, lr.unit, lr.ref_range, *right_cells])

        tbl = Table(
            table_data,
            colWidths=[34 * mm, 16 * mm, 16 * mm, 21 * mm, 34 * mm, 16 * mm, 16 * mm, 21 * mm],
        )
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F766E")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.2),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("LINEAFTER", (3, 0), (3, -1), 1.4, colors.HexColor("#0F766E")),
                    ("PADDING", (0, 0), (-1, -1), 4.5),
                ]
            )
        )
        story.append(tbl)

    elif spec.layout == "plain_list":
        story.append(Paragraph("<b>LABORATORY FINDINGS (PLAIN REPORT FORMAT)</b>", sub_style))
        story.append(Spacer(1, 3 * mm))
        for r in spec.rows:
            line = f"{r.label:<30} : {r.value_str} {r.unit}    (Ref: {r.ref_range})"
            story.append(Paragraph(line.replace(" ", "&nbsp;"), line_style))

    story.append(Spacer(1, 6 * mm))
    story.append(
        Paragraph(
            "<i>Note: 100% synthetic data generated for MedRisk AI OCR verification. "
            "This is a screening aid, not a diagnosis.</i>",
            sub_style,
        )
    )
    doc.build(story)


def _pdf_to_scanned_png(pdf_path: Path, out_png: Path, angle_deg: float = 2.1, seed: int = 42) -> None:
    pages = convert_from_path(str(pdf_path), dpi=200)
    pil_img = pages[0].convert("L")
    pil_img = pil_img.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=248)
    pil_img = pil_img.filter(ImageFilter.GaussianBlur(radius=0.35))

    arr = np.array(pil_img, dtype=np.float32)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, 3.0, size=arr.shape)
    noisy = np.clip(arr + noise, 0, 255)
    # Snap uniform empty paper margins while keeping scanner grain on ink/tables for compact PNGs
    noisy[arr >= 242] = 248.0

    cv_img = cv2.convertScaleAbs(noisy.astype(np.uint8), alpha=0.98, beta=1)
    Image.fromarray(cv_img, mode="L").save(out_png, format="PNG", optimize=True)


def _flatten_expected(rows: list[LabRow]) -> dict[str, float]:
    out: dict[str, float] = {}
    for r in rows:
        if isinstance(r.expected, dict):
            out.update(r.expected)
        else:
            out[r.key] = r.expected
    return out


def main() -> None:
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    expected_manifest: dict[str, Any] = {}

    for idx, spec in enumerate(CASE_SPECS, start=1):
        pdf_path = SAMPLE_DIR / f"{spec.stem}.pdf"
        _build_pdf(spec, pdf_path)
        exp_vals = _flatten_expected(spec.rows)
        expected_manifest[pdf_path.name] = {
            "layout": spec.layout,
            "kind": "pdf",
            "patient_name": spec.patient_name,
            "report_date": spec.report_date,
            "notes": spec.notes,
            "expected_values": exp_vals,
            "expected_review_fields": spec.expected_review_fields,
            "expected_missing_diseases": spec.expected_missing_diseases,
        }

        if spec.make_scan:
            png_path = SAMPLE_DIR / f"{spec.stem}_scan.png"
            angle = 2.2 if idx % 2 == 1 else -1.9
            _pdf_to_scanned_png(pdf_path, png_path, angle_deg=angle, seed=100 + idx)
            expected_manifest[png_path.name] = {
                "layout": f"{spec.layout}_scan",
                "kind": "png_scan",
                "patient_name": spec.patient_name,
                "report_date": spec.report_date,
                "notes": f"{spec.notes} (scanned PNG)",
                "expected_values": exp_vals,
                "expected_review_fields": spec.expected_review_fields,
                "expected_missing_diseases": spec.expected_missing_diseases,
            }

    # Generate 4 dated trend PDFs (Jun / Aug / Oct / Dec 2026)
    trend_labels = {
        "glucose": ("Fasting Glucose", "mg/dL", "70 - 99 mg/dL"),
        "bmi": ("Body Mass Index (BMI)", "kg/m²", "18.5 - 24.9 kg/m²"),
        "cholesterol": ("Total Cholesterol", "mg/dL", "< 200 mg/dL"),
        "serum_creatinine": ("Serum Creatinine", "mg/dL", "0.6 - 1.3 mg/dL"),
        "blood_urea": ("Blood Urea", "mg/dL", "15 - 45 mg/dL"),
        "sodium": ("Serum Sodium", "mmol/L", "135 - 145 mmol/L"),
        "potassium": ("Serum Potassium", "mmol/L", "3.5 - 5.1 mmol/L"),
        "hemoglobin": ("Hemoglobin", "g/dL", "13.0 - 17.5 g/dL"),
        "total_bilirubin": ("Total Bilirubin", "mg/dL", "0.2 - 1.2 mg/dL"),
        "direct_bilirubin": ("Direct Bilirubin", "mg/dL", "0.0 - 0.3 mg/dL"),
        "alkaline_phosphatase": ("Alkaline Phosphatase (ALP)", "U/L", "44 - 147 U/L"),
        "sgpt": ("SGPT (ALT)", "U/L", "7 - 56 U/L"),
        "sgot": ("SGOT (AST)", "U/L", "10 - 40 U/L"),
        "total_proteins": ("Total Protein", "g/dL", "6.0 - 8.3 g/dL"),
        "albumin": ("Serum Albumin", "g/dL", "3.5 - 5.0 g/dL"),
    }

    for stem, date_str, vals in TREND_SPECS:
        rows: list[LabRow] = []
        for k, (lbl, unit, ref) in trend_labels.items():
            rows.append(LabRow(k, lbl, str(vals[k]), unit, ref, vals[k]))
        sys_bp = int(vals["resting_bp"])
        dia_bp = int(vals["blood_pressure"])
        rows.append(
            LabRow(
                "bp",
                "Blood Pressure",
                f"{sys_bp}/{dia_bp}",
                "mmHg",
                "< 120/80 mmHg",
                {"resting_bp": float(sys_bp), "blood_pressure": float(dia_bp)},
            )
        )
        t_spec = CaseSpec(
            stem=stem,
            patient_name="Karthik Raj (Demo Trend)",
            patient_meta="Age: 46 | Gender: Male",
            report_date=date_str,
            layout="table",
            rows=rows,
            notes=f"Longitudinal trend snapshot ({date_str})",
            expected_review_fields=[],
            expected_missing_diseases=[],
            make_scan=False,
        )
        pdf_path = SAMPLE_DIR / f"{stem}.pdf"
        _build_pdf(t_spec, pdf_path)
        expected_manifest[pdf_path.name] = {
            "layout": "table",
            "kind": "trend_pdf",
            "patient_name": t_spec.patient_name,
            "report_date": date_str,
            "notes": t_spec.notes,
            "expected_values": _flatten_expected(rows),
            "expected_review_fields": [],
            "expected_missing_diseases": [],
        }

    expected_file = SAMPLE_DIR / "EXPECTED_VALUES.json"
    expected_file.write_text(json.dumps(expected_manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(expected_manifest)} report entries into {SAMPLE_DIR}")


if __name__ == "__main__":
    main()
