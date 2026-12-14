"""OCR and PDF/image lab report extraction service for MedRisk AI.

Supports:
1. Selectable-text PDFs via pdfplumber (fast, high confidence).
2. Scanned PDFs via pdf2image + OpenCV preprocessing + pytesseract.
3. Images (PNG/JPG) via OpenCV preprocessing + pytesseract.
4. Synonym matching, unit conversion, confidence scoring, and missing-feature checks.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from pytesseract import Output

from app.core.config import BACKEND_DIR
from app.services.ml_service import SUPPORTED_DISEASES, get_disease_metadata

LAB_REFERENCE_PATH = BACKEND_DIR / "app" / "data" / "lab_reference.json"

# Recognized units sorted longest-first for regex matching
UNIT_PATTERN = re.compile(
    r"(mg/dl|mg%|mmol/l|umol/l|µmol/l|meq/l|gm/dl|g/dl|g%|g/l|iu/l|u/l|kg/m2|kg/m²|mmhg|bpm|%)",
    re.IGNORECASE,
)
BP_PAIR_PATTERN = re.compile(r"\b(\d{2,3})\s*/\s*(\d{2,3})\b")
NUMBER_PATTERN = re.compile(
    r"(?<![a-zA-Z])(?:\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)(?![a-zA-Z])"
)


@lru_cache(maxsize=1)
def load_lab_reference() -> dict[str, Any]:
    """Load and cache lab_reference.json."""
    return json.loads(LAB_REFERENCE_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _build_synonym_patterns() -> list[tuple[str, str, re.Pattern[str]]]:
    """Build compiled regex patterns ordered longest-synonym-first."""
    ref = load_lab_reference()["labs"]
    pairs: list[tuple[str, str]] = []
    for canonical, spec in ref.items():
        for syn in spec.get("synonyms", []):
            pairs.append((canonical, syn))

    pairs.sort(key=lambda item: len(item[1]), reverse=True)
    compiled: list[tuple[str, str, re.Pattern[str]]] = []
    for canonical, syn in pairs:
        escaped = re.escape(syn.lower())
        pattern = re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", re.IGNORECASE)
        compiled.append((canonical, syn, pattern))
    return compiled


def _estimate_skew_angle(binary_inv: np.ndarray) -> float:
    """Estimate small skew angle (-10..+10 deg) using horizontal projection variance."""
    h, w = binary_inv.shape[:2]
    scale = min(1.0, 600.0 / max(w, 1))
    small = cv2.resize(binary_inv, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    sh, sw = small.shape[:2]
    center = (sw / 2.0, sh / 2.0)

    best_angle = 0.0
    best_score = -1.0
    for angle in np.arange(-10.0, 10.5, 0.5):
        mat = cv2.getRotationMatrix2D(center, float(angle), 1.0)
        rotated = cv2.warpAffine(
            small,
            mat,
            (sw, sh),
            flags=cv2.INTER_NEAREST,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=0,
        )
        hist = np.sum(rotated > 0, axis=1, dtype=np.float64)
        score = float(np.var(hist))
        if score > best_score:
            best_score = score
            best_angle = float(angle)
    return best_angle


def preprocess_image(image_bgr: np.ndarray) -> np.ndarray:
    """Preprocess a scanned lab report image for Tesseract OCR.

    Steps:
    1. Grayscale conversion
    2. Bicubic upscaling if width < 1400px
    3. Mild denoising preserving thin digits/decimals
    4. Deskewing via projection-profile optimization
    5. Clean Otsu thresholding (avoids table row-shading artifacts)
    """
    if image_bgr.ndim == 3:
        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    else:
        gray = image_bgr.copy()

    _, w = gray.shape[:2]
    if w < 1400:
        scale = max(1.5, 1600.0 / max(w, 1))
        gray = cv2.resize(gray, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    # Mild denoising preserving thin digits/decimals and table grid spacing
    denoised = cv2.fastNlMeansDenoising(gray, None, h=6, templateWindowSize=7, searchWindowSize=21)

    # Binary foreground estimate for skew detection
    _, binary_inv = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    angle = _estimate_skew_angle(binary_inv)

    if abs(angle) >= 0.4:
        nh, nw = denoised.shape[:2]
        mat = cv2.getRotationMatrix2D((nw / 2.0, nh / 2.0), angle, 1.0)
        denoised = cv2.warpAffine(
            denoised,
            mat,
            (nw, nh),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE,
        )

    # Clean Otsu threshold keeps table text crisp without magnifying shaded row backgrounds
    _, clean_bin = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return clean_bin


def _ocr_image_lines(image_bgr: np.ndarray) -> list[tuple[str, float]]:
    """Run OpenCV preprocessing + pytesseract and return (line_text, confidence 0..1)."""
    processed = preprocess_image(image_bgr)
    results: list[tuple[str, float]] = []
    for psm_cfg in ("--psm 4", "--psm 6"):
        data = pytesseract.image_to_data(
            processed,
            output_type=Output.DICT,
            config=psm_cfg,
        )

        lines_words: dict[tuple[int, int, int], list[tuple[str, float]]] = {}
        n_items = len(data["text"])
        for idx in range(n_items):
            word = str(data["text"][idx]).strip()
            if not word:
                continue
            conf_raw = float(data["conf"][idx])
            conf = max(0.0, min(1.0, conf_raw / 100.0)) if conf_raw >= 0 else 0.5
            key = (
                int(data["block_num"][idx]),
                int(data["par_num"][idx]),
                int(data["line_num"][idx]),
            )
            lines_words.setdefault(key, []).append((word, conf))

        for key in sorted(lines_words.keys()):
            words_confs = lines_words[key]
            line_text = " ".join(w for w, _ in words_confs)
            avg_conf = sum(c for _, c in words_confs) / max(len(words_confs), 1)
            results.append((line_text, round(avg_conf, 3)))
    return results


def _extract_pdf_lines(pdf_path: Path) -> tuple[list[tuple[str, float]], str]:
    """Extract lines via pdfplumber if selectable text exists, else OCR via pdf2image."""
    collected_lines: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # Extract tables cleanly as space-separated rows first
            tables = page.extract_tables() or []
            for table in tables:
                for row in table:
                    cells = [str(c).replace("\n", " ").strip() for c in row if c]
                    if cells:
                        collected_lines.append("  ".join(cells))

            raw_text = page.extract_text() or ""
            for line in raw_text.splitlines():
                stripped = line.strip()
                if stripped:
                    collected_lines.append(stripped)

    joined = "\n".join(collected_lines)
    alpha_chars = sum(1 for ch in joined if ch.isalpha())
    if len(joined) >= 80 and alpha_chars >= 30:
        # Deduplicate exact lines while preserving order
        seen: set[str] = set()
        unique_lines: list[tuple[str, float]] = []
        for line in collected_lines:
            if line not in seen:
                seen.add(line)
                unique_lines.append((line, 0.96))
        return unique_lines, "pdfplumber_text"

    # Fallback: scanned / image-only PDF
    pil_pages = convert_from_path(str(pdf_path), dpi=220)
    ocr_lines: list[tuple[str, float]] = []
    for pil_img in pil_pages:
        bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        ocr_lines.extend(_ocr_image_lines(bgr))
    return ocr_lines, "pdf2image_tesseract"


def _convert_unit(
    raw_value: float,
    found_unit: str | None,
    spec: dict[str, Any],
) -> tuple[float, str, bool]:
    """Convert extracted value into the app's standard unit using lab_reference.json."""
    standard_unit = spec["standard_unit"]
    conversions: dict[str, float] = spec.get("unit_conversions", {})
    if not found_unit:
        return round(raw_value, 2), standard_unit, False

    norm_unit = found_unit.strip().lower().replace("µ", "u")
    # Try exact normalized key match
    for unit_key, factor in conversions.items():
        if unit_key.lower().replace("µ", "u") == norm_unit:
            converted = round(raw_value * float(factor), 2)
            return converted, standard_unit, True

    return round(raw_value, 2), found_unit, False


