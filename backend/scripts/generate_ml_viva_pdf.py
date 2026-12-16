"""Generate a concise, print-friendly Portrait A4 PDF Viva Preparation Guide.

Covers everything built up to ML model training & verification in MedRisk AI:
    1. End-to-End Pipeline & Tech Stack Rationale ("What, Tech, Why")
    2. Dataset Selection & Clinical Feature Engineering (Included vs Excluded)
    3. Data Cleaning & Real-World CSV Bug Fixes
    4. Anti-Leakage Splitting, Imputation, Scaling & Conditional SMOTE
    5. Candidate Model Hyperparameters, Selection Formula, Calibration & Full Metrics
    6. SHAP Explainability, Partial-Panel Inference & Automated Testing (pytest)
    7. 16 High-Probability Review / Viva Questions with Crisp Panel-Ready Answers

Outputs:
    docs/MedRisk_AI_ML_Pipeline_Viva_Guide.pdf
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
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
OUTPUT_PDF = REPO_ROOT / "docs" / "MedRisk_AI_ML_Pipeline_Viva_Guide.pdf"

BLACK = colors.black
DARK_GRAY = colors.HexColor("#1F2937")
MUTED_GRAY = colors.HexColor("#4B5563")
RULE_LIGHT = colors.HexColor("#D1D5DB")
ROW_ALT = colors.HexColor("#F9FAFB")


def build_styles() -> dict[str, ParagraphStyle]:
    """Create clean, black-and-white academic typography styles."""
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "VivaTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=15.5,
            leading=19,
            textColor=BLACK,
            alignment=TA_LEFT,
            spaceAfter=2,
        ),
        "subtitle": ParagraphStyle(
            "VivaSub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11.5,
            textColor=MUTED_GRAY,
            spaceAfter=6,
        ),
        "h1": ParagraphStyle(
            "VivaH1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=BLACK,
            spaceBefore=8,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "VivaH2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=9.2,
            leading=12,
            textColor=DARK_GRAY,
            spaceBefore=6,
            spaceAfter=2,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "VivaBody",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=11.2,
            textColor=DARK_GRAY,
            spaceAfter=4,
        ),
        "th": ParagraphStyle(
            "VivaTh",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.6,
            leading=10,
            textColor=BLACK,
            alignment=TA_LEFT,
        ),
        "th_c": ParagraphStyle(
            "VivaThC",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.6,
            leading=10,
            textColor=BLACK,
            alignment=TA_CENTER,
        ),
        "td_k": ParagraphStyle(
            "VivaTdK",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9.8,
            textColor=BLACK,
            alignment=TA_LEFT,
        ),
        "td": ParagraphStyle(
            "VivaTd",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=9.8,
            textColor=DARK_GRAY,
            alignment=TA_LEFT,
        ),
        "td_c": ParagraphStyle(
            "VivaTdC",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=9.8,
            textColor=DARK_GRAY,
            alignment=TA_CENTER,
        ),
        "note": ParagraphStyle(
            "VivaNote",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=7.2,
            leading=9.5,
            textColor=MUTED_GRAY,
            spaceAfter=4,
        ),
    }


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def booktabs_table(
    rows: list[list[Paragraph]],
    col_widths: Sequence[float],
    highlight_rows: set[int] | None = None,
) -> Table:
    """Create a clean academic booktabs-style horizontal-rule table."""
    tbl = Table(rows, colWidths=list(col_widths), repeatRows=1)
    cmds: list[tuple] = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEABOVE", (0, 0), (-1, 0), 1.1, BLACK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.9, BLACK),
        ("LINEBELOW", (0, -1), (-1, -1), 1.1, BLACK),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    for r_idx in range(1, len(rows)):
        if highlight_rows and r_idx in highlight_rows:
            cmds.append(("BACKGROUND", (0, r_idx), (-1, r_idx), colors.HexColor("#EEF2F7")))
        elif r_idx % 2 == 0:
            cmds.append(("BACKGROUND", (0, r_idx), (-1, r_idx), ROW_ALT))
        if r_idx < len(rows) - 1:
            cmds.append(("LINEBELOW", (0, r_idx), (-1, r_idx), 0.35, RULE_LIGHT))
    tbl.setStyle(TableStyle(cmds))
    return tbl


def draw_chrome(canvas, doc) -> None:
    """Draw running header (pages 2+) and footer on every page."""
    canvas.saveState()
    page_w, page_h = doc.pagesize
    if doc.page > 1:
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED_GRAY)
        canvas.drawString(doc.leftMargin, page_h - 10 * mm, "MedRisk AI — ML Pipeline & Viva Preparation Guide")
        canvas.drawRightString(page_w - doc.rightMargin, page_h - 10 * mm, "Technical Review Reference")
        canvas.setStrokeColor(RULE_LIGHT)
        canvas.setLineWidth(0.5)
        canvas.line(doc.leftMargin, page_h - 11.5 * mm, page_w - doc.rightMargin, page_h - 11.5 * mm)

    canvas.setStrokeColor(RULE_LIGHT)
    canvas.setLineWidth(0.5)
    canvas.line(doc.leftMargin, 11.5 * mm, page_w - doc.rightMargin, 11.5 * mm)
    canvas.setFont("Helvetica-Oblique", 7.2)
    canvas.setFillColor(MUTED_GRAY)
    canvas.drawString(
        doc.leftMargin,
        7.5 * mm,
        "Disclaimer: MedRisk AI is a screening aid, not a diagnosis. All values verified from backend/ml/train.py & *_meta.json.",
    )
    canvas.setFont("Helvetica-Bold", 7.2)
    canvas.setFillColor(BLACK)
    canvas.drawRightString(page_w - doc.rightMargin, 7.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def generate_pdf() -> Path:
    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    pagesize = A4
    margin = 14 * mm
    usable_w = pagesize[0] - 2 * margin  # ~515.9 pt

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=pagesize,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
        title="MedRisk AI - ML Pipeline & Technical Viva Guide",
        author="MedRisk AI Team",
    )
    s = build_styles()
    story: list = []

    # -------------------------------------------------------------------------
    # HEADER
    # -------------------------------------------------------------------------
    story.append(p("MedRisk AI — ML Pipeline &amp; Technical Viva Guide", s["title"]))
    story.append(
        p(
            "Complete step-by-step technical reference up to model training &amp; testing: "
            "Dataset Selection, Cleaning, Anti-Leakage Preprocessing, Imbalance Handling, "
            "Training, Calibration, SHAP Explainability, and Viva Q&amp;A.",
            s["subtitle"],
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.2, color=BLACK, spaceAfter=6))

    # -------------------------------------------------------------------------
    # SECTION 1: END-TO-END WORKFLOW ("WHAT, TECH USED, WHY")
    # -------------------------------------------------------------------------
    story.append(p("1. End-to-End ML Pipeline Architecture (What We Did &amp; Why)", s["h1"]))
    story.append(
        p(
            "Implemented in <b>backend/ml/train.py</b> (training) and <b>backend/app/services/ml_service.py</b> "
            "(inference). Every step is scripted for deterministic reproducibility (<b>RANDOM_STATE = 42</b>).",
            s["body"],
        )
    )

    pipe_headers = ["Stage", "What We Implemented", "Technology Used", "Why This Choice Was Made"]
    pipe_w = [72, 148, 108, usable_w - (72 + 148 + 108)]
    pipe_data = [
        [
            "1. Dataset & Feature Selection",
            "4 public datasets (768, 303, 400, 583 rows); removed invasive/hospital-only attributes.",
            "pandas, numpy, FeatureSpec dataclasses",
            "Ensures everyday users can supply all inputs from routine blood/urine lab reports or simple form questions.",
        ],
        [
            "2. Data Cleaning",
            "Physiological 0 -> NaN (Diabetes), BOM + '?' fix (Heart), non-binary Htn fix (CKD), positional column shift fix (ILPD).",
            "pandas (read_csv utf-8-sig, to_numeric coerce)",
            "Raw public CSVs contain corrupted markers, impossible 0 values, and shifted headers that would silently ruin model accuracy.",
        ],
        [
            "3. Anti-Leakage Split",
            "Stratified 80% Train / 20% Held-Out Test split BEFORE any statistics or resampling.",
            "scikit-learn train_test_split (stratify=y)",
            "Prevents test distribution from leaking into medians, scaler means/variances, or SMOTE synthetic samples.",
        ],
        [
            "4. Preprocessing & Imbalance",
            "In-fold median imputation, z-score scaling, and conditional SMOTE (minority < 42%).",
            "SimpleImputer, StandardScaler, imblearn SMOTE + ImbPipeline",
            "Median resists extreme lab outliers; StandardScaler helps Logistic Regression; in-fold SMOTE prevents overfitting CV.",
        ],
        [
            "5. Training, CV & Calibration",
            "Compare LR, RF, XGBoost via 5-fold Stratified CV (0.6*AUC + 0.4*Recall), then Platt calibrate.",
            "scikit-learn, xgboost, CalibratedClassifierCV",
            "Recall-weighted selection avoids missed positive screenings; sigmoid calibration keeps Low/Mod/High % realistic.",
        ],
        [
            "6. SHAP, Export & Verification",
            "Fit Linear/TreeExplainer on train split, save .joblib + meta.json + 3 plots/disease; run pytest.",
            "shap, joblib, matplotlib, pytest",
            "Turns model predictions into plain-language 'Why' factors and verifies partial panels & thresholds automatically.",
        ],
    ]
    pipe_rows = [[p(h, s["th"]) for h in pipe_headers]]
    for row in pipe_data:
        pipe_rows.append([p(c, s["td_k"] if i == 0 else s["td"]) for i, c in enumerate(row)])
    story.append(booktabs_table(pipe_rows, pipe_w))

    # -------------------------------------------------------------------------
    # SECTION 2: DATASET SELECTION & ROUTINE-LAB FEATURE ENGINEERING
    # -------------------------------------------------------------------------
    story.append(p("2. Dataset Selection &amp; Clinical Feature Engineering (docs/ML_FEATURES.md)", s["h1"]))
    story.append(
        p(
            "<b>Core Design Rule:</b> Unlike typical academic notebooks that achieve high accuracy using hospital-only tests "
            "(ECG stress slope, coronary fluoroscopy, thalassemia scans, skinfold calipers), MedRisk AI trains strictly on "
            "<b>routine lab biomarkers</b> (FBS, Lipid, RFT/KFT, LFT, CBC, dipstick albumin) and simple yes/no intake questions.",
            s["body"],
        )
    )

    ds_headers = ["Disease & Raw File", "Rows (Train/Test) & Pos %", "Selected Features (Required | Optional)", "Excluded Features & Why"]
    ds_w = [116, 84, 174, usable_w - (116 + 84 + 174)]
    ds_data = [
        [
            "Diabetes\n(diabetes (1).csv — Pima Indians)",
            "768 total\n(614 / 154)\n34.90% pos.",
            "<b>Req (4):</b> glucose, bmi, blood_pressure (diastolic), age\n<b>Opt (2):</b> insulin, pregnancies",
            "<b>SkinThickness</b> (needs skinfold caliper); <b>DiabetesPedigreeFunction</b> (research genetic formula users cannot compute).",
        ],
        [
            "Heart Disease\n(Heart_disease_cleveland_\nnew 2.csv)",
            "303 total\n(242 / 61)\n45.87% pos.",
            "<b>Req (7):</b> age, sex, resting_bp, cholesterol, fasting_blood_sugar, chest_pain_type (0-3), exercise_angina\n<b>Opt (1):</b> max_heart_rate",
            "<b>restecg, oldpeak, slope</b> (need 12-lead ECG/stress test); <b>ca</b> (invasive fluoroscopy); <b>thal</b> (nuclear scan).",
        ],
        [
            "Kidney Disease (CKD)\n(kidney_model.csv — UCI CKD variant)",
            "400 total\n(320 / 80)\n62.50% pos.",
            "<b>Req (7):</b> blood_pressure, blood_urea, serum_creatinine, sodium, potassium, hemoglobin, hypertension\n<b>Opt (3):</b> urine_albumin, wbc_count, rbc_count",
            "<b>Rbc</b> (pathologist urine microscopy); <b>Sg</b> (specific gravity) &amp; <b>Su</b> (urine sugar) omitted in favor of specific serum RFT markers.",
        ],
        [
            "Liver Disease\n(Indian Liver Patient Dataset (ILPD).csv)",
            "583 total\n(466 / 117)\n71.36% pos.",
            "<b>Req (9):</b> age, sex, total_bilirubin, direct_bilirubin, alkaline_phosphatase, sgpt, sgot, total_proteins, albumin\n<b>Opt (1):</b> ag_ratio",
            "<b>None excluded:</b> all 10 features are standard components of a routine Liver Function Test (LFT) panel + age &amp; sex.",
        ],
    ]
    ds_rows = [[p(h, s["th"]) for h in ds_headers]]
    for row in ds_data:
        ds_rows.append([p(c, s["td_k"] if i == 0 else s["td"]) for i, c in enumerate(row)])
    story.append(booktabs_table(ds_rows, ds_w))

    # -------------------------------------------------------------------------
    # SECTION 3: DATA CLEANING & REAL-WORLD DATA QUALITY FIXES
    # -------------------------------------------------------------------------
    story.append(p("3. Data Cleaning &amp; Schema Fixes (Implemented in Loaders)", s["h1"]))
    cl_headers = ["Dataset", "Raw Data Issue Discovered", "Exact Cleaning Action in train.py", "Why This Matters"]
    cl_w = [78, 152, 155, usable_w - (78 + 152 + 155)]
    cl_data = [
        [
            "Diabetes\n(_load_diabetes)",
            "Physiologically impossible 0 values used as missing placeholders: Glucose (5), BloodPressure (35), BMI (11), Insulin (374).",
            "Replaced 0 with <b>np.nan</b> for those 4 columns (kept Pregnancies=0 valid); left imputation for CV folds.",
            "Dropping 374 insulin-0 rows would discard nearly half the dataset; replacing with 0 would bias medians downward.",
        ],
        [
            "Heart Disease\n(_load_heart)",
            "CSV begins with UTF-8 BOM (\\ufeffage); '?' missing markers; target can encode severity > 0.",
            "Loaded with <b>encoding='utf-8-sig'</b>, stripped headers, replaced '?' -> NaN, binarized <b>(target &gt; 0)</b> to 0/1.",
            "Without utf-8-sig, column lookup 'age' fails; binarizing produces clean screening positive vs negative labels.",
        ],
        [
            "Kidney Disease\n(_load_kidney)",
            "Pre-imputed source CSV had 2 fractional values (0.37) in binary Hypertension ('Htn') and '?' strings.",
            "Coerced non-{0.0, 1.0} values in hypertension to <b>np.nan</b>; documented source pre-imputation honestly.",
            "Prevents invalid fractional categories in a yes/no clinical input and discloses why CKD benchmark metrics are high.",
        ],
        [
            "Liver Disease\n(_load_liver)",
            "<b>Header Shift Bug:</b> CSV cols 4..9 are labeled tot_proteins, albumin, ag_ratio, sgpt, sgot, alkphos, but actual UCI data sits in order alkphos, sgpt, sgot, tot_proteins, albumin, ag_ratio. 4 missing ag_ratio; target 1=patient, 2=healthy.",
            "Read columns <b>positionally (iloc[:, 0..10])</b> rather than by corrupted header name; mapped Male/Female -> 1.0/0.0 and <b>(col10 == 1) -> 1/0</b>.",
            "Blindly reading by header name swaps enzymes (ALP/SGPT up to thousands) with proteins (3-8 g/dL), destroying predictions!",
        ],
    ]
    cl_rows = [[p(h, s["th"]) for h in cl_headers]]
    for row in cl_data:
        cl_rows.append([p(c, s["td_k"] if i == 0 else s["td"]) for i, c in enumerate(row)])
    story.append(booktabs_table(cl_rows, cl_w))
    story.append(
        p(
            "Cleaned snapshots are exported to <b>backend/ml/data/processed/{disease}_clean.csv</b> for inspection.",
            s["note"],
        )
    )

    # -------------------------------------------------------------------------
    # SECTION 4: PREPROCESSING, ANTI-LEAKAGE & CLASS IMBALANCE
    # -------------------------------------------------------------------------
    story.append(CondPageBreak(95 * mm))
    story.append(p("4. Anti-Leakage Preprocessing &amp; Class Imbalance Strategy", s["h1"]))
    pp_headers = ["Component", "Configuration / Formula", "Where Applied", "Technical Rationale"]
    pp_w = [95, 145, 110, usable_w - (95 + 145 + 110)]
    pp_data = [
        [
            "Train / Test Split",
            "test_size=0.20, stratify=y, random_state=42",
            "Once before CV / fitting",
            "Locks away 20% unseen evaluation set with identical class ratio before computing any median, mean, or synthetic row.",
        ],
        [
            "Missing Imputation",
            "SimpleImputer(strategy='median')",
            "Inside CV Pipeline (ImbPipeline / SkPipeline)",
            "Lab values are skewed (e.g., SGOT up to 4929, insulin up to 846); median is robust to outliers and fills omitted optional inputs.",
        ],
        [
            "Feature Scaling",
            "StandardScaler() (zero mean, unit variance)",
            "Inside CV Pipeline after imputer",
            "Prevents large-scale labs (WBC ~8000, ALP ~200) from dominating Logistic Regression weights vs small scales (creatinine ~1.0).",
        ],
        [
            "Conditional SMOTE",
            "SMOTE(random_state=42) ONLY if minority_ratio &lt; 0.42",
            "Strictly INSIDE each CV training fold",
            "Triggered for Diabetes (34.9% pos), Kidney (37.5% neg), Liver (28.6% neg); skipped for Heart (45.9% pos). Never touches val/test folds.",
        ],
        [
            "Algorithmic Weighting",
            "class_weight='balanced' (LR, RF); scale_pos_weight = neg/pos (XGB)",
            "Classifier hyperparameter inside pipeline",
            "Complements SMOTE (and handles mild imbalance on Heart) by penalizing minority-class errors proportionally.",
        ],
    ]
    pp_rows = [[p(h, s["th"]) for h in pp_headers]]
    for row in pp_data:
        pp_rows.append([p(c, s["td_k"] if i == 0 else s["td"]) for i, c in enumerate(row)])
    story.append(booktabs_table(pp_rows, pp_w))

    # -------------------------------------------------------------------------
    # SECTION 5: TRAINING, HYPERPARAMETERS, SELECTION & CALIBRATION
    # -------------------------------------------------------------------------
    story.append(p("5. Model Training, Selection Criterion &amp; Probability Calibration", s["h1"]))

    mod_headers = ["Candidate Model", "Exact Hyperparameters (train.py)", "Why Included in Comparison"]
    mod_w = [110, 215, usable_w - (110 + 215)]
    mod_data = [
        [
            "Logistic Regression\n(logistic_regression)",
            "max_iter=1000, class_weight='balanced', random_state=42",
            "Fast, low-variance linear baseline; excels on small clean datasets (e.g., Heart 242 train rows) without overfitting.",
        ],
        [
            "Random Forest\n(random_forest)",
            "n_estimators=250, max_depth=6, min_samples_leaf=3, class_weight='balanced', random_state=42",
            "Bagged tree ensemble capturing non-linear threshold effects while bounded depth (6) and leaf size (3) curb overfitting.",
        ],
        [
            "XGBoost\n(xgboost)",
            "n_estimators=200, max_depth=3, learning_rate=0.05, subsample=0.85, colsample_bytree=0.85, scale_pos_weight=neg/pos, eval_metric='logloss'",
            "Regularized gradient boosting (shallow depth 3, lr 0.05, 85% row/col subsampling) built for mixed-scale tabular labs.",
        ],
    ]
    mod_rows = [[p(h, s["th"]) for h in mod_headers]]
    for row in mod_data:
        mod_rows.append([p(c, s["td_k"] if i == 0 else s["td"]) for i, c in enumerate(row)])
    story.append(booktabs_table(mod_rows, mod_w))
    story.append(Spacer(1, 5))

    story.append(
        p(
            "<b>Model Selection Rule (Zero Test Leakage):</b> Ranked using 5-fold Stratified CV via "
            "<b>selection_score = 0.6 x CV_ROC_AUC + 0.4 x CV_Recall</b>, balancing overall separation with high screening sensitivity.<br/>"
            "<b>Probability Calibration:</b> The winning pipeline is wrapped in <b>CalibratedClassifierCV(method='sigmoid', cv=5)</b> "
            "(Platt scaling) so predicted percentages match real risk probabilities for <b>Low (&lt;33%)</b>, "
            "<b>Moderate (33%-66%)</b>, and <b>High (&gt;66%)</b>.",
            s["body"],
        )
    )

    story.append(p("Complete Candidate Comparison &amp; Held-Out Test Metrics (from *_meta.json)", s["h2"]))
    met_headers = ["Disease", "Model", "CV AUC", "CV Rec", "Sel. Score", "Test Acc", "Test Prec", "Test Rec", "Test F1", "Test AUC"]
    met_w = [58, 92, 44, 44, 52, 46, 46, 46, 44, usable_w - (58 + 92 + 44 + 44 + 52 + 46 + 46 + 46 + 44)]
    met_raw = [
        ["Diabetes", "Logistic Regression", "0.840", "0.711", "0.7879", "0.701", "0.580", "0.537", "0.558", "0.802"],
        ["Diabetes", "Random Forest", "0.829", "0.748", "0.7966", "0.766", "0.661", "0.685", "0.673", "0.826"],
        ["Diabetes *", "XGBoost (Selected)", "0.816", "0.785", "0.8038", "0.786", "0.698", "0.685", "0.692", "0.831"],
        ["Heart *", "Logistic Reg. (Selected)", "0.834", "0.756", "0.8027", "0.836", "0.846", "0.786", "0.815", "0.914"],
        ["Heart", "Random Forest", "0.834", "0.747", "0.7995", "0.869", "0.833", "0.893", "0.862", "0.932"],
        ["Heart", "XGBoost", "0.798", "0.720", "0.7667", "0.836", "0.800", "0.857", "0.828", "0.898"],
        ["Kidney", "Logistic Regression", "0.994", "0.970", "0.9841", "0.963", "1.000", "0.940", "0.969", "0.987"],
        ["Kidney", "Random Forest", "0.994", "0.975", "0.9865", "0.938", "0.979", "0.920", "0.949", "0.989"],
        ["Kidney *", "XGBoost (Selected)", "0.995", "0.980", "0.9889", "0.938", "0.979", "0.920", "0.949", "0.991"],
        ["Liver", "Logistic Regression", "0.716", "0.568", "0.6569", "0.701", "0.714", "0.964", "0.821", "0.829"],
        ["Liver *", "Random Forest (Selected)", "0.716", "0.610", "0.6734", "0.709", "0.721", "0.964", "0.825", "0.818"],
        ["Liver", "XGBoost", "0.719", "0.562", "0.6560", "0.718", "0.723", "0.976", "0.831", "0.801"],
    ]
    met_rows = [[p(h, s["th"] if i < 2 else s["th_c"]) for i, h in enumerate(met_headers)]]
    winners = {3, 4, 9, 11}  # 1-based row indices of winning models
    for r in met_raw:
        met_rows.append(
            [p(c, s["td_k"] if i == 0 or (i == 1 and "Selected" in c) else (s["td"] if i == 1 else s["td_c"])) for i, c in enumerate(r)]
        )
    story.append(booktabs_table(met_rows, met_w, highlight_rows=winners))
    story.append(
        p(
            "*Highlighted rows mark the model selected strictly by highest CV Selection Score (not test accuracy, avoiding test-set overfitting).",
            s["note"],
        )
    )

    # -------------------------------------------------------------------------
    # SECTION 6: EXPLAINABILITY (SHAP), INFERENCE SERVICE & TESTING
    # -------------------------------------------------------------------------
    story.append(p("6. SHAP Explainability, Runtime Inference &amp; Automated Verification", s["h1"]))
    inf_headers = ["Module / Artifact", "How It Works", "Key Engineering Details"]
    inf_w = [125, 190, usable_w - (125 + 190)]
    inf_data = [
        [
            "SHAP Explainers\n({disease}_explainer.joblib)",
            "Fits imputer + scaler + winning base classifier on X_train; builds <b>LinearExplainer</b> (Heart LR) or <b>TreeExplainer</b> (Diabetes/Kidney/Liver).",
            "At inference, transforms the 1-row user input, extracts positive-class SHAP vector, sorts by |impact|, and labels direction: increases_risk / decreases_risk / neutral.",
        ],
        [
            "Runtime Normalization\n(ml_service.py)",
            "Maps 30+ aliases (e.g., alt->sgpt, ast->sgot, hb->hemoglobin, bu->blood_urea) and derives missing clinical helpers.",
            "Auto-computes <b>fasting_blood_sugar</b> (1 if glucose &gt; 120 mg/dL else 0) and <b>ag_ratio</b> (albumin / (total_proteins - albumin)) if omitted.",
        ],
        [
            "Partial-Report Safety\n(predict_all)",
            "Runs predict_one independently per disease; catches <b>MissingFeaturesError</b> rather than crashing or inventing values.",
            "Returns predictions for assessable diseases and lists exact missing required fields in <b>not_predicted</b>; optional features use training medians.",
        ],
        [
            "Saved Artifacts & Plots\n(backend/ml/artifacts/)",
            "4 calibrated models (.joblib), 4 SHAP bundles, 4 meta JSONs (thresholds, ranges, medians, metrics), 12 evaluation PNGs.",
            "3 plots per disease under plots/: confusion_matrix, roc_curve (all 3 models), and shap_summary beeswarm on held-out test set.",
        ],
        [
            "Automated Unit Tests\n(tests/test_ml.py)",
            "9 pytest cases verifying artifacts, plots, 0.33/0.66 risk bands, SHAP outputs, partial panels, and exception handling.",
            "Verified clean execution: <b>9 passed in 16.67s</b> (covering all 4 disease bundles, SHAP factors, and error checks).",
        ],
    ]
    inf_rows = [[p(h, s["th"]) for h in inf_headers]]
    for row in inf_data:
        inf_rows.append([p(c, s["td_k"] if i == 0 else s["td"]) for i, c in enumerate(row)])
    story.append(booktabs_table(inf_rows, inf_w))

    # -------------------------------------------------------------------------
    # SECTION 7: TECH STACK JUSTIFICATION SUMMARY
    # -------------------------------------------------------------------------
    story.append(p("7. ML Tech Stack Justification Table", s["h1"]))
    ts_headers = ["Technology", "Version / Package", "Role in Pipeline", "Why Chosen Over Alternatives"]
    ts_w = [95, 95, 130, usable_w - (95 + 95 + 130)]
    ts_data = [
        ["Python", "Python 3.11", "Core ML & FastAPI runtime", "Modern typing performance and full compatibility across scikit-learn, XGBoost, and SHAP."],
        ["scikit-learn", ">=1.5.0", "Splits, imputation, scaling, LR/RF, CV, Platt calibration, metrics", "Industry-standard Pipelines prevent data leakage; unified API for CalibratedClassifierCV."],
        ["XGBoost", ">=2.1.0", "Gradient boosted decision trees", "State-of-the-art accuracy on small/medium tabular lab datasets; handles non-linear biomarker interactions."],
        ["imbalanced-learn", ">=0.12.0", "ImbPipeline + SMOTE", "Integrates SMOTE cleanly as a Pipeline step so synthetic resampling runs ONLY inside CV training folds."],
        ["SHAP", ">=0.46.0", "TreeExplainer & LinearExplainer", "Game-theoretic exact local feature attributions (+ plots), stronger consistency than LIME or global Gini importance."],
        ["pandas / numpy", ">=2.2 / >=1.26", "Data cleaning, coercion, CSV I/O", "Clean handling of NaNs, BOM headers, positional column fixes, and DataFrame column-order safety."],
        ["joblib / matplotlib", ">=1.4 / >=3.9", "Model serialization & plots", "Efficient binary serialization for numpy-heavy sklearn/XGBoost objects; publication-grade ROC/CM/SHAP PNGs."],
    ]
    ts_rows = [[p(h, s["th"]) for h in ts_headers]]
    for row in ts_data:
        ts_rows.append([p(c, s["td_k"] if i == 0 else s["td"]) for i, c in enumerate(row)])
    story.append(booktabs_table(ts_rows, ts_w))

    # -------------------------------------------------------------------------
    # SECTION 8: VIVA QUESTIONS & PANEL-READY ANSWERS
    # -------------------------------------------------------------------------
    story.append(CondPageBreak(95 * mm))
    story.append(p("8. Top 16 Viva Questions &amp; Crisp Panel-Ready Answers", s["h1"]))

    qa_headers = ["#", "Likely Panel / Viva Question", "Clear, Technical Answer to Give"]
    qa_w = [30, 162, usable_w - (30 + 162)]
    qa_data = [
        [
            "Q1",
            "Why did you use classical ML (LR, RF, XGBoost) instead of Deep Learning / Neural Networks?",
            "Our datasets are small structured tabular tables (303-768 rows). On tabular data of this size, regularized tree ensembles and linear models outperform deep neural networks, train in seconds on CPU, avoid severe overfitting, and work natively with exact TreeExplainer/LinearExplainer SHAP.",
        ],
        [
            "Q2",
            "Why did you drop features like SkinThickness, ca, thal, and oldpeak if they increase accuracy?",
            "A normal person holding a routine blood report does not have skinfold caliper measurements, coronary fluoroscopy (ca), thalassemia nuclear scans (thal), or treadmill ECG ST-slope. Dropping hospital-only features trades a small accuracy margin for real-world usability (e.g., Heart still achieves 0.914 ROC-AUC).",
        ],
        [
            "Q3",
            "How did you guarantee zero data leakage during training?",
            "We split 80% train / 20% test with stratification FIRST. SimpleImputer, StandardScaler, and conditional SMOTE are chained inside a Pipeline and fitted strictly inside each 5-fold CV training fold—never touching validation folds or the 20% held-out test set.",
        ],
        [
            "Q4",
            "Why use median imputation instead of mean imputation or dropping rows?",
            "Medical lab values are heavily skewed with high outliers (e.g., SGOT up to 4929, insulin up to 846), which distort the mean. Dropping rows with missing values (like 374 zero-insulin rows in Pima) would discard half the training data. Median imputation is outlier-robust and handles omitted optional inputs at runtime.",
        ],
        [
            "Q5",
            "Why apply SMOTE conditionally (only when minority ratio < 0.42)?",
            "Heart (45.9% positive) is nearly balanced, so synthetic oversampling is unnecessary and balanced class weights suffice. Diabetes (34.9%), Kidney (37.5% neg), and Liver (28.6% neg) are imbalanced, so in-fold SMOTE balances minority sensitivity alongside class weights.",
        ],
        [
            "Q6",
            "Why did you select Logistic Regression for Heart when Random Forest had higher test accuracy (0.869 vs 0.836)?",
            "We select models strictly using 5-fold CV Selection Score (0.6*CV_ROC_AUC + 0.4*CV_Recall) on the training set—never by peeking at the held-out test set. LR scored higher on CV (0.8027 vs RF 0.7995) due to higher CV Recall (0.756 vs 0.747), keeping test evaluation completely unbiased.",
        ],
        [
            "Q7",
            "Why weight selection as 0.6 * ROC-AUC + 0.4 * Recall instead of plain Accuracy?",
            "In medical screening, missing an at-risk patient (false negative) is far riskier than flagging a healthy person for confirmatory blood work (false positive), especially on imbalanced data where Accuracy can mislead. Weighting CV Recall + ROC-AUC prioritizes catching true cases.",
        ],
        [
            "Q8",
            "What is CalibratedClassifierCV and why did you apply Platt (sigmoid) scaling?",
            "Tree ensembles and balanced weights push raw probabilities toward extremes or distort class priors. 5-fold sigmoid calibration (Platt scaling) maps raw scores to calibrated probabilities so our Low (<33%), Moderate (33-66%), and High (>66%) thresholds represent true likelihoods.",
        ],
        [
            "Q9",
            "What critical data bugs did you uncover while cleaning the raw datasets?",
            "Two major ones: (1) Pima Diabetes encoded missing glucose/BP/BMI/insulin as 0; (2) the ILPD Liver CSV had shifted column headers for columns 4..9 (swapping enzymes alkphos/sgpt/sgot with protein labels), which we fixed via positional parsing in _load_liver. Also stripped UTF-8 BOM in Heart and fractional Htn (0.37) in Kidney.",
        ],
        [
            "Q10",
            "Why is Liver accuracy (~70.9%) lower while recall is very high (96.4%)?",
            "ILPD has 71.4% positive rows and overlapping enzyme ranges between mild/fatty liver and healthy patients. Because our screening objective prioritizes sensitivity, Random Forest achieves 96.4% recall (0.818 ROC-AUC) while catching nearly all true liver-risk cases.",
        ],
        [
            "Q11",
            "Why is Kidney ROC-AUC 0.991—is there any caveat you should honestly mention?",
            "Yes—and we disclose it openly in MODEL_REPORT.md: the source kidney_model.csv already contained mean-imputed values for some missing electrolytes/counts, which increases class separation compared to messy raw lab data. Also creatinine/urea strongly separate CKD clinically.",
        ],
        [
            "Q12",
            "How does SHAP explainability work if CalibratedClassifierCV wraps the pipeline?",
            "CalibratedClassifierCV provides calibrated risk percentages, while create_shap_bundle fits the exact same imputer, scaler, SMOTE step, and winning base classifier on X_train to attach shap.LinearExplainer (LR) or shap.TreeExplainer (RF/XGBoost) for fast, exact per-feature impact attribution.",
        ],
        [
            "Q13",
            "What happens if a user uploads a partial lab report (e.g., only sugar and cholesterol)?",
            "predict_all assesses each disease independently. Diabetes runs if glucose, bmi, BP, and age are present; Kidney/Liver raise MissingFeaturesError internally and are cleanly reported under not_predicted with the exact missing biomarker names—never fabricated.",
        ],
        [
            "Q14",
            "How do you handle optional features like insulin, max_heart_rate, or A/G ratio when missing?",
            "If A/G ratio is omitted but albumin and total_proteins exist, ml_service auto-computes albumin / (total_proteins - albumin). Similarly fasting_blood_sugar is derived from glucose > 120. Any remaining omitted optional features are filled by the pipeline's training median.",
        ],
        [
            "Q15",
            "Why is your project a 'screening aid, not a diagnosis'?",
            "Models are trained on modest public benchmark cohorts (303-768 rows) with demographic biases (e.g., Pima women, 1980s Cleveland) without prospective hospital trials or CDSCO/FDA clearance. High scores prompt timely doctor consultation, never diagnosis or medication.",
        ],
        [
            "Q16",
            "How did you verify the ML pipeline works end-to-end before Phase 3+?",
            "Running python -m ml.train regenerates all .joblib models, SHAP explainers, meta JSONs, and 12 evaluation PNGs; pytest tests/test_ml.py verifies all 9 automated tests (artifact presence, risk bands, SHAP schema, optional imputation, partial panels, error cases).",
        ],
    ]
    qa_rows = [[p(h, s["th_c"] if i == 0 else s["th"]) for i, h in enumerate(qa_headers)]]
    for row in qa_data:
        qa_rows.append([p(c, s["td_c"] if i == 0 else (s["td_k"] if i == 1 else s["td"])) for i, c in enumerate(row)])
    story.append(booktabs_table(qa_rows, qa_w))

    doc.build(story, onFirstPage=draw_chrome, onLaterPages=draw_chrome)
    return OUTPUT_PDF


if __name__ == "__main__":
    out = generate_pdf()
    print(f"Generated: {out} ({out.stat().st_size:,} bytes)")
