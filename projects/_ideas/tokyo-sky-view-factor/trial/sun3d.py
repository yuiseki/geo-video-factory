"""The winter-solstice day over a station in 3D: PLATEAU++'s textures (color.png) times the sun alone on white
(light_<i>.png), both from pp_sun3d_blender.py, as a clip. Sunlit surfaces lean to the sun's yellow and shaded ones to
the navy of the walkway maps (one colour, one meaning); the clock runs 8:00 to 16:00, the 10-minute images
cross-fading into each other.

usage: sun3d.py <frames dir> <out.mp4> <title> [seconds]

Writes 1920x1080, 30 fps, H.264 with a silent MP3 track (VS Code's preview plays nothing without sound).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
SUN = np.array([255, 216, 74], float)
SHADE = np.array([43, 61, 143], float)
CREDIT = "3D 都市モデル: PLATEAU (国土交通省) を加工"


def tone(color, light):
    """color (h, w, 3) 0..255, light (h, w) 0..1 facing the sun: shaded parts darker and navy, lit parts a touch warm."""
    k = np.clip(light / 0.8, 0, 1)[..., None]
    base = color * (0.38 + 0.70 * k)
    base = base * (1 - 0.40 * (1 - k)) + SHADE * 0.40 * (1 - k)
    base = base * (1 - 0.10 * k) + SUN * 0.10 * k
    return np.clip(base, 0, 255)


def text(d, xy, s, size, fill="white", anchor="la"):
    f = ImageFont.truetype(FONT, size, index=0)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=max(2, size // 12), stroke_fill="black")


def main(frames, out, title, seconds=12.0):
    frames = Path(frames)
    color = np.asarray(Image.open(frames / "color.png").convert("RGB")).astype(float)
    lights = sorted(frames.glob("light_*.png"))
    L = [np.asarray(Image.open(p).convert("L")).astype(float) / 255 for p in lights]
    n = int(seconds * 30)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                           "-r", "30", "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "libmp3lame", "-b:a", "64k",
                           str(out)], stdin=subprocess.PIPE)
    for f in range(n):
        x = f / (n - 1) * (len(L) - 1)
        i = min(int(x), len(L) - 2)
        w = x - i
        img = Image.fromarray(tone(color, L[i] * (1 - w) + L[i + 1] * w).astype(np.uint8))
        d = ImageDraw.Draw(img)
        t = 8 + x * 10 / 60
        hh, mm = int(t), int(t % 1 * 60 // 10 * 10)
        text(d, (60, 50), title, 72)
        text(d, (1860, 50), f"{hh}:{mm:02d}", 80, anchor="ra")
        text(d, (960, 1068), CREDIT, 22, fill="#c8d0f0", anchor="md")
        ff.stdin.write(img.tobytes())
    ff.stdin.close()
    return ff.wait()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3], *(float(a) for a in sys.argv[4:])))
