"""できた動画から、見出しと字幕のほかに何も描かれていない時間を探す。

使い方: python3 scripts/find_empty_frames.py <動画> [秒]     秒 (既定 1.5) 以上続く所を並べる。1 つでもあれば終了コード 1
"""
import subprocess
import sys

import numpy as np

W, H, FPS = 192, 108, 2


def empty(frame, level=60, share=0.004):
    """見出し (上 12%) と字幕 (下 15%) を除いた所に、明るい画素がほとんど無い。"""
    return float((frame[int(H * 0.12):int(H * 0.85)] > level).mean()) < share


def spans(flags, least):
    out, a = [], None
    for i, f in enumerate([*flags, False]):
        if f and a is None:
            a = i
        elif not f and a is not None:
            if (i - a) / FPS >= least:
                out.append((a / FPS, i / FPS))
            a = None
    return out


def main(path, least=1.5):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={FPS},scale={W}:{H}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'],
                         stdin=subprocess.DEVNULL, capture_output=True, check=True).stdout
    q = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
    got = spans([empty(f) for f in q], float(least))
    for a, b in got:
        print(f'{int(a // 60)}:{a % 60:04.1f} から {b - a:.1f} 秒、画が空')
    print(f'{len(q) / FPS:.0f} 秒を調べた。空の所 {len(got)} か所')
    return 1 if got else 0


if __name__ == '__main__':
    raise SystemExit(main(*sys.argv[1:]))
