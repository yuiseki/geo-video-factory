"""字幕の分け方と、画面に出す数字と線のテスト。 python3 -m unittest discover -s body"""
import unittest

import common as C


class Parts(unittest.TestCase):
    def test_subtitles_fit(self):
        w = C.font(C.SUB).getlength
        for n in range(1, 11):
            for l in C.chapter_voice(n).lines:
                cs = C.chunks(l['text'], w, C.W - 90)
                self.assertEqual(''.join(cs), l['text'])
                self.assertTrue(all(w(c) <= C.W - 90 for c in cs), cs)

    def test_jumps_go_from_okinawa_to_hokkaido(self):
        for a, b, _, _ in C.JUMPS:
            p = C.leg_pts(a)
            self.assertLess(p[0][1], 27, a)
            self.assertGreater(p[-1][1], 42, a)
            self.assertEqual(C.ORDER[C.ORDER.index(a) + 1], b)

    def test_numbers(self):
        self.assertEqual(len(C.ORDER), 459)
        self.assertEqual(507 - len(C.ORDER), 48)
        self.assertAlmostEqual(sum(C.km(a) for a, _, _, _ in C.JUMPS), 9600, delta=60)
        self.assertAlmostEqual(C.km(3), 1350, delta=20)
        self.assertAlmostEqual(C.km(58), 2600, delta=60)
        self.assertAlmostEqual(C.km(390), 3260, delta=20)
        self.assertEqual(max(C.ORDER[:-1], key=C.km), 390)

    def test_legs_join_the_routes(self):
        """移動の線が、前の国道の終点から、次の国道の起点まで届いている。"""
        for a, b in zip(C.ORDER, C.ORDER[1:]):
            if C.km(a) < 1:
                continue
            p = C.leg_pts(a)
            for q, r in ((p[0], C.D['ends'][str(a)][1]), (p[-1], C.D['ends'][str(b)][0])):
                self.assertLess(abs(q[0] - r[0]) + abs(q[1] - r[1]), 0.05, (a, b))

    def test_loops_start_and_end_together(self):
        for r in (16, 302):
            u = [q[0] for q in C.loop_parts(r)]
            self.assertLess(u[0], 0.05)
            self.assertGreater(u[-1], 0.93)

    def test_wide_words_stop(self):
        with self.assertRaises(AssertionError):
            C.words(None, 0, None, [(100, 'あ' * 12, 100, C.WHITE, None)])


if __name__ == '__main__':
    unittest.main()
