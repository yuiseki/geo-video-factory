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
                "S1": {"views": 1200, "shown_in_feed": 1500, "engaged_views": 696, "stayed_rate": 0.58, "avg_view_s": 31, "likes": 2,
                       "comments": 0, "subs_gained": 1},
                "S2": {"views": 1100, "engaged_views": 465, "stayed_rate": 0.40, "avg_view_s": 26, "likes": 4,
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

    def test_short_stay_uses_measured_feed_count(self) -> None:
        post = badm.posteriors(self.data)
        stay = post.per_video["S1"]["stay"]
        prior = badm.PRIORS["stay"]
        self.assertEqual(stay.a, prior.a + 870)
        self.assertEqual(stay.b, prior.b + 1500 - 870)

    def test_short_likes_are_per_viewer_who_stayed(self) -> None:
        post = badm.posteriors(self.data)
        like = post.per_video["S2"]["like"]
        self.assertEqual(like.a, badm.PRIORS["like"].a + 4)
        self.assertEqual(like.b, badm.PRIORS["like"].b + 465)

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
        self.assertEqual(inflow.b, badm.PRIORS["inflow"].b + 2305)  # All linked Shorts, including low views
        self.assertEqual((post.inflow.a, post.inflow.b), (inflow.a, inflow.b))

    def test_publish_order_reports_rank_within_the_day(self) -> None:
        rows = badm.publish_order(self.data)
        self.assertEqual([(r.video_id, r.rank, r.delivered) for r in rows],
                         [("S1", 1, True), ("S2", 2, True), ("S3", 3, False)])
        self.assertEqual([r.status for r in rows], ["delivered", "delivered", "undelivered"])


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
        self.assertNotIn("comment", post.per_video["L1"])
        self.assertNotIn("sub", post.per_video["L1"])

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


def _write_data(root: Path, videos, snap_videos, subs=6, hours=41.5, candidates=None,
                taken_at="2026-12-20T17:00:00+09:00") -> "badm.Data":
    write(root / "videos.json", videos)
    write(root / "snapshots" / "s.json", snapshot(taken_at, subs, hours, snap_videos))
    if candidates is not None:
        write(root / "candidates.json", candidates)
    return badm.load(root)


class GoalWeightTests(unittest.TestCase):
    """The goal that is further behind must weigh more for the same share of progress."""

    def _data(self, subs, hours):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return _write_data(Path(tmp.name), [], {}, subs=subs, hours=hours)

    def test_hours_behind_favours_hours_and_subscribers_behind_favours_subscribers(self) -> None:
        hours_behind = badm._goal_weights(self._data(subs=900, hours=400))      # subs 90%, hours 10%
        subs_behind = badm._goal_weights(self._data(subs=100, hours=3600))      # the reverse
        # 1% of each goal: 40 hours, or 10 subscribers
        for weights, hours_wins in ((hours_behind, True), (subs_behind, False)):
            long_like = badm._goal_score(weights, d_hours=40.0, d_subs=0.0)
            short_like = badm._goal_score(weights, d_hours=0.0, d_subs=10.0)
            self.assertEqual(long_like > short_like, hours_wins)

    def test_score_ratio_of_long_and_short_candidates_moves_with_the_lag(self) -> None:
        def ratio(subs, hours):
            tmp = tempfile.TemporaryDirectory()
            self.addCleanup(tmp.cleanup)
            data = _write_data(Path(tmp.name), [], {}, subs=subs, hours=hours, candidates=[
                {"slug": "long", "format": "long", "tags": ["t"]},
                {"slug": "short", "format": "short", "tags": ["t"]}])
            rows = {r.slug: r for r in badm.thompson(data, badm.posteriors(data), draws=300, seed=5)}
            return rows["long"].mean_score / rows["short"].mean_score

        self.assertGreater(ratio(subs=900, hours=400), ratio(subs=100, hours=3600) * 10)


class SharedWorldTests(unittest.TestCase):
    def _data(self, candidates):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        videos = [{"id": "L1", "format": "long", "published_at": "2026-12-12T18:00:00+09:00",
                   "duration_s": 900, "tags": ["a"]}]
        snap = {"L1": {"views": 100, "impressions": 4000, "ctr": 0.02, "avg_view_s": 300, "subs_gained": 2}}
        return _write_data(Path(tmp.name), videos, snap, candidates=candidates)

    def test_identical_candidates_score_the_same_in_every_draw(self) -> None:
        data = self._data([{"slug": "A", "format": "long", "tags": ["a", "b"]},
                           {"slug": "B", "format": "long", "tags": ["b", "a"]}])
        scores = badm.score_matrix(data, badm.posteriors(data), draws=200, seed=7)
        np = __import__("numpy")
        np.testing.assert_array_equal(scores[:, 0], scores[:, 1])
        rows = {r.slug: r for r in badm.thompson(data, badm.posteriors(data), draws=200, seed=7)}
        self.assertEqual(rows["A"].mean_score, rows["B"].mean_score)
        self.assertAlmostEqual(rows["A"].p_best, 0.5)  # a tie is shared, not handed to the first

    def test_more_tags_do_not_shrink_the_spread(self) -> None:
        data = self._data([{"slug": "one", "format": "long", "tags": ["x"]},
                           {"slug": "three", "format": "long", "tags": ["x", "y", "z"]}])
        scores = badm.score_matrix(data, badm.posteriors(data), draws=4000, seed=11)
        var_one, var_three = scores[:, 0].var(), scores[:, 1].var()
        self.assertGreater(var_three, var_one * 0.7)  # an average of three draws would give about 1/3


class PendingShortTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = _write_data(Path(tmp.name), [
            {"id": "S_old", "format": "short", "published_at": "2026-12-20T15:00:00+09:00",
             "duration_s": 31, "tags": ["t"]},
            {"id": "S_new", "format": "short", "published_at": "2026-12-20T16:30:00+09:00",
             "duration_s": 31, "tags": ["t"]},
        ], {"S_old": {"views": 1000, "engaged_views": 500, "stayed_rate": 0.5, "likes": 2},
            "S_new": {"views": 0, "stayed_rate": 0.0, "likes": 0}})

    def test_a_short_younger_than_an_hour_with_no_views_is_left_out(self) -> None:
        post = badm.posteriors(self.data)
        self.assertEqual(post.short_views, 1000.0)
        self.assertNotIn("S_new", post.per_video)
        self.assertEqual(post.per_tag[("short", "t")]["like"].a, badm.PRIORS["like"].a + 2)

    def test_it_is_pending_not_undelivered(self) -> None:
        self.assertEqual(badm.undelivered(self.data), [])
        status = {r.video_id: r.status for r in badm.publish_order(self.data)}
        self.assertEqual(status, {"S_old": "delivered", "S_new": "pending"})


class MissingLongValueTests(unittest.TestCase):
    def test_missing_impressions_and_watch_time_are_not_zeros(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        data = _write_data(Path(tmp.name), [
            {"id": "L1", "format": "long", "published_at": "2026-12-12T18:00:00+09:00", "duration_s": 900},
            {"id": "L2", "format": "long", "published_at": "2026-12-13T18:00:00+09:00", "duration_s": 900},
        ], {"L1": {"views": 100, "impressions": 2000, "avg_view_s": 300}, "L2": {"views": 50}})
        post = badm.posteriors(data)
        self.assertEqual(post.long_impressions, 2000.0)
        self.assertEqual(post.long_watch_s, 300.0)


class RateRangeTests(unittest.TestCase):
    def test_percent_written_rates_are_rejected_with_the_field_name(self) -> None:
        with self.assertRaisesRegex(ValueError, "stayed_rate"):
            badm._short_counts({"views": 100, "stayed_rate": 58})
        with self.assertRaisesRegex(ValueError, "ctr"):
            badm._long_counts({"views": 10, "impressions": 100, "ctr": 2.5}, 0.0)

    def test_rates_on_the_edges_are_accepted(self) -> None:
        self.assertEqual(badm._short_counts({"shown_in_feed": 10, "stayed_rate": 1.0})["stay"], (10.0, 10.0))
        self.assertEqual(badm._long_counts({"views": 0, "impressions": 100, "ctr": 0.0}, 0.0)["click"],
                         (0.0, 100.0))


def _public(root: Path, taken_at, subs, videos, source="public") -> None:
    stamp = taken_at[:16].replace(":", "").replace("-", "-")
    write(root / "public" / f"{stamp}.json",
          {"source": source, "taken_at": taken_at, "channel": {"subscribers": subs}, "videos": videos})


class PublicMergeTests(unittest.TestCase):
    """Public-page values sit in public/ marked as such, and fill in what Studio has not caught up with."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        write(self.root / "videos.json", VIDEOS)
        write(self.root / "snapshots" / "s.json", snapshot("2026-12-21T17:00:00+09:00", 9, 44.0, {
            "L1": {"views": 250, "impressions": 3000, "ctr": 0.025, "avg_view_s": 390, "likes": 2},
            "S1": {"views": 1200, "shown_in_feed": 1500, "engaged_views": 696, "stayed_rate": 0.58, "likes": 2},
            "S2": {"stayed_rate": 0.40, "likes": 4},  # Studio showed "2.1万" and the views were lost
        }))
        _public(self.root, "2026-12-21T18:00:00+09:00", 14, {
            "L1": {"views": 240, "likes": 3},   # the public page lags Studio
            "S1": {"views": 1300, "likes": 3},
            "S2": {"views": 2100, "likes": 5},
        })

    def test_public_snapshots_are_kept_apart_from_studio(self) -> None:
        data = badm.load(self.root)
        self.assertEqual(len(data.snapshots), 1)
        self.assertEqual(len(data.public), 1)
        self.assertEqual(data.public[0].channel["subscribers"], 14)

    def test_a_file_in_public_must_say_it_is_public(self) -> None:
        _public(self.root, "2026-12-21T18:30:00+09:00", 14, {}, source="studio")
        with self.assertRaisesRegex(ValueError, "public"):
            badm.load(self.root)

    def test_counts_take_the_larger_of_the_two_latest_values(self) -> None:
        latest = badm.load(self.root).latest
        self.assertEqual(latest.videos["S1"]["views"], 1300)   # public is newer and larger
        self.assertEqual(latest.videos["L1"]["views"], 250)    # public lags, Studio kept
        self.assertEqual(latest.videos["L1"]["likes"], 3)
        self.assertEqual(latest.videos["S2"]["views"], 2100)   # Studio lost it, public fills in

    def test_rates_and_studio_only_values_come_from_studio(self) -> None:
        latest = badm.load(self.root).latest
        self.assertEqual(latest.videos["S1"]["stayed_rate"], 0.58)
        self.assertEqual(latest.videos["L1"]["impressions"], 3000)
        self.assertEqual(latest.videos["L1"]["avg_view_s"], 390)

    def test_channel_subscribers_come_from_the_newer_source(self) -> None:
        latest = badm.load(self.root).latest
        self.assertEqual(latest.channel["subscribers"], 14)
        self.assertEqual(latest.channel["watch_hours_12m"], 44.0)
        self.assertEqual(latest.taken_at.isoformat(), "2026-12-21T18:00:00+09:00")

    def test_public_only_data_loads(self) -> None:
        (self.root / "snapshots" / "s.json").unlink()
        latest = badm.load(self.root).latest
        self.assertEqual(latest.videos["S1"]["views"], 1300)


class ObservedSubscriberTests(unittest.TestCase):
    """Studio shows a video's subscriptions differently by account and state, and late.

    A video's subscriptions are the largest any record has shown; the channel total minus their sum
    is the number who subscribed without watching a video.
    """

    VIDEOS = [{"id": vid, "format": "long", "published_at": "2026-12-12T18:00:00+09:00", "duration_s": 900}
              for vid in ("A", "B", "C")]

    def _data(self, records, public_subs=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        write(root / "videos.json", self.VIDEOS)
        for i, (taken_at, subs, videos, observer) in enumerate(records):
            snap = snapshot(taken_at, subs, 40.0, videos)
            if observer:
                snap["observer"] = observer
            write(root / "snapshots" / f"{i}.json", snap)
        if public_subs is not None:
            _public(root, "2026-12-21T19:00:00+09:00", public_subs, {})
        return badm.load(root)

    def _three(self):
        editor = {"account": "editor", "acting_as": "default"}
        switched = {"account": "editor", "acting_as": "geo-video-factory"}
        return self._data([
            ("2026-12-21T17:49:00+09:00", 12, {"A": {"views": 100, "subs_gained": 0},
                                               "B": {"views": 100, "subs_gained": 1}, "C": {"views": 100}}, editor),
            ("2026-12-21T18:40:00+09:00", 14, {"A": {"views": 120, "subs_gained": 4},
                                               "B": {"views": 110, "subs_gained": 0}, "C": {"views": 100}}, switched),
            ("2026-12-21T18:50:00+09:00", 14, {"A": {"views": 130, "subs_gained": 0},
                                               "B": {"views": 120, "subs_gained": 0}, "C": {"views": 100}}, editor),
        ])

    def test_each_video_takes_the_largest_count_any_record_showed(self) -> None:
        self.assertEqual(badm.attributed_subscribers(self._three()), {"A": 4.0, "B": 1.0})

    def test_unattributed_residual(self) -> None:
        self.assertEqual(badm.direct_subscribers(self._three()), 9.0)  # 14 - (4 + 1)

    def test_rates_use_observed_counts_and_omit_unknowns(self) -> None:
        post = badm.posteriors(self._three())
        prior = badm.PRIORS["sub"]
        self.assertEqual((post.per_video["A"]["sub"].a, post.per_video["A"]["sub"].b), (prior.a + 4, prior.b + 130))
        self.assertEqual(post.per_video["B"]["sub"].a, prior.a + 1)
        self.assertNotIn("sub", post.per_video["C"])

    def test_more_attributed_than_the_channel_leaves_no_direct(self) -> None:
        data = self._data([("2026-12-21T18:40:00+09:00", 3, {"A": {"views": 100, "subs_gained": 5}}, None)])
        self.assertEqual(badm.direct_subscribers(data), 0.0)

    def test_the_channel_total_may_come_from_the_public_page(self) -> None:
        data = self._data([("2026-12-21T18:40:00+09:00", 14, {"A": {"views": 100, "subs_gained": 4}}, None)],
                          public_subs=15)
        self.assertEqual(badm.direct_subscribers(data), 11.0)

    def test_without_a_channel_total_a_missing_count_stays_missing(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        write(root / "videos.json", self.VIDEOS)
        write(root / "snapshots" / "s.json", {"taken_at": "2026-12-21T18:40:00+09:00", "channel": {},
                                              "videos": {"A": {"views": 100, "subs_gained": 2}, "B": {"views": 100}}})
        post = badm.posteriors(badm.load(root))
        self.assertEqual(post.per_video["A"]["sub"].a, badm.PRIORS["sub"].a + 2)
        self.assertNotIn("sub", post.per_video["B"])

    def test_the_observer_is_kept_and_reported(self) -> None:
        from audience.report import report
        data = self._three()
        self.assertEqual(data.snapshots[1].observer["acting_as"], "geo-video-factory")
        text = report(data, seed=1, draws=20)
        self.assertIn("差分 9 人の経路は不明", text)
        self.assertIn("acting_as=geo-video-factory", text)


class FastWatchHoursTests(unittest.TestCase):
    def test_fast_estimate_sums_views_times_average_view(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        data = _write_data(Path(tmp.name), [
            {"id": "L1", "format": "long", "published_at": "2026-12-12T18:00:00+09:00", "duration_s": 900},
            {"id": "L2", "format": "long", "published_at": "2026-12-13T18:00:00+09:00", "duration_s": 900},
            {"id": "S1", "format": "short", "published_at": "2026-12-13T18:00:00+09:00", "duration_s": 30},
        ], {"L1": {"views": 3600, "avg_view_s": 100}, "L2": {"views": 50},
            "S1": {"views": 9000, "avg_view_s": 30}}, hours=15)
        self.assertAlmostEqual(badm.watch_hours_fast(data), 100.0)  # Shorts and L2 (no average) left out
        self.assertAlmostEqual(badm.current_hours(data), 100.0)    # the larger of Studio's 15 and this

    def test_goal_weights_use_the_current_hours(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        data = _write_data(Path(tmp.name), [
            {"id": "L1", "format": "long", "published_at": "2026-12-12T18:00:00+09:00", "duration_s": 900},
        ], {"L1": {"views": 3600 * 36, "avg_view_s": 100}}, subs=0, hours=0)  # 3,600 hours
        w_h, w_s = badm._goal_weights(data)
        self.assertAlmostEqual(w_h / w_s, 0.1)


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
        self.assertIn("高評価とコメント", text)
        self.assertNotIn("|", text)

    def test_viewer_reactions_are_counted_per_thousand_views(self) -> None:
        from audience.report import reactions
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        data = _write_data(Path(tmp.name), [
            {"id": "S1", "format": "short", "published_at": "2026-12-12T18:00:00+09:00", "title": "米原"},
            {"id": "S2", "format": "short", "published_at": "2026-12-13T18:00:00+09:00", "title": "大宮"},
            {"id": "S3", "format": "short", "published_at": "2026-12-13T18:00:00+09:00", "title": "反応が欠測"},
            {"id": "L1", "format": "long", "published_at": "2026-12-13T18:00:00+09:00", "title": "長尺"},
        ], {"S1": {"views": 3000, "likes": 9, "comments": 6}, "S2": {"views": 1000, "likes": 1, "comments": 0},
            "S3": {"views": 5000}, "L1": {"views": 200, "likes": 0, "comments": 0}})
        text = "\n".join(reactions(data))
        self.assertIn("ショート 2 本: 高評価 10 件 (1,000 再生あたり 2.5 件)、コメント 6 件 (1 本に付いた)", text)
        self.assertIn("長尺 1 本: 高評価 0 件 (1,000 再生あたり 0.0 件)、コメント 0 件 (0 本に付いた)", text)
        self.assertIn("米原 (ショート): コメント 6 件、高評価 9 件、再生 3000 回", text)
        self.assertNotIn("大宮 (", text)
        self.assertNotIn("欠測 (", text)

    def test_missing_data_dir_is_a_usage_error(self) -> None:
        self.assertEqual(badm.main(["--data", "/nonexistent/badm"]), 2)


if __name__ == "__main__":
    unittest.main()
