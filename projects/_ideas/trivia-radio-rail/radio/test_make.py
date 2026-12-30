from pathlib import Path

from make import ORDER, load, spoken

stories = load((Path(__file__).parent / "stories.txt").read_text())


def test_stories():
    assert {s for g in ORDER.values() for s in g} == set(stories)
    for slug, (title, rows) in stories.items():
        lines = [r for r in rows if isinstance(r, str)]
        assert title and len(lines) >= 10, slug
        assert isinstance(rows[0], str) and isinstance(rows[-1], str)  # 前後の間は make.py が付ける
        for line in lines:
            assert not set("{|}") & set(spoken(line)), line
            for word in ("この地図", "画面", "ご覧", "こちらの図", "前の話", "次の話"):  # 画面と前後の話に頼らない
                assert word not in line, line


def test_fifty_stories_once_each():
    assert len(ORDER["all"]) == len(set(ORDER["all"])) == 50
    lines = [r for s in ORDER["all"] for r in stories[s][1] if isinstance(r, str) and len(r) > 14]
    assert len(lines) == len(set(lines))  # 短い問いかけのほかは、同じ文を 2 度聴かせない


def test_misread_words():
    """VOICEVOX が読み違えた語は、必ず読みを指定する。"""
    for _, rows in stories.values():
        for line in (r for r in rows if isinstance(r, str)):
            for word in ("黄色", "小倉", "回送列車", "西和賀町", "作り手", "米原", "栗東", "高崎", "敦賀", "U", "常磐線", "浜名湖", "海風", "けもの道"):  # おうしょく、おぐら、かい・そう、に・しわが、つくりしゅ
                assert word not in spoken(line), line


def test_spoken():
    assert spoken("{小倉|コクラ}に着く") == "コクラに着く"
    assert load("# 覚え\na 題\n一行\n(0.5)\n") == {"a": ("題", ["一行", 0.5])}


def test_every_story_has_a_source():
    rows = [r.split("\t") for r in (Path(__file__).parent / "sources.tsv").read_text().splitlines()[1:]]
    assert [r[0] for r in rows] == ORDER["all"]
    assert all(r[1] for r in rows)
