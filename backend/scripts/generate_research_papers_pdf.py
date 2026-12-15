"""Generate a structured, tabular PDF report analyzing the 5 MedRisk AI base papers.

Creates:
    docs/research_papers/MedRisk_AI_Research_Papers_Analysis.pdf

Contains:
    - Overview & MedRisk AI baseline reference metrics
    - Separate structured tabular analysis + results sub-table for each of the 5 papers
    - Master side-by-side comparative matrix (all 5 papers + MedRisk AI)
    - Consolidated research gaps & MedRisk AI resolution matrix
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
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

# MedRisk AI cohesive palette
TEAL_DARK = colors.HexColor("#0F766E")
TEAL_MED = colors.HexColor("#0D9488")
TEAL_SOFT = colors.HexColor("#CCFBF1")
TEAL_TINT = colors.HexColor("#F0FDFA")
SLATE_DARK = colors.HexColor("#0F172A")
SLATE_BODY = colors.HexColor("#1E293B")
SLATE_MUTED = colors.HexColor("#475569")
SLATE_BORDER = colors.HexColor("#CBD5E1")
ROW_ALT = colors.HexColor("#F8FAFC")
AMBER_SOFT = colors.HexColor("#FEF3C7")
AMBER_BORDER = colors.HexColor("#D97706")


def build_styles() -> dict[str, ParagraphStyle]:
    """Create reusable ReportLab paragraph styles."""
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "MRTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=24,
            textColor=colors.white,
            alignment=TA_LEFT,
            spaceAfter=3,
        ),
        "subtitle": ParagraphStyle(
            "MRSubtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=13,
            textColor=TEAL_SOFT,
            alignment=TA_LEFT,
        ),
        "h1": ParagraphStyle(
            "MRH1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=13.5,
            leading=17,
            textColor=TEAL_DARK,
            spaceBefore=4,
            spaceAfter=4,
        ),
        "h2": ParagraphStyle(
            "MRH2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=13.5,
            textColor=SLATE_DARK,
            spaceBefore=6,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "MRBody",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11.5,
            textColor=SLATE_BODY,
            alignment=TA_LEFT,
        ),
        "th": ParagraphStyle(
            "MRTh",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10.5,
            textColor=colors.white,
            alignment=TA_LEFT,
        ),
        "th_center": ParagraphStyle(
            "MRThCenter",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10.5,
            textColor=colors.white,
            alignment=TA_CENTER,
        ),
        "td_key": ParagraphStyle(
            "MRTdKey",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10.5,
            textColor=SLATE_DARK,
            alignment=TA_LEFT,
        ),
        "td": ParagraphStyle(
            "MRTd",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=10.5,
            textColor=SLATE_BODY,
            alignment=TA_LEFT,
        ),
        "td_small": ParagraphStyle(
            "MRTdSmall",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.4,
            leading=9.6,
            textColor=SLATE_BODY,
            alignment=TA_LEFT,
        ),
        "td_center": ParagraphStyle(
            "MRTdCenter",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=10.5,
            textColor=SLATE_BODY,
            alignment=TA_CENTER,
        ),
        "note": ParagraphStyle(
            "MRNote",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=7.5,
            leading=10,
            textColor=SLATE_MUTED,
        ),
    }


def p(text: str, style: ParagraphStyle) -> Paragraph:
    """Wrap text in a Paragraph safely."""
    return Paragraph(text, style)


def styled_table(
    rows: list[list[Paragraph]],
    col_widths: list[float],
    header_bg: colors.Color = TEAL_DARK,
    alt_bg: colors.Color = ROW_ALT,
    first_col_tint: colors.Color | None = None,
    highlight_last_row: colors.Color | None = None,
    repeat_rows: int = 1,
) -> Table:
    """Build a polished grid table with consistent borders, padding, and row striping."""
    table = Table(rows, colWidths=col_widths, repeatRows=repeat_rows)
    cmds: list[tuple] = [
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, SLATE_BORDER),
        ("LINEBELOW", (0, 0), (-1, 0), 1.2, SLATE_DARK),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5.5),
    ]
    for idx in range(1, len(rows)):
        if idx % 2 == 0:
            cmds.append(("BACKGROUND", (0, idx), (-1, idx), alt_bg))
        else:
            cmds.append(("BACKGROUND", (0, idx), (-1, idx), colors.white))
    if first_col_tint is not None and len(rows) > 1:
        cmds.append(("BACKGROUND", (0, 1), (0, -1), first_col_tint))
    if highlight_last_row is not None and len(rows) > 1:
        cmds.append(("BACKGROUND", (0, -1), (-1, -1), highlight_last_row))
    table.setStyle(TableStyle(cmds))
    return table


def draw_page_chrome(canvas, doc) -> None:
    """Draw running top accent line and footer with disclaimer and page number."""
    canvas.saveState()
    page_w, page_h = doc.pagesize

    # Subtle top bar on pages after the cover banner
    if doc.page > 1:
        canvas.setStrokeColor(TEAL_MED)
        canvas.setLineWidth(1.5)
        canvas.line(doc.leftMargin, page_h - 11 * mm, page_w - doc.rightMargin, page_h - 11 * mm)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(TEAL_DARK)
        canvas.drawString(
            doc.leftMargin,
            page_h - 9.5 * mm,
            "MedRisk AI  |  Base Research Papers Analysis, Comparative Matrix & Gap Synthesis",
        )
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(SLATE_MUTED)
        canvas.drawRightString(
            page_w - doc.rightMargin,
            page_h - 9.5 * mm,
            "Literature Survey Reference",
        )

    # Footer on every page
    canvas.setStrokeColor(SLATE_BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(doc.leftMargin, 11 * mm, page_w - doc.rightMargin, 11 * mm)
    canvas.setFont("Helvetica-Oblique", 7.5)
    canvas.setFillColor(SLATE_MUTED)
    canvas.drawString(
        doc.leftMargin,
        7 * mm,
        "MedRisk AI is a screening aid, not a diagnosis. Metrics reflect published values from each cited base study.",
    )
    canvas.setFont("Helvetica-Bold", 7.5)
    canvas.setFillColor(SLATE_DARK)
    canvas.drawRightString(page_w - doc.rightMargin, 7 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_banner(styles: dict[str, ParagraphStyle], usable_width: float) -> Table:
    """Create the cover header banner."""
    banner_content = [
        [
            p("MedRisk AI — Research Base Papers Analysis", styles["title"]),
        ],
        [
            p(
                "Structured Individual Paper Tables, Quantitative Results, Comparative Matrix & Research Gap Synthesis "
                "for <i>Healthcare Risk Assessment and Personalized Preventive Assistance System</i>",
                styles["subtitle"],
            ),
        ],
    ]
    tbl = Table(banner_content, colWidths=[usable_width])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), TEAL_DARK),
                ("TOPPADDING", (0, 0), (-1, 0), 12),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
                ("TOPPADDING", (0, 1), (-1, 1), 0),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 12),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ]
        )
    )
    return tbl


def add_paper_section(
    story: list,
    styles: dict[str, ParagraphStyle],
    usable_width: float,
    heading: str,
    profile_rows: Iterable[tuple[str, str]],
    results_heading: str,
    results_headers: list[str],
    results_data: list[list[str]],
    results_widths: list[float],
    footnote: str | None = None,
) -> None:
    """Append a dedicated landscape page containing one paper's profile table and results table."""
    story.append(PageBreak())
    story.append(p(heading, styles["h1"]))

    rows: list[list[Paragraph]] = [
        [p("Analysis Dimension", styles["th"]), p("Detailed Findings from Paper", styles["th"])]
    ]
    for key, val in profile_rows:
        rows.append([p(key, styles["td_key"]), p(val, styles["td"])])

    story.append(
        styled_table(
            rows,
            col_widths=[125, usable_width - 125],
            header_bg=TEAL_DARK,
            first_col_tint=TEAL_TINT,
        )
    )
    story.append(Spacer(1, 5))
    story.append(p(results_heading, styles["h2"]))

    res_rows: list[list[Paragraph]] = [
        [p(h, styles["th"] if i == 0 else styles["th_center"]) for i, h in enumerate(results_headers)]
    ]
    for r in results_data:
        res_rows.append(
            [p(cell, styles["td_key"] if i == 0 else styles["td_center"]) for i, cell in enumerate(r)]
        )

    story.append(
        styled_table(
            res_rows,
            col_widths=results_widths,
            header_bg=SLATE_DARK,
        )
    )
    if footnote:
        story.append(Spacer(1, 3))
        story.append(p(footnote, styles["note"]))


