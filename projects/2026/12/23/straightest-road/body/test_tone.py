"""写真をそろえる処理のテスト。 cd body && python3 -m unittest test_tone"""
import unittest

import numpy as np

import tone


class Even(unittest.TestCase):
    def test_patches_vanish_and_fields_stay(self):
        r = np.random.default_rng(1)
        fields = np.kron(r.integers(0, 2, (64, 64)), np.ones((32, 32)))[..., None] * 40   # 畑の明暗
        a = 90 + fields + np.zeros((2048, 2048, 3))
        a[:, 1024:] = a[:, 1024:] * 0.6 + [0, 40, 60]   # 別の年に撮った写真
        out = tone.even(np.clip(a, 0, 255).astype(np.uint8)).astype(float)
        far = lambda x: np.abs(x[:, 300:700].mean((0, 1)) - x[:, 1350:1750].mean((0, 1))).max()
        self.assertGreater(far(a), 30)
        self.assertLess(far(out), 4)
        self.assertGreater(out[:, 300:700].std(), 15)
        self.assertGreater(out[:, 1350:1750].std(), 15)


if __name__ == '__main__':
    unittest.main()
