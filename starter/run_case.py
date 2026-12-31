"""Optional local Python launcher for the supplied incident files."""
import os
import runpy
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    raise SystemExit("Usage: python run_case.py incidents/case-a.env")
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if line.strip() and not line.lstrip().startswith("#"):
        name, value = line.split("=", 1)
        os.environ[name.strip()] = value.strip()
# The native fallback is always local-only, even if the env file says otherwise.
os.environ["APP_HOST"] = "127.0.0.1"
runpy.run_path(str(root / "app.py"), run_name="__main__")
