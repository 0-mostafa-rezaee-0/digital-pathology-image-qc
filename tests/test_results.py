"""Numbers quoted in the README and the lesson must match results/metrics.json."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
M = json.loads((ROOT / "results" / "metrics.json").read_text())
README = " ".join((ROOT / "README.md").read_text().split())
LESSON = " ".join((ROOT / "docs" / "lesson.md").read_text().split())
BY_DEFECT = M["defects"]["by_defect"]


def mean(name, amount) -> str:
    return f"{next(p['mean'] for p in BY_DEFECT[name]['points'] if p['amount'] == amount):.1f}"


def test_defect_numbers():
    for text in (README, LESSON):
        assert f"{mean('warm', 20)} points" in text
        assert f"by {mean('fold', 25)}" in text
    assert f"{mean('stain', -60)} points" in LESSON


def test_warning_rates():
    w, old = M["defects"]["warning"], M["defects_v1"]["warning"]
    assert f"Version 2 held back {w['harmed_flagged']:.0f}% of the harmful images and " \
           f"{w['unharmed_flagged']:.0f}% of the others" in LESSON
    assert f"It held back {w['harmed_flagged']:.0f}% of the damaged tiles" in README
    assert f"managed {old['harmed_flagged']:.0f}% and {old['unharmed_flagged']:.0f}%" in README


def test_normalization_numbers():
    e = M["normalization"]["conditions"]["none_0"]
    assert f"from {e['none']['error']:.1f} to {e['macenko']['error']:.1f} points" in README
    assert f"With Macenko, it was {e['macenko']['error']:.1f} points" in LESSON


def test_scanner_and_real_defect_numbers():
    s, h = M["scanners"]["methods"], M["real"]["histoartifacts"]
    assert f"differed by {s['none']['cv']:.0f}%" in README and f"differed by {s['none']['cv']:.0f}%" in LESSON
    for name, word in (("blur", "blur"), ("fold", "folds"), ("bubble", "air bubbles")):
        assert f"- {word}: {h[name]['flagged']:.0f}% of {h[name]['n']}" in LESSON


def test_nothing_is_left_to_fill_in_and_links_work():
    pages = [*ROOT.glob("*.md"), *(p for top in ("data", "docs", "results", "scripts", "src", "tests", "web")
                                   for p in (ROOT / top).rglob("*.md") if "full" not in p.parts)]
    assert len(pages) > 10
    for page in pages:
        text = page.read_text()
        assert "@@" not in text and "TODO" not in text, page
        for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", text):
            assert (page.parent / link).exists(), f"{page}: {link}"


def test_every_folder_has_a_readme():
    skip = {"__pycache__", "full", "slideqc.egg-info"}
    for top in ("data", "docs", "results", "scripts", "src", "tests", "web"):
        for folder in [ROOT / top, *(ROOT / top).rglob("*")]:
            if folder.is_dir() and not skip & set(folder.relative_to(ROOT).parts):
                assert (folder / "README.md").exists(), folder
