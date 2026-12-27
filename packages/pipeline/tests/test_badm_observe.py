import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audience import badm, observe, public  # noqa: E402
from audience.sources import Snapshot, latest_state  # noqa: E402

JST = timezone(timedelta(hours=9))
T0 = datetime(2026, 12, 22, 10, 0, tzinfo=JST)


def video(vid, published, fmt="short"):
    return {"id": vid, "format": fmt, "published_at": published.isoformat(), "duration_s": 30}


class DueVideoTests(unittest.TestCase):
    def test_a_video_is_due_inside_the_window_of_its_next_point(self) -> None:
        videos = [video("A", T0 - timedelta(minutes=50)), video("B", T0 - timedelta(minutes=40))]
        seen = {"A": [T0 - timedelta(minutes=20)], "B": [T0 - timedelta(minutes=10)]}  # both read at 30 min
        due = observe.due_videos(videos, seen, T0)
        self.assertEqual([(d.video_id, d.point_hours) for d in due], [("A", 1)])  # B's 1 h window opens at 45 min

    def test_a_late_read_covers_the_point(self) -> None:
        videos = [video("A", T0 - timedelta(hours=2))]
        seen = {"A": [T0 - timedelta(minutes=30)]}  # read at 1.5 h, after the 1 h window
        self.assertEqual(observe.due_videos(videos, seen, T0), [])

    def test_mandatory_points_come_before_optional_ones(self) -> None:
        videos = [video("opt", T0 - timedelta(hours=12)), video("must", T0 - timedelta(hours=6))]
        seen = {"opt": [T0 - timedelta(hours=5, minutes=50)], "must": [T0 - timedelta(hours=2, minutes=50)]}
        due = observe.due_videos(videos, seen, T0)
        self.assertEqual([(d.video_id, d.point_hours, d.mandatory) for d in due],
                         [("must", 6, True), ("opt", 12, False)])

    def test_three_hours_is_mandatory_for_shorts_only(self) -> None:
        videos = [video("S", T0 - timedelta(hours=3, minutes=25)), video("L", T0 - timedelta(hours=3), "long"),
                  video("early", T0 - timedelta(hours=2, minutes=25))]
        seen = {v["id"]: [datetime.fromisoformat(v["published_at"]) + timedelta(hours=1)] for v in videos}
        due = observe.due_videos(videos, seen, T0)
        self.assertEqual([(d.video_id, d.point_hours, d.mandatory) for d in due], [("S", 3, True), ("L", 3, False)])
        self.assertEqual(due[0].deadline, T0 + timedelta(minutes=5))  # 30 minutes around the point

    def test_a_long_video_is_due_once_a_day_after_its_last_point(self) -> None:
        videos = [video("L", T0 - timedelta(days=40), "long"), video("S", T0 - timedelta(days=40)),
                  video("M", T0 - timedelta(days=10), "long")]  # M is between its 7-day and 28-day points
        fresh = {"L": [T0 - timedelta(hours=20)], "S": [T0 - timedelta(days=11)], "M": [T0 - timedelta(hours=20)]}
        self.assertEqual(observe.due_videos(videos, fresh, T0), [])
        stale = {"L": [T0 - timedelta(hours=25)], "S": [T0 - timedelta(days=11)], "M": [T0 - timedelta(hours=30)]}
        due = observe.due_videos(videos, stale, T0)
        self.assertEqual([(d.video_id, d.mandatory) for d in due], [("M", True), ("L", True)])  # Shorts add no hours


