"""Create a clean ZIP of this GitHub project folder for LMS submission."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent / "EFERT_MGT353_Inventory_Submission.zip"
EXCLUDE_DIRS = {".git", "__pycache__", "_reproduction_run"}

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        if any(part in EXCLUDE_DIRS for part in p.parts):
            continue
        if p.resolve() == OUT.resolve():
            continue
        z.write(p, Path(ROOT.name) / p.relative_to(ROOT))
print(OUT)
