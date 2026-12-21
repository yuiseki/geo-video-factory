import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audience import badm, public  # noqa: E402

JST = timezone(timedelta(hours=9))


class CollectTests(unittest.TestCase):
    def test_collects_views_likes_and_the_channel_subscribers(self) -> None:
        listed = {"videos": ["L1"], "shorts": ["S1", "S9"]}
        info = {
            "L1": {"view_count": 245, "like_count": 2, "comment_count": None, "channel_follower_count": 14},
            "S1": {"view_count": 21313, "like_count": 38, "comment_count": 1, "channel_follower_count": 14},
            "S9": None,  # the page did not answer
        }
        snap = public.collect(known_ids=["L1", "S0"], list_tab=lambda tab: listed[tab],
                              fetch_video=lambda vid: info.get(vid),
                              now=datetime(2026, 12, 21, 18, 30, tzinfo=JST))
        self.assertEqual(snap["source"], "public")
        self.assertEqual(snap["taken_at"], "2026-12-21T18:30:00+09:00")
        self.assertEqual(snap["channel"], {"subscribers": 14})
        self.assertEqual(snap["videos"]["L1"], {"views": 245, "likes": 2})        # missing values left out
        self.assertEqual(snap["videos"]["S1"], {"views": 21313, "likes": 38, "comments": 1})
        self.assertNotIn("S9", snap["videos"])
        self.assertNotIn("S0", snap["videos"])

    def test_no_answer_at_all_gives_no_subscribers(self) -> None:
        snap = public.collect(known_ids=["A"], list_tab=lambda tab: [], fetch_video=lambda vid: None,
                              now=datetime(2026, 12, 21, 18, 30, tzinfo=JST))
        self.assertEqual(snap["channel"], {})
        self.assertEqual(snap["videos"], {})


class MainTests(unittest.TestCase):
    def test_writes_into_public_and_badm_reads_it(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "videos.json").write_text(json.dumps([
            {"id": "S1", "format": "short", "published_at": "2026-12-21T17:00:00+09:00", "duration_s": 30}]))
        out = public.write_snapshot(root, {"source": "public", "taken_at": "2026-12-21T18:30:00+09:00",
                                           "channel": {"subscribers": 14},
                                           "videos": {"S1": {"views": 500, "likes": 1}}})
        self.assertEqual(out, root / "public" / "2026-12-21T1830.json")
        self.assertEqual(badm.load(root).latest.videos["S1"]["views"], 500)


if __name__ == "__main__":
    unittest.main()
