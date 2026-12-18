"""公開用のファイル名とスキルの案内が共通実装と一致するか確認する。"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from thumbnail_v5 import ROOT, SIZE, save_set


class ThumbnailSkill(unittest.TestCase):
    def test_release_contract(self):
        skill = ROOT / ".agents/skills/geo-video-thumbnail"
        guide = (skill / "references/thumbnail-design.md").read_text()
        self.assertIn("v5", (skill / "SKILL.md").read_text())
        self.assertIn("クリスマス", guide)
        self.assertNotIn("v4.2", guide)
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            out = Path(folder)
            save_set(out, [Image.new("RGB", SIZE, c) for c in ("red", "green", "blue")])
            for file in out.iterdir():
                self.assertIn(file.name, guide)
            with Image.open(out / "preview.png") as sheet:
                self.assertEqual(sheet.size, (1152, 216))
