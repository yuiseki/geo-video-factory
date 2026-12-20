import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audience import badm  # noqa: E402


def write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


VIDEOS = [
    {"id": "L1", "format": "long", "published_at": "2026-12-12T18:00:00+09:00",
     "duration_s": 1338, "tags": ["railway", "history"]},
    {"id": "S1", "format": "short", "published_at": "2026-12-20T15:40:00+09:00",
     "duration_s": 31, "tags": ["railway", "history"], "source_long": "L1"},
    {"id": "S2", "format": "short", "published_at": "2026-12-20T15:44:00+09:00",
     "duration_s": 31, "tags": ["history", "human"], "source_long": "L1"},
    {"id": "S3", "format": "short", "published_at": "2026-12-20T15:51:00+09:00",
     "duration_s": 31, "tags": ["railway"], "source_long": "L1"},
]


def snapshot(taken_at, subs, hours, videos):
    return {"taken_at": taken_at, "channel": {"subscribers": subs, "watch_hours_12m": hours},
            "videos": videos}


class PaceTests(unittest.TestCase):
    def test_matches_the_worked_example_in_the_design_note(self) -> None:
        # 41.5 h and 6 subscribers, 365 days, 7 minutes per long view (tmp/youtube-badm.md section 7)
        pace = badm.required_pace(hours=41.5, subscribers=6, days=365, avg_watch_min=7)
        self.assertEqual(round(pace.remaining_long_views), 33930)
        self.assertEqual(round(pace.long_views_per_day), 93)
        self.assertAlmostEqual(pace.watch_hours_per_day, 10.85, places=2)
        self.assertAlmostEqual(pace.subscribers_per_day, 2.72, places=2)

    def test_reached_goals_need_nothing(self) -> None:
        pace = badm.required_pace(hours=5000, subscribers=1200, days=30, avg_watch_min=7)
        self.assertEqual(pace.remaining_long_views, 0)
        self.assertEqual(pace.subscribers_per_day, 0)


class PosteriorTests(unittest.TestCase):
    def test_beta_update_adds_successes_and_failures(self) -> None:
        post = badm.Beta(1, 1).update(successes=3, trials=10)
        self.assertEqual((post.a, post.b), (4, 8))
        self.assertAlmostEqual(post.mean, 4 / 12)

    def test_gamma_poisson_update_uses_the_exposure(self) -> None:
        post = badm.Gamma(1, 100).update(count=6, exposure=400)
        self.assertEqual((post.a, post.b), (7, 500))
        self.assertAlmostEqual(post.mean, 7 / 500)

    def test_interval_brackets_the_mean(self) -> None:
        lo, hi = badm.Gamma(7, 500).interval(0.9)
        self.assertLess(lo, 7 / 500)
        self.assertGreater(hi, 7 / 500)

    def test_trials_below_successes_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            badm.Beta(1, 1).update(successes=5, trials=3)


class DataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        write(self.root / "videos.json", VIDEOS)
        write(self.root / "snapshots" / "2026-12-20T1700.json", snapshot(
            "2026-12-20T17:00:00+09:00", 6, 41.5, {
                "L1": {"views": 235, "impressions": 2816, "ctr": 0.025, "avg_view_s": 395,
                       "likes": 2, "comments": 0, "subs_gained": 1},
                "S1": {"views": 1000, "stayed_rate": 0.58, "avg_view_s": 31, "likes": 1,
                       "comments": 0, "subs_gained": 0},
                "S2": {"views": 1000, "stayed_rate": 0.40, "avg_view_s": 26, "likes": 4,
                       "comments": 1, "subs_gained": 0},
                "S3": {"views": 3, "stayed_rate": 0.5, "avg_view_s": 30, "likes": 0,
                       "comments": 0, "subs_gained": 0},
            }))
        write(self.root / "snapshots" / "2026-12-21T1700.json", snapshot(
            "2026-12-21T17:00:00+09:00", 9, 44.0, {
                "L1": {"views": 250, "impressions": 3000, "ctr": 0.025, "avg_view_s": 390,
                       "likes": 2, "comments": 0, "subs_gained": 1, "from_shorts": 4},
                "S1": {"views": 1200, "stayed_rate": 0.58, "avg_view_s": 31, "likes": 2,
                       "comments": 0, "subs_gained": 1},
                "S2": {"views": 1100, "stayed_rate": 0.40, "avg_view_s": 26, "likes": 4,
                       "comments": 1, "subs_gained": 0},
                "S3": {"views": 5, "stayed_rate": 0.5, "avg_view_s": 30, "likes": 0,
                       "comments": 0, "subs_gained": 0},
            }))
        self.data = badm.load(self.root)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_latest_snapshot_is_the_cumulative_state(self) -> None:
        self.assertEqual(self.data.latest.channel["subscribers"], 9)
        self.assertEqual(self.data.latest.videos["S1"]["views"], 1200)

    def test_daily_increments_are_differences_not_sums(self) -> None:
        inc = badm.increments(self.data)
        self.assertEqual(inc["2026-12-21T17:00:00+09:00"]["S1"]["views"], 200)
        self.assertEqual(inc["2026-12-21T17:00:00+09:00"]["L1"]["from_shorts"], 4)

    def test_a_correction_downwards_shows_as_a_negative_increment(self) -> None:
        write(self.root / "snapshots" / "2026-12-22T1700.json", snapshot(
            "2026-12-22T17:00:00+09:00", 9, 44.0, {
                "S1": {"views": 1190, "stayed_rate": 0.58, "avg_view_s": 31, "likes": 2,
                       "comments": 0, "subs_gained": 1}}))
        inc = badm.increments(badm.load(self.root))
        self.assertEqual(inc["2026-12-22T17:00:00+09:00"]["S1"]["views"], -10)

    def test_undelivered_short_is_flagged_and_left_out_of_human_rates(self) -> None:
        self.assertEqual(badm.undelivered(self.data), ["S3"])
        post = badm.posteriors(self.data)
        self.assertNotIn("S3", post.per_video)
        self.assertIn("S1", post.per_video)

    def test_short_stay_uses_views_as_the_shown_count(self) -> None:
        post = badm.posteriors(self.data)
        stay = post.per_video["S1"]["stay"]
        prior = badm.PRIORS["stay"]
        self.assertEqual(stay.a, prior.a + 696)  # round(1200 * 0.58)
        self.assertEqual(stay.b, prior.b + 1200 - 696)

    def test_short_likes_are_per_viewer_who_stayed(self) -> None:
        post = badm.posteriors(self.data)
        like = post.per_video["S2"]["like"]
        self.assertEqual(like.a, badm.PRIORS["like"].a + 4)
        self.assertEqual(like.b, badm.PRIORS["like"].b + 440)  # round(1100 * 0.40)

    def test_long_click_rate_uses_impressions(self) -> None:
        post = badm.posteriors(self.data)
        click = post.per_video["L1"]["click"]
        self.assertEqual(click.a, badm.PRIORS["click"].a + 75)  # round(3000 * 0.025)
        self.assertEqual(click.b, badm.PRIORS["click"].b + 3000 - 75)

    def test_tags_pool_every_video_that_carries_them(self) -> None:
        post = badm.posteriors(self.data)
        human_like = post.per_tag[("short", "human")]["like"]
        self.assertEqual(human_like.a, badm.PRIORS["like"].a + 4)
        railway_like = post.per_tag[("short", "railway")]["like"]
        self.assertEqual(railway_like.a, badm.PRIORS["like"].a + 2)  # S3 undelivered, left out

    def test_shorts_feed_inflow_is_counted_against_the_source_shorts(self) -> None:
        post = badm.posteriors(self.data)
        inflow = post.per_video["L1"]["inflow"]
        self.assertEqual(inflow.a, badm.PRIORS["inflow"].a + 4)
        self.assertEqual(inflow.b, badm.PRIORS["inflow"].b + 2300)  # views of S1 and S2

    def test_publish_order_reports_rank_within_the_day(self) -> None:
        rows = badm.publish_order(self.data)
        self.assertEqual([(r.video_id, r.rank, r.delivered) for r in rows],
                         [("S1", 1, True), ("S2", 2, True), ("S3", 3, False)])


class MissingValueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        write(self.root / "videos.json", [
            {"id": "L1", "format": "long", "published_at": "2026-12-12T18:00:00+09:00", "duration_s": 900,
             "tags": ["seen"]},
            {"id": "L2", "format": "long", "published_at": "2026-12-13T18:00:00+09:00", "duration_s": 900,
             "tags": ["other"]},
        ])
        write(self.root / "snapshots" / "s.json", snapshot("2026-12-20T17:00:00+09:00", 6, 41.5, {
            "L1": {"views": 100, "impressions": 10000, "ctr": 0.01, "avg_view_s": 300, "likes": 1},
            "L2": {"views": 100, "impressions": 10000, "ctr": 0.01, "avg_view_s": 300, "likes": 1},
        }))
        self.data = badm.load(self.root)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_a_value_studio_did_not_show_is_not_a_zero(self) -> None:
        post = badm.posteriors(self.data)
        self.assertNotIn("sub", post.per_video["L1"])
        self.assertNotIn("comment", post.per_video["L1"])

    def test_a_long_video_without_shorts_has_no_inflow_rate(self) -> None:
        self.assertNotIn("inflow", badm.posteriors(self.data).per_video["L1"])

    def test_an_unseen_tag_borrows_the_whole_format_not_the_prior(self) -> None:
        post = badm.posteriors(self.data)
        pooled = post.per_format["long"]["click"]
        self.assertEqual(pooled.a, badm.PRIORS["click"].a + 200)
        rng_draws = [badm._sample_rate(post, "long", ["never"], "click", __import__("numpy").random.default_rng(i))
                     for i in range(200)]
        self.assertAlmostEqual(sum(rng_draws) / len(rng_draws), pooled.mean, delta=0.002)


class ThompsonTests(unittest.TestCase):
    def test_well_supported_tag_wins_most_draws(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        videos = []
        snap = {}
        for i in range(4):
            videos.append({"id": f"A{i}", "format": "short", "published_at": "2026-12-20T10:00:00+09:00",
                           "duration_s": 31, "tags": ["good"]})
            snap[f"A{i}"] = {"views": 1000, "stayed_rate": 0.5, "avg_view_s": 20, "likes": 10,
                             "comments": 2, "subs_gained": 5}
            videos.append({"id": f"B{i}", "format": "short", "published_at": "2026-12-20T10:00:00+09:00",
                           "duration_s": 31, "tags": ["poor"]})
            snap[f"B{i}"] = {"views": 1000, "stayed_rate": 0.5, "avg_view_s": 20, "likes": 0,
                             "comments": 0, "subs_gained": 0}
        write(root / "videos.json", videos)
        write(root / "snapshots" / "s.json", snapshot("2026-12-20T20:00:00+09:00", 6, 41.5, snap))
        write(root / "candidates.json", [
            {"slug": "good-idea", "format": "short", "tags": ["good"]},
            {"slug": "poor-idea", "format": "short", "tags": ["poor"]},
        ])
        data = badm.load(root)
        ranking = badm.thompson(data, badm.posteriors(data), draws=500, seed=1)
        self.assertEqual(ranking[0].slug, "good-idea")
        self.assertGreater(ranking[0].p_best, 0.9)

    def test_unknown_tags_fall_back_to_the_prior_and_still_get_explored(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        write(root / "videos.json", [])
        write(root / "snapshots" / "s.json", snapshot("2026-12-20T20:00:00+09:00", 6, 41.5, {}))
        write(root / "candidates.json", [
            {"slug": "x", "format": "long", "tags": ["new"]},
            {"slug": "y", "format": "long", "tags": ["other"]},
        ])
        data = badm.load(root)
        ranking = badm.thompson(data, badm.posteriors(data), draws=400, seed=2)
        for row in ranking:
            self.assertGreater(row.p_best, 0.2)


class ReportTests(unittest.TestCase):
    def test_cli_writes_a_report_without_tables(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        write(root / "videos.json", VIDEOS)
        write(root / "snapshots" / "s.json", snapshot("2026-12-20T17:00:00+09:00", 6, 41.5, {
            "L1": {"views": 235, "impressions": 2816, "ctr": 0.025, "avg_view_s": 395, "likes": 2,
                   "comments": 0, "subs_gained": 1},
            "S1": {"views": 1000, "stayed_rate": 0.58, "avg_view_s": 31, "likes": 1, "comments": 0,
                   "subs_gained": 0}}))
        write(root / "candidates.json", [{"slug": "c", "format": "long", "tags": ["railway"]}])
        out = root / "report.md"
        self.assertEqual(badm.main(["--data", str(root), "--out", str(out), "--seed", "3"]), 0)
        text = out.read_text(encoding="utf-8")
        self.assertIn("目標までのペース", text)
        self.assertIn("公開の順番", text)
        self.assertIn("企画の候補", text)
        self.assertNotIn("|", text)

    def test_missing_data_dir_is_a_usage_error(self) -> None:
        self.assertEqual(badm.main(["--data", "/nonexistent/badm"]), 2)


if __name__ == "__main__":
    unittest.main()
