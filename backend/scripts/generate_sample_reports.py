"""Generate 5 synthetic lab reports in /sample_reports/ for OCR testing and evaluation.

Layouts generated (100% synthetic data, no real patient records):
1. sample_1_table_report.pdf   - Clean ReportLab table layout (selectable PDF text)
2. sample_2_plain_list.pdf     - Plain-text list with clinical synonyms & SI units (selectable PDF text)
3. sample_3_scanned_pdf.pdf    - Image-only PDF (no selectable text; forces pdf2image + Tesseract)
4. sample_4_rotated_scan.png   - Slightly rotated (~3.5 deg) scanned PNG image
5. sample_5_low_quality.jpg    - Lower-resolution, noisy, compressed JPG image
"""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT_DIR = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT_DIR / "sample_reports"


GROUND_TRUTH: dict[str, dict[str, float]] = {
    "sample_1_table_report.pdf": {
        "glucose": 154.0,
        "hba1c": 7.4,
        "cholesterol": 238.0,
        "hdl": 38.0,
        "ldl": 152.0,
        "triglycerides": 210.0,
        "serum_creatinine": 1.6,
        "blood_urea": 48.0,
        "sodium": 138.0,
        "potassium": 4.6,
        "hemoglobin": 12.2,
        "sgpt": 68.0,
        "sgot": 62.0,
        "total_bilirubin": 1.8,
        "direct_bilirubin": 0.7,
        "alkaline_phosphatase": 176.0,
        "total_proteins": 6.8,
        "albumin": 3.7,
        "resting_bp": 142.0,
        "blood_pressure": 88.0,
    },
    "sample_2_plain_list.pdf": {
        # Glucose in mmol/L (6.5 * 18.0182 = 117.12 mg/dL), Creatinine in umol/L (97 * 0.01131 = 1.10 mg/dL)
        "glucose": 117.12,
        "hba1c": 6.1,
        "cholesterol": 192.0,
        "hdl": 48.0,
        "ldl": 114.0,
        "triglycerides": 138.0,
        "serum_creatinine": 1.1,
        "blood_urea": 29.0,
        "sodium": 141.0,
        "potassium": 4.2,
        "hemoglobin": 14.3,
        "sgpt": 36.0,
        "sgot": 31.0,
        "total_bilirubin": 0.9,
        "direct_bilirubin": 0.2,
        "alkaline_phosphatase": 108.0,
        "total_proteins": 7.2,
        "albumin": 4.3,
        "resting_bp": 124.0,
        "blood_pressure": 78.0,
    },
    "sample_3_scanned_pdf.pdf": {
        "glucose": 132.0,
        "hba1c": 6.6,
        "cholesterol": 218.0,
        "hdl": 42.0,
        "ldl": 138.0,
        "triglycerides": 185.0,
        "serum_creatinine": 1.3,
        "blood_urea": 38.0,
        "sodium": 139.0,
        "potassium": 4.5,
        "hemoglobin": 13.1,
        "sgpt": 52.0,
        "sgot": 48.0,
        "total_bilirubin": 1.4,
        "direct_bilirubin": 0.5,
        "alkaline_phosphatase": 154.0,
        "total_proteins": 6.9,
        "albumin": 3.8,
        "resting_bp": 134.0,
        "blood_pressure": 84.0,
    },
    "sample_4_rotated_scan.png": {
        "glucose": 108.0,
        "hba1c": 5.8,
        "cholesterol": 184.0,
        "hdl": 52.0,
        "ldl": 102.0,
        "triglycerides": 128.0,
        "serum_creatinine": 0.9,
        "blood_urea": 26.0,
        "sodium": 140.0,
        "potassium": 4.1,
        "hemoglobin": 14.8,
        "sgpt": 28.0,
        "sgot": 25.0,
        "total_bilirubin": 0.8,
        "direct_bilirubin": 0.2,
        "alkaline_phosphatase": 94.0,
        "total_proteins": 7.4,
        "albumin": 4.4,
        "resting_bp": 118.0,
        "blood_pressure": 76.0,
    },
    "sample_5_low_quality.jpg": {
        "glucose": 186.0,
        "hba1c": 8.2,
        "cholesterol": 264.0,
        "hdl": 34.0,
        "ldl": 172.0,
        "triglycerides": 254.0,
        "serum_creatinine": 2.2,
        "blood_urea": 62.0,
        "sodium": 135.0,
        "potassium": 5.1,
        "hemoglobin": 10.9,
        "sgpt": 84.0,
        "sgot": 79.0,
        "total_bilirubin": 2.3,
        "direct_bilirubin": 1.0,
        "alkaline_phosphatase": 218.0,
        "total_proteins": 6.2,
        "albumin": 3.2,
        "resting_bp": 156.0,
        "blood_pressure": 94.0,
    },
}


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _create_table_pdf(out_path: Path) -> None:
    doc = SimpleDocTemplate(str(out_path), pagesize=A4, topMargin=16 * mm, bottomMargin=16 * mm)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph("<b>SYNTHETIC DIAGNOSTIC LAB REPORT (SAMPLE 1 - TABLE)</b>", styles["Title"]),
        Paragraph("Patient: Synthetic Test Profile A | Age: 52 | Sex: Male | Ref ID: SYN-001", styles["Normal"]),
        Spacer(1, 6 * mm),
    ]

    rows = [
        ["Test Name", "Result", "Unit", "Reference Range"],
        ["Glucose (Fasting)", "154", "mg/dL", "70 - 99"],
        ["HbA1c", "7.4", "%", "< 5.7"],
        ["Total Cholesterol", "238", "mg/dL", "< 200"],
        ["HDL Cholesterol", "38", "mg/dL", ">= 40"],
        ["LDL Cholesterol", "152", "mg/dL", "< 100"],
        ["Triglycerides", "210", "mg/dL", "< 150"],
        ["S. Creatinine", "1.6", "mg/dL", "0.6 - 1.3"],
        ["Blood Urea", "48", "mg/dL", "15 - 45"],
        ["Serum Sodium", "138", "mEq/L", "135 - 145"],
        ["Serum Potassium", "4.6", "mEq/L", "3.5 - 5.1"],
        ["Hemoglobin (Hb)", "12.2", "g/dL", "12.0 - 17.5"],
        ["SGPT (ALT)", "68", "U/L", "7 - 56"],
        ["SGOT (AST)", "62", "U/L", "10 - 40"],
        ["Total Bilirubin", "1.8", "mg/dL", "0.2 - 1.2"],
        ["Direct Bilirubin", "0.7", "mg/dL", "0.0 - 0.3"],
        ["Alkaline Phosphatase", "176", "U/L", "44 - 147"],
        ["Total Protein", "6.8", "g/dL", "6.0 - 8.3"],
        ["Serum Albumin", "3.7", "g/dL", "3.5 - 5.0"],
        ["Blood Pressure", "142/88", "mmHg", "120/80"],
    ]

    table = Table(rows, colWidths=[65 * mm, 30 * mm, 30 * mm, 45 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)


def _create_plain_list_pdf(out_path: Path) -> None:
    doc = SimpleDocTemplate(str(out_path), pagesize=A4, topMargin=16 * mm, bottomMargin=16 * mm)
    styles = getSampleStyleSheet()
    lines = [
        "<b>SYNTHETIC PREVENTIVE HEALTH LAB REPORT (SAMPLE 2 - PLAIN LIST)</b>",
        "Patient: Synthetic Test Profile B | Age: 39 | Gender: Female | Ref ID: SYN-002",
        "",
        "FBS : 6.5 mmol/L",
        "Glycated Hemoglobin (HbA1c) : 6.1 %",
        "Serum Cholesterol : 192 mg/dL",
        "HDL-C : 48 mg/dL",
        "LDL-C : 114 mg/dL",
        "Triglycerides : 138 mg/dL",
        "Serum Creatinine : 97 umol/L",
        "Blood Urea : 29 mg/dL",
        "Sodium : 141 mmol/L",
        "Potassium : 4.2 mmol/L",
        "Hb : 14.3 g/dL",
        "ALT (SGPT) : 36 U/L",
        "AST (SGOT) : 31 U/L",
        "Bilirubin Total : 0.9 mg/dL",
        "Bilirubin Direct : 0.2 mg/dL",
        "ALP : 108 U/L",
        "Total Proteins : 7.2 g/dL",
        "Albumin : 4.3 g/dL",
        "Blood Pressure : 124/78 mmHg",
    ]
    story = [Paragraph(line if line else "&nbsp;", styles["Normal"]) for line in lines]
    doc.build(story)


def _render_report_image(
    title: str,
    lines: list[str],
    width: int = 1240,
    height: int = 1754,
    font_size: int = 28,
) -> Image.Image:
    img = Image.new("RGB", (width, height), color=(252, 252, 250))
    draw = ImageDraw.Draw(img)
    title_font = _load_font(font_size + 6)
    body_font = _load_font(font_size)

    y = 70
    draw.text((70, y), title, fill=(15, 23, 42), font=title_font)
    y += 55
    draw.line([(70, y), (width - 70, y)], fill=(15, 118, 110), width=3)
    y += 40

    for line in lines:
        draw.text((70, y), line, fill=(20, 20, 20), font=body_font)
        y += int(font_size * 1.95)
    return img


def _build_lines_from_truth(truth: dict[str, float]) -> list[str]:
    return [
        f"Glucose (Fasting)       {truth['glucose']:.0f} mg/dL",
        f"HbA1c                   {truth['hba1c']:.1f} %",
        f"Total Cholesterol       {truth['cholesterol']:.0f} mg/dL",
        f"HDL Cholesterol         {truth['hdl']:.0f} mg/dL",
        f"LDL Cholesterol         {truth['ldl']:.0f} mg/dL",
        f"Triglycerides           {truth['triglycerides']:.0f} mg/dL",
        f"S. Creatinine           {truth['serum_creatinine']:.1f} mg/dL",
        f"Blood Urea              {truth['blood_urea']:.0f} mg/dL",
        f"Serum Sodium            {truth['sodium']:.0f} mEq/L",
        f"Serum Potassium         {truth['potassium']:.1f} mEq/L",
        f"Hemoglobin              {truth['hemoglobin']:.1f} g/dL",
        f"SGPT (ALT)              {truth['sgpt']:.0f} U/L",
        f"SGOT (AST)              {truth['sgot']:.0f} U/L",
        f"Total Bilirubin         {truth['total_bilirubin']:.1f} mg/dL",
        f"Direct Bilirubin        {truth['direct_bilirubin']:.1f} mg/dL",
        f"Alkaline Phosphatase    {truth['alkaline_phosphatase']:.0f} U/L",
        f"Total Protein           {truth['total_proteins']:.1f} g/dL",
        f"Serum Albumin           {truth['albumin']:.1f} g/dL",
        f"Blood Pressure          {truth['resting_bp']:.0f}/{truth['blood_pressure']:.0f} mmHg",
    ]


def _create_scanned_pdf(out_path: Path) -> None:
    lines = _build_lines_from_truth(GROUND_TRUTH["sample_3_scanned_pdf.pdf"])
    img = _render_report_image(
        "SYNTHETIC DIAGNOSTIC LAB REPORT (SCANNED PDF)",
        lines,
    )
    img.save(out_path, "PDF", resolution=150.0)


def _create_rotated_png(out_path: Path) -> None:
    lines = _build_lines_from_truth(GROUND_TRUTH["sample_4_rotated_scan.png"])
    img = _render_report_image(
        "SYNTHETIC LAB REPORT (ROTATED SCAN)",
        lines,
    )
    arr = np.array(img)
    # Add subtle scanner grain and rotate by 3.5 degrees
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 4, arr.shape).astype(np.int16)
    noisy = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    h, w = noisy.shape[:2]
    mat = cv2.getRotationMatrix2D((w / 2, h / 2), 3.5, 1.0)
    rotated = cv2.warpAffine(
        noisy,
        mat,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(248, 248, 245),
    )
    cv2.imwrite(str(out_path), cv2.cvtColor(rotated, cv2.COLOR_RGB2BGR))


