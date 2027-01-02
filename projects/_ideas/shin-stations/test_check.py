import check as c


def sample():
    mid = {"say": "駅は田んぼの中にできました。", "caption": "駅は|田んぼの中", "picture": "地図", "sources": [{"url": "https://example.jp/a", "file": "a.txt", "quote": "田の 中に駅"}]}
    end = {"say": "あなたの町の駅はどうですか？", "caption": "あなたの町の|駅はどう？", "picture": "駅"}
    return dict(slug="a", title="駅は、なぜ田んぼの中にある？", head="なぜ田んぼ？", sub="静岡県", answer="安い土地", side="駅", note="無し", description="あ" * 120 + "出典 https://example.jp/a", lines=[end, mid, mid, mid, end])


def test_a_good_script_passes():
    assert c.problems(sample(), {"a.txt": "昔は田の中に駅が"}) == []


def test_a_quote_missing_from_the_saved_page_is_found():
    assert any("原文" in b for b in c.problems(sample(), {"a.txt": "別の文"}))
    assert any("原文" in b for b in c.problems(sample(), {}))


def test_long_scripts_and_missing_sources_are_found():
    w = sample()
    w["lines"][1] = w["lines"][1] | {"say": "あ" * 161, "sources": []}
    bad = " ".join(c.problems(w, {"a.txt": "田の中に駅"}))
    assert "160" in bad and "出典が無い" in bad


def test_saved_pages_are_read_whatever_the_text_format(tmp_path):
    (tmp_path / "a.md").write_text("本文")
    (tmp_path / "b.pdf").write_bytes(b"%PDF")
    assert c.saved(tmp_path) == {"a.md": "本文"}