class PublicScheduleTests(unittest.TestCase):
    def test_the_interval_grows_with_age(self) -> None:
        self.assertEqual([observe.public_interval_minutes(h) for h in (1, 10, 50, 100, 400, 1000)],
                         [5, 15, 30, 60, 360, 1440])

    def test_old_videos_are_still_read_but_less_often(self) -> None:
        videos = [video("new", T0 - timedelta(hours=1)), video("old", T0 - timedelta(days=10), "long"),
                  video("older", T0 - timedelta(days=10), "long"), video("never", T0 - timedelta(days=10), "long")]
        seen = {"new": T0 - timedelta(minutes=5), "old": T0 - timedelta(hours=2), "older": T0 - timedelta(hours=7)}
        self.assertEqual(public.due_ids(videos, seen, T0), ["new", "older", "never"])

    def test_collect_skips_known_videos_that_are_not_due(self) -> None:
        snap = public.collect(known_ids=["A"], list_tab=lambda tab: ["A", "B", "N"],
                              fetch_video=lambda vid: {"view_count": 1, "channel_follower_count": 3},
                              now=T0, skip_ids=["B"])
        self.assertEqual(sorted(snap["videos"]), ["A", "N"])  # N is new to videos.json and always read

    def test_last_seen_reads_the_public_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for minute, ids in ((0, ["A", "B"]), (5, ["A"])):
                public.write_snapshot(root, {"source": "public", "channel": {},
                                             "taken_at": (T0 + timedelta(minutes=minute)).isoformat(),
                                             "videos": {vid: {"views": 1} for vid in ids}})
            self.assertEqual(public.last_seen(root), {"A": T0 + timedelta(minutes=5), "B": T0})


class CompletionRateTests(unittest.TestCase):
    def test_a_percentage_written_as_a_whole_number_is_rejected(self) -> None:
        from audience.store import _read_snapshots
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.json"
            for value, ok in ((0.49, True), (49, False), (-0.1, False)):
                path.write_text(json.dumps({"taken_at": T0.isoformat(), "videos": {"S": {"completion_rate": value}}}))
                if ok:
                    self.assertEqual(_read_snapshots(Path(tmp))[0].videos["S"]["completion_rate"], 0.49)
                else:
                    with self.assertRaisesRegex(ValueError, "completion_rate"):
                        _read_snapshots(Path(tmp))


    def test_a_completion_rate_only_record_is_not_an_observation(self) -> None:
        # Stored data must not satisfy a mandatory point: the next
        # snapshot still owes the views reading (2026-12-24).
        snaps = [Snapshot(T0, {}, {"S": {"completion_rate": 0.49}}),
                 Snapshot(T0 + timedelta(hours=1), {}, {"S": {"views": 1200}})]
        self.assertEqual(observe.observed_times(snaps), {"S": [T0 + timedelta(hours=1)]})


class LongKpiTests(unittest.TestCase):
    def _read(self, tmp, values):
        from audience.store import _read_snapshots
        (Path(tmp) / "a.json").write_text(json.dumps({"taken_at": T0.isoformat(), "videos": {"L": values}}))
        return _read_snapshots(Path(tmp))[0].videos["L"]

    def test_rates_are_fractions(self) -> None:
        for key in ("intro_retention", "suggested_ctr", "browse_ctr", "search_ctr"):
            with self.subTest(key), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(self._read(tmp, {key: 0.03})[key], 0.03)
                with self.assertRaisesRegex(ValueError, key):
                    self._read(tmp, {key: 3})

    def test_impressions_by_source_are_counts(self) -> None:
        for key in ("suggested_impressions", "browse_impressions", "search_impressions"):
            with self.subTest(key), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(self._read(tmp, {key: 0})[key], 0)
                with self.assertRaisesRegex(ValueError, key):
                    self._read(tmp, {key: -1})


