"""Opening candidate 1 (正午に太陽が消える): the winter-solstice sun crossing the skyline at the best spot by Shibuya,
then by Ueno, then both with their hours, then the Yamanote loop. 1920x1080, 30 fps, narrated with VOICEVOX.

    uv run --no-project --with numpy --with shapely --with pyproj --with matplotlib --with pillow python render_opening1.py

Reads ../trial/out/open_sky/<station>/skylines.npz and picks.json (written by trial/open_sky.py). Needs a VOICEVOX
engine (VOICEVOX_URL, default http://127.0.0.1:50021) and ffmpeg. Writes candidates/opening1.mp4 (H.264 + MP3, so
VS Code can play it); the narration is cached in out/opening1/.
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
TRIAL = HERE.parent / "trial"
sys.path.insert(0, str(TRIAL))
from thumbs import stations  # noqa: E402

OUT = HERE / "out" / "opening1"
MP4 = HERE / "candidates" / "opening1.mp4"
W, H, FPS = 1920, 1080, 30
VOICE, SPEED = 52, 0.95                       # 雀松朱司 (VOICEVOX), as in the Hakone video
VOICEVOX = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
GAP = 0.5                                     # seconds of quiet after each line
BG, SKY, BLD, SUN, HID = "#0e1630", "#5fb0ff", "#111111", "#ffd84a", "#9a9a9a"
CREDIT = "3D 点群: 東京都デジタルツイン実現プロジェクト (2024)、駅: 国土数値情報 鉄道データ (国土交通省) を加工、VOICEVOX:雀松朱司"
plt.rcParams["font.family"] = "Noto Sans CJK JP"

LINES = [
    "冬至の日、渋谷駅前で一番日の当たる場所に立っても、お昼の12時すぎには、太陽がビルに隠れてしまいます。",
    "ところが、上野駅前の日だまりでは、夕方の3時すぎまで日が当たります。",
    "同じ山手線の駅前なのに、冬の日照は、倍近くちがいます。",
    "では、山手線の30駅で、駅前の日だまりが一番長いのは、どの駅でしょうか。",
]
SPEECH = {"12時": "じゅうにじ", "3時": "さんじ", "30駅": "さんじゅうえき"}


def say(text: str, path: Path) -> float:
    """Synthesize one line (cached) and return its length in seconds."""
    if not path.exists():
        spoken = text
        for k, v in SPEECH.items():
            spoken = spoken.replace(k, v)
        q = urllib.parse.urlencode({"text": spoken, "speaker": VOICE})
        query = json.loads(urllib.request.urlopen(urllib.request.Request(f"{VOICEVOX}/audio_query?{q}", method="POST")).read())
        query["speedScale"] = SPEED
        req = urllib.request.Request(f"{VOICEVOX}/synthesis?speaker={VOICE}", data=json.dumps(query).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        path.write_bytes(urllib.request.urlopen(req).read())
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def skyline(name):
    z = np.load(TRIAL / "out" / "open_sky" / name / "skylines.npz")
    hours = json.loads((TRIAL / "out" / "open_sky" / name / "picks.json").read_text())[0]["winter_sun_h_pointcloud"]
    return np.nan_to_num(z["skyline"][0]), z["sun_az"], z["sun_el"], hours


def sun_at(az, el, t):
    """The sun's azimuth and elevation at t hours (8 to 16), between the 10-minute samples."""
    ts = 8 + np.arange(len(az)) * 10 / 60
    return float(np.interp(t, ts, np.unwrap(np.radians(az)) * 180 / np.pi) % 360), float(np.interp(t, ts, el))


def lit(sky, az, el):
    return el > 0 and el > sky[int(np.floor(az % 360 / (360 / len(sky)))) % len(sky)]


def outline(t, size):
    t.set_path_effects([pe.withStroke(linewidth=size / 6, foreground="black")])
    return t


