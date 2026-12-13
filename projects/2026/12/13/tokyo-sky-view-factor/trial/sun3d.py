"""The winter-solstice day over a station in 3D: PLATEAU++'s textures (color.png) times the sun alone on white
(light_<i>.png), both from pp_sun3d_blender.py, as a clip. Sunlit surfaces lean to the sun's yellow and shaded ones to
the navy of the walkway maps (one colour, one meaning); the clock runs 8:00 to 16:00, the 10-minute images
cross-fading into each other.

usage: sun3d.py <frames dir> <out.mp4> <title> [seconds] [sunlit.npz]

With sunlit.npz (open_sky.py) and the frames dir's eyes_px.json, the day runs twice: first the shadows alone, then
again with each walkway eye the camera can see drawn yellow while the sun reaches it and navy while it does not.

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


def dots(d, eyes, lit_now):
    for (x, y, seen), on in zip(eyes, lit_now):
        if seen and 0 <= x < 1920 and 0 <= y < 1080:
            c = tuple(int(v) for v in (SUN if on else SHADE))
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=c, outline=(255, 255, 255) if on else None)


def main(frames, out, title, seconds=12.0, sunlit=None):
    frames = Path(frames)
    credit = CREDIT + ("、地理院タイル (全国最新写真 シームレス) を加工" if (frames / "ortho_ground.png").exists() else "")
    if sunlit:                     # the walkway eyes stand on OpenStreetMap's walkways
        credit += "、歩道: © OpenStreetMap contributors"
    color = np.asarray(Image.open(frames / "color.png").convert("RGB")).astype(float)
    lights = sorted(frames.glob("light_*.png"))
    L = [np.asarray(Image.open(p).convert("L")).astype(float) / 255 for p in lights]
    n = int(seconds * 30)
    lit = eyes = None
    if sunlit:
        import json
        lit = np.load(sunlit)["lit"]
        eyes = json.loads((frames / "eyes_px.json").read_text())
    passes = 2 if lit is not None else 1
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                           "-r", "30", "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "libmp3lame", "-b:a", "64k",
                           str(out)], stdin=subprocess.PIPE)
    for f in range(n * passes):
        second = f >= n
        f = f % n
        x = f / (n - 1) * (len(L) - 1)
        i = min(int(x), len(L) - 2)
        w = x - i
        img = Image.fromarray(tone(color, L[i] * (1 - w) + L[i + 1] * w).astype(np.uint8))
        d = ImageDraw.Draw(img)
        if second:
            dots(d, eyes, lit[:, min(int(round(x)), lit.shape[1] - 1)])
            text(d, (60, 150), "黄 = 日なた  紺 = 日陰", 40)
        t = 8 + x * 10 / 60
        hh, mm = int(t), int(t % 1 * 60 // 10 * 10)
        text(d, (60, 50), title, 72)
        text(d, (1860, 50), f"{hh}:{mm:02d}", 80, anchor="ra")
        text(d, (960, 1068), credit, 22, fill="#c8d0f0", anchor="md")
        ff.stdin.write(img.tobytes())
    ff.stdin.close()
    return ff.wait()


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(a[0], a[1], a[2], float(a[3]) if len(a) > 3 else 12.0, a[4] if len(a) > 4 else None))
