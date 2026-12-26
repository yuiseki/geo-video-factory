import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from audience import outside


def video(channel, title, views, age=30.0, minutes=15.0):
    return outside.Video(channel, title, float(views), age, minutes)


def world(channels=40, each=30, effect=0.5, seed=1):
    """Channels of very different size; a title with 'なぜ' gets 10**effect times the views."""
    rng = np.random.default_rng(seed)
    out = []
    for c in range(channels):
        level = rng.uniform(2, 5)
        for i in range(each):
            why = i % 2 == 0
            z = level + effect * why + rng.normal(0, 0.3)
            out.append(video(f"c{c}", "なぜ橋が高い" if why else "橋の話", 10**z))
    return out


class OutsideTest(unittest.TestCase):
    def test_titles_are_read_by_rule(self):
        got = dict(zip(outside.NAMES, outside.traits("なぜ県境に到達できない？")))
        self.assertEqual((got["なぜ"], got["境目"], got["全国"]), (1, 1, 0))

    def test_an_effect_is_found_whatever_the_size_of_the_channels(self):
        fit = outside.fit(world())
        why = outside.NAMES.index("なぜ")
        self.assertTrue(0.25 < fit.effect[why] < 0.52, fit.effect[why])  # pulled toward zero, never past the truth
        self.assertGreater(fit.effect[why] / fit.error[why], 5)

    def test_transfer_is_scored_on_channels_the_fit_has_not_seen(self):
        self.assertGreater(outside.transfer(world())[0], 0.5)
        mean, error, n = outside.transfer(world(effect=0.0))
        self.assertLess(abs(mean), 4 * error + 0.05)
        self.assertEqual(n, 40)

    def test_channels_with_few_videos_and_new_videos_are_left_out(self):
        rows = world(channels=3) + [video("few", "なぜ", 10)] + [video("c0", "なぜ", 10, age=1)]
        self.assertEqual(len(outside.usable(rows)), 90)

    def test_lists_are_read_without_guessing_missing_values(self):
        with TemporaryDirectory() as d:
            rows = [
                {"id": "a", "title": "t", "view_count": 5, "duration": 600, "timestamp": 0},
                {"id": "b", "title": "t", "view_count": None, "duration": 600, "timestamp": 0},
                {"id": "c", "title": "t", "view_count": 5, "duration": 60, "timestamp": 0},
            ]
            day = {"name": "x", "taken": "1970-01-11T00:00:00+00:00", "videos": rows}
            (Path(d) / "UCx.json").write_text(json.dumps(day), encoding="utf-8")
            got = outside.read(Path(d))
        self.assertEqual([(v.channel, v.age_days, v.minutes) for v in got], [("UCx", 10.0, 10.0)])


if __name__ == "__main__":
    unittest.main()
