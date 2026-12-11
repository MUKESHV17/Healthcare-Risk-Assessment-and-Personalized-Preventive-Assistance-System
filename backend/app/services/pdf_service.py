"""Branded multi-page ReportLab PDF generator for MedRisk AI screening reports.

Supports both English (``lang="en"``) and Tamil (``lang="ta"``) using bundled
open-licensed Noto Sans and Noto Sans Tamil TTF fonts, with visual Tamil vowel
reordering so ReportLab renders Tamil cleanly alongside Latin/numeric tokens.
"""

from __future__ import annotations

import io
import os
import re
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.graphics.shapes import Circle, Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.core.config import BACKEND_DIR
from app.services.ocr_service import load_lab_reference

FONTS_DIR = BACKEND_DIR / "app" / "assets" / "fonts"

TEAL_PRIMARY = colors.HexColor("#0F766E")
TEAL_LIGHT = colors.HexColor("#CCFBF1")
SLATE_DARK = colors.HexColor("#0F172A")
SLATE_MUTED = colors.HexColor("#475569")
SLATE_BORDER = colors.HexColor("#CBD5E1")
BG_SOFT = colors.HexColor("#F8FAFC")

RISK_COLORS = {
    "Low": (colors.HexColor("#059669"), colors.HexColor("#ECFDF5")),
    "Moderate": (colors.HexColor("#D97706"), colors.HexColor("#FFFBEB")),
    "High": (colors.HexColor("#DC2626"), colors.HexColor("#FEF2F2")),
}

TAMIL_PRE_VOWEL_RE = re.compile(
    r"(\u0B95\u0BCD\u0BB7|[\u0B95-\u0BB9])([\u0BC6\u0BC7\u0BC8\u0BCA\u0BCB\u0BCC])"
)
TAMIL_RUN_RE = re.compile(r"([\u0B80-\u0BFF]+)")


@lru_cache(maxsize=1)
def _register_fonts() -> None:
    """Register Noto Sans (Latin) and Noto Sans Tamil fonts once per process."""
    latin_reg = FONTS_DIR / "NotoSans-Regular.ttf"
    latin_bold = FONTS_DIR / "NotoSans-Bold.ttf"
    tamil_reg = FONTS_DIR / "NotoSansTamil-Regular.ttf"
    tamil_bold = FONTS_DIR / "NotoSansTamil-Bold.ttf"

    if latin_reg.exists():
        pdfmetrics.registerFont(TTFont("NotoSans", str(latin_reg)))
    if latin_bold.exists():
        pdfmetrics.registerFont(TTFont("NotoSans-Bold", str(latin_bold)))
    if tamil_reg.exists():
        pdfmetrics.registerFont(TTFont("NotoSansTamil", str(tamil_reg)))
    if tamil_bold.exists():
        pdfmetrics.registerFont(TTFont("NotoSansTamil-Bold", str(tamil_bold)))


def shape_tamil_for_reportlab(text: str) -> str:
    """Reorder Tamil pre-base and split vowel signs visually for ReportLab."""

    def _repl(match: re.Match[str]) -> str:
        cons, vowel = match.group(1), match.group(2)
        if vowel in ("\u0BC6", "\u0BC7", "\u0BC8"):
            return vowel + cons
        if vowel == "\u0BCA":
            return "\u0BC6" + cons + "\u0BBE"
        if vowel == "\u0BCB":
            return "\u0BC7" + cons + "\u0BBE"
        if vowel == "\u0BCC":
            return "\u0BC6" + cons + "\u0BD7"
        return match.group(0)

    return TAMIL_PRE_VOWEL_RE.sub(_repl, text)


def format_bilingual_markup(text: str, bold: bool = False) -> str:
    """Escape XML entities and wrap Tamil runs in NotoSansTamil font tags."""
    shaped = shape_tamil_for_reportlab(text)
    escaped = escape(shaped)
    tamil_font = "NotoSansTamil-Bold" if bold else "NotoSansTamil"
    if tamil_font not in pdfmetrics.getRegisteredFontNames():
        tamil_font = "NotoSansTamil"
    return TAMIL_RUN_RE.sub(rf'<font name="{tamil_font}">\1</font>', escaped)


def _p(text: str, style: ParagraphStyle, bold: bool = False) -> Paragraph:
    return Paragraph(format_bilingual_markup(text, bold=bold), style)


