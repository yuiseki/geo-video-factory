import unittest

from place_release import problems, rechapter, stamps


class T(unittest.TestCase):
    def test_stamps(self):
        self.assertEqual(stamps([61.6, 117.0, 500]), ['0:00', '1:01', '2:58'])

    def test_rechapter(self):
        self.assertEqual(rechapter('0:00 A\n10:44 B\n', ['0:00', '1:02']), '0:00 A\n1:02 B\n')
        with self.assertRaises(ValueError):
            rechapter('0:00 A\n', ['0:00', '1:02'])

    def test_problems(self):
        ok = '■ 道の結果\n■ 計算について\n■ 出典\n声：VOICEVOX:四国めたん\n'
        self.assertEqual(problems(ok), [])
        self.assertTrue(problems(ok + '<'))


if __name__ == '__main__':
    unittest.main()
