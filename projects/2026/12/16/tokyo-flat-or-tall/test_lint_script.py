import unittest

from lint_script import exempt


class ExceptionsTest(unittest.TestCase):
    def test_labels(self):
        for label in ("語り:", "画:", "数字と出典:"):
            self.assertTrue(exempt("script.md", "trailing_colon", label))
        self.assertFalse(exempt("script.md", "trailing_colon", "前置き:"))
        self.assertFalse(exempt("opening.md", "trailing_colon", "語り:"))

    def test_scope(self):
        for name in ("opening.md", "script.md"):
            self.assertTrue(exempt(name, "excess_list", ""))
            self.assertFalse(exempt(name, "negative_parallelism", "- 「AではなくB。」"))
            self.assertFalse(exempt(name, "ai_phrase", "語り:"))
        self.assertFalse(exempt("notes.md", "dialogue_period", ""))

    def test_exact_photo_instruction(self):
        from lint_script import PHOTO
        self.assertTrue(exempt("script.md", "negative_parallelism", PHOTO))
        self.assertFalse(exempt("script.md", "negative_parallelism", PHOTO + "追加"))

    def test_opening_has_no_period_exception(self):
        self.assertTrue(exempt("script.md", "dialogue_period", ""))
        self.assertFalse(exempt("opening.md", "dialogue_period", ""))