def _parse_lines(lines_with_conf: list[tuple[str, float]]) -> list[dict[str, Any]]:
    """Parse canonical biomarker fields from extracted report lines."""
    labs_ref = load_lab_reference()["labs"]
    patterns = _build_synonym_patterns()
    extracted_by_name: dict[str, dict[str, Any]] = {}

    for line_text, line_conf in lines_with_conf:
        # Skip obvious header/patient metadata lines
        lower_line = line_text.lower()
        if lower_line.startswith(("test name", "patient:", "ref id")):
            continue

        # Collect all non-overlapping synonym matches left-to-right so two-column rows parse both columns
        line_matches: list[tuple[int, int, str]] = []
        used_spans: list[tuple[int, int]] = []
        for canonical, _, pattern in patterns:
            for match in pattern.finditer(line_text):
                start, end = match.start(), match.end()
                if any(not (end <= us or start >= ue) for us, ue in used_spans):
                    continue
                used_spans.append((start, end))
                line_matches.append((start, end, canonical))

        line_matches.sort(key=lambda item: item[0])

        for idx, (_, end, canonical) in enumerate(line_matches):
            next_start = (
                line_matches[idx + 1][0] if idx + 1 < len(line_matches) else len(line_text)
            )
            tail = line_text[end:next_start]

            # Special handling for combined blood pressure e.g. "142/88 mmHg"
            if canonical == "resting_bp":
                bp_match = BP_PAIR_PATTERN.search(tail)
                if bp_match:
                    sys_val = float(bp_match.group(1))
                    dia_val = float(bp_match.group(2))
                    for bp_key, bp_val in (("resting_bp", sys_val), ("blood_pressure", dia_val)):
                        if bp_key in extracted_by_name and extracted_by_name[bp_key]["confidence"] >= line_conf:
                            continue
                        bp_spec = labs_ref[bp_key]
                        in_valid = bp_spec["valid_min"] <= bp_val <= bp_spec["valid_max"]
                        is_abnormal = not (bp_spec["normal_min"] <= bp_val <= bp_spec["normal_max"])
                        extracted_by_name[bp_key] = {
                            "name": bp_key,
                            "display_name": bp_spec["display_name"],
                            "value": bp_val,
                            "unit": bp_spec["standard_unit"],
                            "confidence": round(line_conf, 3),
                            "source_text": line_text,
                            "needs_review": bool(line_conf < 0.75 or not in_valid),
                            "is_abnormal": is_abnormal,
                            "normal_range": bp_spec["normal_range_text"],
                        }
                    continue

            # Skip if this field was already parsed with higher confidence
            if canonical in extracted_by_name and extracted_by_name[canonical]["confidence"] >= line_conf:
                continue

            num_match = NUMBER_PATTERN.search(tail)
            if not num_match:
                continue

            raw_num_str = num_match.group(0).replace(",", "")
            try:
                raw_val = float(raw_num_str)
            except ValueError:
                continue

            unit_search_region = tail[num_match.end() : num_match.end() + 24]
            unit_match = UNIT_PATTERN.search(unit_search_region)
            found_unit = unit_match.group(1) if unit_match else None

            spec = labs_ref[canonical]
            std_val, std_unit, _ = _convert_unit(raw_val, found_unit, spec)
            in_valid = spec["valid_min"] <= std_val <= spec["valid_max"]
            is_abnormal = not (spec["normal_min"] <= std_val <= spec["normal_max"])

            extracted_by_name[canonical] = {
                "name": canonical,
                "display_name": spec["display_name"],
                "value": std_val,
                "unit": std_unit,
                "confidence": round(line_conf, 3),
                "source_text": line_text,
                "needs_review": bool(line_conf < 0.75 or not in_valid),
                "is_abnormal": is_abnormal,
                "normal_range": spec["normal_range_text"],
            }

    return list(extracted_by_name.values())


