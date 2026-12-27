"""公開済みの長編 (12月13日 富士見坂、12月27日 新幹線の遠回り) を差し替えるための v6 サムネイル。

関連動画の欄では小さく出るので、絵は 1 つ、字は 2 行だけにする。決まりは scripts/v6_dec28.py にある。
使い方: python3 scripts/v6_published.py [fuji|shinkansen ...]
"""

import subprocess
import sys

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageDraw
from thumbnail_v5 import stamp
from v5_dec26_29 import load
from v6_dec28 import sea, words
from v6_jan03 import tint
from v6_yearend import CACHE, DARK, RED, SEAL, WHITE, done, vivid

SLUGS = {"fuji": "2026-12/2026-12-13-mt-fuji-at-tokyo", "shinkansen": "2026-12/2026-12-27-shinkansen-detours"}


# ---- 富士見坂: 本編の 3D の画 (地理院の標高と PLATEAU の建物) から作る --------
def frame(t):
    f = CACHE / f"fuji/t{t}.png"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        video = v51.ROOT / "projects/_release" / SLUGS["fuji"] / "video.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", f], check=True, stdin=subprocess.DEVNULL)
    im = Image.open(f).convert("RGB").crop((250, 100, 1450, 775)).resize((1280, 720), Image.Resampling.LANCZOS)
    return vivid(im, 1.12, 1.5)


SEEN, HIDDEN = 143, 146.5


def ridge(im):
    """富士山のある所を、稜線の形の赤い線で示す (見える画の空との境目を、列ごとに読む)。"""
    a = np.asarray(frame(SEEN), "i4")
    white = (a.min(2) > 200) | ((a[..., 2] - a[..., 0] < 60) & (a.min(2) > 120))
    xs = range(590, 1120, 14)  # 590 より左は、手前のビルが稜線にかかる
    pts = [(x, int(np.argmax(white[150:, x])) + 150) for x in xs]
    d = ImageDraw.Draw(im)
    for w, col in ((30, "white"), (17, RED)):
        d.line(pts, fill=col, width=w, joint="curve")
    return im


def fuji():
    m = Image.new("L", (1280, 720))
    ImageDraw.Draw(m).rectangle((0, 0, 765, 720), fill=255)
    a = Image.composite(frame(SEEN), frame(HIDDEN), m)
    ImageDraw.Draw(a).line((765, 0, 765, 720), fill="white", width=12)
    words(a, ("富士山が", "white", 165), ("消えた？", v51.YELLOW, 175), width=700, y=30)
    stamp(a, centre=(1190, 90), **SEAL)
    b = ridge(frame(HIDDEN))
    words(b, ("富士山は", "white", 165), ("この裏？", v51.YELLOW, 175), width=700, y=30)
    stamp(b, centre=(1190, 90), **SEAL)
    c = frame(HIDDEN)
    words(c, ("富士見坂", "white", 165), ("富士なし？", v51.YELLOW, 165), width=820, y=30)
    stamp(c, centre=(1190, 90), **SEAL)
    return (("1-half", a), ("2-behind", b), ("3-none", c))


# ---- 新幹線の遠回り ---------------------------------------------------------
def shinkansen():
    (C,) = load("shinkansen-detours", "common")

    def ground(name, cam):
        """陸を緑、海を青に塗る。陸の形は駅の回の海岸線を使う。"""
        (F,) = load("farthest-from-station", "common")
        g, m = Image.fromarray(C.shot(name, cam)), Image.new("L", (1920, 1080))
        for r in F.polys("land")[0]:
            q = C.xy(cam, r)
            if q.max(0).min() > 0 and q[:, 0].min() < 1920 and q[:, 1].min() < 1080 and np.ptp(q, axis=0).sum() > 3:
                ImageDraw.Draw(m).polygon([tuple(p) for p in q.tolist()], fill=255)
        return np.array(Image.composite(tint(g, (24, 74, 52), (196, 226, 150)), sea(g.size), m))

    def track(a, p, w, col=RED):
        C.line(a, p, DARK, w + 20, halo=False)
        C.line(a, p, col, w, halo=False)

    st = ("東海道", "名古屋", "京都")
    cam = C.fit(135.68, 34.92, 136.95, 35.46, (700, 330, 1840, 980))
    a = ground("tokai", cam)  # nagoya の下絵は左端が足りない
    p, e = C.xy(cam, C.between(*st)), C.xy(cam, C.chord(*st))
    C.line(a, e, WHITE, 20, dash=(46, 32), halo=False)
    track(a, p, 46)
    for q in (e[0], e[-1]):
        C.dot(a, *q, 36, WHITE)
    one = words(done(Image.fromarray(a)), ("なぜ北へ", "white", 175), ("曲がる？", v51.YELLOW, 185), width=720, y=30)
    for q, s in ((e[0], "名古屋"), (e[-1], "京都")):
        v51.label(one, min(q[0] / 1.5, 1130), q[1] / 1.5 + 78, s, 84)
    stamp(one, centre=(100, 625), **SEAL)

    cam = C.fit(129.6, 31.0, 141.8, 42.0, (800, 10, 1900, 1070))
    a = ground("japan", cam)
    for n in C.ENDS:
        track(a, C.xy(cam, C.between(n, *C.ENDS[n])), 24)
    two = words(done(Image.fromarray(a)), ("遠回り", "white", 190), ("1位は？", v51.YELLOW, 200), width=700, y=40)
    stamp(two, centre=(1190, 635), **SEAL)

    cam = C.fit(135.2, 33.9, 140.1, 36.4, (640, 200, 1900, 1040))
    a = ground("japan", cam)  # tokai の下絵は左端が足りない
    p, e = C.xy(cam, C.between("東海道")), C.xy(cam, C.chord("東海道"))
    C.line(a, e, WHITE, 20, dash=(46, 32), halo=False)
    track(a, p, 40)
    for q in (e[0], e[-1]):
        C.dot(a, *q, 32, WHITE)
    three = words(done(Image.fromarray(a)), ("なぜ", "white", 200), ("遠回り？", v51.YELLOW, 185), width=700, y=40)
    stamp(three, centre=(100, 625), **SEAL)
    return (("1-north", one), ("2-first", two), ("3-detour", three))


def render(root, which):
    for key in which:
        out = root / SLUGS[key] / "thumbnails/v6"
        out.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGB", (1152, 216))
        for i, (name, im) in enumerate(globals()[key]()):
            im.save(out / f"{name}.jpg", quality=94, subsampling=0)
            sheet.paste(im.resize((384, 216), Image.Resampling.LANCZOS), (384 * i, 0))
        sheet.save(out / "preview.png")
        print(key, flush=True)


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release", sys.argv[1:] or tuple(SLUGS))
