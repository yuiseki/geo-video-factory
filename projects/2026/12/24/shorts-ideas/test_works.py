from collections import Counter
from pathlib import Path
from engine import form, load

IDEAS = [f.stem.replace("_", "-") for f in sorted(Path(__file__).parent.glob("works/*.py"))]
WORKS = load(IDEAS)


def test_form():
    bad = {s: b for s, (_, w) in WORKS.items() if (b := form(s, w))}
    assert not bad, bad


def test_titles_differ():
    """同じ題と、公開済みを含むほかの Shorts と同じ題が無い。"""
    n = Counter(w["title"] for _, w in WORKS.values())
    assert max(n.values()) == 1, n.most_common(3)
    from engine import BASE

    others = {f.read_text().strip() for f in BASE.glob("*/*/title.md") if "/".join(f.parts[-3:-1]) not in WORKS}
    assert not others & set(n)


def test_scenes_exist():
    """場面の関数と、根拠のフォルダがある。企画は、制作に入ると _ideas/ から 年/月/日/ へ移る。"""
    projects = Path(__file__).resolve().parents[4]
    for s, (m, _) in WORKS.items():
        assert callable(getattr(m, s.split("/")[1].replace("-", "_"), None)), s
        idea = s.split("/")[0]
        assert (projects / "_ideas" / idea).is_dir() or list(projects.glob(f"2*/*/*/{idea}")), s


def test_descriptions_have_no_unfilled_names():
    import re

    base = Path(__file__).resolve().parents[4] / "_release/_shorts"
    bad = [str(p.relative_to(base)) for p in base.glob("*/*/description.txt") if re.search(r"\{[A-Za-z_]+\}", p.read_text())]
    assert not bad


def test_scratch_names_differ_between_processes(monkeypatch):
    """並列の処理が同じ下絵を同時に作っても、書きかけのファイルの名前がぶつからない。"""
    import os
    import kit

    f = Path("x/base.png")
    monkeypatch.setattr(os, "getpid", lambda: 1)
    a = kit.scratch(f)
    monkeypatch.setattr(os, "getpid", lambda: 2)
    assert a != kit.scratch(f) and a.parent == f.parent and a.suffix == ".png"