def compute_missing_required_features(extracted_names: set[str]) -> dict[str, Any]:
    """Return missing required ML features per disease and as a deduplicated list."""
    missing_by_disease: dict[str, list[str]] = {}
    all_missing: set[str] = set()

    # Auto-derive fasting_blood_sugar when glucose is extracted
    effective_names = set(extracted_names)
    if "glucose" in effective_names:
        effective_names.add("fasting_blood_sugar")

    for disease in SUPPORTED_DISEASES:
        meta = get_disease_metadata(disease)
        required = meta["required_features"]
        missing = [feat for feat in required if feat not in effective_names]
        if missing:
            missing_by_disease[disease] = missing
            all_missing.update(missing)

    return {
        "missing_required_by_disease": missing_by_disease,
        "all_missing_required_features": sorted(all_missing),
    }


def extract_lab_report(file_path: str | Path) -> dict[str, Any]:
    """Extract structured biomarker values from a PDF, PNG, or JPG lab report."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Report file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".pdf":
        lines_with_conf, method = _extract_pdf_lines(path)
    elif suffix in {".png", ".jpg", ".jpeg"}:
        img_bgr = cv2.imread(str(path))
        if img_bgr is None:
            raise ValueError("Could not decode uploaded image file.")
        lines_with_conf = _ocr_image_lines(img_bgr)
        method = "opencv_tesseract"
    else:
        raise ValueError(f"Unsupported file extension '{suffix}'. Allowed: .pdf, .png, .jpg, .jpeg")

    extracted_fields = _parse_lines(lines_with_conf)
    extracted_values = {item["name"]: item["value"] for item in extracted_fields}
    missing_info = compute_missing_required_features(set(extracted_values.keys()))

    return {
        "filename": path.name,
        "extraction_method": method,
        "extracted_count": len(extracted_fields),
        "fields": extracted_fields,
        "extracted_values": extracted_values,
        "missing_required_by_disease": missing_info["missing_required_by_disease"],
        "all_missing_required_features": missing_info["all_missing_required_features"],
        "raw_text_preview": "\n".join(line for line, _ in lines_with_conf[:40]),
        "disclaimer": "This is a screening aid, not a diagnosis.",
    }
