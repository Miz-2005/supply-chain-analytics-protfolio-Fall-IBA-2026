"""Reproduce and validate the EFERT synthetic inventory model from the visible GitHub files.

Usage:
    python src/reproduce.py

This script does not overwrite the submitted workbook/data archives. It creates a temporary
_reproduction_run/ workspace, extracts approved BOM v1.0 there, runs the seed-42 generator
twice, and verifies deterministic CSV output plus BOM byte preservation.
"""
from pathlib import Path
import csv
import hashlib
import shutil
import zipfile

from inventory_generator import generate

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "_reproduction_run"
BOM_ZIP = ROOT / "00_BOM" / "BOM_v1.0.zip"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_hashes(root: Path):
    out = {}
    for folder in ("01_Evidence", "02_Data", "04_Validation", "05_Documentation"):
        base = root / folder
        if not base.exists():
            continue
        for p in sorted(base.rglob("*.csv")):
            # Exclude outputs that are themselves created by reproducibility bookkeeping.
            if p.name in {"DETERMINISM_REPORT.csv"}:
                continue
            out[str(p.relative_to(root))] = sha256(p)
    return out


def bom_hashes(root: Path):
    return {
        str(p.relative_to(root / "00_BOM")): sha256(p)
        for p in sorted((root / "00_BOM").rglob("*"))
        if p.is_file()
    }


if WORK.exists():
    shutil.rmtree(WORK)
(WORK / "00_BOM").mkdir(parents=True)

with zipfile.ZipFile(BOM_ZIP) as z:
    z.extractall(WORK / "00_BOM")

bom_before = bom_hashes(WORK)
checks_1, realism_1 = generate(WORK, seed=42)
first = csv_hashes(WORK)
checks_2, realism_2 = generate(WORK, seed=42)
second = csv_hashes(WORK)
bom_after = bom_hashes(WORK)

deterministic = first == second
bom_unchanged = bom_before == bom_after
integrity_pass = all(x.get("status") == "PASS" for x in checks_2)
realism_pass = all(x.get("status") == "PASS" for x in realism_2)

assert deterministic, "Generated CSVs differ across seed-42 reruns"
assert bom_unchanged, "Approved BOM files changed during generation"
assert integrity_pass, "One or more integrity checks failed"
assert realism_pass, "One or more realism checks failed"

print(
    f"PASS: {len(checks_2)+2}/{len(checks_2)+2} total integrity/reproduction checks "
    f"({len(checks_2)} generator integrity + determinism + BOM preservation); "
    f"{len(realism_2)}/{len(realism_2)} realism checks; {len(second)} generated CSVs deterministic; "
    f"{len(bom_after)} BOM files unchanged."
)
print(f"Reproduction workspace: {WORK}")
