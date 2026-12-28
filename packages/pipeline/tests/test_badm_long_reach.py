import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audience import long_reach  # noqa: E402
from audience.sources import Snapshot  # noqa: E402
from audience.store import Data  # noqa: E402

T0 = datetime(2026, 1, 1, 17, 0, tzinfo=timezone(timedelta(hours=9)))


def data(values, fmt="long"):
    meta = {v: {"id": v, "format": fmt, "published_at": T0.isoformat(), "title": v} for v in values}
    return Data(meta, [Snapshot(T0 + timedelta(hours=48), {}, values)])


class LongReachTests(unittest.TestCase):
    def test_the_interval_holds_the_rate_and_narrows_with_impressions(self):
        few, many = long_reach.interval(2, 100), long_reach.interval(200, 10000)
        self.assertTrue(few[0] < 0.02 < few[1] and many[0] < 0.02 < many[1])
        self.assertLess(many[1] - many[0], few[1] - few[0])
        self.assertEqual(long_reach.interval(0, 100)[0], 0.0)

    def test_sources_are_pooled_by_impressions_not_by_averaging_rates(self):
        d = data({"A": {"views": 9, "suggested_impressions": 900, "suggested_ctr": 0.01},
                  "B": {"views": 9, "suggested_impressions": 100, "suggested_ctr": 0.05}})
        self.assertEqual(long_reach.pooled(d)["関連動画"], (1000, 14))

    def test_a_rate_without_impressions_is_left_out(self):
        self.assertEqual(long_reach.pooled(data({"A": {"views": 1, "browse_ctr": 0.03}})), {})

    def test_shorts_are_not_read_as_long_videos(self):
        self.assertEqual(long_reach.pooled(data({"S": {"impressions": 900, "ctr": 0.1}}, "short")), {})

    def test_few_impressions_are_marked_as_not_ready_to_judge(self):
        d = data({"A": {"views": 9, "impressions": 499, "ctr": 0.02}, "B": {"views": 9, "impressions": 500, "ctr": 0.02}})
        lines = long_reach.report(d).splitlines()
        self.assertTrue(any("499 回" in x and "まだ判定しない" in x for x in lines))
        self.assertTrue(any("  - 全体: 500 回" in x and "まだ判定しない" not in x for x in lines))

    def test_missing_values_are_named_not_shown_as_zero(self):
        text = long_reach.report(data({"A": {"views": 9}}))
        self.assertIn("冒頭30秒の維持率 記録なし", text)
        self.assertIn("平均視聴時間 記録なし", text)


if __name__ == "__main__":
    unittest.main()
