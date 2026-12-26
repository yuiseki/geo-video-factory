"""字幕の分け方と、地図の部品のテスト。 python3 -m unittest discover -s body"""
import unittest

import common as C


class Parts(unittest.TestCase):
    def test_subtitles_fit(self):
        w = C.font(C.SUB).getlength
        for n in range(1, 10):
            for l in C.chapter_voice(n).lines:
                cs = C.chunks(l['text'], w, C.W - 90)
                self.assertEqual(''.join(cs), l['text'])
                self.assertTrue(all(w(c) <= C.W - 90 for c in cs), cs)

    def test_lines_meet(self):
        """つながらなかった区間の両端が、甲浦駅と奈半利駅に来ている。"""
        for p, n in ((C.MISS[0], '甲浦'), (C.MISS[-1], '奈半利'), (C.EAST[-1], '甲浦'), (C.WEST[-1], '奈半利')):
            q = C.ST[n]
            self.assertLess(abs(p[0] - q[0]) + abs(p[1] - q[1]), 0.006, n)

    def test_rings(self):
        sq = [[0, 0], [1, 0], [1, 1], [0, 0]]
        self.assertEqual(C.rings({'type': 'MultiPolygon', 'coordinates': [[sq], [sq]]}), [sq, sq])

    def test_wide_words_stop(self):
        with self.assertRaises(AssertionError):
            C.words(None, 0, None, [(100, 'あ' * 12, 100, C.WHITE, None)])


if __name__ == '__main__':
    unittest.main()
