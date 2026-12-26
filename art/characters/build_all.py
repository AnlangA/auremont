"""Master build script for all Auremont character & prop assets.

Run via:
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P art/characters/build_all.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build_knight
import build_princess
import build_horse
import build_props


def write_registry() -> Path:
    reg_dir = ROOT / "assets" / "characters"
    reg_dir.mkdir(parents=True, exist_ok=True)
    reg_path = reg_dir / "registry.json"
    registry = {
        "schema_version": 1,
        "roles": {
            "knight": "characters/knight/manifest.json",
            "princess": "characters/princess/manifest.json",
        },
    }
    reg_path.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")
    return reg_path


def main() -> None:
    build_knight.build_knight()
    build_princess.build_princess()
    build_horse.build_horse()
    build_props.build_props()
    reg_path = write_registry()
    print(f"[build_all] Completed all character & mount builds and updated {reg_path}", flush=True)


if __name__ == "__main__":
    main()
