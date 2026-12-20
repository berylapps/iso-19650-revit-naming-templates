#!/usr/bin/env python3
"""Zero-dependency ISO 19650 Revit Sheet List Pre-Flight QA Validator.

Usage:
    python scripts/validate_iso19650_csv.py samples/valid-iso19650-sheets.csv
    python scripts/validate_iso19650_csv.py samples/defective-sheets-for-qa.csv --json
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

PAPER_CATALOG = [
    ("ISO A0", 841.0, 1189.0),
    ("ISO A1", 594.0, 841.0),
    ("ISO A2", 420.0, 594.0),
    ("ISO A3", 297.0, 420.0),
    ("ISO A4", 210.0, 297.0),
    ("ANSI D", 558.8, 863.6),
    ("ARCH D", 609.6, 914.4),
]

STANDARD_DISCIPLINES = {"ARC", "STR", "MEP", "CIV", "LND", "ELC", "MEC", "PLM", "GEN"}
ILLEGAL_WIN_RE = re.compile(r'[\\/:*?"<>|]')


def match_paper(w: float, h: float) -> tuple[str, bool, bool]:
    if w <= 0 or h <= 0:
        return "Missing TitleBlock", False, True
    s, l = min(w, h), max(w, h)
    for name, ps, pl in PAPER_CATALOG:
        if abs(s - ps) <= 5.0 and abs(l - pl) <= 5.0:
            return name, True, False
    return f"Custom ({round(w)}x{round(h)})", False, False


def sanitize_filename(raw: str) -> str:
    cleaned = ILLEGAL_WIN_RE.sub("_", raw)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    cleaned = re.sub(r"_{2,}", "_", cleaned).strip().rstrip(". ")
    return cleaned or "Untitled_Sheet"


def validate_csv(csv_path: Path, template: str) -> dict:
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for idx, raw_row in enumerate(reader, start=1):
            sheet_no = (raw_row.get("SheetNumber") or f"S{idx}").strip()
            sheet_name = (raw_row.get("SheetName") or "").strip()
            discipline = (raw_row.get("Discipline") or "").strip().upper()
            revision = (raw_row.get("Revision") or "").strip()
            project = (raw_row.get("ProjectNumber") or "PRJ").strip()
            originator = (raw_row.get("Originator") or discipline or "GEN").strip().upper()
            try:
                w = float(raw_row.get("WidthMm") or 0)
                h = float(raw_row.get("HeightMm") or 0)
            except ValueError:
                w, h = 0.0, 0.0

            expanded = template.format(
                ProjectNumber=project,
                Originator=originator,
                Discipline=discipline or "GEN",
                SheetNumber=sheet_no,
                SheetName=sheet_name,
                Revision=revision or "00",
            )
            sanitized = sanitize_filename(expanded)
            paper_label, matched_std, invalid_tb = match_paper(w, h)

            errors: list[str] = []
            warnings: list[str] = []
            if invalid_tb:
                errors.append("MISSING_TITLEBLOCK")
            elif not matched_std:
                warnings.append("CUSTOM_PAPER_SIZE")
            if not sheet_name:
                warnings.append("BLANK_SHEET_NAME")
            if not revision or revision == "0":
                warnings.append("MISSING_REVISION")
            if expanded != sanitized:
                warnings.append("ILLEGAL_WIN_CHARS_SANITIZED")
            if discipline and discipline not in STANDARD_DISCIPLINES:
                warnings.append(f"NON_STANDARD_DISCIPLINE:{discipline}")

            rows.append(
                {
                    "row": idx,
                    "sheetNumber": sheet_no,
                    "sheetName": sheet_name,
                    "discipline": discipline,
                    "revision": revision,
                    "paper": paper_label,
                    "outputPdf": f"{sanitized}.pdf",
                    "errors": errors,
                    "warnings": warnings,
                }
            )

    counts = Counter(r["outputPdf"].lower() for r in rows)
    for r in rows:
        if counts[r["outputPdf"].lower()] > 1:
            r["errors"].append("DUPLICATE_FILENAME")

    blocking_errors = sum(len(r["errors"]) for r in rows)
    warning_count = sum(len(r["warnings"]) for r in rows)
    clean_count = sum(1 for r in rows if not r["errors"] and not r["warnings"])
    return {
        "file": str(csv_path),
        "sheetsChecked": len(rows),
        "clean": clean_count,
        "warnings": warning_count,
        "blockingErrors": blocking_errors,
        "passed": blocking_errors == 0,
        "rows": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an ISO 19650 Revit sheet list CSV.")
    parser.add_argument("csv_file", type=Path, help="Path to sheet list CSV")
    parser.add_argument(
        "--template",
        default="{ProjectNumber}-{Originator}-{Discipline}-{SheetNumber}-{SheetName}-Rev{Revision}",
        help="Output filename template",
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")
    args = parser.parse_args()

    if not args.csv_file.is_file():
        print(f"Error: CSV file not found: {args.csv_file}", file=sys.stderr)
        return 2

    report = validate_csv(args.csv_file, args.template)
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"ISO 19650 Pre-Flight QA: {report['sheetsChecked']} sheets | "
            f"Clean={report['clean']} | Warnings={report['warnings']} | "
            f"BlockingErrors={report['blockingErrors']}"
        )
        for r in report["rows"]:
            flags = r["errors"] + r["warnings"]
            status = "OK" if not flags else ", ".join(flags)
            print(f"  [{r['sheetNumber']:5s}] {r['paper']:18s} -> {r['outputPdf']}  ({status})")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
