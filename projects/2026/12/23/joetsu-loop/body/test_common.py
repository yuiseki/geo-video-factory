"""字幕の分け方と、文字の大きさの検査のテスト。 cd body && python3 -m unittest test_common"""
import unittest

import common as C

VOICES = [C.PROJ / 'opening/out', *(C.BODY / f'out/ch{n:02d}' for n in range(1, 8))]


class Text(unittest.TestCase):
    def test_every_line_fits_in_one_row(self):
        for kind, folder in (('black' if i == 0 else 'sans', f) for i, f in enumerate(VOICES)):
            w = C.font(C.SUB, kind).getlength
            for l in C.Voice(folder).lines:
                cs = C.chunks(l['text'], w, C.ROW)
                self.assertEqual(''.join(cs), l['text'])
                self.assertTrue(all(w(c) <= C.ROW for c in cs), cs)

    def test_cues_do_not_overlap(self):
        for i, folder in enumerate(VOICES):
            cs = C.cues(folder, 'sans' if i else 'black')
            self.assertTrue(all(b - a > 0.8 for a, b, _ in cs), cs)
            self.assertTrue(all(p[1] <= q[0] + 0.3 for p, q in zip(cs, cs[1:])), cs)

    def test_breaks_at_punctuation(self):
        cs = C.chunks('坂は66.7パーミル。レールのあいだの歯に、機関車の歯車をかみ合わせて登りました。', len, 23)
        self.assertTrue(all(c[-1] in '、。' for c in cs), cs)

    def test_small_text_stops(self):
        with self.assertRaises(AssertionError):
            C.text(None, (0, 0), 'あ', 42)
        C.text(None, (0, 0), 'あ', 20, a=0, small=True)  # 出典の帯だけは小さくてよい

    def test_tag_goes_through_the_same_check(self):
        with self.assertRaises(AssertionError):
            C.tag(C.draw(C.blank()), 500, 500, 'あ', 44)


if __name__ == '__main__':
    unittest.main()
