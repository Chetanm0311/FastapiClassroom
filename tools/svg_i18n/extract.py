"""Write a skeleton strings file for a module: every unique <text> string in its source SVGs.

    python tools/svg_i18n/extract.py 02_get_requests
Existing translations are kept; new strings get empty en/hi/mr values to fill in.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build  # noqa: E402


def main(name: str) -> None:
    folder = next((f for f in build.module_sources() if f.name == name), None)
    if folder is None:
        sys.exit(f"no source SVGs for {name}")
    table = build.load_strings(name)
    for svg in sorted(folder.glob("*.svg")):
        for text in build.texts_of(svg.read_text(encoding="utf-8")):
            table.setdefault(text, {"en": "", "hi": "", "mr": ""})
    path = build.STRINGS / f"{name}.json"
    path.write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{path.relative_to(build.ROOT)}: {len(table)} strings")


if __name__ == "__main__":
    main(sys.argv[1])
