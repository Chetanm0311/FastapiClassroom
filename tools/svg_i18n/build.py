"""Build English / Hindi / Marathi variants of every lesson SVG (and the animation.html viewers).

Sources:   tools/svg_src/<module path>/<name>.svg     (original SVGs; regenerate with tools/make_visuals.py)
Strings:   tools/svg_i18n/strings/<module folder name>.json
           {"<text exactly as in the source SVG>": {"en": "...", "hi": "...", "mr": "..."}, ...}
           optional "__title__": {"en","hi","mr"} for the animation.html page title (FastAPI modules only)
Output:    <module>/<name>.svg (English), <name>.hi.svg, <name>.mr.svg, and <module>/animation.html

    python tools/svg_i18n/build.py            # build everything, fail if any string is missing
    python tools/svg_i18n/build.py --missing  # only list untranslated strings per module
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tools" / "svg_src"
STRINGS = ROOT / "tools" / "svg_i18n" / "strings"
LANGS = ("en", "hi", "mr")
TEXT_RE = re.compile(r"(<text\b[^>]*>)([^<]+)(?=<)")   # text may be followed by <animate/> or </text>

PAGE = {
    "en": ("Animation", "The animation loops. Refresh the page to restart it."),
    "hi": ("ऐनिमेशन", "ऐनिमेशन लगातार चलता रहता है। दोबारा शुरू करने के लिए पेज रीफ़्रेश करें।"),
    "mr": ("ॲनिमेशन", "ॲनिमेशन सतत चालू राहते. पुन्हा सुरू करण्यासाठी पेज रिफ्रेश करा."),
}
IMG_ALT = {
    "en": ("1. Story scene", "2. Flow animation", "3. Code line by line"),
    "hi": ("1. कहानी का दृश्य", "2. प्रवाह का ऐनिमेशन", "3. कोड, लाइन दर लाइन"),
    "mr": ("1. गोष्टीतील दृश्य", "2. प्रवाहाचे ॲनिमेशन", "3. कोड, ओळी ओळीने"),
}


def module_sources():
    for folder in sorted(p for p in SRC.rglob("*") if p.is_dir() and list(p.glob("*.svg"))):
        yield folder


def load_strings(name: str) -> dict:
    path = STRINGS / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def texts_of(svg: str) -> list[str]:
    return [html.unescape(m.group(2)) for m in TEXT_RE.finditer(svg)]


def missing_for(folder: Path) -> list[str]:
    table = load_strings(folder.name)
    found: list[str] = []
    for svg in sorted(folder.glob("*.svg")):
        for text in texts_of(svg.read_text(encoding="utf-8")):
            entry = table.get(text)
            if (not entry or not all(entry.get(lang) for lang in LANGS)) and text not in found:
                found.append(text)
    return found


def localize(svg: str, table: dict, lang: str) -> str:
    def swap(m: re.Match) -> str:
        original = html.unescape(m.group(2))
        return m.group(1) + html.escape(table[original][lang], quote=False)

    return TEXT_RE.sub(swap, svg)


def write_html(dest: Path, table: dict, names: list[str]) -> None:
    title = table.get("__title__")
    if not title:
        return
    order = ["story-scene", "animation", "code-walkthrough"]
    shown = [n for n in order if n in names]
    alts = {lang: [IMG_ALT[lang][order.index(n)] for n in shown] for lang in LANGS}
    data = json.dumps({"title": title, "page": PAGE, "alt": alts, "names": shown}, ensure_ascii=False)
    dest.joinpath("animation.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Animation</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 860px; margin: 30px auto; background: #fafafa; padding: 0 12px; }}
    img {{ width: 100%; border-radius: 16px; box-shadow: 0 2px 8px #0002; margin-bottom: 16px; }}
    p {{ color: #666; }}
    select {{ float: right; padding: 4px 8px; }}
  </style>
</head>
<body>
  <select id="lang"><option value="en">English</option><option value="hi">हिन्दी</option><option value="mr">मराठी</option></select>
  <h1 id="h"></h1>
  <div id="imgs"></div>
  <p id="note"></p>
  <script>
    const D = {data};
    const box = document.getElementById("imgs");
    D.names.forEach(() => box.appendChild(document.createElement("img")));
    const sel = document.getElementById("lang");
    function show(lang) {{
      const sfx = lang === "en" ? "" : "." + lang;
      document.documentElement.lang = lang;
      document.title = document.getElementById("h").textContent = D.title[lang];
      D.names.forEach((n, i) => {{ const img = box.children[i]; img.src = n + sfx + ".svg"; img.alt = D.alt[lang][i]; }});
      document.getElementById("note").textContent = D.page[lang][1];
      localStorage.setItem("lang", lang);
    }}
    sel.value = new URLSearchParams(location.search).get("lang") || localStorage.getItem("lang") || "en";
    sel.onchange = () => show(sel.value);
    show(sel.value);
  </script>
</body>
</html>
""", encoding="utf-8")


def main() -> int:
    only_missing = "--missing" in sys.argv
    total_missing = 0
    for folder in module_sources():
        miss = missing_for(folder)
        if miss:
            total_missing += len(miss)
            print(f"{folder.name}: {len(miss)} untranslated")
            for text in miss:
                print("   ", repr(text))
    if total_missing or only_missing:
        return 1 if total_missing else 0
    for folder in module_sources():
        table = load_strings(folder.name)
        dest = ROOT / folder.relative_to(SRC)
        for svg in sorted(folder.glob("*.svg")):
            source = svg.read_text(encoding="utf-8")
            for lang in LANGS:
                name = svg.name if lang == "en" else f"{svg.stem}.{lang}.svg"
                (dest / name).write_text(localize(source, table, lang), encoding="utf-8")
        write_html(dest, table, [p.stem for p in folder.glob("*.svg")])
        print("built", folder.relative_to(SRC))
    return 0


if __name__ == "__main__":
    sys.exit(main())
