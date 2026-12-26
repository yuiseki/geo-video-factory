"""字幕の分け方のテスト。 python3 -m unittest discover -s body"""
import unittest

import common as C


class Chunks(unittest.TestCase):
    def test_fits(self):
        w = C.font(C.SUB).getlength
        for n in range(1, 9):
            for l in C.chapter_voice(n).lines:
                cs = C.chunks(l['text'], w, C.W - 90)
                self.assertEqual(''.join(cs), l['text'])
                self.assertTrue(all(w(c) <= C.W - 90 for c in cs), cs)

    def test_breaks(self):
        cs = C.chunks('地図の線に、幅40メートルの帯を当てると、30.7キロのあいだ、道は帯から出ません。', len, 20)
        self.assertTrue(all(c[-1] in '、。' for c in cs), cs)

    def test_count(self):
        """語りが言う本数と、画面に並べる輪の数が同じ。"""
        n = len(C.ALL)
        t = (C.PROJ / 'script.md').read_text(encoding='utf-8')
        self.assertIn(f'日本に{n}本ありました', t)
        self.assertIn(f'日本に{n}本。', t)
        self.assertIn(f'日本で{n + 1}本目', t)
        self.assertNotIn(f'{n - 1}本', t)

    def test_small_text_stops(self):
        with self.assertRaises(AssertionError):
            C.text(None, (0, 0), 'あ', 42)


if __name__ == '__main__':
    unittest.main()
