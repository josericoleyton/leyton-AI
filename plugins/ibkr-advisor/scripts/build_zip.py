#!/usr/bin/env python3
"""Package the plugin for upload to claude.ai (Customize > Plugins > Upload plugin).

Usage: python plugins/ibkr-advisor/scripts/build_zip.py
Writes plugins/ibkr-advisor/dist/ibkr-advisor-<version>.zip containing the manifest,
skills, and hooks. Tests, evals, and build output are left out.
"""

import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = [".claude-plugin", "skills", "hooks", "README.md"]
EXCLUDE_PARTS = {"__pycache__"}


def main() -> None:
    version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    out = ROOT / "dist" / f"ibkr-advisor-{version}.zip"
    out.parent.mkdir(exist_ok=True)
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in INCLUDE:
            path = ROOT / name
            files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
            for f in files:
                if EXCLUDE_PARTS & set(f.parts):
                    continue
                zf.write(f, f.relative_to(ROOT).as_posix())
                count += 1
    print(f"{out} ({count} files)")


if __name__ == "__main__":
    main()
