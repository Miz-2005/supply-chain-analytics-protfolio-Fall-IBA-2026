"""Reproduce the synthetic data, optimisation outputs, validation and HTML dashboard."""
import subprocess, sys
from pathlib import Path
here=Path(__file__).resolve().parent
for f in ("generate_data","model","validate","build_dashboards"):
    print(f"\n=== {f} ===", flush=True)
    subprocess.run([sys.executable, str(here/f"{f}.py")], check=True, cwd=here)
print("\nCurated Excel workbook and management recommendation are supplied in /excel and project root.")
