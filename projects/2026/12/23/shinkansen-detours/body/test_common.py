"""字幕の分け方と、小さい文字を止める仕組みのテスト。 cd body && python3 -m unittest test_common"""
import unittest

import common as C
from PIL import Image

FOLDERS = [(C.BODY / f'out/ch{n:02d}', 'sans') for n in range(1, 9)] + [(C.PROJ / 'opening/out', 'black')]


class Chunks(unittest.TestCase):
    def test_fits(self):
        for folder, kind in FOLDERS:
            w = C.font(C.SUB, kind).getlength
            for l in C.Voice(folder).lines:
                cs = C.chunks(l['text'], w, C.W - 90)
                self.assertEqual(''.join(cs), l['text'])
                self.assertTrue(all(w(c) <= C.W - 90 for c in cs), cs)

    def test_breaks(self):
        cs = C.chunks('高崎から敦賀まで、まっすぐ結べば275キロ。そこに、470キロの線路が延びています。', len, 22)
        self.assertTrue(all(c[-1] in '、。' for c in cs), cs)

    def test_particle_stays_with_its_word(self):
        cs = C.chunks('鈴鹿山脈の15キロのトンネルをあきらめて開業してから、', len, 20)
        self.assertEqual(cs, ['鈴鹿山脈の15キロのトンネルを', 'あきらめて開業してから、'])

    def test_cues_in_order(self):
        """切り替えの時刻が前後せず、1 行が 0.8 秒より長く出ている。"""
        for folder, kind in FOLDERS:
            cs = C.cues(folder, kind)
            self.assertTrue(all(b - a > 0.8 for a, b, _ in cs))
            self.assertEqual([a for a, _, _ in cs], sorted(a for a, _, _ in cs))


class SmallText(unittest.TestCase):
    def test_small_text_stops(self):
        with self.assertRaises(AssertionError):
            C.text(None, (0, 0), 'あ', 42)

    def test_unit_is_not_small(self):
        """数の単位は、数を小さくしても 56 px を下回らない。"""
        C.LOG = []
        C.number(C.draw(Image.new('RGB', (C.W, C.H))), (100, 500), '87', 'km', 100)
        b = [b for b, s, _ in C.LOG if s == 'km'][0]
        C.LOG = None
        self.assertGreater(b[2] - b[0], C.font(C.MIN, 'black').getlength('km') - 6)


if __name__ == '__main__':
    unittest.main()