def generate_pdf() -> Path:
    """Build and write the complete research analysis PDF."""
    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    pagesize = landscape(A4)
    left_margin = 14 * mm
    right_margin = 14 * mm
    top_margin = 15 * mm
    bottom_margin = 15 * mm
    usable_width = pagesize[0] - left_margin - right_margin  # ~762.5 pt

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=pagesize,
        leftMargin=left_margin,
        rightMargin=right_margin,
        topMargin=top_margin,
        bottomMargin=bottom_margin,
        title="MedRisk AI - Base Research Papers Analysis",
        author="MedRisk AI Project Team",
    )
    styles = build_styles()
    story: list = []

    # -------------------------------------------------------------------------
    # PAGE 1: COVER + PAPER INDEX + MEDRISK AI BASELINE
    # -------------------------------------------------------------------------
    story.append(build_banner(styles, usable_width))
    story.append(Spacer(1, 8))
    story.append(p("1. Studied Base Papers Overview", styles["h1"]))

    index_headers = ["ID", "Authors & Year", "Paper Title", "Venue", "DOI", "Disease Domain"]
    index_widths = [28, 128, 250, 130, 128, usable_width - (28 + 128 + 250 + 130 + 128)]
    index_rows_raw = [
        [
            "P1",
            "Bhaduaria, Javid, & Khara (2025)",
            "Advanced Heart Attack Risk Prediction Using Stacked Hybrid Machine Learning",
            "Journal of Mobile Multimedia, Vol. 21 (3&4), pp. 393-406",
            "10.13052/jmm1550-4646.21343",
            "Heart Attack Risk",
        ],
        [
            "P2",
            "Cleymans et al. (2025)",
            "Analyzing Random Forest's Predictive Capability for Type 1 Diabetes Progression",
            "IEEE Open J. Instrum. Meas., Vol. 4, Art. 1000211",
            "10.1109/OJIM.2025.3551837",
            "Type 1 Diabetes Progression",
        ],
        [
            "P3",
            "Ghosh, Widatalla, & Khandoker (2025)",
            "Machine Learning Framework for Early Detection of CKD Stages Using Optimized eGFR",
            "IEEE Access, Vol. 13, pp. 78057-78072",
            "10.1109/ACCESS.2025.3565549",
            "CKD Stages 1-5 & eGFR",
        ],
        [
            "P4",
            "El-Sofany (2024)",
            "Predicting Heart Diseases Using Machine Learning and Different Data Classification Techniques",
            "IEEE Access, Vol. 12, pp. 106146-106160",
            "10.1109/ACCESS.2024.3437181",
            "Heart Disease Classification",
        ],
        [
            "P5",
            "Nazirun et al. (2024)",
            "Prediction Models for Type 2 Diabetes Progression: A Systematic Review",
            "IEEE Access, Vol. 12, pp. 161595-161619",
            "10.1109/ACCESS.2024.3432118",
            "Type 2 Diabetes (SLR)",
        ],
    ]
    idx_rows = [
        [p(h, styles["th_center"] if i == 0 else styles["th"]) for i, h in enumerate(index_headers)]
    ]
    for r in index_rows_raw:
        idx_rows.append(
            [p(val, styles["td_center"] if i == 0 else styles["td_small"]) for i, val in enumerate(r)]
        )
    story.append(styled_table(idx_rows, index_widths, header_bg=TEAL_DARK))
    story.append(Spacer(1, 8))

    story.append(
        p("2. MedRisk AI Implemented Reference Baseline (from docs/MODEL_REPORT.md)", styles["h1"])
    )
    mr_headers = [
        "Disease",
        "Dataset (Rows / Pos %)",
        "Selected Calibrated Model",
        "Test Accuracy",
        "Test Precision",
        "Test Recall",
        "Test F1",
        "Test ROC-AUC",
        "Key Design Choice",
    ]
    mr_widths = [85, 118, 128, 62, 62, 58, 52, 66, usable_width - (85 + 118 + 128 + 62 + 62 + 58 + 52 + 66)]
    mr_raw = [
        ["Diabetes", "Pima Indians (768 / 34.9%)", "XGBoost (Platt calibrated)", "0.786", "0.698", "0.685", "0.692", "0.831", "Drops skinfold/pedigree; routine glucose/BMI/BP/age"],
        ["Heart Disease", "UCI Cleveland (303 / 45.9%)", "Logistic Regression (calibrated)", "0.836", "0.846", "0.786", "0.815", "0.914", "Drops invasive ca/thal/oldpeak/slope for routine labs"],
        ["Kidney Disease", "UCI CKD variant (400 / 62.5%)", "XGBoost (Platt calibrated)", "0.938", "0.979", "0.920", "0.949", "0.991", "In-fold SMOTE + SHAP; routine SCr/urea/electrolytes/Hb"],
        ["Liver Disease", "ILPD Liver (583 / 71.4%)", "Random Forest (calibrated)", "0.709", "0.721", "0.964", "0.825", "0.818", "High screening recall (96.4%) on standard LFT panel"],
    ]
    mr_rows = [
        [p(h, styles["th"] if i in (0, 1, 2, 8) else styles["th_center"]) for i, h in enumerate(mr_headers)]
    ]
    for r in mr_raw:
        mr_rows.append(
            [
                p(
                    cell,
                    styles["td_key"]
                    if i == 0
                    else (styles["td_small"] if i in (1, 2, 8) else styles["td_center"]),
                )
                for i, cell in enumerate(r)
            ]
        )
    story.append(styled_table(mr_rows, mr_widths, header_bg=SLATE_DARK))

    # -------------------------------------------------------------------------
    # PAGE 2: PAPER 01
    # -------------------------------------------------------------------------
    add_paper_section(
        story,
        styles,
        usable_width,
        heading="Paper 01: Advanced Heart Attack Risk Prediction Using Stacked Hybrid Machine Learning",
        profile_rows=[
            ("Citation & Venue", "R. S. Bhaduaria, I. Javid (corr.: iqra.javid@sharda.ac.in), and A. Khara, <i>Journal of Mobile Multimedia</i>, Vol. 21 (3&4), pp. 393-406, River Publishers, 2025. Received 08 Jan 2025; Accepted 01 May 2025. DOI: 10.13052/jmm1550-4646.21343."),
            ("Objective", "Evaluate whether stacking and voting hybrid ensembles outperform standalone classical ML models in predicting heart attack risk while controlling variance across clinical and exercise-stress inputs."),
            ("Dataset & Features", "Public Kaggle Heart dataset: 11 predictors + binary HeartDisease target. Age 28-77 (quartiles 47/54/60), RestingBP 0-200, Cholesterol 173-603, FastingBS (~25% pos.), MaxHR 60-202 (median 138), ExerciseAngina (~40% yes), Sex, ChestPainType, RestingECG, Oldpeak, ST_Slope. Low multicollinearity (mostly [-0.4, +0.4]); top target correlations: ST_Slope (0.56) and ExerciseAngina (0.49)."),
            ("Methodology", "StandardScaler normalization, 80/20 train-test split (random_state=42), and 5-fold cross-validation. Proposed Stacking Hybrid uses Random Forest (base) feeding XGBoost (meta-learner); compared against Voting Hybrids (RF+SVM; GB+RF+SVM) and standalone RF (n_estimators=100), SVM, KNN, LR (max_iter=1000), Gaussian NB, and Decision Tree."),
            ("Key Findings", "Stacking Hybrid (RF+XGBoost) achieved highest Accuracy (89.13%), Macro/Weighted F1 (0.89), and ROC-AUC (0.95), with 0.92 precision and 0.89 recall on heart-disease cases, improving nearly 10 percentage points over Decision Tree (79.35%)."),
            ("Limitations", "1) Heavy reliance on stress-test/ECG features (ST_Slope, Oldpeak, RestingECG) absent in routine blood reports. 2) Raw RestingBP includes 0 values if uncleaned. 3) No SHAP/LIME patient-level explainability or probability calibration. 4) Single public dataset without external hospital validation."),
            ("Relevance to MedRisk AI", "Validates RF/XGBoost/LR benchmarking, StandardScaler, and 80/20 + 5-fold CV design; highlights why MedRisk AI omits ECG stress features to stay usable from routine lab reports (achieving 0.914 ROC-AUC with calibrated LR)."),
        ],
        results_heading="Paper 01 Experimental Results (Table 1 & ROC-AUC Comparison)",
        results_headers=["Model", "Accuracy", "Precision (0 / 1)", "Recall (0 / 1)", "F1 (0 / 1)", "Macro / Wtd F1", "ROC-AUC"],
        results_data=[
            ["Stacking Hybrid (RF + XGBoost)", "89.13%", "0.85 / 0.92", "0.90 / 0.89", "0.87 / 0.90", "0.89 / 0.89", "0.95"],
            ["Voting Hybrid (GB + RF + SVM)", "88.59%", "0.85 / 0.91", "0.88 / 0.89", "0.87 / 0.90", "-", "0.95"],
            ["Random Forest (RF)", "88.04%", "-", "-", "-", "-", "0.95"],
            ["Support Vector Machine (SVM)", "86.96%", "-", "-", "-", "-", "0.95"],
            ["K-Nearest Neighbors (KNN)", "84.78%", "-", "-", "-", "-", "0.93"],
            ["Logistic Regression (LR)", "84.24%", "-", "-", "-", "-", "0.91"],
            ["Gaussian Naive Bayes (GNB)", "83.70%", "-", "-", "-", "-", "0.91"],
            ["Decision Tree (DT)", "79.35%", "-", "-", "-", "-", "0.80"],
        ],
        results_widths=[190, 82, 102, 102, 102, 102, usable_width - (190 + 82 + 102 + 102 + 102 + 102)],
        footnote="Dash (-) indicates class-wise breakdown not tabulated verbatim in the summary table alongside overall Accuracy and ROC-AUC.",
    )

    # -------------------------------------------------------------------------
    # PAGE 3: PAPER 02
    # -------------------------------------------------------------------------
    add_paper_section(
        story,
        styles,
        usable_width,
        heading="Paper 02: Analyzing Random Forest's Predictive Capability for Type 1 Diabetes Progression",
        profile_rows=[
            ("Citation & Venue", "N. F. Cleymans, M. Van De Casteele, J. Vandewalle, A. K. Desouter, F. K. Gorus, and K. Barbe (VUB / UZ Brussel), <i>IEEE Open Journal of Instrumentation and Measurement</i>, Vol. 4, Art. 1000211, 2025. Published 17 Mar 2025. DOI: 10.1109/OJIM.2025.3551837."),
            ("Objective", "Assess Random Survival Forests (RSF) vs. Cox Proportional Hazards (Cox PH) for modeling time-to-progression in preclinical Type 1 Diabetes (T1D) and uncovering genetic-immunological pairwise interactions."),
            ("Dataset & Features", "Pseudonymized Belgian Diabetes Registry (BDR, Mar 1989-Dec 2015), AAb+ first-degree relatives (<40 yrs). Model 1 (pre-stage 1 single AAb+ -> stage 1 multiple AAb+): n=218 (162 censored, 56 events). Model 2 (stage 1 -> stage 3 clinical T1D): n=228 (96 censored, 132 events; 36 shared). Features: HLA alleles (DQ2/DQ8, A*24, B*18, B*39, DRB1:15), non-HLA SNPs (CTLA4, FUT2, IL21, ERBB3, CENPW, CLEC16A, GSDM, IFIH1, RGS1, CD226), autoantibodies (IAA, GADA, IA-2A, ZnT8A), age at first AAb, sex, diabetic mother."),
            ("Methodology", "Random Survival Forests (randomForestSRC in R) using log-rank split rule (Model 1: 150,000 trees, nodesize=1, mtry=3, 20 predictors; Model 2: 50,000 trees, nodesize=1, mtry=2, 18 predictors), compared with Cox PH. Also tested 3-yr (n=176) and 9-yr (n=124) binary RF. Evaluated via Harrell's C-index / Error Rate (ER = 1 - C), conditional permutation VIMP (95% jackknife CIs), and Joint-VIMP (Avw) verified by Kaplan-Meier log-rank tests (p < 0.05)."),
            ("Key Findings", "Model 1 OOB ER (0.189) matched/edged Cox PH (0.192); Model 2 Cox PH (0.322) slightly outperformed OOB RSF (0.348). Binary RF reached 0.716 (3-yr) and 0.782 (9-yr) OOB accuracy. Joint-VIMP identified novel validated interactions (e.g., DQ2/DQ8*CTLA4, ERBB3*IAA/GADA, CLEC16*CENPW, GSDM*IL21)."),
            ("Limitations", "1) Stratifies relative risk rather than predicting exact onset date. 2) Omits metabolic time-series (glucose, insulin, CGM). 3) Small single-registry cohort lacking external validation. 4) Requires HLA genotyping, SNP arrays, and autoantibodies absent in routine lab panels."),
            ("Relevance to MedRisk AI", "Clarifies clinical boundary between autoimmune T1D progression (genetic/AAb testing) and MedRisk AI's routine metabolic/T2D screening; reinforces longitudinal multi-visit risk tracking (/trends, /compare)."),
        ],
        results_heading="Paper 02 Survival & Horizon Classification Results (Table 2 & Section IV)",
        results_headers=["Task / Cohort", "RF In-Bag ER", "RF OOB Error Rate", "Cox PH Error Rate", "Horizon Binary RF Acc.", "Top Validated Joint-VIMP Interactions (p < 0.05)"],
        results_data=[
            ["Model 1: Pre-Stage 1 -> Stage 1 (n=218)", "0.017", "0.189", "0.192", "3-yr: 0.716 (n=176)", "DQ2/DQ8*CTLA4; ERBB3*(IAA or GADA); AgeFirstAAb*GSDM; AgeFirstAAb*CTLA4"],
            ["Model 2: Stage 1 -> Stage 3 T1D (n=228)", "0.062", "0.348", "0.322", "9-yr (M1): 0.782 (n=124)", "CLEC16*CENPW; GSDM*IL21; IFIH1*RGS1; CD226*CENPW"],
        ],
        results_widths=[175, 70, 82, 82, 108, usable_width - (175 + 70 + 82 + 82 + 108)],
        footnote="ER = 1 - Harrell's C-index (lower ER indicates better concordance). Binary RF 3-yr and 9-yr OOB accuracies apply to Pre-Stage 1 -> Stage 1 progression.",
    )

    # -------------------------------------------------------------------------
    # PAGE 4: PAPER 03
    # -------------------------------------------------------------------------
    add_paper_section(
        story,
        styles,
        usable_width,
        heading="Paper 03: ML Framework for Early Detection of CKD Stages Using Optimized eGFR",
        profile_rows=[
            ("Citation & Venue", "S. K. Ghosh, N. Widatalla, and A. H. Khandoker (Khalifa University), <i>IEEE Access</i>, Vol. 13, pp. 78057-78072, 2025. Published 29 Apr 2025. DOI: 10.1109/ACCESS.2025.3565549."),
            ("Objective", "Build an accurate, leakage-free, explainable framework to estimate CKD-EPI eGFR continuously via bio-inspired optimization (SVR-GWO) and classify patients across KDIGO CKD Stages 1-5 using XGBoost and SHAP."),
            ("Dataset & Features", "UK Biobank (App. 106155; initial 20,927 ICD-10 N18.1-N18.5 CKD cases; excluded 5,116 missing SCr/SCysC -> N=15,811, ages 40-69, mean 62.22 +/- 6.07 yrs, 51.96% male). Retained 10 low-VIF (<10) predictors: Age (1.08), Sex (1.06), BMI (1.17), SCr (3.96), Cystatin C (4.05), HbA1c (1.09), CRP (1.10), Albumin (1.10), SBP (1.34), DBP (1.32). Labels derived via 3 CKD-EPI eGFR equations mapped to KDIGO Stages 1-5."),
            ("Methodology", "Regression: Linear Regression vs. SVR vs. Grey Wolf Optimizer-tuned SVR (SVR-GWO: 40 agents, 3 iterations; RBF C=5.05, eps=0.5, gamma=0.06, 70/30 split). Classification: 70:30 stratified split, StandardScaler, SMOTE applied strictly INSIDE training folds of Stratified 5-Fold CV (zero leakage), GridSearch tuning of XGBoost, RF, DT, and SVM. Explainability via global stacked SHAP + local force & waterfall plots."),
            ("Key Findings", "SVR-GWO cut eGFR RMSE by 37.3% (3.03 -> 1.90) and raised R<super>2</super> to 0.99. In multi-class KDIGO staging, XGBoost reached 97.76% accuracy, 97.68% precision, 97.64% recall, and 97.45% F1. SHAP confirmed Cystatin C and Serum Creatinine as top drivers, with BMI/CRP/Albumin secondary."),
            ("Limitations", "1) Cystatin C is rarely present in routine Indian lab panels. 2) Target KDIGO labels were equation-derived from input biomarkers rather than measured iohexol GFR. 3) UK Biobank age range (40-69) limits generalization to younger or South Asian cohorts without recalibration."),
            ("Relevance to MedRisk AI", "Strongest methodological blueprint for MedRisk AI: in-fold SMOTE inside Stratified 5-Fold CV without leakage, XGBoost + SHAP stack (MedRisk AI Kidney test ROC-AUC 0.991), and KDIGO staging guidance."),
        ],
        results_heading="Paper 03 Regression & Multi-Class KDIGO Staging Results (Tables 6 & 8)",
        results_headers=["Task / Model", "Key Metric 1", "Key Metric 2", "Key Metric 3", "Key Metric 4", "Notes"],
        results_data=[
            ["Regression: Baseline SVR (eGFR SCr-SCysC)", "RMSE: 3.03", "MAPE: 2.97%", "R²: 0.97", "WIA: -", "Standard SVR before GWO optimization"],
            ["Regression: SVR-GWO (eGFR SCr-SCysC)", "RMSE: 1.90 (-37.3%)", "MAPE: 1.86% (-37.4%)", "R²: 0.99 (+2.06%)", "WIA: 0.99", "Tuned RBF kernel (C=5.05, eps=0.5, gamma=0.06)"],
            ["Stages 1-5: XGBoost (in-fold SMOTE)", "Accuracy: 97.76%", "Precision: 97.68%", "Recall: 97.64%", "F1: 97.45%", "n_estimators=200, max_depth=10, lr=0.2"],
            ["Stages 1-5: Random Forest (RF)", "Accuracy: 96.19%", "Precision: -", "Recall: -", "F1: 96.12%", "Entropy, n_estimators=100, max_depth=20"],
            ["Stages 1-5: Decision Tree (DT)", "Accuracy: 95.15%", "Precision: -", "Recall: -", "F1: 95.14%", "Entropy, max_depth=20"],
            ["Stages 1-5: Support Vector Machine (SVM)", "Accuracy: 93.66%", "Precision: -", "Recall: -", "F1: 93.68%", "Polynomial kernel, C=1"],
        ],
        results_widths=[195, 102, 102, 95, 90, usable_width - (195 + 102 + 102 + 95 + 90)],
    )

    # -------------------------------------------------------------------------
    # PAGE 5: PAPER 04
    # -------------------------------------------------------------------------
    add_paper_section(
        story,
        styles,
        usable_width,
        heading="Paper 04: Predicting Heart Diseases Using ML and Different Data Classification Techniques",
        profile_rows=[
            ("Citation & Venue", "H. F. El-Sofany (King Khalid Univ. & Cairo Higher Inst.), <i>IEEE Access</i>, Vol. 12, pp. 106146-106160, 2024. Published 01 Aug 2024. DOI: 10.1109/ACCESS.2024.3437181."),
            ("Objective", "Benchmark 10 ML classifiers paired with SMOTE class balancing and statistical feature selection across merged public + private clinical cohorts, add SHAP explainability, and deploy an Android/PHP/MySQL/Heroku prototype."),
            ("Dataset & Features", "Combined N=503 records (45.9% HD+, 54.1% HD-): UCI Cleveland (303 samples, cleaned 4 ca and 2 thal entries) + Private Egyptian specialized hospital cohort (200 samples, 2022-2024). Base 13 features (SF-1): age, sex, chol, trestbps, cp, fbs, thalach, restecg, oldpeak, exang, ca, slope, thal. Feature selection (ANOVA FSM1, Chi-square FSM2, Mutual Info FSM3) produced SF-2 (10 features: drops trestbps, fbs, restecg) and SF-3 (9 features: also drops chol)."),
            ("Methodology", "StandardScaler preprocessing, 75/25 train-test split, SMOTE oversampling, and 10 classifiers (A1-A10): NB, SVM, Voting, XGBoost, AdaBoost, Bagging, DT, KNN, RF, LR. Computed SHAP feature attributions plus domain adaptation testing and an Android client connected to a PHP/MySQL backend."),
            ("Key Findings", "XGBoost (A4) with SMOTE on SF-2 (10 features) achieved 97.57% accuracy, 96.61% sensitivity, 90.48% specificity, 95.00% precision, 92.68% F1, and 0.98 AUC. Top SHAP features were ca (fluoroscopy), thal (thalassemia defect), cp, and oldpeak."),
            ("Limitations", "1) Top SHAP predictors (ca, thal, oldpeak, slope) require invasive/hospital cardiology diagnostics unavailable to routine preventive users. 2) Mobile UI outputs assertive diagnostic text ('you have a serious heart problem'). 3) Lacks probability calibration and multi-disease preventive care."),
            ("Relevance to MedRisk AI", "Uses the exact UCI Cleveland cohort as MedRisk AI; demonstrates why MedRisk AI intentionally drops ca/thal/oldpeak/slope to stay accessible from routine labs while enforcing calibrated risk bands and non-diagnostic screening disclaimers."),
        ],
        results_heading="Paper 04 Classification Performance Summary (Tables 6 & 7)",
        results_headers=["Classifier (Code)", "Feature Subset", "Accuracy", "Sensitivity", "Specificity", "Precision", "F1-Score", "AUC"],
        results_data=[
            ["XGBoost (A4) + SMOTE", "SF-2 (10 feat.)", "97.57%*", "96.61%", "90.48%", "95.00%", "92.68%", "0.98"],
            ["Random Forest (A9)", "SF-1 / SF-2 / SF-3", "93.07%", "94.92%", "90.48%", "-", "91.57%", "-"],
            ["Bagging (A6)", "SF-2 (10 feat.)", "92.08%", "-", "-", "-", "-", "-"],
            ["Support Vector Machine (A2)", "Evaluated", "89.11%", "-", "-", "-", "-", "-"],
            ["Logistic Regression (A10)", "SF-3 (9 feat.)", "88.12%", "-", "-", "-", "-", "-"],
            ["Logistic Regression (A10)", "SF-1 / SF-2", "86.14%", "-", "-", "-", "-", "-"],
        ],
        results_widths=[168, 108, 78, 78, 78, 78, 78, usable_width - (168 + 108 + 78 + 78 + 78 + 78 + 78)],
        footnote="*Abstract, Table 6, and Table 7 report 97.57% accuracy for XGBoost on SF-2 (minor narrative text also mentions 97.64% / 97.75%).",
    )

    # -------------------------------------------------------------------------
    # PAGE 6: PAPER 05
    # -------------------------------------------------------------------------
    add_paper_section(
        story,
        styles,
        usable_width,
        heading="Paper 05: Prediction Models for Type 2 Diabetes Progression: A Systematic Review",
        profile_rows=[
            ("Citation & Venue", "N. N. N. Nazirun, A. A. Wahab, A. Selamat, H. Fujita, O. Krejcar, K. Kuca, and G. H. Seng, <i>IEEE Access</i>, Vol. 12, pp. 161595-161619, 2024. Published 22 Jul 2024. DOI: 10.1109/ACCESS.2024.3432118."),
            ("Objective", "Systematically review Type 2 Diabetes (T2D) progression prediction models (2018-2022) following PRISMA and Kitchenham SLR guidelines to catalog algorithms, datasets, preprocessing gaps, evaluation metrics, and open challenges."),
            ("Search & Corpus", "Searched ScienceDirect, ProQuest, PubMed, IEEE Xplore, and Web of Science: 1,379 initial records -> 117 refined + 4 hand-searched -> 118 deduplicated -> 40 primary studies (37 journal, 3 conference) spanning 41 datasets (22 EHR, 7 RCT, 7 repository incl. 5 Pima Indians studies, 3 clinical, 2 survey)."),
            ("Taxonomy & Findings", "Modeling split: 72% Machine Learning (29/40), 15% Mathematical/Statistical (6/40: Cox, HMM, GLMM, BN, TDA/PTS), 13% Deep Learning (DNN, MLP, CNN, RNN, LSTM, GRU). Top algorithms: Random Forest (52.5%), SVM (40.0%), Logistic Regression (27.5%), XGBoost (27.5%), Decision Tree (20.0%), GBM (12.5%), AdaBoost (12.5%)."),
            ("Preprocessing & Metric Gaps", "Missing data handled in 52.5% (21/40); explicit train/test split in 37.5%; scaling in 32.5%; feature selection in 25%; class imbalance handling in 22.5%; outlier handling in 22.5%; multicollinearity checks in 5%. Out of 126 evaluation metric uses, Accuracy (26), AUC-ROC (20), Sensitivity (19), Specificity (14) led—while calibration metrics (MCE, Brier score) appeared in only ~0.8% (1/126) each."),
            ("Core Research Gaps", "Table 12 highlights: 1) Small, non-diverse datasets (including Pima Indians biases). 2) Lack of external multi-cohort validation. 3) Black-box opacity hurting clinical trust. 4) Neglected probability calibration & usability. 5) Inconsistent missing-data & imbalance workflows."),
            ("Relevance to MedRisk AI", "Empirical validation for MedRisk AI's core stack: LR + RF + XGBoost comparison, CalibratedClassifierCV (directly filling the ~0.8% calibration gap), SHAP + bilingual plain-language UI, Recall-weighted screening selection, and transparent Pima limitation disclosure."),
        ],
        results_heading="Paper 05 Quantitative Literature Distribution (n = 40 Studies, 126 Metric Instances)",
        results_headers=["Audit Category", "Top Finding 1", "Top Finding 2", "Top Finding 3", "Critical Under-Reported Area"],
        results_data=[
            ["Paradigm Split (n=40)", "ML: 72% (29/40)", "Mathematical: 15% (6/40)", "Deep Learning: 13% (5/40)", "Unified multi-disease screening frameworks"],
            ["Algorithm Frequency", "RF: 52.5% (21/40)", "SVM: 40.0% (16/40)", "LR & XGBoost: 27.5% each (11/40)", "DT 20%, GBM 12.5%, AdaBoost 12.5%"],
            ["Preprocessing Audit", "Missing values: 52.5%", "Train/test split: 37.5%", "Scaling: 32.5% | Feat. Sel.: 25%", "Imbalance: 22.5% | Outliers: 22.5% | VIF: 5%"],
            ["Evaluation Metrics (126)", "Accuracy: 26 uses", "AUC-ROC: 20 uses", "Sensitivity: 19 | Specificity: 14", "Calibration (MCE / Brier): ~0.8% (1/126 each)"],
        ],
        results_widths=[135, 130, 135, 165, usable_width - (135 + 130 + 135 + 165)],
    )

    # -------------------------------------------------------------------------
    # PAGE 7: MASTER COMPARATIVE TABLE (ALL 5 PAPERS + MEDRISK AI)
    # -------------------------------------------------------------------------
    story.append(PageBreak())
    story.append(p("Master Comparative Table: 5 Base Research Papers vs. MedRisk AI", styles["h1"]))
    story.append(
        p(
            "Side-by-side synthesis of datasets, preprocessing rigor, algorithms, peak metrics, explainability, "
            "probability calibration, and practical deployment constraints.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 4))

    comp_headers = [
        "Paper / System",
        "Disease Scope",
        "Dataset & Size",
        "Preprocessing & Imbalance",
        "Algorithms Evaluated",
        "Best Reported Result",
        "Explainability & Calibration",
        "Key Constraint / Limitation",
    ]
    comp_widths = [88, 68, 92, 92, 95, 102, 100, usable_width - (88 + 68 + 92 + 92 + 95 + 102 + 100)]
    comp_raw = [
        [
            "P1: Bhaduaria et al. (2025)",
            "Heart Attack Risk",
            "Kaggle Heart dataset (age 28-77; 11 features)",
            "StandardScaler; 80/20 split + 5-fold CV",
            "Stacking (RF+XGB), Voting hybrids, RF, SVM, KNN, LR, GNB, DT",
            "Stacking: 89.13% Acc, 0.89 F1, 0.95 AUC",
            "Correlation heatmap only; no SHAP or calibration",
            "Needs stress-ECG ST_Slope / Oldpeak; raw BP contains 0s",
        ],
        [
            "P2: Cleymans et al. (2025)",
            "T1D Progression (Stages 1 & 3)",
            "Belgian Diabetes Registry (n=218 / n=228)",
            "Right-censored survival split; 3-yr / 9-yr subsets",
            "Random Survival Forest (150k/50k trees), Binary RF, Cox PH",
            "M1 OOB ER 0.189; 9-yr RF Acc 0.782",
            "Conditional VIMP & Joint-VIMP; survival ranking (no calibration)",
            "Requires HLA/SNP/AAb biomarkers; no exact onset time",
        ],
        [
            "P3: Ghosh et al. (2025)",
            "CKD Stages 1-5 & eGFR",
            "UK Biobank CKD (N=15,811, ages 40-69)",
            "70/30 split, VIF<10, StandardScaler, in-fold SMOTE (5-fold CV)",
            "SVR-GWO, LR; XGBoost, RF, DT, SVM",
            "SVR-GWO R² 0.99; XGBoost 97.76% Acc, 97.64% Rec",
            "Global + local SHAP (force/waterfall); no calibration reported",
            "Needs Cystatin C; equation-derived stages; UK 40-69 bias",
        ],
        [
            "P4: El-Sofany (2024)",
            "Heart Disease + App",
            "UCI Cleveland (303) + Egypt Hosp. (200) = 503",
            "StandardScaler, 75/25 split, SMOTE, ANOVA/Chi2/MI",
            "XGBoost, RF, Bagging, Voting, SVM, LR, KNN, AdaBoost, DT, NB",
            "XGBoost (SF-2): 97.57% Acc, 96.61% Sens, 0.98 AUC",
            "SHAP global ranking; no calibration reported",
            "Top features (ca, thal, oldpeak) invasive; diagnostic app wording",
        ],
        [
            "P5: Nazirun et al. (2024)",
            "T2D Progression (SLR)",
            "40 studies / 41 datasets (22 EHR, 7 RCT, 5 Pima)",
            "52.5% missing-value, 32.5% scaling, 22.5% imbalance",
            "72% ML (RF 52.5%, SVM 40%, LR/XGB 27.5%), 15% Math, 13% DL",
            "Meta-audit of 126 metrics (Acc, AUC, Sens top 3)",
            "Flags black-box opacity & ~0.8% calibration gap",
            "Small datasets, weak external validation, low clinical usability",
        ],
        [
            "MedRisk AI (This Project)",
            "4 Diseases: Diabetes, Heart, Kidney, Liver",
            "Pima (768), Cleveland (303), CKD (400), ILPD (583)",
            "80/20 split before median impute, StandardScaler, in-fold SMOTE",
            "Calibrated LR, RF, XGBoost (0.6*AUC + 0.4*Recall selection)",
            "ROC-AUC: 0.831 (D), 0.914 (H), 0.991 (K), 0.818 (L)",
            "SHAP top factors (EN/TA) + 5-fold Platt calibration",
            "Small academic datasets; routine-feature trade-off; screening only",
        ],
    ]
    comp_rows = [[p(h, styles["th"]) for h in comp_headers]]
    for r_idx, r in enumerate(comp_raw):
        style_first = styles["td_key"]
        comp_rows.append(
            [p(cell, style_first if c_idx == 0 else styles["td_small"]) for c_idx, cell in enumerate(r)]
        )

    story.append(
        styled_table(
            comp_rows,
            comp_widths,
            header_bg=TEAL_DARK,
            highlight_last_row=TEAL_TINT,
        )
    )

    # -------------------------------------------------------------------------
    # PAGE 8: CONSOLIDATED RESEARCH GAPS & MEDRISK AI RESOLUTION MATRIX
    # -------------------------------------------------------------------------
    story.append(PageBreak())
    story.append(p("Consolidated Research Gaps & How MedRisk AI Addresses Them", styles["h1"]))
    story.append(
        p(
            "Synthesis of systemic gaps uncovered across Papers 01-05, showing concrete engineering resolutions "
            "implemented in MedRisk AI alongside remaining scope for future clinical studies.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 5))

    gap_headers = [
        "Gap ID & Theme",
        "Evidence in Base Papers",
        "Practical / Clinical Impact",
        "How MedRisk AI Resolves the Gap",
        "Remaining Scope / Future Work",
    ]
    gap_widths = [110, 145, 140, 205, usable_width - (110 + 145 + 140 + 205)]
    gap_raw = [
        [
            "Gap 1: Invasive & Hospital-Only Feature Dependence",
            "P1 (ST_Slope, Oldpeak), P2 (HLA, SNPs, autoantibodies), P3 (Cystatin C), P4 (ca fluoroscopy, thal scan).",
            "Inflates offline accuracy but locks out everyday users holding standard preventive blood/urine reports.",
            "Trained all 4 models strictly on routine, patient-accessible labs & simple form inputs (docs/ML_FEATURES.md) + automated OCR extraction with manual verification.",
            "Support optional Cystatin C / eGFR and resting ECG fields when specialized reports are uploaded.",
        ],
        [
            "Gap 2: Neglected Probability Calibration",
            "P5 found MCE/Brier calibration in only ~0.8% of 126 metric uses; P1, P3, P4 report uncalibrated classification scores.",
            "Raw classifier scores distort percentage risk communication and misalign Low/Moderate/High triage thresholds.",
            "Applied 5-fold CalibratedClassifierCV (Platt scaling) across all 4 diseases so Low (<33%), Moderate (33-66%), and High (>66%) thresholds reflect calibrated risk.",
            "Add reliability diagrams & Brier score tracking on prospective Indian multi-hospital validation cohorts.",
        ],
        [
            "Gap 3: Black-Box Opacity for Lay Users",
            "P1 uses correlation heatmaps only; P5 flags ensemble black-box opacity; P3 & P4 SHAP charts target technical/clinical readers.",
            "Patients without medical training cannot interpret raw SHAP plots or medical jargon (e.g., SGPT, SCr, albumin).",
            "Translates SHAP feature contributions into plain-language 'Why' summaries + MedicalTerm tooltips loaded in English and Tamil + PDF reports.",
            "Conduct native clinician validation of Tamil medical terminology and patient comprehension studies.",
        ],
        [
            "Gap 4: Data Leakage & Preprocessing Inconsistency",
            "P5: only 52.5% handle missing values, 32.5% scale, 22.5% address imbalance; P1 notes raw BP=0; P4 SMOTE placement unclear.",
            "Applying imputation, scaling, or SMOTE before splitting leaks test distribution and inflates benchmark metrics.",
            "Follows P3's strict anti-leakage design: 80/20 stratified hold-out split first, then median imputer + StandardScaler + conditional SMOTE strictly inside CV folds.",
            "Replace pre-imputed UCI CKD source CSV with raw un-imputed multi-center Indian nephrology records.",
        ],
        [
            "Gap 5: Single-Disease Silos & Static Snapshots",
            "Each paper isolates one disease (Heart in P1/P4, T1D in P2, CKD in P3, T2D in P5) without multi-organ tracking.",
            "Patients with metabolic syndrome frequently share overlapping Diabetes, Heart, Kidney, and Liver risks over time.",
            "Unified 4-disease screening engine + longitudinal /trends charts + /compare ('Improved / Worsened') + interactive What-If risk simulator.",
            "Incorporate stroke/obesity models and survival-style time-to-progression forecasting (inspired by P2).",
        ],
        [
            "Gap 6: Diagnostic Framing & Actionability Gap",
            "P4 mobile prototype warns 'you have a serious heart problem'; most papers stop at a class label with no follow-up plan.",
            "Creates liability/anxiety without guiding diet, retesting, warning signs, or specialist consultation.",
            "Enforces 'This is a screening aid, not a diagnosis' across UI/PDF, paired with ICMR-NIN/WHO/ADA/AHA/KDIGO Indian diet & lifestyle plans + OpenStreetMap hospital finder.",
            "Prospective clinical trials, regulatory clearance, and live ABDM / HFR hospital appointment integration.",
        ],
    ]
    gap_rows = [[p(h, styles["th"]) for h in gap_headers]]
    for r in gap_raw:
        gap_rows.append(
            [p(cell, styles["td_key"] if i == 0 else styles["td_small"]) for i, cell in enumerate(r)]
        )
    story.append(
        styled_table(
            gap_rows,
            gap_widths,
            header_bg=SLATE_DARK,
            first_col_tint=AMBER_SOFT,
        )
    )

    doc.build(story, onFirstPage=draw_page_chrome, onLaterPages=draw_page_chrome)
    return OUTPUT_PDF


if __name__ == "__main__":
    out = generate_pdf()
    print(f"Generated: {out} ({out.stat().st_size:,} bytes)")
