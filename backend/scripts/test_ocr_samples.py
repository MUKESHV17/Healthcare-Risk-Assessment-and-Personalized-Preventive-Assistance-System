"""Evaluate OCR accuracy across all synthetic sample reports in /sample_reports/.

Usage:
    cd backend
    .venv/bin/python -m scripts.test_ocr_samples
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.ocr_service import extract_lab_report  # noqa: E402

SAMPLE_DIR = ROOT_DIR / "sample_reports"
EXPECTED_PATH = SAMPLE_DIR / "EXPECTED_VALUES.json"
GROUND_TRUTH_PATH = SAMPLE_DIR / "ground_truth.json"
EVAL_DOC_PATH = ROOT_DIR / "docs" / "OCR_EVALUATION.md"


def _within_tolerance(expected: float, actual: float) -> bool:
    tol = max(0.3, abs(expected) * 0.03)
    return abs(actual - expected) <= tol


def _evaluate_entry(filename: str, spec: dict[str, Any]) -> dict[str, Any]:
    file_path = SAMPLE_DIR / filename
    result = extract_lab_report(file_path)
    extracted = result["extracted_values"]
    fields_by_name = {f["name"]: f for f in result["fields"]}
    expected_vals: dict[str, float] = spec["expected_values"]

    matched = 0
    mismatches: list[str] = []
    for key, exp in expected_vals.items():
        if key not in extracted:
            mismatches.append(f"{key} (missing)")
            continue
        act = float(extracted[key])
        if _within_tolerance(float(exp), act):
            matched += 1
        else:
            mismatches.append(f"{key} (exp={exp}, got={act})")

    total = len(expected_vals)
    acc = round((matched / total) * 100.0, 1) if total else 100.0

    # Check expected needs_review flags (e.g., Case 8b creatinine=18)
    flagged_ok = True
    notes: list[str] = []
    for rf in spec.get("expected_review_fields", []):
        is_flagged = bool(fields_by_name.get(rf, {}).get("needs_review"))
        if is_flagged:
            notes.append(f"`{rf}` flagged needs_review=True")
        else:
            flagged_ok = False
            notes.append(f"MISS: `{rf}` not flagged")

    missing_diseases = sorted(result.get("missing_required_by_disease", {}).keys())
    exp_missing = sorted(spec.get("expected_missing_diseases", []))
    if exp_missing:
        if all(d in missing_diseases for d in exp_missing):
            notes.append(f"missing={','.join(exp_missing)}")
        else:
            notes.append(f"missing_got={','.join(missing_diseases)}")

    if mismatches:
        notes.append("misses: " + "; ".join(mismatches))
    elif not notes:
        notes.append("All fields exact")

    return {
        "filename": filename,
        "layout": spec.get("layout", "table"),
        "method": result.get("extraction_method", ""),
        "expected_count": total,
        "matched_count": matched,
        "accuracy_pct": acc,
        "flagged_ok": flagged_ok,
        "notes": " | ".join(notes),
    }


def main() -> None:
    expected_manifest: dict[str, Any] = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))
    results = [_evaluate_entry(fname, spec) for fname, spec in expected_manifest.items()]

    total_expected = sum(r["expected_count"] for r in results)
    total_matched = sum(r["matched_count"] for r in results)
    overall_acc = round((total_matched / total_expected) * 100.0, 1) if total_expected else 100.0

    # Print console table
    header = f"{'Sample File':<36} | {'Layout':<16} | {'Matched':<8} | {'Acc %':>6} | Notes"
    print(header)
    print("-" * len(header))
    for r in results:
        frac = f"{r['matched_count']}/{r['expected_count']}"
        print(f"{r['filename']:<36} | {r['layout']:<16} | {frac:<8} | {r['accuracy_pct']:>5.1f}% | {r['notes']}")
    print("-" * len(header))
    print(f"OVERALL (22 Case & Trend Reports): {total_matched}/{total_expected} ({overall_acc:.1f}%)")

    # Also summarize the original 5 multi-format benchmark files if present
    baseline_rows: list[dict[str, Any]] = []
    if GROUND_TRUTH_PATH.exists():
        gt = json.loads(GROUND_TRUTH_PATH.read_text(encoding="utf-8"))
        for fname, exp_map in gt.items():
            if (SAMPLE_DIR / fname).exists():
                baseline_rows.append(
                    _evaluate_entry(
                        fname,
                        {
                            "layout": fname.split("_", 2)[-1].rsplit(".", 1)[0],
                            "expected_values": exp_map,
                            "expected_review_fields": [],
                            "expected_missing_diseases": [],
                        },
                    )
                )

    md_lines = [
        "# MedRisk AI — OCR Extraction Accuracy Evaluation",
        "",
        "> **Mandatory Disclaimer:** *This is a screening aid, not a diagnosis.*",
        "",
        "Generated automatically by `python -m scripts.test_ocr_samples` across all synthetic reports in `/sample_reports/` (`Sample Diagnostics Lab`, 100% synthetic data).",
        "",
        f"## 8-Case Suite & 4 Longitudinal Trend Reports ({total_matched}/{total_expected} fields matched — **{overall_acc:.1f}% overall**)",
        "",
        "| Sample File | Layout | Method | Matched | Accuracy | Verification Notes |",
        "| --- | --- | --- | ---: | ---: | --- |",
    ]
    for r in results:
        md_lines.append(
            f"| `{r['filename']}` | {r['layout']} | `{r['method']}` | "
            f"{r['matched_count']}/{r['expected_count']} | **{r['accuracy_pct']:.1f}%** | {r['notes']} |"
        )

    if baseline_rows:
        b_tot = sum(r["expected_count"] for r in baseline_rows)
        b_hit = sum(r["matched_count"] for r in baseline_rows)
        b_acc = round((b_hit / b_tot) * 100.0, 1) if b_tot else 100.0
        md_lines.extend(
            [
                "",
                f"## Baseline 5-Layout Stress Suite ({b_hit}/{b_tot} fields matched — **{b_acc:.1f}% overall**)",
                "",
                "| Sample File | Method | Matched | Accuracy | Verification Notes |",
                "| --- | --- | ---: | ---: | --- |",
            ]
        )
        for r in baseline_rows:
            md_lines.append(
                f"| `{r['filename']}` | `{r['method']}` | {r['matched_count']}/{r['expected_count']} | **{r['accuracy_pct']:.1f}%** | {r['notes']} |"
            )

    md_lines.append("")
    EVAL_DOC_PATH.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"\nSaved markdown evaluation report to {EVAL_DOC_PATH}")


if __name__ == "__main__":
    main()