def panorama(ax, sky, az, el, t, lo=90, hi=270, top=62):
    """South-facing skyline from lo to hi degrees, the sun's path so far as dots, the sun now as a disc."""
    deg = (np.arange(len(sky)) + 0.5) * 360 / len(sky)
    m = (deg >= lo) & (deg <= hi)
    ax.axhspan(0, 90, color=SKY, zorder=0)
    ax.fill_between(deg[m], 0, sky[m], color=BLD, step="mid", zorder=3)
    ts = 8 + np.arange(len(az)) * 10 / 60
    past = ts <= t
    on = np.array([lit(sky, a, e) for a, e in zip(az, el)])
    ax.scatter(az[past & on], el[past & on], s=70, color=SUN, edgecolor="white", lw=0.8, zorder=2)
    ax.scatter(az[past & ~on], el[past & ~on], s=40, color=HID, alpha=0.7, zorder=4)
    a, e = sun_at(az, el, t)
    if lit(sky, a, e):
        ax.scatter([a], [e], s=2600, color=SUN, alpha=0.35, lw=0, zorder=2)
        ax.scatter([a], [e], s=900, color=SUN, edgecolor="white", lw=2, zorder=2)
    else:
        ax.scatter([a], [e], s=900, facecolor="none", edgecolor=HID, lw=3, linestyle="--", zorder=4)   # behind the buildings
    ax.set_xlim(lo, hi); ax.set_ylim(0, top); ax.axis("off")


def clock(fig, t, x=0.95, y=0.86, size=64):
    hh, mm = int(t), int(round((t % 1) * 60 / 10) * 10) % 60
    outline(fig.text(x, y, f"{hh}:{mm:02d}", color="white", fontsize=size, weight="black", ha="right", va="center"), size)


def wrap(text, width=30):
    if len(text) <= width:
        return text
    cuts = [i + 1 for i, c in enumerate(text) if c == "、"]
    k = min(cuts, key=lambda i: abs(i - len(text) / 2)) if cuts else len(text) // 2
    return text[:k] + "\n" + text[k:]


def caption(fig, text):
    t = fig.text(0.5, 0.09, wrap(text), color="white", fontsize=34, weight="bold", ha="center", va="center", linespacing=1.3)
    outline(t, 34)


def credit(fig):
    fig.text(0.5, 0.012, CREDIT, color="#9aa6c8", fontsize=14, ha="center", va="bottom")


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def scene_one(fig, name, label, colour, u, at, line):
    """One station's panorama; the clock runs 8:00 to 16:00, reaching hide_t at fraction `at` of the scene."""
    sky, az, el, hours = skyline(name)
    on = np.array([lit(sky, a, e) for a, e in zip(az, el)])
    ts = 8 + np.arange(len(az)) * 10 / 60
    last = ts[np.nonzero(on)[0][-1]] + 10 / 60          # when the sun goes behind for good
    t = float(np.interp(u, [0, at, 1], [8, last, 16]))
    ax = fig.add_axes([0.03, 0.21, 0.94, 0.58])
    panorama(ax, sky, az, el, t)
    outline(fig.text(0.05, 0.86, label, color=colour, fontsize=60, weight="black", va="center"), 60)
    clock(fig, t)
    fig.text(0.03, 0.195, "東", color="white", fontsize=28, weight="bold", va="top")
    fig.text(0.5, 0.195, "南", color="white", fontsize=28, weight="bold", va="top", ha="center")
    fig.text(0.97, 0.195, "西", color="white", fontsize=28, weight="bold", va="top", ha="right")
    if t >= last - 1e-6 and not lit(sky, *sun_at(az, el, t)):
        h, m = int(last), int(round((last % 1) * 60))
        outline(fig.text(0.5, 0.72, f"{h}:{m:02d} ビルに隠れる", color=HID if u > at + 0.08 else "white",
                         fontsize=48, weight="black", ha="center", va="center"), 48)
    caption(fig, line)


def scene_both(fig, u, line):
    for k, (name, label, colour) in enumerate([("渋谷", "渋谷駅前", "#8fb4ff"), ("ueno", "上野駅前", SUN)]):
        sky, az, el, hours = skyline(name)
        ax = fig.add_axes([0.03, 0.55 - k * 0.36, 0.94, 0.28])
        panorama(ax, sky, az, el, 16)
        outline(fig.text(0.05, 0.80 - k * 0.37, label, color=colour, fontsize=44, weight="black", va="center"), 44)
        v = hours * ease(u / 0.5)
        outline(fig.text(0.95, 0.80 - k * 0.37, f"{v:.1f} 時間", color="white", fontsize=56, weight="black",
                         ha="right", va="center"), 56)
    caption(fig, line)


