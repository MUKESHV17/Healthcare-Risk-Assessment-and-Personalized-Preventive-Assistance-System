"""Generate a concise, black-and-white, tabular PDF analyzing the 5 MedRisk AI base papers.

Creates:
    docs/research_papers/MedRisk_AI_Research_Papers_Analysis.pdf

Design:
    - Standard Portrait A4, pure black-and-white (zero colored fills or banners)
    - Clean academic horizontal-rule tables (booktabs style)
    - Short, plain-English, easy-to-scan bulleted/tabular points for each paper
    - Includes all key citations, datasets, metrics, limitations, comparison, and research gaps
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    CondPageBreak,
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PDF = (
    REPO_ROOT
    / "docs"
    / "research_papers"
    / "MedRisk_AI_Research_Papers_Analysis.pdf"
)

# Strictly black-and-white / neutral grayscale palette
INK_BLACK = colors.HexColor("#111111")
INK_MUTED = colors.HexColor("#555555")
RULE_DARK = colors.HexColor("#111111")
RULE_LIGHT = colors.HexColor("#CCCCCC")


def build_styles() -> dict[str, ParagraphStyle]:
    """Create crisp monochrome styles optimized for quick reading."""
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleBW",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=18.5,
            textColor=INK_BLACK,
            alignment=TA_LEFT,
            spaceAfter=2,
        ),
        "subtitle": ParagraphStyle(
            "SubtitleBW",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=12.5,
            textColor=INK_MUTED,
            alignment=TA_LEFT,
            spaceAfter=6,
        ),
        "h1": ParagraphStyle(
            "H1BW",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=11.2,
            leading=14.5,
            textColor=INK_BLACK,
            spaceBefore=9,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2BW",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10.0,
            leading=13.0,
            textColor=INK_BLACK,
            spaceBefore=7,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "intro": ParagraphStyle(
            "IntroBW",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.8,
            leading=12.2,
            textColor=INK_BLACK,
            spaceAfter=5,
        ),
        "caption": ParagraphStyle(
            "CaptionBW",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.4,
            leading=11.0,
            textColor=INK_BLACK,
            spaceBefore=4,
            spaceAfter=2,
            keepWithNext=True,
        ),
        "th": ParagraphStyle(
            "ThLeft",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.0,
            leading=10.2,
            textColor=INK_BLACK,
            alignment=TA_LEFT,
        ),
        "th_center": ParagraphStyle(
            "ThCenter",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.0,
            leading=10.2,
            textColor=INK_BLACK,
            alignment=TA_CENTER,
        ),
        "th_right": ParagraphStyle(
            "ThRight",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.0,
            leading=10.2,
            textColor=INK_BLACK,
            alignment=TA_RIGHT,
        ),
        "td": ParagraphStyle(
            "TdLeft",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.1,
            leading=10.6,
            textColor=INK_BLACK,
            alignment=TA_LEFT,
        ),
        "td_bold": ParagraphStyle(
            "TdBold",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.1,
            leading=10.6,
            textColor=INK_BLACK,
            alignment=TA_LEFT,
        ),
        "td_center": ParagraphStyle(
            "TdCenter",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.1,
            leading=10.6,
            textColor=INK_BLACK,
            alignment=TA_CENTER,
        ),
        "td_right": ParagraphStyle(
            "TdRight",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.1,
            leading=10.6,
            textColor=INK_BLACK,
            alignment=TA_RIGHT,
        ),
        "note": ParagraphStyle(
            "NoteBW",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=7.6,
            leading=10.2,
            textColor=INK_MUTED,
            spaceBefore=2,
            spaceAfter=5,
        ),
    }


def p(text: str, style: ParagraphStyle) -> Paragraph:
    """Wrap text in a ReportLab Paragraph."""
    return Paragraph(text, style)


def bw_table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float],
    styles: dict[str, ParagraphStyle],
    alignments: Sequence[str] | None = None,
    bold_first_col: bool = True,
    pad_v: float = 3.5,
) -> Table:
    """Build a clean black-and-white horizontal-rule table with zero colored fills."""
    n_cols = len(headers)
    if alignments is None:
        alignments = ["L"] * n_cols

    def h_style(a: str) -> ParagraphStyle:
        if a == "C":
            return styles["th_center"]
        if a == "R":
            return styles["th_right"]
        return styles["th"]

    def c_style(idx: int, a: str) -> ParagraphStyle:
        if idx == 0 and bold_first_col and a == "L":
            return styles["td_bold"]
        if a == "C":
            return styles["td_center"]
        if a == "R":
            return styles["td_right"]
        return styles["td"]

    data: list[list[Paragraph]] = [
        [p(h, h_style(alignments[i])) for i, h in enumerate(headers)]
    ]
    for row in rows:
        data.append([p(cell, c_style(i, alignments[i])) for i, cell in enumerate(row)])

    tbl = Table(data, colWidths=list(col_widths), repeatRows=1)
    cmds: list[tuple] = [
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, RULE_DARK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, RULE_DARK),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, RULE_DARK),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    if len(data) > 2:
        cmds.append(("LINEBELOW", (0, 1), (-1, -2), 0.35, RULE_LIGHT))
    tbl.setStyle(TableStyle(cmds))
    return tbl


def draw_chrome(canvas, doc) -> None:
    """Draw simple black-and-white page header (pages 2+) and footer."""
    canvas.saveState()
    page_w, page_h = doc.pagesize

    if doc.page > 1:
        canvas.setStrokeColor(RULE_LIGHT)
        canvas.setLineWidth(0.5)
        canvas.line(doc.leftMargin, page_h - 12 * mm, page_w - doc.rightMargin, page_h - 12 * mm)
        canvas.setFont("Helvetica", 7.8)
        canvas.setFillColor(INK_MUTED)
        canvas.drawString(doc.leftMargin, page_h - 10 * mm, "MedRisk AI — Base Research Papers Summary")
        canvas.drawRightString(page_w - doc.rightMargin, page_h - 10 * mm, "Literature Reference")

    canvas.setStrokeColor(RULE_LIGHT)
    canvas.setLineWidth(0.5)
    canvas.line(doc.leftMargin, 12 * mm, page_w - doc.rightMargin, 12 * mm)
    canvas.setFont("Helvetica-Oblique", 7.6)
    canvas.setFillColor(INK_MUTED)
    canvas.drawString(
        doc.leftMargin,
        8 * mm,
        "Note: MedRisk AI is a preventive screening aid, not a diagnosis. Metrics reflect published values from each paper.",
    )
    canvas.setFont("Helvetica-Bold", 7.8)
    canvas.setFillColor(INK_BLACK)
    canvas.drawRightString(page_w - doc.rightMargin, 8 * mm, f"Page {doc.page}")
    canvas.restoreState()


def add_paper_block(
    story: list,
    styles: dict[str, ParagraphStyle],
    usable_width: float,
    title: str,
    summary_rows: list[tuple[str, str]],
    results_caption: str,
    results_headers: list[str],
    results_rows: list[list[str]],
    results_widths: list[float],
    results_alignments: list[str],
    footnote: str | None = None,
) -> None:
    """Render one paper cleanly as a short key-point summary table + results table."""
    story.append(CondPageBreak(230))
    story.append(p(title, styles["h2"]))

    summary_table_rows = [[k, v] for k, v in summary_rows]
    story.append(
        bw_table(
            headers=["Aspect", "Key Points"],
            rows=summary_table_rows,
            col_widths=[92, usable_width - 92],
            styles=styles,
            alignments=["L", "L"],
            bold_first_col=True,
            pad_v=3.2,
        )
    )

    story.append(p(results_caption, styles["caption"]))
    story.append(
        bw_table(
            headers=results_headers,
            rows=results_rows,
            col_widths=results_widths,
            styles=styles,
            alignments=results_alignments,
            bold_first_col=True,
            pad_v=3.0,
        )
    )
    if footnote:
        story.append(p(footnote, styles["note"]))
    else:
        story.append(Spacer(1, 6))


def generate_pdf() -> Path:
    """Build and write the concise black-and-white tabular research PDF."""
    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    pagesize = A4
    margin = 16 * mm
    usable_width = pagesize[0] - 2 * margin  # ~504.6 pt

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=pagesize,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="MedRisk AI - Base Research Papers Summary",
        author="MedRisk AI Project",
    )
    styles = build_styles()
    story: list = []

    # -------------------------------------------------------------------------
    # PAGE 1: TITLE + OVERVIEW + MEDRISK AI BASELINE
    # -------------------------------------------------------------------------
    story.append(p("MedRisk AI — Base Research Papers Summary", styles["title"]))
    story.append(
        p(
            "Simple, concise tabular overview of 5 peer-reviewed papers (2024–2025), baseline models, "
            "comparison, and research gaps.",
            styles["subtitle"],
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.0, color=RULE_DARK, spaceAfter=6))

    story.append(p("1. Studied Base Papers (Overview)", styles["h1"]))
    t1_widths = [24, 96, 152, 138, usable_width - (24 + 96 + 152 + 138)]
    story.append(
        bw_table(
            headers=["ID", "Authors & Year", "Paper Title", "Journal & DOI", "Focus Area"],
            rows=[
                [
                    "P1",
                    "Bhaduaria, Javid, & Khara (2025)",
                    "Advanced Heart Attack Risk Prediction Using Stacked Hybrid ML",
                    "J. Mobile Multimedia 21(3&amp;4)<br/>DOI: 10.13052/jmm1550-4646.21343",
                    "Heart Attack Risk",
                ],
                [
                    "P2",
                    "Cleymans et al. (2025)",
                    "Analyzing Random Forest's Predictive Capability for Type 1 Diabetes Progression",
                    "IEEE Open J. Instrum. Meas. 4<br/>DOI: 10.1109/OJIM.2025.3551837",
                    "Type 1 Diabetes Progression",
                ],
                [
                    "P3",
                    "Ghosh, Widatalla, & Khandoker (2025)",
                    "ML Framework for Early Detection of CKD Stages Using Optimized eGFR",
                    "IEEE Access 13, pp. 78057–78072<br/>DOI: 10.1109/ACCESS.2025.3565549",
                    "Kidney Disease (CKD 1–5)",
                ],
                [
                    "P4",
                    "El-Sofany (2024)",
                    "Predicting Heart Diseases Using ML and Different Classification Techniques",
                    "IEEE Access 12, pp. 106146–106160<br/>DOI: 10.1109/ACCESS.2024.3437181",
                    "Heart Disease + App",
                ],
                [
                    "P5",
                    "Nazirun et al. (2024)",
                    "Prediction Models for Type 2 Diabetes Progression: A Systematic Review",
                    "IEEE Access 12, pp. 161595–161619<br/>DOI: 10.1109/ACCESS.2024.3432118",
                    "Type 2 Diabetes (Review)",
                ],
            ],
            col_widths=t1_widths,
            styles=styles,
            alignments=["C", "L", "L", "L", "L"],
            bold_first_col=False,
        )
    )
    story.append(Spacer(1, 6))

    story.append(p("2. MedRisk AI Reference Models (Routine Lab Inputs Only)", styles["h1"]))
    story.append(
        p(
            "All MedRisk AI models use an 80/20 split before preprocessing, in-fold scaling/SMOTE (5-fold CV), "
            "and Platt probability calibration so Low (&lt;33%), Moderate (33–66%), and High (&gt;66%) risk scores stay reliable.",
            styles["intro"],
        )
    )
    t2_widths = [54, 78, 76, 34, 34, 34, 32, 46, usable_width - (54 + 78 + 76 + 34 + 34 + 34 + 32 + 46)]
    story.append(
        bw_table(
            headers=["Disease", "Dataset (Rows / Pos%)", "Selected Model", "Acc.", "Prec.", "Rec.", "F1", "ROC-AUC", "Key Routine Inputs"],
            rows=[
                ["Diabetes", "Pima Indians (768 / 34.9%)", "XGBoost (calibrated)", "0.786", "0.698", "0.685", "0.692", "0.831", "Glucose, BMI, BP, age (no skinfold)"],
                ["Heart", "UCI Cleveland (303 / 45.9%)", "Logistic Regression", "0.836", "0.846", "0.786", "0.815", "0.914", "Routine labs (drops ca/thal/oldpeak/slope)"],
                ["Kidney", "UCI CKD (400 / 62.5%)", "XGBoost (calibrated)", "0.938", "0.979", "0.920", "0.949", "0.991", "Creatinine, urea, salts, Hb + in-fold SMOTE"],
                ["Liver", "ILPD Liver (583 / 71.4%)", "Random Forest", "0.709", "0.721", "0.964", "0.825", "0.818", "Standard liver panel (96.4% recall)"],
            ],
            col_widths=t2_widths,
            styles=styles,
            alignments=["L", "L", "L", "R", "R", "R", "R", "R", "L"],
            bold_first_col=True,
        )
    )

    # -------------------------------------------------------------------------
    # SECTION 3: INDIVIDUAL PAPER TABLES (SHORT, CLEAR POINTS)
    # -------------------------------------------------------------------------
    story.append(CondPageBreak(260))
    story.append(p("3. Individual Base Paper Summaries", styles["h1"]))

    # Paper 1
    add_paper_block(
        story,
        styles,
        usable_width,
        title="Paper 1: Heart Attack Risk Prediction Using Stacked Hybrid ML (Bhaduaria et al., 2025)",
        summary_rows=[
            ("Citation", "Bhaduaria, Javid, & Khara, <i>J. Mobile Multimedia</i>, Vol. 21(3&amp;4), pp. 393–406, 2025. DOI: 10.13052/jmm1550-4646.21343."),
            ("Goal", "Check if combining models (Stacking and Voting) predicts heart attack risk better than single ML models."),
            ("Data Used", "Kaggle Heart dataset (11 features, ages 28–77): BP, cholesterol, fasting sugar, max heart rate, chest pain, plus ECG stress tests (ST_Slope, Oldpeak, RestingECG)."),
            ("Method", "StandardScaler, 80/20 split, 5-fold CV. Tested Stacking (RF -> XGBoost), Voting hybrids, RF, SVM, KNN, LR, GNB, and Decision Tree."),
            ("Main Result", "Stacking (RF + XGBoost) performed best: <b>89.13% Accuracy</b>, <b>0.89 F1</b>, <b>0.95 ROC-AUC</b> (0.92 precision / 0.89 recall on positive cases)."),
            ("Limitations", "1) Needs ECG stress tests missing in basic blood reports. 2) Raw BP contains 0s if uncleaned. 3) No SHAP explanations or calibration. 4) Single dataset."),
            ("For MedRisk AI", "Confirms RF/XGBoost/LR benchmarking and 80/20 + 5-fold CV; shows why MedRisk AI drops ECG stress tests to work from routine labs (0.914 AUC)."),
        ],
        results_caption="Paper 1 Results Summary:",
        results_headers=["Model", "Accuracy", "Precision (0 / 1)", "Recall (0 / 1)", "F1 (0 / 1)", "ROC-AUC"],
        results_rows=[
            ["Stacking Hybrid (RF + XGBoost)", "89.13%", "0.85 / 0.92", "0.90 / 0.89", "0.87 / 0.90", "0.95"],
            ["Voting Hybrid (GB + RF + SVM)", "88.59%", "0.85 / 0.91", "0.88 / 0.89", "0.87 / 0.90", "0.95"],
            ["Random Forest (RF)", "88.04%", "—", "—", "—", "0.95"],
            ["Support Vector Machine (SVM)", "86.96%", "—", "—", "—", "0.95"],
            ["KNN / LR / GNB / Decision Tree", "84.78% to 79.35%", "—", "—", "—", "0.93 to 0.80"],
        ],
        results_widths=[148, 72, 74, 68, 68, usable_width - (148 + 72 + 74 + 68 + 68)],
        results_alignments=["L", "R", "C", "C", "C", "R"],
        footnote="Dash (—) means class-wise metrics were not reported in the original summary table.",
    )

    # Paper 2
    add_paper_block(
        story,
        styles,
        usable_width,
        title="Paper 2: Random Forest for Type 1 Diabetes Progression (Cleymans et al., 2025)",
        summary_rows=[
            ("Citation", "Cleymans et al., <i>IEEE Open J. Instrum. Meas.</i>, Vol. 4, Art. 1000211, 2025. DOI: 10.1109/OJIM.2025.3551837."),
            ("Goal", "Compare Random Survival Forests (RSF) vs. Cox models to predict Type 1 Diabetes (T1D) progression and gene-immune interactions."),
            ("Data Used", "Belgian Diabetes Registry (relatives &lt;40 yrs): Model 1 (early autoantibodies, n=218) and Model 2 (to clinical T1D, n=228). Uses HLA genes, SNPs, and autoantibodies."),
            ("Method", "RSF (150k / 50k trees) vs. Cox PH, plus 3-year (n=176) and 9-year (n=124) binary RF. Checked variable importance (VIMP &amp; Joint-VIMP)."),
            ("Main Result", "Model 1 RSF Error Rate <b>0.189</b> edged Cox (0.192); Model 2 Cox (0.322) edged RSF (0.348). 3-yr RF Acc <b>0.716</b>, 9-yr Acc <b>0.782</b>. Found validated gene-antibody pairs."),
            ("Limitations", "1) Gives relative risk, not exact onset date. 2) No glucose/insulin trends. 3) Small single-registry cohort. 4) Requires costly genetic &amp; antibody tests."),
            ("For MedRisk AI", "Defines clear boundary: autoimmune T1D needs genetic tests, while MedRisk AI targets routine metabolic/T2D screening with multi-visit trend tracking."),
        ],
        results_caption="Paper 2 Survival &amp; Horizon Results:",
        results_headers=["Task / Cohort", "RF In-Bag ER", "RF OOB ER", "Cox PH ER", "Binary RF Acc.", "Top Validated Interactions (p &lt; 0.05)"],
        results_rows=[
            ["M1: Pre-Stage 1 -> Stage 1 (n=218)", "0.017", "0.189", "0.192", "3-yr: 0.716", "DQ2/DQ8*CTLA4; ERBB3*(IAA/GADA); Age*GSDM"],
            ["M2: Stage 1 -> Stage 3 T1D (n=228)", "0.062", "0.348", "0.322", "9-yr: 0.782", "CLEC16*CENPW; GSDM*IL21; IFIH1*RGS1"],
        ],
        results_widths=[125, 50, 48, 48, 62, usable_width - (125 + 50 + 48 + 48 + 62)],
        results_alignments=["L", "R", "R", "R", "L", "L"],
        footnote="ER = 1 - Harrell's C-index (lower ER = better survival ranking). OOB = out-of-bag error.",
    )

    # Paper 3
    add_paper_block(
        story,
        styles,
        usable_width,
        title="Paper 3: Early CKD Stage Detection Using Optimized eGFR &amp; SHAP (Ghosh et al., 2025)",
        summary_rows=[
            ("Citation", "Ghosh, Widatalla, &amp; Khandoker, <i>IEEE Access</i>, Vol. 13, pp. 78057–78072, 2025. DOI: 10.1109/ACCESS.2025.3565549."),
            ("Goal", "Estimate kidney filtration rate (eGFR) accurately and classify CKD Stages 1–5 without data leakage, using SHAP for clear explanations."),
            ("Data Used", "UK Biobank CKD cohort (N=15,811, ages 40–69). 10 low-overlap features (VIF &lt; 10): Age, Sex, BMI, Creatinine, Cystatin C, HbA1c, CRP, Albumin, SBP, DBP."),
            ("Method", "Regression: Grey Wolf Optimizer-tuned SVR (SVR-GWO). Staging: 70/30 split, scaling + SMOTE strictly <i>inside</i> 5-fold CV training folds, XGBoost/RF/DT/SVM + SHAP."),
            ("Main Result", "SVR-GWO cut eGFR RMSE by <b>37.3%</b> (3.03 -> <b>1.90</b>, <b>R² 0.99</b>). XGBoost hit <b>97.76% Accuracy</b> and <b>97.64% Recall</b>. Top SHAP drivers: Cystatin C &amp; Creatinine."),
            ("Limitations", "1) Cystatin C is rare in routine Indian lab panels. 2) Stage labels came from equations, not measured GFR. 3) UK age 40–69 bias."),
            ("For MedRisk AI", "Strongest blueprint for MedRisk AI: strict zero-leakage in-fold SMOTE inside 5-fold CV + XGBoost + SHAP (MedRisk AI Kidney ROC-AUC <b>0.991</b>)."),
        ],
        results_caption="Paper 3 Regression &amp; CKD Staging Results:",
        results_headers=["Task / Model", "Key Metric 1", "Key Metric 2", "Key Metric 3", "Key Metric 4", "Notes"],
        results_rows=[
            ["eGFR: Baseline SVR", "RMSE: 3.03", "MAPE: 2.97%", "R²: 0.97", "WIA: —", "Standard SVR before tuning"],
            ["eGFR: SVR-GWO", "RMSE: 1.90 (-37%)", "MAPE: 1.86%", "R²: 0.99", "WIA: 0.99", "GWO-tuned RBF kernel"],
            ["Stages 1–5: XGBoost", "Acc: 97.76%", "Prec: 97.68%", "Rec: 97.64%", "F1: 97.45%", "In-fold SMOTE (zero leakage)"],
            ["Stages 1–5: RF / DT / SVM", "Acc: 96.2% / 95.2% / 93.7%", "—", "—", "F1: 96.1 / 95.1 / 93.7%", "Compared under same CV"],
        ],
        results_widths=[115, 92, 64, 62, 74, usable_width - (115 + 92 + 64 + 62 + 74)],
        results_alignments=["L", "L", "L", "L", "L", "L"],
    )

    # Paper 4
    add_paper_block(
        story,
        styles,
        usable_width,
        title="Paper 4: Heart Disease Prediction Using ML, SMOTE &amp; SHAP (El-Sofany, 2024)",
        summary_rows=[
            ("Citation", "El-Sofany, <i>IEEE Access</i>, Vol. 12, pp. 106146–106160, 2024. DOI: 10.1109/ACCESS.2024.3437181."),
            ("Goal", "Test 10 ML models with SMOTE and feature selection on heart datasets, explain results with SHAP, and deploy a mobile app prototype."),
            ("Data Used", "N=503 records (45.9% positive): UCI Cleveland (303) + Egyptian hospital cohort (200). Tested 13 features (SF-1), 10 features (SF-2), and 9 features (SF-3)."),
            ("Method", "StandardScaler, 75/25 split, SMOTE balancing, 10 classifiers (XGBoost, RF, Bagging, SVM, LR, etc.), ANOVA/Chi2/MI selection, SHAP, Android/PHP app."),
            ("Main Result", "XGBoost + SMOTE on SF-2 (10 features) scored <b>97.57% Accuracy</b>, <b>96.61% Sensitivity</b>, <b>95.00% Precision</b>, <b>0.98 AUC</b>. Top SHAP: ca, thal, cp, oldpeak."),
            ("Limitations", "1) Top features (ca fluoroscopy, thal scan, oldpeak) require hospital heart tests. 2) App gives alarming diagnostic wording. 3) No probability calibration."),
            ("For MedRisk AI", "Uses the same UCI Cleveland data; explains why MedRisk AI drops invasive ca/thal/oldpeak/slope and enforces safe non-diagnostic screening wording."),
        ],
        results_caption="Paper 4 Classification Results Summary:",
        results_headers=["Model", "Features", "Accuracy", "Sensitivity", "Specificity", "Precision", "F1-Score", "AUC"],
        results_rows=[
            ["XGBoost + SMOTE", "SF-2 (10)", "97.57%", "96.61%", "90.48%", "95.00%", "92.68%", "0.98"],
            ["Random Forest", "SF-1/2/3", "93.07%", "94.92%", "90.48%", "—", "91.57%", "—"],
            ["Bagging / SVM", "SF-2 / All", "92.08% / 89.11%", "—", "—", "—", "—", "—"],
            ["Logistic Regression", "SF-3 / SF-1,2", "88.12% / 86.14%", "—", "—", "—", "—", "—"],
        ],
        results_widths=[108, 60, 68, 52, 52, 48, 48, usable_width - (108 + 60 + 68 + 52 + 52 + 48 + 48)],
        results_alignments=["L", "L", "R", "R", "R", "R", "R", "R"],
    )

    # Paper 5
    add_paper_block(
        story,
        styles,
        usable_width,
        title="Paper 5: Type 2 Diabetes Progression Models — Systematic Review (Nazirun et al., 2024)",
        summary_rows=[
            ("Citation", "Nazirun et al., <i>IEEE Access</i>, Vol. 12, pp. 161595–161619, 2024. DOI: 10.1109/ACCESS.2024.3432118."),
            ("Goal", "Review Type 2 Diabetes prediction papers (2018–2022) to audit popular algorithms, datasets, preprocessing gaps, and metrics."),
            ("Data Used", "Screened 1,379 records down to <b>40 primary studies</b> across <b>41 datasets</b> (22 EHR, 7 RCT, 7 repositories incl. 5 Pima Indians, 3 clinical, 2 survey)."),
            ("Method", "PRISMA/Kitchenham systematic review tracking model types, preprocessing rigor, and 126 evaluation metric occurrences."),
            ("Main Result", "<b>72% ML</b> (RF 52.5%, SVM 40%, LR &amp; XGBoost 27.5%). Missing values handled in only 52.5%, scaling in 32.5%, imbalance in 22.5%. Calibration used in only <b>~0.8%</b> each."),
            ("Limitations", "Flags small non-diverse datasets (like Pima), weak external validation, black-box models, and neglected probability calibration."),
            ("For MedRisk AI", "Directly justifies MedRisk AI's LR/RF/XGBoost comparison, <b>5-fold Platt calibration</b> (fixing the ~0.8% gap), recall-weighted selection, and plain-language SHAP."),
        ],
        results_caption="Paper 5 Literature Audit (40 Studies, 126 Metric Uses):",
        results_headers=["Audit Area", "Finding 1", "Finding 2", "Finding 3", "Major Gap Found"],
        results_rows=[
            ["Model Types (n=40)", "ML: 72% (29/40)", "Math/Stat: 15% (6/40)", "Deep Learning: 13% (5/40)", "No multi-disease screening"],
            ["Top Algorithms", "Random Forest: 52.5%", "SVM: 40.0%", "LR &amp; XGBoost: 27.5% each", "DT 20%, GBM/AdaBoost 12.5%"],
            ["Preprocessing", "Missing data: 52.5%", "Train/test split: 37.5%", "Scaling 32.5%, FeatSel 25%", "Imbalance 22.5%, VIF 5%"],
            ["Metrics (126 uses)", "Accuracy: 26", "AUC-ROC: 20", "Sensitivity 19, Specificity 14", "Calibration (MCE/Brier): ~0.8%"],
        ],
        results_widths=[88, 92, 92, 108, usable_width - (88 + 92 + 92 + 108)],
        results_alignments=["L", "L", "L", "L", "L"],
    )

    # -------------------------------------------------------------------------
    # SECTION 4: COMPACT MASTER COMPARISON & RESEARCH GAPS
    # -------------------------------------------------------------------------
    story.append(CondPageBreak(200))
    story.append(p("4. Side-by-Side Comparison: Base Papers vs. MedRisk AI", styles["h1"]))
    comp_widths = [76, 84, 96, 118, usable_width - (76 + 84 + 96 + 118)]
    story.append(
        bw_table(
            headers=["Study / System", "Scope & Dataset", "Best Method & Score", "Explainability & Calibration", "Main Limitation"],
            rows=[
                ["P1: Bhaduaria (2025)", "Heart; Kaggle (11 feat.)", "Stacking (RF+XGB): 89.1% Acc, 0.95 AUC", "Heatmap only; no calibration", "Needs ECG stress tests; raw BP=0"],
                ["P2: Cleymans (2025)", "T1D; Belgian Reg. (218/228)", "RSF ER 0.189; 9-yr RF Acc 0.782", "VIMP/Joint-VIMP; no calibration", "Needs HLA/SNP/AAb; no onset date"],
                ["P3: Ghosh (2025)", "CKD 1–5; UK Biobank (15,811)", "SVR-GWO R² 0.99; XGB 97.8% Acc", "Global + local SHAP; no calibration", "Needs Cystatin C; UK 40–69 bias"],
                ["P4: El-Sofany (2024)", "Heart; UCI+Egypt (503)", "XGB+SMOTE: 97.6% Acc, 0.98 AUC", "Global SHAP; no calibration", "Invasive ca/thal; diagnostic UI text"],
                ["P5: Nazirun (2024)", "T2D SLR (40 studies)", "72% ML (RF 52.5%, LR/XGB 27.5%)", "Flags opacity & ~0.8% calib. gap", "Small datasets, weak validation"],
                ["MedRisk AI", "4 Diseases (Pima, UCI, ILPD)", "AUC: 0.831 D, 0.914 H, 0.991 K, 0.818 L", "Plain SHAP (EN/TA) + Platt calib.", "Small public datasets; screening only"],
            ],
            col_widths=comp_widths,
            styles=styles,
            alignments=["L", "L", "L", "L", "L"],
            bold_first_col=True,
            pad_v=3.2,
        )
    )
    story.append(Spacer(1, 8))

    story.append(CondPageBreak(200))
    story.append(p("5. Research Gaps Identified &amp; How MedRisk AI Solves Them", styles["h1"]))
    gap_widths = [86, 128, 166, usable_width - (86 + 128 + 166)]
    story.append(
        bw_table(
            headers=["Research Gap", "Problem in Base Papers", "How MedRisk AI Solves It", "Future Scope"],
            rows=[
                [
                    "1. Hospital-Only Tests",
                    "P1–P4 rely on ECG stress tests, fluoroscopy (ca), thal scans, HLA genes, or Cystatin C.",
                    "Trained strictly on routine blood/urine labs + OCR report reading with manual verification.",
                    "Optional Cystatin C / ECG upload support",
                ],
                [
                    "2. Uncalibrated Risk Scores",
                    "P5 found calibration in only ~0.8% of metrics; P1, P3, P4 report uncalibrated scores.",
                    "Applies 5-fold Platt calibration so Low (&lt;33%), Moderate (33–66%), High (&gt;66%) bands match true risk.",
                    "Reliability plots on hospital cohorts",
                ],
                [
                    "3. Hard-to-Read Black Boxes",
                    "P1 uses heatmaps; P3/P4 SHAP plots are technical for everyday patients.",
                    "Translates SHAP into plain-language 'Why' summaries + medical tooltips (English &amp; Tamil) + PDF.",
                    "Clinician check of Tamil terms",
                ],
                [
                    "4. Data Leakage Risk",
                    "P5 notes inconsistent missing/scaling/SMOTE steps; P1 notes raw BP=0.",
                    "Splits 80/20 first, then runs imputation, scaling, and SMOTE strictly inside 5-fold CV.",
                    "Use un-imputed multi-center CKD data",
                ],
                [
                    "5. Single-Disease Silos",
                    "Each study covers only 1 disease with static one-time predictions.",
                    "Unifies 4 diseases + multi-visit trend charts, visit comparisons, and a What-If simulator.",
                    "Add stroke/obesity &amp; time forecasts",
                ],
                [
                    "6. Diagnostic Framing &amp; No Next Steps",
                    "P4 warns 'serious heart problem'; most stop at a label without lifestyle guidance.",
                    "Enforces 'screening aid, not a diagnosis' + ICMR-NIN/WHO/ADA/AHA/KDIGO plans + hospital map.",
                    "Clinical trials &amp; ABDM integration",
                ],
            ],
            col_widths=gap_widths,
            styles=styles,
            alignments=["L", "L", "L", "L"],
            bold_first_col=True,
            pad_v=3.2,
        )
    )

    doc.build(story, onFirstPage=draw_chrome, onLaterPages=draw_chrome)
    return OUTPUT_PDF


if __name__ == "__main__":
    out = generate_pdf()
    print(f"Generated: {out} ({out.stat().st_size:,} bytes)")
