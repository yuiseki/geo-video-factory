"""python3 -m unittest test_make_fragments (run in this directory). Needs no VOICEVOX engine."""
import json
import os
import unittest

import make_fragments as m

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(os.path.dirname(HERE))

MD = """# t
## 0. 冒頭
> 東海道新幹線は、新丹那トンネルを二分ほどで抜けます。[F01]
地の文は読まない
> 都と鎌倉を行き来する人が増えます。[R S4]
## 1. 次
> 一〇二〇年、都へ向かいました。[RH K1]
"""


class Fragments(unittest.TestCase):
    def test_reads_only_quoted_lines_and_drops_source_tags(self):
        frags = m.fragments(MD)
        self.assertEqual([f["id"] for f in frags], ["001", "002", "003"])
        self.assertEqual(frags[0]["text"], "東海道新幹線は、新丹那トンネルを二分ほどで抜けます。")
        self.assertEqual(frags[2]["chapter"], "1. 次")

    def test_kanji_year_becomes_digits(self):
        self.assertEqual(m.to_synth("一〇二〇年、都へ"), "1020年、都へ")
        self.assertEqual(m.to_synth("約七・九キロ"), "約7.9キロ")


class FixesByContent(unittest.TestCase):
    def test_fix_is_found_by_the_words_of_the_fragment(self):
        frags = m.fragments(MD)
        fixes = {"新丹那トンネルを": [{"from": "新丹那", "to": "しんたんな"}, {"from": "二分", "to": "にふん"}],
                 "都と鎌倉": [{"from": "都と", "to": "みやこと"}, {"accent": {"カマクラ": 0}}],
                 "一〇二〇年、都": [{"kana": ["ト'エ", "ミヤコ'エ"]}]}
        plan = m.plan(frags, fixes)
        self.assertEqual(plan["001"]["synth"], "東海道新幹線は、しんたんなトンネルをにふんほどで抜けます。")
        self.assertEqual(plan["002"]["synth"], "みやこと鎌倉を行き来する人が増えます。")
        self.assertEqual(plan["002"]["accents"], {"カマクラ": 0})
        self.assertEqual(plan["003"]["kana_fixes"], [["ト'エ", "ミヤコ'エ"]])
        self.assertEqual(plan["003"]["synth"], "1020年、都へ向かいました。")

    def test_key_that_matches_no_fragment_is_an_error(self):
        with self.assertRaises(SystemExit):
            m.plan(m.fragments(MD), {"足柄峠": [{"from": "足柄", "to": "あしがら"}]})

    def test_key_that_matches_two_fragments_is_an_error(self):
        with self.assertRaises(SystemExit):
            m.plan(m.fragments(MD), {"都": [{"from": "都", "to": "みやこ"}]})

    def test_from_that_is_not_in_the_fragment_is_an_error(self):
        with self.assertRaises(SystemExit):
            m.plan(m.fragments(MD), {"都と鎌倉": [{"from": "湯坂道", "to": "ゆさかみち"}]})

    def test_old_numbered_fixes_still_work(self):
        plan = m.plan(m.fragments(MD), {"002": [{"from": "都と", "to": "みやこと"}]})
        self.assertEqual(plan["002"]["synth"], "みやこと鎌倉を行き来する人が増えます。")


class Fixes07(unittest.TestCase):
    """fixes-v0.7.json against script-v0.7.md: every key and every "from" must still find its words."""

    def setUp(self):
        self.frags = m.fragments(open(os.path.join(PROJECT, "cowrite", "script-v0.7.md"), encoding="utf-8").read())
        self.fixes = json.load(open(os.path.join(HERE, "fixes-v0.7.json"), encoding="utf-8"))
        self.plan = m.plan(self.frags, self.fixes)

    def test_every_fix_applies(self):
        self.assertEqual(len(self.frags), 145)

    # v0.4 readings that the 7th draft replaces on purpose, with the reason
    REPLACED = {
        "それまでの三島駅は、しもとがりえきに": "hiragana split it into シモトガ/リエキ (heard 仕事が利益); 下土狩駅 without quotes reads シモトガリエキ",
    }

    def test_v04_fixes_carry_over_to_unchanged_sentences(self):
        """Every reading fixed in the 4th draft is still given to VOICEVOX where the 7th draft has the same sentence."""
        path = os.path.join(PROJECT, "out", "narration-v0.4", "fragments.json")
        v04 = json.load(open(path, encoding="utf-8"))
        fixed04 = json.load(open(os.path.join(HERE, "fixes-v0.4.json"), encoding="utf-8"))
        by_text = {f["text"]: f for f in self.frags}
        checked = 0
        for f in v04:
            if f["id"] not in fixed04 or f["text"] not in by_text:
                continue
            synth = self.plan[by_text[f["text"]]["id"]]["synth"]
            for fix in fixed04[f["id"]]:
                if fix["to"] in self.REPLACED:
                    continue
                with self.subTest(text=f["text"], to=fix["to"]):
                    self.assertIn(fix["to"], synth)
                checked += 1
        self.assertGreater(checked, 50)

    def test_readings_named_in_the_brief(self):
        synth = "\n".join(p["synth"] for p in self.plan.values())
        for reading in ["しんたんなトンネル", "にふん", "たんなトンネル", "いざよいにっき", "みやこへ向かいました",
                        "ハコネジュク", "つばめ", "あずまかがみ"]:
            self.assertIn(reading, synth)
        for raw in ["丹那トンネル", "十六夜日記", "箱根宿", "「燕」", "吾妻鏡", "都へ"]:
            self.assertNotIn(raw, synth)


if __name__ == "__main__":
    unittest.main()


class ReadingRules(unittest.TestCase):
    """Readings fixed by the sentence's shape, which an ASR round trip cannot see (both sides go through VOICEVOX)."""

    def test_per_year_rate_read_as_toshi_is_flagged(self):
        f = {"id": "017", "text": "いまも、年に四センチほど本州を押し続けています。",
             "kana": "イ'マモ、トシ'ニ/ヨンセン_チホド'/ホ'ンシュウオ"}
        hits = m.misreadings([f])
        self.assertEqual([h["id"] for h in hits], ["017"])
        self.assertIn("ネン", hits[0]["want"])

    def test_per_year_rate_read_as_nen_passes(self):
        f = {"id": "017", "text": "いまも、年に四センチほど", "kana": "イ'マモ、ネ'ンニ/ヨンセン_チホド'"}
        self.assertEqual(m.misreadings([f]), [])

    def test_sono_toshi_is_not_flagged(self):
        f = {"id": "058", "text": "その年は分かっていません。", "kana": "ソノ'/トシ'ワ/ワカ'ッテ/イマセ'ン"}
        self.assertEqual(m.misreadings([f]), [])
