import unittest

import find_empty_frames as f
import numpy as np


class Empty(unittest.TestCase):
    def test_only_heading_and_subtitle_is_empty(self):
        q = np.full((f.H, f.W), 25, np.uint8)
        q[:10, :80] = 240
        q[95:103, 30:160] = 240
        self.assertTrue(f.empty(q))
        q[50:60, 80:110] = 240
        self.assertFalse(f.empty(q))

    def test_spans(self):
        self.assertEqual(f.spans([True] * 4 + [False, True, True], 1.5), [(0.0, 2.0)])


if __name__ == '__main__':
    unittest.main()