def scene_ring(fig, u, line, rows):
    ax = fig.add_axes([0.05, 0.13, 0.55, 0.85]); ax.set_facecolor(BG)
    lon = np.array([r["lon"] for r in rows]); lat = np.array([r["lat"] for r in rows])
    x, y = lon * np.cos(np.radians(35.7)), lat
    ax.plot(np.r_[x, x[0]], np.r_[y, y[0]], color="#9acd32", lw=12, alpha=0.5, solid_capstyle="round", zorder=1)
    n = int(np.clip(u / 0.6, 0, 1) * len(rows) + 0.999)
    for i, (r, xi, yi) in enumerate(zip(rows, x, y)):
        on = i < n
        ax.scatter(xi, yi, s=360 if on else 160, color="white" if on else "#3a4266", edgecolor="white" if on else "#3a4266",
                   lw=2, zorder=3)
        if on:
            ux, uy = xi - x.mean(), yi - y.mean()
            d = np.hypot(ux, uy)
            ax.text(xi + ux / d * 0.0035, yi + uy / d * 0.0035, r["name"], ha="left" if ux > 0 else "right",
                    va="center", fontsize=16, weight="bold", color="white", zorder=4)
    ax.set_aspect("equal"); ax.axis("off"); ax.margins(0.22)
    outline(fig.text(0.60, 0.62, "山手線 30 駅", color="white", fontsize=64, weight="black", va="center"), 72)
    outline(fig.text(0.60, 0.45, "日だまり 1 位は？", color=SUN, fontsize=64, weight="black", va="center"), 64)
    fig.text(0.97, 0.93, f"{n}/30", color="white", fontsize=36, weight="bold", ha="right", va="center")
    caption(fig, line)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lens = [say(s, OUT / f"line{i}.wav") for i, s in enumerate(LINES)]
    durs = [l + GAP for l in lens]
    # the words "12時" and "3時すぎ" fall about two-thirds and four-fifths of the way through their lines
    scenes = [lambda f, u: scene_one(f, "渋谷", "渋谷駅前の 1 位", "#8fb4ff", u, 0.62, LINES[0]),
              lambda f, u: scene_one(f, "ueno", "上野駅前の 1 位", SUN, u, 0.78, LINES[1]),
              lambda f, u: scene_both(f, u, LINES[2]),
              None]
    rows = stations()
    scenes[3] = lambda f, u: scene_ring(f, u, LINES[3], rows)
    total = sum(durs)
    print(f"lines {[round(l, 2) for l in lens]} s, total {total:.1f} s", flush=True)
    # narration: each line followed by GAP seconds of quiet
    pcm = b""
    for i in range(len(LINES)):
        with wave.open(str(OUT / f"line{i}.wav")) as w:
            rate, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            pcm += w.readframes(w.getnframes()) + b"\0" * int(GAP * rate) * ch * sw
    with wave.open(str(OUT / "narration.wav"), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(rate); w.writeframes(pcm)
    MP4.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(OUT / "narration.wav"), "-c:v", "libx264", "-pix_fmt",
                           "yuv420p", "-r", str(FPS), "-c:a", "libmp3lame", "-b:a", "192k", "-shortest", str(MP4)],
                          stdin=subprocess.PIPE)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
    for k, (scene, d) in enumerate(zip(scenes, durs)):
        n = int(round(d * FPS))
        for i in range(n):
            fig.clf(); fig.set_facecolor(BG)
            scene(fig, i / max(n - 1, 1))
            credit(fig)
            fig.canvas.draw()
            ff.stdin.write(fig.canvas.buffer_rgba().tobytes())
        print(f"scene {k + 1}: {n} frames", flush=True)
    ff.stdin.close()
    ff.wait()
    print(MP4, flush=True)
    return ff.returncode


if __name__ == "__main__":
    sys.exit(main())
