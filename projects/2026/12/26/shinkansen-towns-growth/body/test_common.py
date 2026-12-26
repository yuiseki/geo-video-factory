"""語りの数と計算の表、字幕の分け方のテスト。 python3 -m unittest discover -s body"""
import unittest

import common as C


class Parts(unittest.TestCase):
    def test_numbers_match_the_table(self):
        self.assertEqual((len(C.TOWNS), sum(map(C.UPS, C.TOWNS))), (90, 37))
        self.assertEqual((len(C.VS), sum(t['gap'] > 0 for t in C.VS)), (83, 36))
        a = [t for t in C.VS if t['before'] > 0]
        b = [t for t in C.VS if t['before'] <= 0]
        self.assertEqual((len(a), sum(t['gap'] > 0 for t in a), len(b), sum(t['gap'] > 0 for t in b)), (34, 23, 49, 13))
        self.assertGreater(sum(t['pop1'] < t['pop0'] for t in C.TOWNS), 45)

    def test_village(self):
        self.assertEqual([t['name'] for t in C.TOWNS if t['name'].endswith('村')], ['西郷村'])
        t = max(C.VS, key=lambda t: t['gap'])
        self.assertEqual((t['name'], t['pop0'], t['pop1']), ('西郷村', 12744, 20740))
        self.assertAlmostEqual((20740 + 55322) / (12744 + 60253), 1.042, 3)

    def test_subtitles_fit(self):
        w = C.font(C.SUB).getlength
        for n in range(1, 8):
            for l in C.chapter_voice(n).lines:
                cs = C.chunks(l['text'], w, C.W - 90)
                self.assertEqual(''.join(cs), l['text'])
                self.assertTrue(all(w(c) <= C.W - 90 for c in cs), cs)


if __name__ == '__main__':
    unittest.main()
