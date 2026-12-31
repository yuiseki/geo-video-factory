from datetime import date, datetime, timedelta, timezone

import pytest

from audience import decide as d
from audience.sources import Snapshot
from audience.store import Data

DAY = date(2027, 1, 3)


def slots(*rows):
    return [d.Slot(DAY + timedelta(days=i), slug, state) for i, (slug, state) in enumerate(rows)]


def test_open_slots_take_the_best_idea_left_and_finished_videos_stay():
    value = dict(a=3.0, b=2.0, c=1.0)
    got = d.fill(slots(("c", "仮"), ("done", "完成"), ("", "仮")), list(value), lambda chosen, day: value)
    assert [s.slug for s in got] == ["a", "done", "b"]


def test_the_value_is_asked_again_after_every_choice():
    def value(chosen, day):
        return dict(a=3.0, b=2.9, c=2.0) if not chosen else dict(b=1.0, c=2.0)  # a と b は同じことを教える

    assert [s.slug for s in d.fill(slots(("", "仮"), ("", "仮")), ["a", "b", "c"], value)] == ["a", "c"]


def test_a_small_difference_does_not_reshuffle_the_plan_and_started_work_stays():
    value = dict(a=1.05, b=1.0, c=0.5)
    got = d.fill(slots(("b", "仮"), ("c", "仮"), ("d", "制作中")), list(value), lambda chosen, day: value)
    assert [s.slug for s in got] == ["b", "a", "d"]  # b は a と 1 割以内、c は大きく劣る


def test_a_quota_is_met_with_the_best_idea_that_satisfies_it():
    value = dict(a=5.0, b=4.0, c=3.0, x=1.0, y=0.5)
    got = d.fill(slots(*[("", "仮")] * 4), list(value), lambda chosen, day: value, [dict(slugs=["x", "y"], one_in=3)])
    assert [s.slug for s in got] == ["a", "b", "x", "c"]


def test_a_quota_counts_from_its_own_start():
    plan = slots(("old1", "完成"), ("old2", "完成"), ("", "仮"), ("", "仮"), ("", "仮"))
    value = dict(a=5.0, b=4.0, x=1.0)
    quota = [dict(slugs=["x"], one_in=3, **{"from": str(DAY + timedelta(days=2))})]
    assert [s.slug for s in d.fill(plan, list(value), lambda c, day: value, quota)][2:] == ["a", "b", "x"]


def test_work_is_ordered_by_deadline_and_finished_things_are_left_out():
    plan = slots(("done", "完成"), ("a", "仮"))
    shorts = {DAY: (10, 3), DAY + timedelta(days=1): (10, 1), DAY + timedelta(days=2): (0, 0)}
    work = d.work_queue(plan, shorts, per_day=10, safe_per_day=3, lead_days=2)
    assert [(w.due, w.what) for w in work] == [
        (DAY - timedelta(days=1), "長編 a"),
        (DAY - timedelta(days=1), "登録者を増やす Shorts 2 本"),
        (DAY, "Shorts 10 本 (うち登録者を増やす 3 本)"),
    ]


def test_only_what_the_model_cannot_settle_goes_to_the_owner():
    assert d.questions(["a"], {}, []) == []
    assert d.questions(["a"], {"a": "名前の使用許可"}, []) == ["a: 名前の使用許可"]
    assert d.questions([], {"a": "名前の使用許可"}, [DAY]) == [f"{DAY}: 条件に合う企画が無い"]


def test_the_reading_nearest_two_days_is_used_and_young_videos_wait():
    start = datetime(2026, 12, 20, tzinfo=timezone.utc)
    videos = {i: dict(format="long", published_at=start.isoformat()) for i in ("old", "young")}
    videos["young"]["published_at"] = (start + timedelta(hours=60)).isoformat()
    shots = [Snapshot(start + timedelta(hours=h), {}, {i: dict(views=v) for i in videos}) for h, v in ((10, 5), (47, 50), (70, 90))]
    data = Data(videos, [], [], shots)
    assert d.settled(data, "old") == 50
    assert d.settled(data, "young") is None


def test_an_unknown_tag_or_a_missing_idea_stops_the_run(tmp_path):
    (tmp_path / "f.tsv").write_text("企画\t要素\t扱い\na\t鉄道\t候補\na\t街\t候補\n")
    with pytest.raises(ValueError, match="a"):
        d.read_features(tmp_path / "f.tsv")
    with pytest.raises(ValueError, match="要素"):
        d.tag_rows([["鉄道", "鉃道"]], ["鉄道"])


def test_a_published_video_without_tags_is_found():
    videos = {v: dict(id=v, format="short") for v in ("a", "b", "c")}
    assert d.untagged(Data(videos, [], [], []), {"a": ([], "")}, {"c": ([], "")}) == ["b"]


def test_a_planned_video_without_tags_stops_the_run_with_its_name():
    plan = slots(("known", "完成"), ("radio", "完成"), ("open", "仮"), ("other", "制作中"))
    with pytest.raises(ValueError, match="radio, other"):
        d.planned(plan, {"known": (["鉄道"], "")})
    assert d.planned(plan[:1], {"known": (["鉄道"], "")}) == [(DAY, ["鉄道"], "long")]


def test_a_published_video_is_not_proposed_again():
    plan = slots(("out", "完成"), ("moved", "仮"), ("sure", "固定"), ("open", "仮"))
    longs = {s: (["鉄道"], "候補") for s in ("out", "moved", "sure", "open", "new")} | {"wait": (["鉄道"], "待つ: 結果")}
    assert list(d.candidates(plan, longs, DAY)) == ["moved", "open", "new"]


def test_close_ideas_are_reported_as_close():
    from audience.decision_report import near

    ideas = [d.Idea(s, v, v, 0.0) for s, v in (("a", 1.0), ("b", 0.9), ("c", 0.5))]
    assert "上位 2 件" in near(ideas)
    assert near([ideas[0], ideas[2]]) == ""
