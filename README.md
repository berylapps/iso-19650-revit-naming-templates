# ISO 19650 Revit Sheet Naming Templates & Pre-Flight QA Validator

[![Live Free Web Validator](https://img.shields.io/badge/Free%20Web%20Validator-ISO%2019650-2563eb)](https://sheetbridge.berylapps.com/tools/iso-19650-naming-validator/)
[![License: MIT](https://img.shields.io/badge/License-MIT-16a34a.svg)](./LICENSE)

Open-source **ISO 19650-2 Revit sheet naming templates**, **3 production-ready Excel `.xlsx` Revit schedule templates**, and a **zero-dependency Python Pre-Flight QA CLI validator** for BIM Managers, Architectural Technologists, and MEP Coordinators.

Built and maintained by the team behind **[SheetBridge for Autodesk® Revit®](https://sheetbridge.berylapps.com/)** — an offline Revit 2024–2026 batch PDF/DWG exporter and unit-safe Excel schedule sync add-in on flat office pricing.

---

## What's Included

| Folder / File | Purpose |
| :--- | :--- |
| `templates/01-architectural-sheet-index-iso19650.xlsx` | ISO 19650-2 Architectural Sheet Index & Transmittal starter template |
| `templates/02-door-window-hardware-schedule.xlsx` | Door & Window Hardware schedule with `_SheetBridge_ElementId` + unit-safe columns |
| `templates/03-mep-equipment-panel-schedule.xlsx` | MEP Equipment & Electrical Panel schedule starter template |
| `samples/valid-iso19650-sheets.csv` | Clean ISO 19650 sheet list (passes all Pre-Flight QA checks) |
| `samples/defective-sheets-for-qa.csv` | Realistic broken submission pack (illegal Windows chars, duplicate output filenames, missing revisions, invalid paper size) |
| `scripts/validate_iso19650_csv.py` | Zero-dependency Python 3 CLI validator (emits table + JSON QA report and CI-friendly exit code) |

---

## Quick Start: Validate a Revit Sheet List CSV Locally (Zero Dependencies)

```bash
# 1. Run against the clean ISO 19650 sample (exits 0)
python scripts/validate_iso19650_csv.py samples/valid-iso19650-sheets.csv

# 2. Run against the defective sample to see Pre-Flight QA blocking errors (exits 1)
python scripts/validate_iso19650_csv.py samples/defective-sheets-for-qa.csv

# 3. Export JSON report for CI / ACC / Procore handoff audits
python scripts/validate_iso19650_csv.py samples/defective-sheets-for-qa.csv --json
```

Prefer a zero-install browser UI? Paste your CSV directly into the **[Free Offline ISO 19650 Sheet Naming Validator](https://sheetbridge.berylapps.com/tools/iso-19650-naming-validator/)** (runs 100% locally in your browser tab — zero file uploads).

---

## ISO 19650-2 Filename Pattern & Rules Checked

Default naming convention:

```text
{ProjectNumber}-{Originator}-{Discipline}-{SheetNumber}-{SheetName}-Rev{Revision}
```

Example clean output:
```text
PRJ2601-ATN-ARC-A101-Ground Floor Plan-RevP02.pdf
```

### Checks Performed by `validate_iso19650_csv.py`
1. **Duplicate Output Filename Detection (Blocking Error)** — prevents silent overwrite collisions when batch-exporting PDF/DWG binders.
2. **Missing Title Block / Paper Size Validation (Blocking Error)** — flags `<= 0` dimensions and classifies ISO (`A0`–`A4`), ANSI (`D`), ARCH (`D`), or `Custom` sheet sizes.
3. **Illegal Windows Filename Character Audit (Warning / Auto-Sanitize)** — catches `\ / : * ? " < > |` in Revit Sheet Names before export fails.
4. **Blank Sheet Name & Missing Revision Check (Warning)** — catches missing `P01`/`C01` ISO 19650 revision codes before ACC/Procore transmittal upload.
5. **Discipline Code Check (Warning)** — validates standard discipline tags (`ARC`, `STR`, `MEP`, `CIV`, `LND`, `ELC`, `MEC`, `PLM`, `GEN`).

---

## Engineering Guides & Revit Workflow Resources

- **Free Browser ISO 19650 Validator & Transmittal CSV Generator**: https://sheetbridge.berylapps.com/tools/iso-19650-naming-validator/
- **Revit 2024–2026 Excel Schedule Round-Trip Guide (64-bit ElementId & `UnitUtils` mm↔ft safety)**: https://sheetbridge.berylapps.com/guides/revit-export-schedule-to-excel/
- **Batch PDF + DWG Release & Mixed-Size Binder Guide**: https://sheetbridge.berylapps.com/guides/revit-batch-export-pdf-dwg-iso-19650/
- **Air-Gapped GPO / Intune `.bundle` Deployment Guide**: https://sheetbridge.berylapps.com/guides/offline-revit-plugin-gpo-intune-deployment/
- **Flat Office Pricing Comparison (SheetBridge vs DiRootsOne + ProSheets)**: https://sheetbridge.berylapps.com/vs/diroots/

---

## License & Trademark Notice

MIT License. Autodesk® and Revit® are registered trademarks of Autodesk, Inc. This repository and SheetBridge are independent tools developed by BerylApps and are not affiliated with, endorsed by, or sponsored by Autodesk, Inc.
