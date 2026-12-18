import hashlib
import json
from pathlib import Path

import pytest

from paths import RESULTS
from render_explorer import EXPLORER, MARKER, TEMPLATE, UnsafeResult, build, embedded


def results_files() -> dict:
    return {p.stem: p for p in sorted(RESULTS.glob("*.json"))}


def test_the_explorer_embeds_every_result_byte_for_byte():
    assert EXPLORER.is_file(), "site/explorer.html is missing: run make explorer"
    blocks = embedded(EXPLORER.read_bytes().decode("utf-8"))
    files = results_files()
    assert set(blocks) == set(files), "site/explorer.html is out of date with results/: run make explorer"
    for name, path in files.items():
        raw = path.read_bytes()
        assert blocks[name]["file"] == f"results/{path.name}"
        assert blocks[name]["body"].encode("utf-8") == raw, f"the copy of {path.name} differs: run make explorer"
        assert blocks[name]["sha"] == hashlib.sha256(raw).hexdigest()


def test_the_explorer_is_a_fresh_build_of_the_template_too():
    page = EXPLORER.read_bytes().decode("utf-8")
    assert page == build(RESULTS, TEMPLATE.read_text(encoding="utf-8")), "site/explorer.html is older than its template: run make explorer"


def test_a_build_copies_each_file_unchanged(tmp_path: Path):
    (tmp_path / "b.json").write_text('{\n  "data": {"x": "caf\\u00e9 & <b>"}\n}\n')
    (tmp_path / "a.json").write_text('{"data": 1}')
    page = build(tmp_path, f"<main>{MARKER}</main>")
    blocks = embedded(page)
    assert list(blocks) == ["a", "b"]
    for name in blocks:
        assert blocks[name]["body"] == (tmp_path / f"{name}.json").read_text()
        json.loads(blocks[name]["body"])


@pytest.mark.parametrize("text", ['{"note": "</script>"}', '{"note": "</SCRIPT"}', '{"note": "<!-- x"}'])
def test_a_result_that_would_end_its_block_early_is_refused(tmp_path: Path, text: str):
    (tmp_path / "bad.json").write_text(text)
    with pytest.raises(UnsafeResult):
        build(tmp_path, MARKER)


def test_the_template_holds_the_marker_once_and_no_result():
    template = TEMPLATE.read_text(encoding="utf-8")
    assert template.count(MARKER) == 1
    assert 'type="application/json"' not in template.replace('script[type="application/json"]', "")


def test_the_page_loads_nothing_from_outside_itself():
    page = TEMPLATE.read_text(encoding="utf-8")
    for needle in ("<script src", "<link", "fetch(", "XMLHttpRequest", "import(", "http://", "https://", "@import"):
        assert needle not in page.replace('"http://www.w3.org/2000/svg"', ""), needle