class LatestStateTests(unittest.TestCase):
    def test_each_value_comes_from_the_newest_record_that_has_it(self) -> None:
        snaps = [
            Snapshot(T0, {"subscribers": 14, "watch_hours_12m": 15},
                     {"L": {"views": 240, "avg_view_s": 360, "from_shorts": 10}, "S": {"views": 900}}),
            Snapshot(T0 + timedelta(hours=1), {"subscribers": 20}, {"S": {"views": 1200, "stayed_rate": 0.4}}),
            Snapshot(T0 + timedelta(hours=2), {}, {"L": {"views": 250}}),
        ]
        state = latest_state(snaps)
        self.assertEqual(state.taken_at, T0 + timedelta(hours=2))
        self.assertEqual(state.channel, {"subscribers": 20, "watch_hours_12m": 15})
        self.assertEqual(state.channel_times["subscribers"], T0 + timedelta(hours=1))
        self.assertEqual(state.videos["L"], {"views": 250, "avg_view_s": 360, "from_shorts": 10})
        self.assertEqual(state.videos["S"], {"views": 1200, "stayed_rate": 0.4})
        self.assertEqual(snaps[0].videos["L"]["views"], 240)  # the records themselves stay as written
        self.assertIsNone(latest_state([]))

    def test_partial_studio_reads_do_not_drop_the_watch_hours(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "snapshots").mkdir()
            (root / "videos.json").write_text(json.dumps([
                video("L", T0 - timedelta(days=9), "long"), video("S", T0 - timedelta(hours=3))]))
            full = {"taken_at": T0.isoformat(), "channel": {"subscribers": 14, "watch_hours_12m": 15},
                    "videos": {"L": {"views": 240, "avg_view_s": 360, "impressions": 2800, "ctr": 0.026},
                               "S": {"views": 900, "stayed_rate": 0.5, "engaged_views": 400}}}
            part = {"taken_at": (T0 + timedelta(hours=1)).isoformat(), "channel": {"subscribers": 20},
                    "videos": {"S": {"views": 1200, "stayed_rate": 0.4, "engaged_views": 500}}}
            (root / "snapshots" / "a.json").write_text(json.dumps(full))
            (root / "snapshots" / "b.json").write_text(json.dumps(part))
            data = badm.load(root)
            self.assertAlmostEqual(badm.watch_hours_fast(data), 24.0)
            self.assertAlmostEqual(badm.current_hours(data), 24.0)
            self.assertEqual(data.latest.channel["subscribers"], 20)
            self.assertEqual(data.latest.videos["L"]["views"], 240)
            self.assertIn("L", badm.posteriors(data).per_video)

    def test_measured_watch_hours_are_used_before_views_times_average(self) -> None:
        videos = {"A": {"format": "long"}, "B": {"format": "long"}, "S": {"format": "short"}}
        snap = Snapshot(T0, {}, {"A": {"views": 100, "avg_view_s": 360, "watch_hours": 12.5},
                                 "B": {"views": 10, "avg_view_s": 360}, "S": {"views": 900, "watch_hours": 3.0}})
        self.assertAlmostEqual(badm.watch_hours_fast(badm.Data(videos, [snap])), 13.5)

    def test_observed_times_list_the_reads_of_each_video(self) -> None:
        # Only a record carrying views counts as a read; an entry
        # without the mandatory core field does not (2026-12-24).
        snaps = [Snapshot(T0, {}, {"A": {"views": 1}}),
                 Snapshot(T0 + timedelta(hours=1), {}, {"A": {}, "B": {"views": 2}})]
        self.assertEqual(observe.observed_times(snaps), {"A": [T0], "B": [T0 + timedelta(hours=1)]})

    def test_public_subscribers_win_only_when_they_were_read_later(self) -> None:
        studio = [Snapshot(T0 + timedelta(hours=1), {"subscribers": 20}, {})]
        pub = [Snapshot(T0, {"subscribers": 18}, {"S": {"views": 5}}),
               Snapshot(T0 + timedelta(hours=2), {}, {"S": {"views": 9}})]  # the page gave no count this time
        data = badm.Data({}, studio, [], pub)
        self.assertEqual(data.latest.channel["subscribers"], 20)
        self.assertEqual(data.latest.videos["S"]["views"], 9)


if __name__ == "__main__":
    unittest.main()
