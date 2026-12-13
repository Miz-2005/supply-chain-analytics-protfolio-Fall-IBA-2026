"""Rebuild the BOM, data, analysis, sourcing model, validation, dashboards, workbook, Power Query scripts, notebook and documents."""
import subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
for f in ("bom","generate_data","analysis","sourcing","validate","build_dashboards","build_workbook","build_power_query","build_notebook","build_docs"):
    print(f"\n=== {f} ===", flush=True); subprocess.run([sys.executable, str(here/f"{f}.py")], check=True, cwd=here)
