"""道路の回の原稿。声を作る道具は、鉄道の回の make.py を RADIO_DIR で使い回す。"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "trivia-radio-rail/radio"))
from make import load, spoken  # noqa: E402

STORIES = load((HERE / "stories.txt").read_text())
LINES = [(s, r) for s, (_, rows) in STORIES.items() for r in rows if isinstance(r, str)]


def test_fifty_stories_and_a_source_for_each():
    rows = [r.split("\t") for r in (HERE / "sources.tsv").read_text().splitlines()[1:]]
    order = [r[0] for r in rows]
    assert len(order) == len(set(order)) == 50 and ["intro", *order] == list(STORIES)
    assert all(r[1] for r in rows)


def test_each_story_stands_alone():
    for slug, (title, rows) in STORIES.items():
        assert title and isinstance(rows[0], str) and isinstance(rows[-1], str), slug
    for slug, r in LINES:
        assert not set("{|}") & set(spoken(r)), r
        assert not re.search("この地図|画面|ご覧|こちらの図|前の話|次の話", r), r
    long = [r for _, r in LINES if len(r) > 14]
    assert len(long) == len(set(long))


def test_tokaido_hits_come_first_and_only_the_intro_and_the_last_name_the_channel():
    order = list(STORIES)
    assert order[1:3] == ["ashigara", "eruption"]
    assert {s for s, r in LINES if "地理雑学放送局" in r} == {"intro", order[-1]}


def test_misread_words():
    """VOICEVOX が読み違えた語は、必ず読みを指定する。読みの中の「は」「へ」は助詞に読まれるので、カタカナで書く。"""
    for _, r in LINES:
        assert not re.search("浜名湖|那覇|此花|塚|一里ごと|二里目|黄色|山道だ|の宿[はかま]|例幣使", spoken(r)), r
        for yomi in re.findall(r"\|([^}]+)\}", r):
            assert not re.search("[はへを]", yomi), r
