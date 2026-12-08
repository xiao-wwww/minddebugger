"""Package phase-gated, browser-local educational demo with recorded runtime evidence."""

import json
import shutil
from pathlib import Path
from backend.engine import admit
from backend.program import DIAGNOSTIC, TRANSFER

root = Path("frontend/dist")
runtime = root / "runtime"
runtime.mkdir(exist_ok=True)
for name in (
    "pyodide.js",
    "pyodide.asm.js",
    "pyodide.asm.wasm",
    "python_stdlib.zip",
    "pyodide-lock.json",
):
    shutil.copy(Path("frontend/node_modules/pyodide") / name, runtime / name)
for name in ("__init__", "program", "engine", "session"):
    shutil.copy(Path("backend") / (name + ".py"), runtime / (name + ".py"))
pool = [admit(f, seed) for f in DIAGNOSTIC for seed in (1, 2)]
for f in TRANSFER:
    for seed in (15, 16, 17, 19, 20, 21, 40, 41, 42, 44, 45, 46):
        pool.append(admit(f, seed))
(runtime / "experiments.json").write_text(json.dumps(pool, separators=(",", ":")))
shutil.copy("deploy/demo.py", runtime / "demo.py")
shutil.copy("deploy/demo-worker.js", root / "demo-worker.js")
shutil.copytree("docs/third-party", root / "licenses", dirs_exist_ok=True)
shutil.copy("docs/evidence/v0.2/live-walkthrough.webm", root / "walkthrough.webm")
(root / ".nojekyll").touch()
