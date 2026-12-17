import json
import unittest
from pathlib import Path

from check_video_colors import TRIAL, audit, findings, is_source, sources


class VideoColors(unittest.TestCase):
    def test_literals(self):
        cases = [
            "#F39700", "#facc15ff", "#EDE6D6", "0x182338",
            "rgba(11,17,27,${opacity})", "(255, 196, 92, int(a))",
            "np.array([4,8,18])", "#D97706", "#fbbf24",
        ]
        for case in cases:
            with self.subTest(case=case):
                self.assertEqual(len(list(findings(case))), 1)

    def test_policy_examples(self):
        for color in ("#FACC15 #EAB308 #F59E0B #D97706 #FBBF24 #D9A441 #CA8A04 "
                      "#FDE047 #EDE6D6 #0F172A #1E293B #111827 #0A162C #080D16 "
                      "#0B111A #0E1628 #050A14").split():
            self.assertTrue(list(findings(color)), color)

    def test_boundaries(self):
        for color in ["(150,80,0)", "(150,130,0)", "(200,180,130)", "(102,78,42)"]:
            self.assertTrue(list(findings(color)), color)
        for color in ["(150,79,0)", "(150,131,0)", "(200,180,131)", "(101,78,42)"]:
            self.assertFalse(list(findings(color)), color)

    def test_allowed(self):
        self.assertFalse(list(findings("#16161D #ff7a1a #ffffff (22,22,29) #0055FF")))

    def test_non_colors(self):
        self.assertFalse(list(findings("for i in (1, 3, 5)")))
        self.assertFalse(list(findings("pad: [24, 30, 74, 96]")))
        self.assertFalse(list(findings("storeys = [3, 4, 5, 6, 8]")))

    def test_scope(self):
        for path in ["trial/thumbs.mjs", "opening/thumbs.py", "packaging/shots/a.json",
                     "thumbnails/render.py", "body/out/a.py", "body/data/a.json"]:
            self.assertFalse(is_source(Path(path)))
        self.assertTrue(is_source(Path("trial/shots/ch1.json")))

    def test_route_context(self):
        path = TRIAL / "shots/ch3-v1.json"
        overlays = [
            {"type": "line", "coords": [[139.700058, 35.6586014]], "color": "#f39700"},
            {"type": "label", "text": "東京メトロ銀座線", "color": "#f39700"},
            {"type": "line", "coords": [[0, 0]], "color": "#f39700"},
            {"type": "subtitle", "text": "東京メトロ銀座線", "color": "#f39700"},
        ]
        source = json.dumps({"shots": [{"overlays": overlays}], "background": "#f39700"})
        self.assertEqual(len(list(audit(path, source))), 3)
        self.assertEqual(len(list(audit(Path("elsewhere.json"), source))), 5)
        code = "GINZA = '#f39700'\nBG = '#f39700'"
        self.assertEqual(list(audit(TRIAL / "make_ch3_shot.py", code)), [(2, "mustard", "#f39700")])

    def test_ginza_preserved(self):
        for name in ["make_ginza_ribbon.py", "make_ginza_viaduct.py", "make_platform_plates.py",
                     "make_crammed_shot.py", "make_ch3_shot.py", "shots/opening-v1.json"]:
            self.assertIn("#f39700", (TRIAL / name).read_text(), name)

    def test_release(self):
        paths = list(sources())
        for slug in ["roads-to-the-moon", "shibuya-complex-valley", "tokyo-flat-or-tall"]:
            self.assertTrue(any(slug in path.parts for path in paths), slug)
        self.assertTrue(any(path.name == "flyover.css" for path in paths))
        for path in paths:
            with self.subTest(path=path):
                self.assertFalse(list(audit(path, path.read_text()))[:3])
