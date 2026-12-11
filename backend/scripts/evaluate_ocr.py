"""Evaluate OCR extraction across all 5 synthetic sample reports and write /docs/OCR_EVALUATION.md.

Usage:
    cd backend
    .venv/bin/python -m scripts.evaluate_ocr
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
SAMPLE_DIR = ROOT_DIR / "sample_reports"
DOCS_DIR = ROOT_DIR / "docs"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.ocr_service import extract_lab_report  # noqa: E402


def evaluate_all() -> dict[str, Any]:
    """Run extraction on all 5 sample reports and compare against ground truth."""
    ground_truth: dict[str, dict[str, float]] = json.loads(
        (SAMPLE_DIR / "ground_truth.json").read_text(encoding="utf-8")
    )

    summary_rows: list[dict[str, Any]] = []
    detailed_sections: list[str] = []

    for filename, expected_map in ground_truth.items():
        report_path = SAMPLE_DIR / filename
        result = extract_lab_report(report_path)
        extracted_map = result["extracted_values"]
        fields_by_name = {f["name"]: f for f in result["fields"]}

        matched = 0
        total = len(expected_map)
        rows_md: list[str] = [
            "| Field | Expected | Extracted | Unit | Confidence | Needs Review | Match |",
            "| --- | ---: | ---: | --- | ---: | --- | --- |",
        ]

        for field_name, exp_val in expected_map.items():
            ext_field = fields_by_name.get(field_name)
            if ext_field is None:
                rows_md.append(
                    f"| `{field_name}` | {exp_val} | *MISSING* | - | - | - | FAIL |"
                )
                continue

            ext_val = float(ext_field["value"])
            tol = max(0.25, abs(exp_val) * 0.02)
            is_match = abs(ext_val - exp_val) <= tol
            if is_match:
                matched += 1
            rows_md.append(
                f"| `{field_name}` | {exp_val} | {ext_val} | {ext_field['unit']} | "
                f"{ext_field['confidence']:.2f} | {ext_field['needs_review']} | "
                f"{'PASS' if is_match else 'MISMATCH'} |"
            )

        accuracy_pct = round((matched / max(total, 1)) * 100.0, 1)
        summary_rows.append(
            {
                "filename": filename,
                "method": result["extraction_method"],
                "matched": matched,
                "total": total,
                "accuracy_pct": accuracy_pct,
            }
        )

        detailed_sections.extend(
            [
                f"### `{filename}`",
                f"- **Method:** `{result['extraction_method']}`",
                f"- **Accuracy:** {matched}/{total} ({accuracy_pct}%)",
                f"- **Missing Required ML Features (outside lab sheet):** {', '.join(result['all_missing_required_features']) or 'None'}",
                "",
                *rows_md,
                "",
            ]
        )

    lines = [
        "# MedRisk AI — OCR & Lab Parsing Evaluation",
        "",
        "> **Disclaimer:** *This is a screening aid, not a diagnosis.*",
        "",
        "All evaluations below were executed on **100% synthetic sample reports** located in `/sample_reports/`.",
        "",
        "## Summary Accuracy Across 5 Sample Reports",
        "",
        "| Sample Report | Extraction Method | Matched / Expected | Accuracy |",
        "| --- | --- | ---: | ---: |",
    ]
    total_matched = 0
    total_expected = 0
    for row in summary_rows:
        total_matched += row["matched"]
        total_expected += row["total"]
        lines.append(
            f"| `{row['filename']}` | `{row['method']}` | "
            f"{row['matched']} / {row['total']} | **{row['accuracy_pct']}%** |"
        )

    overall_pct = round((total_matched / max(total_expected, 1)) * 100.0, 1)
    lines.extend(
        [
            f"| **Overall** | Combined Pipeline | **{total_matched} / {total_expected}** | **{overall_pct}%** |",
            "",
            "## Detailed Field-by-Field Comparison",
            "",
            *detailed_sections,
        ]
    )

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DOCS_DIR / "OCR_EVALUATION.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"OCR Evaluation complete: Overall {total_matched}/{total_expected} ({overall_pct}%) -> {out_path}")
    return {"overall_pct": overall_pct, "summary": summary_rows}


if __name__ == "__main__":
    evaluate_all()
