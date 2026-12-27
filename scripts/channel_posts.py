"""YouTube の「投稿」(チャンネルのお知らせ) に付ける、正方形の画像を作る。

フィードでは 1:1 で出る (https://support.google.com/youtube/answer/7124474)。クイズの画像は、問いではなく回答に付く。
文面は projects/_release/_posts/<日>/post.md にある。
見どころ紹介の札は、本編の場面 1 つと問い 1 つ。問いと場面の時刻は projects/_release/_posts/highlights.json にある。
使い方: python3 scripts/channel_posts.py [quiz|straight|highlights ...]
"""

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from v5_dec26_29 import load
from v6_dec28 import sea, words
from v6_jan03 import tint
from v6_yearend import DARK, RED, WHITE, along, vivid

OUT = v51.ROOT / "projects/_release/_posts"
SIDE = 1080
QUIZ = {"1-tokaido": "東海道", "2-sanyo": "山陽", "3-hokuriku": "北陸", "4-joetsu": "上越"}


def square(im, left):
    return im.crop((left, 0, left + SIDE, SIDE))


def quiz():
    """新幹線ごとに、線路 (赤) と、端の駅をまっすぐ結んだ点線 (白)。縮尺は線ごとにちがう。"""
    (C,), (F,) = load("shinkansen-detours", "common"), load("farthest-from-station", "common")
    left = (1920 - SIDE) // 2
    for name, line in QUIZ.items():
        p, e = C.between(line), C.chord(line)
        (w, s), (e1, n) = p.min(0), p.max(0)
        cam = C.fit(w, s, e1, n, (left + 130, 130, left + SIDE - 130, SIDE - 130))
        g, m = Image.fromarray(C.shot("japan", cam)), Image.new("L", (1920, 1080))
        for r in F.polys("land")[0]:
            q = C.xy(cam, r)
            if q.max(0).min() > 0 and q[:, 0].min() < 1920 and q[:, 1].min() < 1080 and np.ptp(q, axis=0).sum() > 3:
                ImageDraw.Draw(m).polygon([tuple(v) for v in q.tolist()], fill=255)
        m = m.filter(ImageFilter.MedianFilter(9))  # 市町村の境のすき間を埋める
        a = np.array(Image.composite(tint(g, (24, 74, 52), (196, 226, 150)), sea(g.size), m))
        q = C.xy(cam, e)
        C.line(a, q, WHITE, 16, dash=(38, 28), halo=False)
        C.line(a, C.xy(cam, p), DARK, 52, halo=False)
        C.line(a, C.xy(cam, p), RED, 34, halo=False)
        for v in q:
            C.dot(a, *v, 30, WHITE)
        yield name, square(Image.fromarray(a), left)


def straight():
    """国道12号の直線を、地面の近くから見た画。"""
    (C,) = load("straightest-road", "common")
    p = C.DATA()["chords"]["r12"]
    im = square(vivid(along(p["a"], p["b"], 150, 420, 1150, 1330, 26).convert("RGB")), 790)
    yield "straight", words(im, ("この道は", "white", 150), ("なぜ直線？", v51.YELLOW, 175), width=1000, y=40)


BG, MINT = (22, 22, 29), (96, 240, 196)


def frame(video, t, y=105):
    """本編の場面。上の章の題と、下の字幕と出典の帯は切り落とす (出典は投稿の文に書く)。"""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "f.png"
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", f], check=True, stdin=subprocess.DEVNULL)
        return Image.open(f).convert("RGB").crop((0, y, 1920, 915)).resize((SIDE, (915 - y) * SIDE // 1920), Image.Resampling.LANCZOS)


def fit(s, width, size):
    """幅に収まる字の大きさ (サムネイルの下限 150px は、投稿の札には当てはめない)。"""
    return min(size, int(size * width / ImageFont.truetype(v51.SANS, size).getlength(s)))


def card(video, t, top, lines, foot, y=105):
    im = Image.new("RGB", (SIDE, SIDE), BG)
    d = ImageDraw.Draw(im)
    size = min(fit(s, 980, 118) for s in lines)
    if size < 84:
        raise ValueError(f"字が小さい: {size} {lines}")

    def put(y, s, col, z):
        d.text((SIDE / 2, y), s, col, ImageFont.truetype(v51.SANS, z), anchor="mm")

    put(88, top, MINT, 56)
    for i, s in enumerate(lines):
        put(215 + 145 * i, s, ("white", v51.YELLOW)[i], size)
    im.paste(frame(video, t, y), (0, 455))
    put(995, foot, "white", fit(foot, 1000, 52))
    return im


def highlights():
    """長尺ごとに、表紙 1 枚と見どころ 3 枚。"""
    jobs = []
    for slug, v in json.loads((OUT / "highlights.json").read_text(encoding="utf-8")).items():
        out = OUT / "highlights" / slug
        out.mkdir(parents=True, exist_ok=True)
        for i, (t, *lines) in enumerate(v["cards"]):
            top, foot = (v["label"], "見どころを3つ紹介 →") if i == 0 else (f"見どころ {i}", f"動画の {v['at'][i - 1]} から")
            jobs.append((out / f"{i}.jpg", (v51.ROOT / "projects/_release" / v["folder"] / "video.mp4", t, top, lines, foot, v.get("y", 105))))

    def run(job):
        card(*job[1]).save(job[0], quality=94, subsampling=0)

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(run, jobs))
    print(len(jobs), "枚")


DAYS = {"quiz": "2026-12-28", "straight": "2026-12-29"}

if __name__ == "__main__":
    for key in sys.argv[1:] or (*DAYS, "highlights"):
        if key == "highlights":
            highlights()
            continue
        out = OUT / DAYS[key]
        out.mkdir(parents=True, exist_ok=True)
        for name, im in globals()[key]():
            assert im.size == (SIDE, SIDE), im.size
            im.save(out / f"{name}.jpg", quality=94, subsampling=0)
            print(out / f"{name}.jpg", flush=True)
