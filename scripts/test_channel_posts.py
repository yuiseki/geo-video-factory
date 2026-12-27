"""投稿の文面が、YouTube の字数の上限と、動画の章の時刻に合っているか。"""

import json
import re

from channel_posts import OUT

RELEASE = OUT.parent


def test_highlights_match_chapters():
    texts = re.findall(r"^## (\S+)", (OUT / "highlights.md").read_text(encoding="utf-8"), re.M)
    data = json.loads((OUT / "highlights.json").read_text(encoding="utf-8"))
    assert sorted(texts) == sorted(data)
    for name, v in data.items():
        chapters = re.findall(r"^(\d+:\d\d) ", (RELEASE / v["folder"] / "description.txt").read_text(encoding="utf-8"), re.M)
        assert len(v["cards"]) == 4 and len(v["at"]) == 3, name
        assert set(v["at"]) <= set(chapters), name
        for (t, *lines), at in zip(v["cards"][1:], v["at"]):
            start, nxt = chapters.index(at), chapters.index(at) + 1
            seconds = [int(c.split(":")[0]) * 60 + int(c.split(":")[1]) for c in chapters] + [10**6]
            assert seconds[start] <= t < seconds[nxt], (name, at, t)
            assert lines[-1].endswith("？"), name


def entries(name):
    return re.split(r"^## ", (OUT / name).read_text(encoding="utf-8").split("\n# 節目")[0], flags=re.M)[1:]


def test_quizzes():
    for q in entries("quizzes.md"):
        choices = re.findall(r"^- (.+)$", q, re.M)
        assert len(choices) == 4 and sum(c.endswith(" ←") for c in choices) == 1, q[:30]
        assert all(len(c) <= 80 for c in choices)
        assert len(q.split("解説: ")[1]) <= 500, q[:30]


def test_polls():
    for q in entries("polls.md"):
        choices = re.findall(r"^- (.+)$", q, re.M)
        assert len(choices) == 4 and all(len(c) <= 65 for c in choices), q[:30]
