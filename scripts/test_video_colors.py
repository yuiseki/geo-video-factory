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

    def test_catalog(self):
        for name in ["flyover/scripts/build.py", "flyover/shots/episode/ch02.json",
                     "cowrite/section.py", "chapters/common.py", "scenes/shots.json",
                     "_ideas/example/opening/compose.py", "compose_overlays.py"]:
            self.assertTrue(is_source(Path(name)), name)
        for name in ["trial/cover.py", "trial/anomaly2.py", "_release/example/image.py",
                     "east-west-lines/trial/04_map.py", "trial/make_crammed_shot.py"]:
            self.assertFalse(is_source(Path(name)), name)

    def test_binary_header_and_data(self):
        for value in ["0x46546C67", '"labels": [0, 1, 2]', "'yticks': [0, 10, 20]",
                      "np.percentile(x, [5, 50, 95])", "plot pad [24, 30, 74, 96]"]:
            self.assertFalse(list(findings(value)), value)
        self.assertTrue(list(findings('nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.03, 1)')))

    def test_channel_formats(self):
        for code in ("rgba[..., 0], rgba[..., 1], rgba[..., 2] = 255, 214, 92",
                     "np.array([0.02, 0.03, 0.07], np.float32)",
                     "np.full((h, w, 3), [0.02, 0.03, 0.07], np.float32)",
                     "color=(1.0, 0.86, 0.1)"):
            self.assertEqual(len(list(findings(code))), 1, code)

    def test_body_palettes(self):
        for p in sources():
            if p.name in {"make_shots.py", "deck_photo.py", "render_openings.py"}:
                self.assertNotRegex(p.read_text(), r"from thumbs import .*?(DIVIDE|hcol)")

    def test_body_drawing_helpers(self):
        for path in sources():
            if "stack-tokyo-buildings" in path.parts and path.suffix == ".py":
                self.assertNotRegex(path.read_text(), r"thumbs\.(stars|dots|city)\(")
        self.assertTrue(list(findings("fill=(int(250 * g), int(214 * g), int(150 * g), 255)")))
        self.assertTrue(list(findings("np.stack([val * 255, val * 196, val * 100], -1)")))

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

    def test_subject_colors_are_scoped(self):
        path = Path("santa-delivers-japan/body/ch07/render.py")
        code = "GOLD = (190, 130, 40)\nfill=(190, 130, 40)"
        self.assertEqual(list(audit(path, code)), [(2, "mustard", "#be8228")])
        path = Path("largest-empty-circle/body/ch06/render.py")
        code = "np.abs(a - np.array([65, 79, 85]))\nfill=(65, 79, 85)"
        self.assertEqual(list(audit(path, code)), [(2, "navy", "#414f55")])

    def test_turntable_background(self):
        body = TRIAL.parents[2] / "16/skytree-shadow/body"
        blender = (body / "turntable_blender.py").read_text()
        chapter = (body / "ch08/render.py").read_text()
        self.assertIn("sc.render.film_transparent = True", blender)
        self.assertIn("base.alpha_composite(im,", chapter)

    def test_release(self):
        paths = list(sources())
        for slug in ["roads-to-the-moon", "shibuya-complex-valley", "tokyo-flat-or-tall",
                     "tokaido-hakone-video", "east-west-lines", "tokyo-river-recall", "moyashi"]:
            self.assertTrue(any(slug in path.parts for path in paths), slug)
        self.assertTrue(any(path.name == "flyover.css" for path in paths))
        for path in paths:
            with self.subTest(path=path):
                self.assertFalse(list(audit(path, path.read_text()))[:3])
