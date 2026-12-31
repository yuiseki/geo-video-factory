from datetime import datetime, timedelta, timezone
from unittest import TestCase
from audience.badm import Data, Snapshot, posteriors, _short_counts
from audience.windows import analyze, reach_draws

start = datetime(2026, 1, 1, tzinfo=timezone.utc)


def sample():
    videos = {
        i: dict(
            format="short",
            tags=[i, "common"],
            published_at=start.isoformat(),
            source_long="L",
        )
        for i in "abc"
    }

    def snap(minutes, **values):
        return Snapshot(start + timedelta(minutes=minutes), {}, values)

    return Data(
        videos,
        [
            snap(44, c={"views": 50}),
            snap(51, a={"views": 400}),
            snap(61, a={"views": 100, "shown_in_feed": 0}, b={"views": 20}),
            snap(
                2880,
                a={"views": 4000, "stayed_rate": 0.7},
                b={"views": 50},
                c={"views": 100, "stayed_rate": 0.3},
            ),
        ],
        public=[snap(2900, a={"views": 9000, "likes": 30})],
    )


def many(n):
    """48 時間の値がそろった n 本。全部に known の要素があり、再生数だけが違う。"""
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    videos = {f"v{i}": dict(format="short", published_at=start.isoformat(), tags=["known"]) for i in range(n)}
    shot = Snapshot(start + timedelta(hours=48), {}, {f"v{i}": dict(views=100 * (i + 1)) for i in range(n)})
    return Data(videos, [shot])


class Windows(TestCase):
    def test_no_synthetic_denominators(self):
        self.assertEqual(_short_counts(dict(views=900, stayed_rate=0.5, likes=2)), {})
        counts = _short_counts(
            dict(
                views=900, stayed_rate=0.5, shown_in_feed=800, engaged_views=90, likes=2
            )
        )
        self.assertEqual(counts, {"stay": (400, 800), "like": (2, 90)})

    def test_matching(self):
        result = analyze(sample())
        g = result["groups"]["all"]
        self.assertEqual(g["initial"]["n"], 2)
        self.assertEqual(g["initial"]["hits"], 1)
        self.assertEqual(g["expansion"]["n"], 1)
        self.assertEqual(g["expansion"]["hits"], 1)
        self.assertEqual(g["48"]["views_median"], 100)
        self.assertEqual(g["1"]["feed_n"], 1)
        self.assertEqual(g["24"]["n"], 0)
        self.assertIsNone(g["24"]["stay_mean"])
        self.assertEqual(g["48"]["stay_mean"], 0.5)
        self.assertAlmostEqual(g["48"]["stay_without_top"], 0.3)

    def test_no_public_exposure(self):
        d = sample()
        d.snapshots[-1].videos["a"]["subs_gained"] = 2
        self.assertEqual(posteriors(d).per_video["a"]["sub"].b, 5000)

    def test_no_future_or_public_only_windows(self):
        d = sample()
        d.snapshots = d.snapshots[:2]
        self.assertEqual(analyze(d)["groups"]["all"]["1"]["n"], 0)
        d.snapshots = []
        self.assertEqual(analyze(d)["groups"]["all"]["48"]["n"], 0)

    def test_reach(self):
        import numpy as np

        d = sample()
        d.candidates = [dict(format="short", tags=[i]) for i in "aba"]
        x = reach_draws(d, 500, np.random.default_rng(1))
        np.testing.assert_equal(x[:, 0], x[:, 2])
        self.assertGreater(x[:, 0].mean(), x[:, 1].mean())

    def test_reach_of_an_untried_tag_is_as_wide_as_three_videos(self):
        import numpy as np

        d = many(40)
        d.candidates = [dict(format="short", tags=[t]) for t in ("known", "new", "newer")]
        x = reach_draws(d, 20000, np.random.default_rng(1))
        views = np.array([d.snapshots[-1].videos[v]["views"] for v in d.videos])
        # ディリクレ分布 (重みの合計 3) で平均を取ったときの標準偏差
        self.assertAlmostEqual(x[:, 1].std() / (views.std() / 2), 1, delta=0.05)
        self.assertGreater(x[:, 1].std(), 2 * x[:, 0].std())
        np.testing.assert_equal(x[:, 1], x[:, 2])  # 観測の無い題材どうしは同じ世界

    def test_source_and_order_sensitivity(self):
        d = sample()
        d.videos["a"]["features"] = {"arm": "visual"}
        d.videos["b"]["source_long"] = "M"
        d.videos["c"]["source_long"] = "M"
        g = analyze(d)["groups"]
        self.assertEqual(g["feature:arm=visual"]["48"]["n"], 1)
        self.assertEqual(g["all"]["48"]["parent_count"], 2)
        self.assertEqual(g["all"]["48"]["stay_without_top_parent"], 0.3)
        self.assertEqual(g["all"]["48"]["n"], 3)
        self.assertIsNone(g["all"]["48"]["likes_per_ev"])
        self.assertEqual(g["all"]["48"]["at_least_3000"]["hits"], 1)

    def test_zero_missing_differ(self):
        d = sample()
        d.snapshots[-1].videos["a"].update(engaged_views=100, likes=0)
        self.assertEqual(analyze(d)["groups"]["all"]["48"]["likes_per_ev"], 0)
        self.assertEqual(analyze(d, "public")["groups"]["all"]["48"]["n"], 0)

    def test_insufficient_data_not_zero(self):
        g = analyze(sample())["groups"]["all"]
        self.assertIsNone(g["24"]["at_least_3000"]["mean"])
        self.assertEqual(g["24"]["due"], 3)

    def test_links_and_coverage(self):
        d = sample()
        g = analyze(d)["groups"]["all"]
        self.assertEqual(g["paired"]["n"], 2)
        self.assertEqual(g["paired"]["views_delta_median"], 1965)
        self.assertIsNone(g["paired"]["feed_delta_median"])
        self.assertEqual(g["paired"]["expansion_with_stay_n"], 0)

    def test_bad_input(self):
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from audience.badm import load

        with TemporaryDirectory() as root:
            p = Path(root)
            (p / "videos.json").write_text('[{"id":"x"},{"id":"x"}]')
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load(p)
            (p / "videos.json").write_text('[{"id":"x"}]')
            (p / "snapshots").mkdir()
            (p / "snapshots" / "studio.json").write_text(
                json.dumps(
                    {
                        "taken_at": start.isoformat(),
                        "videos": {"x": {"shown_in_feed": -1}},
                    }
                )
            )
            with self.assertRaisesRegex(ValueError, "shown_in_feed"):
                load(p)

    def test_cutoff_avoids_future_leakage(self):
        from audience.badm import as_of

        original = sample()
        d = as_of(original, start + timedelta(minutes=70))
        self.assertEqual(len(original.snapshots), 4)
        self.assertFalse(d.public)
        self.assertEqual(analyze(d)["groups"]["all"]["48"]["due"], 0)
        self.assertEqual(d.latest.videos["a"]["views"], 100)
