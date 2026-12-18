"""Writes site/explorer.html: the explorer template with every results/*.json embedded byte for byte.

Browsers refuse fetch() from file://, so the page carries copies of the results instead of reading them. Each copy
sits in its own JSON script block with the SHA-256 of its file, which the page checks in the browser and
tests/test_render_explorer.py checks against results/. The page computes no metric; it reads values and draws them.
"""
import hashlib
import re
from html import escape
from pathlib import Path

from paths import RESULTS, ROOT

TEMPLATE = ROOT / "00-build" / "explorer-template.html"
EXPLORER = ROOT / "site" / "explorer.html"
MARKER = "<!-- results: written by 00-build/render_explorer.py -->"
BLOCK = re.compile(
    r'<script type="application/json" id="result-(?P<name>[^"]+)" data-name="(?P=name)" '
    r'data-file="(?P<file>[^"]+)" data-sha256="(?P<sha>[0-9a-f]{64})">(?P<body>.*?)</script>',
    re.DOTALL,
)


class UnsafeResult(ValueError):
    pass


def block(path: Path) -> str:
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    # Either sequence could end the script block early or switch the parser into a state that changes the copy.
    if "</" in text or "<!--" in text:
        raise UnsafeResult(f"{path.name} contains '</' or '<!--' and cannot be embedded unchanged")
    name = path.stem
    return (f'<script type="application/json" id="result-{escape(name)}" data-name="{escape(name)}" '
            f'data-file="results/{escape(path.name)}" data-sha256="{hashlib.sha256(raw).hexdigest()}">{text}</script>')


def build(results: Path, template: str) -> str:
    if template.count(MARKER) != 1:
        raise ValueError("the explorer template must hold the results marker exactly once")
    blocks = "\n".join(block(p) for p in sorted(results.glob("*.json")))
    return template.replace(MARKER, blocks)


def embedded(page: str) -> dict:
    return {m["name"]: m.groupdict() for m in BLOCK.finditer(page)}


def main() -> None:
    page = build(RESULTS, TEMPLATE.read_text(encoding="utf-8"))
    EXPLORER.parent.mkdir(parents=True, exist_ok=True)
    EXPLORER.write_bytes(page.encode("utf-8"))
    print(f"wrote {EXPLORER.relative_to(ROOT)} with {len(embedded(page))} results embedded")


if __name__ == "__main__":
    main()