def _create_low_quality_jpg(out_path: Path) -> None:
    lines = _build_lines_from_truth(GROUND_TRUTH["sample_5_low_quality.jpg"])
    img = _render_report_image(
        "SYNTHETIC LAB REPORT (LOW QUALITY SCAN)",
        lines,
    )
    # Downscale slightly, apply slight Gaussian blur + uneven shading, save at JPEG quality 55
    small = img.resize((880, 1245), Image.Resampling.BILINEAR)
    blurred = small.filter(ImageFilter.GaussianBlur(radius=0.6))
    arr = np.array(blurred).astype(np.float32)
    # Subtle lighting gradient across page
    grad = np.linspace(0.90, 1.0, arr.shape[1], dtype=np.float32)[None, :, None]
    arr = np.clip(arr * grad, 0, 255).astype(np.uint8)
    Image.fromarray(arr).save(out_path, "JPEG", quality=55)


def generate_all() -> None:
    """Create all 5 synthetic sample reports and ground_truth.json."""
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    _create_table_pdf(SAMPLE_DIR / "sample_1_table_report.pdf")
    _create_plain_list_pdf(SAMPLE_DIR / "sample_2_plain_list.pdf")
    _create_scanned_pdf(SAMPLE_DIR / "sample_3_scanned_pdf.pdf")
    _create_rotated_png(SAMPLE_DIR / "sample_4_rotated_scan.png")
    _create_low_quality_jpg(SAMPLE_DIR / "sample_5_low_quality.jpg")

    truth_path = SAMPLE_DIR / "ground_truth.json"
    truth_path.write_text(json.dumps(GROUND_TRUTH, indent=2), encoding="utf-8")
    print(f"Generated 5 synthetic sample reports + ground_truth.json in {SAMPLE_DIR}")


if __name__ == "__main__":
    generate_all()
