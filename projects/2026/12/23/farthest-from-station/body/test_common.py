"""字幕の分け方のテスト。 python3 -m unittest discover -s body"""
import unittest

import common as C


class Chunks(unittest.TestCase):
    def test_fits(self):
        w = C.font(C.SUB).getlength
        for n in range(1, 8):
            for l in C.chapter_voice(n).lines:
                cs = C.chunks(l['text'], w, C.W - 90)
                self.assertEqual(''.join(cs), l['text'])
                self.assertTrue(all(w(c) <= C.W - 90 for c in cs), cs)

    def test_breaks(self):
        cs = C.chunks('一方、茨城県の坂東市は、都心から40キロほどなのに、駅まで平均7.9キロあります。', len, 20)
        self.assertTrue(all(c[-1] in '、。' for c in cs), cs)

    def test_small_text_stops(self):
        with self.assertRaises(AssertionError):
            C.text(None, (0, 0), 'あ', 42)


if __name__ == '__main__':
    unittest.main()