def _risk_bar_drawing(percentage: float, level: str) -> Drawing:
    """Create a compact horizontal risk progress bar for table cells."""
    bar_w = 68
    bar_h = 8
    d = Drawing(bar_w, 14)
    fg, _ = RISK_COLORS.get(level, (TEAL_PRIMARY, TEAL_LIGHT))
    d.add(Rect(0, 3, bar_w, bar_h, fillColor=colors.HexColor("#E2E8F0"), strokeColor=None, rx=3, ry=3))
    fill_w = max(2.0, min(bar_w, (percentage / 100.0) * bar_w))
    d.add(Rect(0, 3, fill_w, bar_h, fillColor=fg, strokeColor=None, rx=3, ry=3))
    return d


def _brand_logo_drawing() -> Drawing:
    """Create a vector MedRisk AI shield/pulse emblem."""
    d = Drawing(28, 28)
    d.add(Circle(14, 14, 13, fillColor=TEAL_PRIMARY, strokeColor=None))
    d.add(String(7.5, 10, "M+", fontName="NotoSans-Bold", fontSize=10, fillColor=colors.white))
    return d


def _generate_trend_chart_png(history_rows: list[dict[str, Any]], lang: str) -> io.BytesIO | None:
    """Render a compact matplotlib risk-over-time chart when >=2 assessments exist."""
    if len(history_rows) < 2:
        return None

    dates = [
        datetime.fromisoformat(str(r["created_at"]).replace("Z", "+00:00")).strftime("%b %d")
        for r in history_rows
    ]
    series_cfg = [
        ("diabetes", "Diabetes" if lang == "en" else "Diabetes", "#0F766E"),
        ("heart", "Heart" if lang == "en" else "Heart", "#0284C7"),
        ("kidney", "Kidney" if lang == "en" else "Kidney", "#D97706"),
        ("liver", "Liver" if lang == "en" else "Liver", "#7C3AED"),
    ]

    fig, ax = plt.subplots(figsize=(6.4, 2.4), dpi=150)
    plotted = False
    for key, label, color in series_cfg:
        ys = []
        xs = []
        for idx, row in enumerate(history_rows):
            pred = (row.get("results") or {}).get("predictions", {}).get(key)
            if pred is not None:
                xs.append(dates[idx])
                ys.append(float(pred["percentage"]))
        if len(ys) >= 2:
            ax.plot(xs, ys, marker="o", linewidth=2, markersize=4, label=label, color=color)
            plotted = True

    if not plotted:
        plt.close(fig)
        return None

    ax.axhline(33, color="#F59E0B", linestyle="--", linewidth=0.8, alpha=0.7)
    ax.axhline(66, color="#EF4444", linestyle="--", linewidth=0.8, alpha=0.7)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Risk %", fontsize=8)
    ax.tick_params(axis="both", labelsize=7.5)
    ax.grid(alpha=0.2)
    ax.legend(loc="upper right", ncol=4, fontsize=7, frameon=False)
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf


