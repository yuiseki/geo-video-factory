"""つぎはぎの空中写真を、1 枚の写真に見えるようにそろえる。

広い範囲の空中写真は、撮影の年と季節が場所ごとに違い、緑、青緑、紫の四角がまだらに並ぶ。色は実際の
土地の違いを表していないので捨て、明るさとその幅を、まわり (半径 1.5〜2 km) の平均でそろえる。
"""
import cv2
import numpy as np

TINT = np.array([0.97, 1.0, 0.93], np.float32)   # わずかに緑を残した灰色


def even(rgb, sigma=170, mean=0.36, spread=0.115):
    """rgb (uint8) と同じ大きさの、色を抜いて明るさをそろえた画像 (uint8)。"""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    blur = lambda a: cv2.resize(cv2.GaussianBlur(cv2.resize(a, None, fx=1 / 8, fy=1 / 8, interpolation=cv2.INTER_AREA), (0, 0), sigma / 8),
                                (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
    m = blur(g)
    sd = np.sqrt(np.maximum(blur((g - m) ** 2), 1e-6))
    z = (g - m) / np.maximum(sd, 0.03)
    out = mean + spread * 2.2 * np.tanh(z / 2.2)
    return (np.clip(out[..., None] * TINT, 0, 1) * 255).round().astype(np.uint8)
