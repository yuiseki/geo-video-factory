from pathlib import Path

from make import ALL, CHIME, GAP, INTRO, ORDER, RATE, chime, load, spoken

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
    assert len(ALL) == len(set(ALL)) == 50 and ORDER["all"] == [INTRO, *ALL]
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
    assert [r[0] for r in rows] == ALL
    assert all(r[1] for r in rows)


def test_shinkansen_hits_come_first_and_themes_do_not_jump():
    """離脱は初めに決まるので、伸びた新幹線の話から始める。地下鉄や駅の話を、新幹線の話の間に挟まない。"""
    assert ALL[:5] == ["kanmon", "tohoku", "maibara", "hokuriku", "sekigahara"]
    text = {s: "".join(r for r in stories[s][1] if isinstance(r, str)) for s in ALL}
    assert all("新幹線" in text[s] for s in ALL[:8])
    rail = ["".join(stories[s][1][:1] + [stories[s][0]]).count("新幹線") > 0 or s in ("shinosaka", "omagari", "nakayama", "seikan") for s in ALL]
    assert sum(b and not a for a, b in zip([False] + rail, rail)) == 2  # 新幹線のまとまりは 2 つだけ


def test_chime_leaves_time_to_fly():
    assert len(chime()) == round(CHIME * RATE) and CHIME + GAP > 4


def test_only_the_intro_and_the_last_story_name_the_channel():
    for slug, (_, rows) in stories.items():
        said = any("地理雑学放送局" in r for r in rows if isinstance(r, str))
        assert said == (slug in (INTRO, ALL[-1])), slug