class _FooterCanvas(canvas.Canvas):
    """Canvas adding the mandatory screening disclaimer and Page X of Y footer."""

    def __init__(self, *args: Any, footer_text: str = "", **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._saved_page_states: list[dict[str, Any]] = []
        self._footer_text = footer_text

    def showPage(self) -> None:
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(total_pages)
            super().showPage()
        super().save()

    def _draw_footer(self, total_pages: int) -> None:
        self.saveState()
        page_w = A4[0]
        self.setStrokeColor(SLATE_BORDER)
        self.setLineWidth(0.5)
        self.line(16 * mm, 16 * mm, page_w - 16 * mm, 16 * mm)

        self.setFont("NotoSans", 7.5)
        self.setFillColor(SLATE_MUTED)
        self.drawString(16 * mm, 11 * mm, self._footer_text)
        self.drawRightString(
            page_w - 16 * mm,
            11 * mm,
            f"Page {self._pageNumber} of {total_pages}",
        )
        self.restoreState()


def generate_assessment_pdf(
    *,
    assessment: dict[str, Any],
    user: dict[str, Any],
    history_rows: list[dict[str, Any]] | None = None,
    lang: str = "en",
) -> bytes:
    """Render a multi-page branded screening report PDF and return raw bytes."""
    _register_fonts()
    lang_key = "ta" if lang == "ta" else "en"
    is_ta = lang_key == "ta"

    buf = io.BytesIO()
    footer_msg = (
        "This report is a screening aid generated by an AI system. "
        "It is not a diagnosis. Please consult a qualified doctor."
    )

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=22 * mm,
        title=f"MedRisk AI Screening Report #{assessment['id']}",
    )

    base = getSampleStyleSheet()
    style_title = ParagraphStyle(
        "MedTitle",
        parent=base["Normal"],
        fontName="NotoSans-Bold",
        fontSize=15,
        leading=19,
        textColor=SLATE_DARK,
    )
    style_h2 = ParagraphStyle(
        "MedH2",
        parent=base["Normal"],
        fontName="NotoSans-Bold",
        fontSize=11.5,
        leading=15,
        textColor=TEAL_PRIMARY,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True,
    )
    style_body = ParagraphStyle(
        "MedBody",
        parent=base["Normal"],
        fontName="NotoSans",
        fontSize=9,
        leading=13,
        textColor=SLATE_DARK,
    )
    style_small = ParagraphStyle(
        "MedSmall",
        parent=base["Normal"],
        fontName="NotoSans",
        fontSize=8,
        leading=11,
        textColor=SLATE_MUTED,
    )

    story: list[Any] = []

    # 1. Header Banner
    created_raw = str(assessment.get("created_at", ""))
    try:
        created_str = datetime.fromisoformat(created_raw.replace("Z", "+00:00")).strftime(
            "%d %b %Y, %I:%M %p"
        )
    except ValueError:
        created_str = created_raw[:16]

    patient_name = str(user.get("name", "Patient"))
    patient_age = user.get("age") or (assessment.get("verified_values") or {}).get("age") or "—"
    patient_gender = user.get("gender") or "—"

    header_tbl = Table(
        [
            [
                _brand_logo_drawing(),
                _p(
                    "MedRisk AI — Preventive Health Screening Report"
                    if not is_ta
                    else "MedRisk AI — தடுப்பு சுகாதார பரிசோதனை அறிக்கை",
                    style_title,
                    bold=True,
                ),
                _p(f"Report #{assessment['id']}\n{created_str}", style_small),
            ],
            [
                "",
                _p(
                    f"Patient: {patient_name}   |   Age: {patient_age}   |   Gender: {patient_gender}"
                    if not is_ta
                    else f"பயனர்: {patient_name}   |   வயது: {patient_age}   |   பாலினம்: {patient_gender}",
                    style_body,
                ),
                _p(
                    f"Source: {str(assessment.get('source', 'manual')).upper()}"
                    if not is_ta
                    else f"மூலம்: {str(assessment.get('source', 'manual')).upper()}",
                    style_small,
                ),
            ],
        ],
        colWidths=[12 * mm, 126 * mm, 40 * mm],
    )
    header_tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BACKGROUND", (0, 0), (-1, -1), BG_SOFT),
                ("BOX", (0, 0), (-1, -1), 0.75, TEAL_PRIMARY),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(header_tbl)
    story.append(Spacer(1, 5 * mm))

    plan = assessment.get("plan") or {}
    results = assessment.get("results") or {}
    predictions: dict[str, Any] = results.get("predictions") or {}

    # 2. Plain-Language Summary + High-Risk Safety Alert
    story.append(
        _p(
            "Plain-Language Summary" if not is_ta else "எளிய சுருக்கம்",
            style_h2,
            bold=True,
        )
    )
    summary_obj = plan.get("summary") or {}
    summary_text = (
        summary_obj.get(lang_key)
        or summary_obj.get("en")
        or "Screening summary generated from your verified biomarkers."
    )
    safety = plan.get("safety") or {}
    if safety.get("consult_doctor_prominent"):
        cta = safety.get(f"primary_call_to_action_{lang_key}") or safety.get(
            "primary_call_to_action_en", ""
        )
        summary_text = f"{summary_text}\n\nIMPORTANT: {cta}"

    summary_box = Table([[_p(summary_text, style_body)]], colWidths=[178 * mm])
    summary_box.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor("#FEF2F2")
                    if safety.get("consult_doctor_prominent")
                    else TEAL_LIGHT,
                ),
                ("BOX", (0, 0), (-1, -1), 0.6, SLATE_BORDER),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(summary_box)
    story.append(Spacer(1, 3 * mm))

    # 3. 4-Disease Risk Table with Color-Coded Levels & Visual Bars
    story.append(
        _p(
            "Disease Screening Risk Summary"
            if not is_ta
            else "4 நோய்களுக்கான பரிசோதனை ஆபத்து",
            style_h2,
            bold=True,
        )
    )

    risk_rows: list[list[Any]] = [
        [
            _p("Condition" if not is_ta else "நோய்", style_body, bold=True),
            _p("Risk %" if not is_ta else "ஆபத்து %", style_body, bold=True),
            _p("Level" if not is_ta else "நிலை", style_body, bold=True),
            _p("Visual Indicator" if not is_ta else "அளவுகோல்", style_body, bold=True),
        ]
    ]
    row_bg_styles: list[tuple[Any, ...]] = [
        ("BACKGROUND", (0, 0), (-1, 0), TEAL_PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, SLATE_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]
    # Header white text style override
    style_hdr = ParagraphStyle("MedHdr", parent=style_body, textColor=colors.white)
    risk_rows[0] = [
        _p("Condition" if not is_ta else "நோய்", style_hdr, bold=True),
        _p("Risk %" if not is_ta else "ஆபத்து %", style_hdr, bold=True),
        _p("Level" if not is_ta else "நிலை", style_hdr, bold=True),
        _p("Visual Indicator" if not is_ta else "அளவுகோல்", style_hdr, bold=True),
    ]

    for idx, (d_key, pred) in enumerate(predictions.items(), start=1):
        per_d = (plan.get("per_disease") or {}).get(d_key, {})
        d_name = per_d.get(f"display_name_{lang_key}") or pred.get("display_name", d_key)
        pct = float(pred.get("percentage", 0.0))
        level = str(pred.get("level", "Low"))
        fg, bg = RISK_COLORS.get(level, (SLATE_DARK, BG_SOFT))
        level_style = ParagraphStyle(f"Lvl{idx}", parent=style_body, textColor=fg)

        level_display = (
            level
            if not is_ta
            else {"Low": "குறைவு", "Moderate": "மிதமானது", "High": "அதிகம்"}.get(level, level)
        )

        risk_rows.append(
            [
                _p(d_name, style_body, bold=True),
                _p(f"{pct:.1f}%", style_body, bold=True),
                _p(level_display, level_style, bold=True),
                _risk_bar_drawing(pct, level),
            ]
        )
        row_bg_styles.append(("BACKGROUND", (2, idx), (2, idx), bg))

    risk_tbl = Table(risk_rows, colWidths=[62 * mm, 26 * mm, 34 * mm, 56 * mm])
    risk_tbl.setStyle(TableStyle(row_bg_styles))
    story.append(risk_tbl)
    story.append(Spacer(1, 3 * mm))

    # 4. Plain-Language "Why" & "What to Do" per Disease
    story.append(
        _p(
            "Why These Scores & Next Steps"
            if not is_ta
            else "காரணங்கள் மற்றும் அடுத்த படிகள்",
            style_h2,
            bold=True,
        )
    )
    for d_key, pred in predictions.items():
        per_d = (plan.get("per_disease") or {}).get(d_key, {})
        d_name = per_d.get(f"display_name_{lang_key}") or pred.get("display_name", d_key)
        why_txt = per_d.get(f"why_{lang_key}") or per_d.get("why_en", "")
        do_txt = per_d.get(f"what_to_do_{lang_key}") or per_d.get("what_to_do_en", "")
        factors = pred.get("top_factors", [])[:3]
        factor_line = ", ".join(
            f"{f['display_name']}={f['value']} {f['unit']} ({'+risk' if f['direction']=='increases_risk' else '-risk'})"
            for f in factors
        )
        lbl_factors = "Top factors" if not is_ta else "முக்கிய காரணிகள்"
        lbl_action = "Action" if not is_ta else "செயல்பாடு"
        level_lbl = (
            pred["level"]
            if not is_ta
            else {"Low": "குறைவு", "Moderate": "மிதமானது", "High": "அதிகம்"}.get(
                pred["level"], pred["level"]
            )
        )
        block = (
            f"<b>{format_bilingual_markup(d_name, bold=True)}</b> ({pred['percentage']}% — {format_bilingual_markup(level_lbl)}): "
            f"{format_bilingual_markup(why_txt)}<br/>"
            f"<i>{format_bilingual_markup(lbl_factors)}:</i> {format_bilingual_markup(factor_line)}<br/>"
            f"<i>{format_bilingual_markup(lbl_action)}:</i> {format_bilingual_markup(do_txt)}"
        )
        story.append(Paragraph(block, style_body))
        story.append(Spacer(1, 2.5 * mm))

    # 5. Verified Lab Values Table
    story.append(
        _p(
            "Verified Lab Values" if not is_ta else "சரிபார்க்கப்பட்ட பரிசோதனை அளவுகள்",
            style_h2,
            bold=True,
        )
    )
    lab_ref = load_lab_reference().get("labs", {})
    lab_rows: list[list[Any]] = [
        [
            _p("Biomarker" if not is_ta else "பரிசோதனை", style_hdr, bold=True),
            _p("Your Value" if not is_ta else "மதிப்பு", style_hdr, bold=True),
            _p("Normal Range" if not is_ta else "இயல்பு வரம்பு", style_hdr, bold=True),
            _p("Status" if not is_ta else "நிலை", style_hdr, bold=True),
        ]
    ]
    verified_vals: dict[str, Any] = assessment.get("verified_values") or {}
    for k, val in verified_vals.items():
        if not isinstance(val, (int, float)) or k not in lab_ref:
            continue
        spec = lab_ref[k]
        name = spec.get(f"display_name_{'ta' if is_ta else 'en'}") or spec.get("display_name", k)
        nmin = float(spec["normal_min"])
        nmax = float(spec["normal_max"])
        if val < nmin:
            status_lbl = "Low" if not is_ta else "குறைவு"
        elif val > nmax:
            status_lbl = "High" if not is_ta else "அதிகம்"
        else:
            status_lbl = "Normal" if not is_ta else "இயல்பு"
        lab_rows.append(
            [
                _p(name, style_body),
                _p(f"{val} {spec['standard_unit']}", style_body, bold=True),
                _p(spec["normal_range_text"], style_small),
                _p(status_lbl, style_body),
            ]
        )

    if len(lab_rows) > 1:
        lab_tbl = Table(lab_rows, colWidths=[68 * mm, 34 * mm, 50 * mm, 26 * mm])
        lab_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), TEAL_PRIMARY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BG_SOFT]),
                    ("GRID", (0, 0), (-1, -1), 0.35, SLATE_BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(lab_tbl)
        story.append(Spacer(1, 3 * mm))

    # 6. Personalized Preventive Plan
    story.append(
        _p(
            "Personalized Preventive Plan"
            if not is_ta
            else "தனிப்பயனாக்கப்பட்ட தடுப்புத் திட்டம்",
            style_h2,
            bold=True,
        )
    )
    diet_plan = plan.get("diet_plan") or {}
    eat_more = "; ".join(item.get(lang_key) or item.get("en", "") for item in (diet_plan.get("eat_more") or [])[:4])
    limit_txt = "; ".join(item.get(lang_key) or item.get("en", "") for item in (diet_plan.get("limit") or [])[:3])
    avoid_txt = "; ".join(item.get(lang_key) or item.get("en", "") for item in (diet_plan.get("avoid") or [])[:3])

    lbl_eat = "Eat More" if not is_ta else "அதிகம் சேர்க்கவும்"
    lbl_limit = "Limit" if not is_ta else "குறைக்கவும்"
    lbl_avoid = "Avoid" if not is_ta else "தவிர்க்கவும்"
    lbl_act = "Weekly Activity" if not is_ta else "வாராந்திர உடற்பயிற்சி"
    lbl_retest = "Retest Schedule" if not is_ta else "மறுபரிசோதனை அட்டவணை"
    lbl_spec = "Recommended Specialists" if not is_ta else "பரிந்துரைக்கப்படும் நிபுணர்கள்"
    lbl_warn = (
        "Warning Signs — See a doctor immediately"
        if not is_ta
        else "எச்சரிக்கை அறிகுறிகள் — உடனே மருத்துவரை அணுகவும்"
    )

    story.append(_p(f"{lbl_eat}: {eat_more}", style_body))
    story.append(_p(f"{lbl_limit}: {limit_txt}", style_body))
    story.append(_p(f"{lbl_avoid}: {avoid_txt}", style_body))
    story.append(Spacer(1, 2 * mm))

    act = plan.get("activity_plan") or {}
    act_text = act.get(f"schedule_{lang_key}") or act.get("schedule_en", "")
    story.append(
        _p(
            f"{lbl_act} ({act.get('weekly_minutes', 150)} min/wk): {act_text}",
            style_body,
        )
    )
    story.append(Spacer(1, 2 * mm))

    retest_items = plan.get("retest_schedule") or []
    retest_summary = " | ".join(
        f"{r.get(f'test_{lang_key}') or r.get('test_en')}: {r.get(f'when_{lang_key}') or r.get('when_en')}"
        for r in retest_items
    )
    if retest_summary:
        story.append(_p(f"{lbl_retest}: {retest_summary}", style_body))

    specs = plan.get("specialist_recommendations") or []
    spec_line = " | ".join(
        f"{s.get(f'specialist_{lang_key}') or s.get('specialist_en')} ({s.get('urgency', 'routine')})"
        for s in specs
    )
    if spec_line:
        story.append(_p(f"{lbl_spec}: {spec_line}", style_body))

    warns = " ".join(w.get(lang_key) or w.get("en", "") for w in (plan.get("warning_signs") or []))
    if warns:
        story.append(Spacer(1, 2 * mm))
        warn_tbl = Table(
            [[_p(f"{lbl_warn}: {warns}", style_body)]],
            colWidths=[178 * mm],
        )
        warn_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FEF2F2")),
                    ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#FCA5A5")),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(warn_tbl)

    # 7. Trend / Comparison Section (if historical assessments exist)
    if history_rows and len(history_rows) >= 2:
        story.append(Spacer(1, 3 * mm))
        trend_heading = _p(
            "Longitudinal Risk Trend"
            if not is_ta
            else "காலப்போக்கில் ஆபத்துப் போக்கு",
            style_h2,
            bold=True,
        )
        chart_buf = _generate_trend_chart_png(history_rows, lang_key)
        trend_flowables: list[Any] = [trend_heading]
        if chart_buf is not None:
            trend_flowables.append(RLImage(chart_buf, width=170 * mm, height=64 * mm))
            trend_flowables.append(Spacer(1, 2.5 * mm))

        prev_row = history_rows[-2]
        prev_preds = (prev_row.get("results") or {}).get("predictions") or {}
        comp_rows: list[list[Any]] = [
            [
                _p("Condition" if not is_ta else "நோய்", style_hdr, bold=True),
                _p("Previous" if not is_ta else "முந்தையது", style_hdr, bold=True),
                _p("Current" if not is_ta else "தற்போதையது", style_hdr, bold=True),
                _p("Change" if not is_ta else "மாற்றம்", style_hdr, bold=True),
            ]
        ]
        for d_key, pred in predictions.items():
            prev_p = prev_preds.get(d_key)
            if not prev_p:
                continue
            per_d = (plan.get("per_disease") or {}).get(d_key, {})
            d_name = per_d.get(f"display_name_{lang_key}") or pred.get("display_name", d_key)
            old_pct = float(prev_p.get("percentage", 0.0))
            new_pct = float(pred.get("percentage", 0.0))
            diff = round(new_pct - old_pct, 1)
            if diff <= -1.0:
                chg_txt = f"{diff:+.1f}% (Improved)" if not is_ta else f"{diff:+.1f}% (மேம்பட்டுள்ளது)"
            elif diff >= 1.0:
                chg_txt = f"{diff:+.1f}% (Worsened)" if not is_ta else f"{diff:+.1f}% (அதிகரித்துள்ளது)"
            else:
                chg_txt = f"{diff:+.1f}% (No change)" if not is_ta else f"{diff:+.1f}% (மாற்றம் இல்லை)"
            comp_rows.append(
                [
                    _p(d_name, style_body, bold=True),
                    _p(f"{old_pct:.1f}%", style_body),
                    _p(f"{new_pct:.1f}%", style_body, bold=True),
                    _p(chg_txt, style_body),
                ]
            )
        if len(comp_rows) > 1:
            comp_tbl = Table(comp_rows, colWidths=[54 * mm, 34 * mm, 36 * mm, 54 * mm])
            comp_tbl.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), TEAL_PRIMARY),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BG_SOFT]),
                        ("GRID", (0, 0), (-1, -1), 0.35, SLATE_BORDER),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                        ("PADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            trend_flowables.append(comp_tbl)
        story.append(KeepTogether(trend_flowables))

    doc.build(
        story,
        canvasmaker=lambda *args, **kwargs: _FooterCanvas(
            *args, footer_text=footer_msg, **kwargs
        ),
    )
    return buf.getvalue()
