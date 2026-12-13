"""Package the project as one ZIP beside the project folder, leaving out caches and version-control files."""
import zipfile
import config as c
out = c.ROOT.parent/f"{c.ROOT.name}.zip"; skip = {"__pycache__", ".git", ".ipynb_checkpoints", ".venv"}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(c.ROOT.rglob("*")):
        if p.is_file() and not skip & set(p.parts): z.write(p, p.relative_to(c.ROOT.parent))
with zipfile.ZipFile(out) as z: assert z.testzip() is None; n = len(z.namelist())
print(out, f"{out.stat().st_size/1e6:.1f} MB, {n} files")
