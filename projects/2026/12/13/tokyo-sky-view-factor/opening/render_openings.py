"""Opening candidates 1 to 4 (candidates/README.md), drawn only from what trial/open_sky.py computed. 1920x1080,
30 fps, narrated with VOICEVOX.

    uv run --no-project --with numpy --with shapely --with pyproj --with matplotlib --with pillow python render_openings.py <1-4 or 4-1> ...

1 正午に太陽が消える: the winter-solstice sun crossing the skyline at the best spot by Shibuya, then by Ueno.
2 空が閉じていく: the same spots looking straight up (fisheyes).
3 30 個の穴を埋める: the Yamanote loop, the computed stations filled in one by one.
4 地図に日だまりが浮かぶ: the walkways around Ueno lit and shaded through the day, then the best spot pinned.

Reads ../trial/out/open_sky/<station>/skylines.npz, sunlit.npz, eyes.csv, picks.json and osm_*.json. Needs a VOICEVOX
engine (VOICEVOX_URL, default http://127.0.0.1:50021) and ffmpeg. Writes candidates/opening<N>.mp4 (H.264 + MP3, so
VS Code can play it); the narration is cached in out/opening<N>/.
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
from PIL import Image

HERE = Path(__file__).resolve().parent
TRIAL = HERE.parent / "trial"
sys.path.insert(0, str(TRIAL))
from sun_palette import hcol  # noqa: E402
from thumbs import stations  # noqa: E402

W, H, FPS = 1920, 1080, 30
VOICE, SPEED = 52, 0.95                       # 雀松朱司 (VOICEVOX), as in the Hakone video
VOICEVOX = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
GAP = 0.5                                     # seconds of quiet after each line
BG, SKY, BLD, SUN, HID = "#16161d", "#5fb0ff", "#111111", "#ffee54", "#9a9a9a"
SHADE = "#2b3d8f"          # behind the buildings: the navy of opening 4's shaded walkways, one colour one meaning
CREDIT = "3D 点群: 東京都デジタルツイン実現プロジェクト (2024)、駅: 国土数値情報 鉄道データ (国土交通省) を加工、VOICEVOX:雀松朱司"
plt.rcParams["font.family"] = "Noto Sans CJK JP"

# Only what VOICEVOX 0.26 misreads; it reads 3.8時間, 12時 and 10分 right on its own, and hiragana spellings
# make it worse (いちばんひのあたる came out as イチツガイノ). Check new lines with audio_query's kana.
SPEECH = {"一番日の当たる": "一番、日の当たる",  # else イチバンビノ
          "日照": "ニッショウ",  # else ヒデリ
          # found by ../body/kana_check.py on 2026-12-13 (the owner heard the first two)
          "何時間日が": "何時間、日が",        # else ナンジカンビガ
          "新南改札": "シンミナミ改札",        # else シンナン
          "駒込": "コマゴメ",                  # else コマゴミ
          "日影": "ニチエイ",                  # the law's word; else ヒカゲ
          "3.7時間": "3.7じかん", "7.7時間": "7.7じかん",   # else テンシチジカン
          "開け具合": "ひらけ具合", "低く開けて": "低くひらけて",   # else アケ
          "1駅ずつ": "ひと駅ずつ",            # else イチエキ
          "パンダ橋": "パンダばし"}            # else パンダキョオ


def spoken(text: str) -> str:
    """Spell out the words VOICEVOX misreads; longer keys first, so 8時 never eats into 3.8時間."""
    for k in sorted(SPEECH, key=len, reverse=True):
        text = text.replace(k, SPEECH[k])
    return text


def say(text: str, path: Path) -> float:
    # the cache is keyed by the file name; a line whose text changed must be deleted first (main does it)
    """Synthesize one line (cached) and return its length in seconds."""
    if not path.exists():
        q = urllib.parse.urlencode({"text": spoken(text), "speaker": VOICE})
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


_VIEWS = {}


PLATEAU = "3D 都市モデル: PLATEAU (国土交通省) を加工"
OSM = "地図: © OpenStreetMap contributors"
DRAWN = set()                  # sources drawn in the current frame beyond CREDIT; credit() appends them


def view(name):
    """The composed panorama (trial/compose_panorama.py: PLATEAU++ walls, point cloud where it has none, sky above
    the skyline the hours came from), or None where it was not made."""
    if name not in _VIEWS:
        f = TRIAL / "out" / "open_sky" / name / "panorama_composed.png"
        _VIEWS[name] = np.asarray(Image.open(f)) if f.exists() else None
    return _VIEWS[name]


def panorama(ax, sky, az, el, t, lo=90, hi=270, top=62, name=None):
    """South-facing skyline from lo to hi degrees, the sun's path so far as dots, the sun now as a disc. With the
    station's composed panorama the buildings are drawn as seen; otherwise as a flat silhouette."""
    deg = (np.arange(len(sky)) + 0.5) * 360 / len(sky)
    m = (deg >= lo) & (deg <= hi)
    ax.axhspan(0, 90, color=SKY, zorder=0)
    v = view(name) if name else None
    if v is not None:
        DRAWN.add(PLATEAU)             # the composed panorama's walls are PLATEAU++: the credit bar must say so
        ax.imshow(v, extent=(90, 270, 0, 62), aspect="auto", interpolation="bilinear", zorder=3)
    else:
        ax.fill_between(deg[m], 0, sky[m], color=BLD, step="mid", zorder=3)
    ts = 8 + np.arange(len(az)) * 10 / 60
    past = ts <= t
    on = np.array([lit(sky, a, e) for a, e in zip(az, el)])
    ax.scatter(az[past & on], el[past & on], s=70, color=SUN, edgecolor="white", lw=0.8, zorder=2)
    ax.scatter(az[past & ~on], el[past & ~on], s=60, color=SHADE, edgecolor="white", lw=1.2, zorder=4)
    a, e = sun_at(az, el, t)
    if lit(sky, a, e):
        ax.scatter([a], [e], s=2600, color=SUN, alpha=0.35, lw=0, zorder=2)
        ax.scatter([a], [e], s=900, color=SUN, edgecolor="white", lw=2, zorder=2)
    else:
        ax.scatter([a], [e], s=900, facecolor=SHADE, edgecolor="white", lw=3, linestyle="--", alpha=0.85, zorder=4)   # behind the buildings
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


def credit(fig, extra=None):
    """The credit bar; a scene that shows more sources returns them (a string) and they are appended, as are the
    sources the frame's drawing parts noted in DRAWN (PLATEAU for a composed panorama, OpenStreetMap for a map)."""
    more = [x for x in sorted(DRAWN) if x not in CREDIT and not (extra and "PLATEAU" in extra and "PLATEAU" in x)]
    if extra:
        more.append(extra)
    DRAWN.clear()
    t = fig.text(0.5, 0.012, "、".join([CREDIT, *more]), color="#9aa6c8", fontsize=14, ha="center", va="bottom")
    w = t.get_window_extent(renderer=fig.canvas.get_renderer()).width
    if w > W - 40:                 # longer than the frame: shrink rather than run off both edges
        t.set_fontsize(14 * (W - 40) / w)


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
    panorama(ax, sky, az, el, t, name=name)
    outline(fig.text(0.05, 0.86, label, color=colour, fontsize=60, weight="black", va="center"), 60)
    clock(fig, t)
    fig.text(0.03, 0.195, "東", color="white", fontsize=28, weight="bold", va="top")
    fig.text(0.5, 0.195, "南", color="white", fontsize=28, weight="bold", va="top", ha="center")
    fig.text(0.97, 0.195, "西", color="white", fontsize=28, weight="bold", va="top", ha="right")
    if t >= last - 1e-6 and not lit(sky, *sun_at(az, el, t)):
        h, m = int(last), int(round((last % 1) * 60))
        outline(fig.text(0.5, 0.72, f"{h}:{m:02d} ビルに隠れる", color="#8fa3ff" if u > at + 0.08 else "white",
                         fontsize=48, weight="black", ha="center", va="center"), 48)
    caption(fig, line)


def scene_both(fig, u, line):
    for k, (name, label, colour) in enumerate([("渋谷", "渋谷駅前", "#8fb4ff"), ("ueno", "上野駅前", SUN)]):
        sky, az, el, hours = skyline(name)
        ax = fig.add_axes([0.03, 0.55 - k * 0.36, 0.94, 0.28])
        panorama(ax, sky, az, el, 16, name=name)
        outline(fig.text(0.05, 0.80 - k * 0.37, label, color=colour, fontsize=44, weight="black", va="center"), 44)
        v = hours * ease(u / 0.5)
        outline(fig.text(0.95, 0.80 - k * 0.37, f"{v:.1f} 時間", color="white", fontsize=56, weight="black",
                         ha="right", va="center"), 56)
    caption(fig, line)


def scene_ring(fig, u, line, rows, filled=(), headline=("山手線 30 駅", "日だまり 1 位は？"), light=True, hidden=(),
               inward=()):
    """The loop. With light, the names come on one by one; `filled` stations (names) get their hours' colour and value,
    `hidden` ones a gold "?" (the top that the video keeps for the end). The corner counts the filled ones. `inward`
    names are written under their circle, inside the loop (巣鴨 would sit under 駒込's circle)."""
    ax = fig.add_axes([0.05, 0.13, 0.55, 0.85]); ax.set_facecolor(BG)
    lon = np.array([r["lon"] for r in rows]); lat = np.array([r["lat"] for r in rows])
    x, y = lon * np.cos(np.radians(35.7)), lat
    ax.plot(np.r_[x, x[0]], np.r_[y, y[0]], color="#9acd32", lw=12, alpha=0.5, solid_capstyle="round", zorder=1)
    n = int(np.clip(u / 0.6, 0, 1) * len(rows) + 0.999) if light else len(rows)
    for i, (r, xi, yi) in enumerate(zip(rows, x, y)):
        on = i < n
        full = r["name"] in filled
        if r["name"] in hidden:
            ax.scatter(xi, yi, s=900, color=BG, edgecolor=SUN, lw=4, zorder=3)
            ax.text(xi, yi, "?", ha="center", va="center", fontsize=22, weight="black", color=SUN, zorder=5)
        col = hcol(r["hours"]) if full else ("white" if on else "#4b4b52")
        if r["name"] not in hidden:
            ax.scatter(xi, yi, s=900 if full else (360 if on else 160), color=col, edgecolor="white" if on else "#4b4b52",
                       lw=3 if full else 2, zorder=3)
        if full:
            ax.text(xi, yi, f"{r['hours']:.1f}", ha="center", va="center", fontsize=13, weight="black",
                    color="black" if r["hours"] > 5 else "white", zorder=5)
        if on:
            ux, uy = xi - x.mean(), yi - y.mean()
            d = np.hypot(ux, uy)
            if r["name"] in inward:      # straight towards the middle of the loop, under the circle
                ax.text(xi, yi - 0.0045, r["name"], ha="center", va="top", fontsize=16, weight="bold", color="white",
                        zorder=4)
            else:
                ax.text(xi + ux / d * 0.0035, yi + uy / d * 0.0035, r["name"], ha="left" if ux > 0 else "right",
                        va="center", fontsize=16, weight="bold", color="white", zorder=4)
    ax.set_aspect("equal"); ax.axis("off"); ax.margins(0.22)
    outline(fig.text(0.60, 0.62, headline[0], color="white", fontsize=64, weight="black", va="center"), 72)
    outline(fig.text(0.60, 0.45, headline[1], color=SUN, fontsize=64, weight="black", va="center"), 64)
    count = len(filled) if filled or hidden else n
    fig.text(0.97, 0.93, f"{count}/30", color="white", fontsize=36, weight="bold", ha="right", va="center")
    caption(fig, line)


def fisheye(ax, sky, az, el, t, grow=1.0):
    """Looking straight up, north at the top and east on the left (as seen from below). The buildings rise from the
    horizon to their height as grow goes 0 to 1; the sun's path so far, lit or behind the buildings."""
    th = np.radians((np.arange(len(sky)) + 0.5) * 360 / len(sky))
    s_ = sky * grow
    ax.set_theta_zero_location("N"); ax.set_theta_direction(1)
    ax.set_ylim(0, 90); ax.axis("off")
    full = np.linspace(0, 2 * np.pi, 361)
    ax.fill_between(full, 0, 90, color=SKY, zorder=1)
    ax.fill_between(np.r_[th, th[0]], 90 - np.r_[s_, s_[0]], 90, color=BLD, zorder=2)
    if t is not None:
        ts = 8 + np.arange(len(az)) * 10 / 60
        past = ts <= t
        on = np.array([lit(sky, a, e) for a, e in zip(az, el)])
        ax.scatter(np.radians(az[past & on]), 90 - el[past & on], s=60, color=SUN, edgecolor="white", lw=0.8, zorder=3)
        ax.scatter(np.radians(az[past & ~on]), 90 - el[past & ~on], s=35, color=HID, alpha=0.8, zorder=3)
        a, e = sun_at(az, el, t)
        if e > 0:
            if lit(sky, a, e):
                ax.scatter([np.radians(a)], [90 - e], s=1400, color=SUN, edgecolor="white", lw=2, zorder=4)
            else:
                ax.scatter([np.radians(a)], [90 - e], s=1400, facecolor="none", edgecolor=HID, lw=3, linestyle="--", zorder=4)
    for lab, ang in (("北", 0), ("東", 90), ("南", 180), ("西", 270)):
        ax.text(np.radians(ang), 99, lab, ha="center", va="center", fontsize=26, weight="bold", color="white")


def scene_fish(fig, name, label, colour, u, line, grow=None, run=True, hours=False):
    sky, az, el, h = skyline(name)
    ax = fig.add_axes([0.27, 0.17, 0.46, 0.70], projection="polar")
    g = ease(u / 0.6) if grow else 1.0
    t = float(np.interp(u, [0, 1], [8, 16])) if run else None
    fisheye(ax, sky, az, el, t, g)
    outline(fig.text(0.05, 0.86, label, color=colour, fontsize=56, weight="black", va="center"), 56)
    if run:
        clock(fig, t)
    if hours:
        outline(fig.text(0.95, 0.55, f"{h * ease(u / 0.8):.1f} 時間", color="white", fontsize=64, weight="black",
                         ha="right", va="center"), 64)
    caption(fig, line)


def scene_fish_pair(fig, u, line):
    for k, (name, label, colour) in enumerate([("ueno", "上野駅前", SUN), ("渋谷", "渋谷駅前", "#8fb4ff")]):
        sky, az, el, h = skyline(name)
        ax = fig.add_axes([0.06 + k * 0.5, 0.20, 0.38, 0.60], projection="polar")
        fisheye(ax, sky, az, el, 16)
        outline(fig.text(0.25 + k * 0.5, 0.88, f"{label} {h:.1f} 時間", color=colour, fontsize=48, weight="black",
                         ha="center", va="center"), 48)
    caption(fig, line)


def station_origin(key, label):
    """The local frame open_sky.py used: stations.json's node, else the N02 polygon's centroid (7 decimals)."""
    st = json.loads((TRIAL / "stations.json").read_text())
    if key in st:
        return st[key]["lon"], st[key]["lat"]
    from shapely.geometry import shape
    f = next(f for f in json.loads((TRIAL / "stations_n02.geojson").read_text())["features"]
             if f["properties"]["name"] == label)
    c = shape(f["geometry"]).centroid
    return round(c.x, 7), round(c.y, 7)


class StationMap:
    """The walkways around a station: OSM drawn once as a background, the eyes coloured each frame."""

    def __init__(self, key="ueno", label="上野", rect=(0.30, 0.15, 0.68, 0.83)):
        d = TRIAL / "out" / "open_sky" / key
        import csv
        rows = list(csv.DictReader(open(d / "eyes.csv")))
        z = np.load(d / "sunlit.npz")
        self.xy = np.array([[float(rows[i]["east"]), float(rows[i]["north"])] for i in z["rows"]])
        self.lit = z["lit"]
        self.hours = self.lit.sum(1) / 6
        self.pick = json.loads((d / "picks.json").read_text())[0]
        self.rect = rect
        sys.path.insert(0, str(TRIAL))
        from open_sky import station_polygon, tr
        origin = station_origin(key, label)
        pad = 30
        self.lim = (self.xy[:, 0].min() - pad, self.xy[:, 0].max() + pad, self.xy[:, 1].min() - pad, self.xy[:, 1].max() + pad)
        bg = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
        ax = bg.add_axes(rect); ax.set_facecolor("#16161d")
        osm = max(d.glob("osm_*.json"), key=lambda f: f.stat().st_size)
        for w in json.loads(osm.read_text())["elements"]:
            g = w.get("geometry")
            if w["type"] != "way" or not g:
                continue
            q = tr.to_enu([p["lon"] for p in g], [p["lat"] for p in g], origin)[:, :2]
            t = w.get("tags", {})
            if "building" in t:
                ax.fill(q[:, 0], q[:, 1], color="#36363d", lw=0)
            elif "highway" in t:
                ax.plot(q[:, 0], q[:, 1], color="#4c4c53", lw=2 if t["highway"] in ("footway", "path", "pedestrian") else 4)
        poly = station_polygon(label, origin)
        if poly.geom_type == "Polygon":
            xs, ys = poly.exterior.xy
            ax.fill(xs, ys, color="#9acd32", alpha=0.85)
        else:                                            # N02 gives some stations (目白) as a line along the platform
            for g in getattr(poly, "geoms", [poly]):
                xs, ys = g.xy
                ax.plot(xs, ys, color="#9acd32", alpha=0.85, lw=14, solid_capstyle="round")
        ax.text(poly.centroid.x, poly.centroid.y, f"{label}駅", fontsize=26, weight="black", color="white", ha="center", va="center")
        ax.set_xlim(*self.lim[:2]); ax.set_ylim(*self.lim[2:]); ax.set_aspect("equal"); ax.axis("off")
        bg.canvas.draw()
        self.bg = np.asarray(bg.canvas.buffer_rgba()).copy()
        plt.close(bg)

    def axes(self, fig):
        DRAWN.add(OSM)                 # the streets and buildings drawn are OpenStreetMap's (ODbL)
        fig.figimage(self.bg, 0, 0, zorder=-1)            # under the axes, or it hides the eyes
        ax = fig.add_axes(self.rect); ax.patch.set_alpha(0)
        ax.set_xlim(*self.lim[:2]); ax.set_ylim(*self.lim[2:]); ax.set_aspect("equal"); ax.axis("off")
        return ax


def scene_map_day(fig, m, u, line, title=None, stop=None, versus=None):
    """The clock runs 8 to 16 over the line (or to `stop` and holds there), the walkways lit yellow or shaded navy;
    the corner keeps the share of walkway lit now."""
    t = float(np.interp(u, [0, 1], [8, 16 - 1e-6]))
    if stop is not None:
        t = float(np.interp(u, [0, 0.35], [8, stop]))
    k = min(int((t - 8) * 6), m.lit.shape[1] - 1)
    ax = m.axes(fig)
    on = m.lit[:, k]
    ax.scatter(m.xy[~on, 0], m.xy[~on, 1], s=30, color="#2b3d8f", lw=0, zorder=2)
    ax.scatter(m.xy[on, 0], m.xy[on, 1], s=46, color=SUN, lw=0, zorder=3)
    clock(fig, t, x=0.25, y=0.80, size=72)
    if title:
        outline(fig.text(0.03, 0.92, title, color="white", fontsize=48, weight="black", va="center"), 48)
    outline(fig.text(0.03, 0.62, "黄 = 日なた\n紺 = 日陰", color="white", fontsize=30, weight="bold", va="center",
                     linespacing=1.4), 30)
    outline(fig.text(0.03, 0.46, "日なたの歩道", color="white", fontsize=30, weight="bold", va="center"), 30)
    outline(fig.text(0.03, 0.37, f"{on.mean() * 100:.0f}%", color=SUN, fontsize=64, weight="black", va="center"), 64)
    if versus is not None and stop is not None and u > 0.4:    # held at `stop`: the other station at the same time
        vm, vlabel = versus
        share = vm.lit[:, min(int((stop - 8) * 6), vm.lit.shape[1] - 1)].mean()
        outline(fig.text(0.03, 0.28, f"{vlabel}は {share * 100:.0f}%", color="white", fontsize=34, weight="bold",
                         va="center"), 34)
    caption(fig, line)


def scene_map_best(fig, m, u, line):
    ax = m.axes(fig)
    ax.scatter(m.xy[:, 0], m.xy[:, 1], c=[hcol(h) for h in m.hours], s=40, lw=0, zorder=2)
    p = m.pick
    pop = ease((u - 0.35) / 0.15)
    if pop > 0:
        ax.scatter([p["east"]], [p["north"]], s=2600 * pop, marker="v", color="#ff3b3b", edgecolor="white", lw=4, zorder=5)
        outline(fig.text(0.03, 0.70, "冬至の日照", color="white", fontsize=36, weight="bold", va="center"), 36)
        outline(fig.text(0.03, 0.58, f"{p['winter_sun_h_pointcloud']:.1f} 時間", color=SUN, fontsize=72, weight="black",
                         va="center"), 72)
        outline(fig.text(0.03, 0.44, f"{p['gate']}から\n歩いて {p['gate_on_foot_m']} m", color="white", fontsize=36,
                         weight="bold", va="center", linespacing=1.3), 36)
    caption(fig, line)


SIDE_MAP = (0.01, 0.19, 0.42, 0.80)        # the map on the left when a panorama stands beside it
SIDE_PANO = [0.45, 0.42, 0.53, 0.36]


def view_fan(ax, p, r=45):
    """The pick, and a south-facing half disc from it: what the panorama beside the map looks at."""
    from matplotlib.patches import Wedge
    ax.add_patch(Wedge((p["east"], p["north"]), r, 180, 360, color="white", alpha=0.28, lw=0, zorder=4))
    ax.scatter([p["east"]], [p["north"]], s=1400, marker="v", color="#ff3b3b", edgecolor="white", lw=3, zorder=5)


def scene_map_pano(fig, m, name, label, colour, u, line, at=None, best=False):
    """The station's map on the left and its best spot's panorama on the right, on one clock. The clock runs 8 to 16
    (reaching the hide time at fraction `at`, when given). With best, the map shows each walkway's hours and the
    panorama's pick is announced with its hours; otherwise the walkways are lit yellow or shaded navy now."""
    sky, az, el, hours = skyline(name)
    on_sun = np.array([lit(sky, a, e) for a, e in zip(az, el)])
    ts = 8 + np.arange(len(az)) * 10 / 60
    if at is not None:
        last = ts[np.nonzero(on_sun)[0][-1]] + 10 / 60
        t = float(np.interp(u, [0, at, 1], [8, last, 16 - 1e-6]))
    else:
        t = float(np.interp(u, [0, 0.85], [8, 16 - 1e-6]))
    ax = m.axes(fig)
    if best:
        ax.scatter(m.xy[:, 0], m.xy[:, 1], c=[hcol(h) for h in m.hours], s=30, lw=0, zorder=2)
    else:
        k = min(int((t - 8) * 6), m.lit.shape[1] - 1)
        on = m.lit[:, k]
        ax.scatter(m.xy[~on, 0], m.xy[~on, 1], s=22, color="#2b3d8f", lw=0, zorder=2)
        ax.scatter(m.xy[on, 0], m.xy[on, 1], s=34, color=SUN, lw=0, zorder=3)
    view_fan(ax, m.pick)
    pax = fig.add_axes(SIDE_PANO)
    panorama(pax, sky, az, el, t, name=name)
    outline(fig.text(0.45, 0.88, label, color=colour, fontsize=52, weight="black", va="center"), 52)
    clock(fig, t, x=0.98, y=0.88, size=60)
    fig.text(0.45, 0.405, "東", color="white", fontsize=22, weight="bold", va="top")
    fig.text(0.715, 0.405, "南", color="white", fontsize=22, weight="bold", va="top", ha="center")
    fig.text(0.98, 0.405, "西", color="white", fontsize=22, weight="bold", va="top", ha="right")
    p = m.pick
    if best:
        so_far = on_sun[ts <= t].sum() / 6
        outline(fig.text(0.45, 0.27, f"日が当たる {so_far:.1f} 時間", color=SUN, fontsize=52, weight="black",
                         va="center"), 52)
        where = (f"{p['gate']}から歩いて {p['gate_on_foot_m']} m" if p.get("gate")
                 else f"駅から {p['from_station_m']} m")
        outline(fig.text(0.45, 0.20, where, color="white", fontsize=32, weight="bold", va="center"), 32)
    else:
        share = m.lit[:, min(int((t - 8) * 6), m.lit.shape[1] - 1)].mean()
        outline(fig.text(0.45, 0.27, f"日なたの歩道 {share * 100:.0f}%", color=SUN, fontsize=44, weight="black",
                         va="center"), 44)
        if at is not None and t >= last - 1e-6 and not lit(sky, *sun_at(az, el, t)):
            h, mm = int(last), int(round((last % 1) * 60))
            outline(fig.text(0.98, 0.27, f"{h}:{mm:02d} ビルに隠れる", color="#8fa3ff", fontsize=40, weight="black",
                             ha="right", va="center"), 40)
    caption(fig, line)


RING_LINE = "では、山手線の30駅で、駅前の日だまりが一番長いのは、どの駅でしょうか。"
HEAD = ("山手線 30 駅", "冬の日だまり")


def top3(rows):
    return tuple(r["name"] for r in rows if r["rank"] <= 3)


def rest_upto(rows, u):
    """渋谷 and 上野, then the others from the shadiest up as u goes 0 to 0.8, never the top 3."""
    rest = sorted((r for r in rows if r["rank"] > 3 and r["name"] not in ("渋谷", "上野")), key=lambda r: r["hours"])
    k = int(np.clip(u / 0.8, 0, 1) * len(rest) + 0.999)
    return ("渋谷", "上野") + tuple(r["name"] for r in rest[:k])


def candidates(rows):
    """Each candidate: (lines, scene makers). A scene maker takes (fig, u, line)."""

    maps = {}

    def ueno_map():
        return smap("ueno", "上野")

    def smap(key, label):
        if key not in maps:
            maps[key] = StationMap(key, label)
        return maps[key]
    return {
        1: ([
            "冬至の日、渋谷駅前で一番日の当たる場所に立っても、お昼の12時すぎには、太陽がビルに隠れてしまいます。",
            "ところが、上野駅前の日だまりでは、夕方の3時すぎまで日が当たります。",
            "同じ山手線の駅前なのに、冬の日照は、倍近くちがいます。",
            RING_LINE,
        ], [
            # the words "12時" and "3時すぎ" fall about two-thirds and four-fifths of the way through their lines
            lambda f, u, l: scene_one(f, "渋谷", "渋谷駅前の 1 位", "#8fb4ff", u, 0.62, l),
            lambda f, u, l: scene_one(f, "ueno", "上野駅前の 1 位", SUN, u, 0.78, l),
            lambda f, u, l: scene_both(f, u, l),
            lambda f, u, l: scene_ring(f, u, l, rows),
        ]),
        2: ([
            "冬至の日、上野駅前の日だまりで空を見上げると、こんなに広い空が見えます。",
            "ところが、渋谷駅前の一番の日だまりでは、空は、ビルの隙間の細い形だけになります。",
            "空が狭いと、冬の低い太陽は、すぐにビルに隠れます。日が当たるのは、3.8時間だけです。",
            RING_LINE,
        ], [
            lambda f, u, l: scene_fish(f, "ueno", "上野駅前の 1 位", SUN, u, l),
            lambda f, u, l: scene_fish(f, "渋谷", "渋谷駅前の 1 位", "#8fb4ff", u, l, grow=True, run=False),
            lambda f, u, l: scene_fish(f, "渋谷", "渋谷駅前の 1 位", "#8fb4ff", u, l, hours=True),
            lambda f, u, l: scene_ring(f, u, l, rows),
        ]),
        3: ([
            "山手線の30駅。冬の駅前で、日に当たれる場所を探しました。",
            "渋谷駅前の一番の日だまりは、冬至の日に3.8時間。上野駅前は、7.3時間です。",
            "ほかの駅も、1駅ずつ計算しました。",
            "残るのは、あと3駅。日だまり1位の駅は、最後に発表します。",
        ], [
            lambda f, u, l: scene_ring(f, u, l, rows, headline=HEAD),
            lambda f, u, l: scene_ring(f, u, l, rows, filled=("渋谷",) if u < 0.5 else ("渋谷", "上野"), headline=HEAD,
                                       light=False),
            lambda f, u, l: scene_ring(f, u, l, rows, filled=rest_upto(rows, u), headline=HEAD, light=False),
            lambda f, u, l: scene_ring(f, u, l, rows, filled=rest_upto(rows, 1), hidden=top3(rows),
                                       headline=("残り 3 駅", "日だまり 1 位は？"), light=False),
        ]),
        4: ([
            "冬至の上野駅前。8時から16時まで、どこに日が当たるかを、10分ごとに計算しました。",
            "一番長く日が当たるのは、公園口を出て3分、国立西洋美術館の前です。",
            "渋谷駅前では、お昼の12時でも、日が当たる歩道は1割もありません。",
            "山手線の30駅、それぞれの駅前の日だまりを、探しました。一番の駅は、どこでしょうか。",
        ], [
            lambda f, u, l: scene_map_day(f, ueno_map(), u, l, title="上野駅前"),
            lambda f, u, l: scene_map_best(f, ueno_map(), u, l),
            lambda f, u, l: scene_map_day(f, smap("渋谷", "渋谷"), u, l, title="渋谷駅前", stop=12,
                                          versus=(ueno_map(), "上野駅前")),
            lambda f, u, l: scene_ring(f, u, l, rows),
        ]),
    }


def render(n, lines, scenes, out=None, mp4=None):
    """Narrate `lines` with VOICEVOX and draw scene k over line k. The body sections (../body/) pass their own `out`
    (narration cache) and `mp4`; the openings default to out/opening<n>/ and candidates/opening<n>.mp4."""
    out = Path(out) if out else HERE / "out" / f"opening{n}"
    mp4 = Path(mp4) if mp4 else HERE / "candidates" / f"opening{n}.mp4"
    out.mkdir(parents=True, exist_ok=True)
    said = out / "lines.json"
    old = json.loads(said.read_text()) if said.exists() else []
    voiced = [spoken(s) for s in lines]                # keyed by what is spoken, so a new reading re-synthesizes
    for i, s in enumerate(voiced):
        if i >= len(old) or old[i] != s:
            (out / f"line{i}.wav").unlink(missing_ok=True)
    said.write_text(json.dumps(voiced, ensure_ascii=False, indent=1))
    lens = [say(s, out / f"line{i}.wav") for i, s in enumerate(lines)]
    durs = [l + GAP for l in lens]
    print(f"opening{n}: lines {[round(l, 2) for l in lens]} s, total {sum(durs):.1f} s", flush=True)
    pcm = b""
    for i in range(len(lines)):
        with wave.open(str(out / f"line{i}.wav")) as w:
            rate, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            pcm += w.readframes(w.getnframes()) + b"\0" * int(GAP * rate) * ch * sw
    with wave.open(str(out / "narration.wav"), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(rate); w.writeframes(pcm)
    mp4.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(out / "narration.wav"), "-c:v", "libx264", "-pix_fmt",
                           "yuv420p", "-r", str(FPS), "-c:a", "libmp3lame", "-b:a", "192k", "-shortest", str(mp4)],
                          stdin=subprocess.PIPE)
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
    for k, (scene, line, d) in enumerate(zip(scenes, lines, durs)):
        frames = int(round(d * FPS))
        for i in range(frames):
            fig.clf(); fig.set_facecolor(BG)
            extra = scene(fig, i / max(frames - 1, 1), line)
            credit(fig, extra if isinstance(extra, str) else None)
            fig.canvas.draw()
            ff.stdin.write(fig.canvas.buffer_rgba().tobytes())
        print(f"  scene {k + 1}: {frames} frames", flush=True)
    plt.close(fig)
    ff.stdin.close()
    ff.wait()
    print(mp4, flush=True)
    return ff.returncode


def variant_4_1(lines, scenes):
    """4 with Shibuya told by its panorama (opening 1's scene: PLATEAU++ and point cloud, the sun hiding at 12:10)
    instead of its walkway map."""
    lines, scenes = list(lines), list(scenes)
    lines[2] = "渋谷駅前では、一番日の当たる場所に立っても、お昼の12時すぎには、太陽がビルに隠れてしまいます。"
    # "12時" falls about three-fifths of the way through the line
    scenes[2] = lambda f, u, l: scene_one(f, "渋谷", "渋谷駅前の 1 位", "#8fb4ff", u, 0.62, l)
    return lines, scenes


def variant_4_2(lines, scenes):
    """4 with a panorama beside the map: Ueno's best spot after its pin drops, Shibuya's map and panorama on one clock."""
    lines, scenes = list(lines), list(scenes)
    maps = {}

    def side(key, label):
        if key not in maps:
            maps[key] = StationMap(key, label, rect=SIDE_MAP)
        return maps[key]
    lines[2] = "渋谷駅前では、一番日の当たる場所に立っても、お昼の12時すぎには、太陽がビルに隠れてしまいます。"
    scenes[1] = lambda f, u, l: scene_map_pano(f, side("ueno", "上野"), "ueno", "上野駅前の 1 位", SUN, u, l, best=True)
    scenes[2] = lambda f, u, l: scene_map_pano(f, side("渋谷", "渋谷"), "渋谷", "渋谷駅前の 1 位", "#8fb4ff", u, l,
                                               at=0.62)   # "12時" about three-fifths of the way through
    return lines, scenes


def variant_4_3(lines, scenes):
    """4-2 with 目白 (4th, 7.7 h) as the sunny example: 上野 is 3rd in true solar time and the top is kept hidden."""
    lines, scenes = variant_4_2(lines, scenes)
    maps = {}

    def side(key, label):
        if key not in maps:
            maps[key] = StationMap(key, label, rect=SIDE_MAP)
        return maps[key]

    def full(key, label):
        if (key, 0) not in maps:
            maps[(key, 0)] = StationMap(key, label)
        return maps[(key, 0)]
    lines[0] = "冬至の目白駅前。8時から16時まで、どこに日が当たるかを、10分ごとに計算しました。"
    lines[1] = "一番長く日が当たるのは、駅を出てすぐ、目白通りの歩道です。"
    scenes[0] = lambda f, u, l: scene_map_day(f, full("目白", "目白"), u, l, title="目白駅前")
    scenes[1] = lambda f, u, l: scene_map_pano(f, side("目白", "目白"), "目白", "目白駅前の 1 位", SUN, u, l, best=True)
    return lines, scenes


def variant_4_4(lines, scenes):
    """4-3 with 池袋 (6.2 h) instead of 目白: thumbnails show stations many people use (JR East ridership, 2nd on the
    Yamanote line), and 池袋 against 渋谷 (3.8 h) is the widest gap among the major stations."""
    lines, scenes = variant_4_2(lines, scenes)
    maps = {}

    def side(key, label):
        if key not in maps:
            maps[key] = StationMap(key, label, rect=SIDE_MAP)
        return maps[key]

    def full(key, label):
        if (key, 0) not in maps:
            maps[(key, 0)] = StationMap(key, label)
        return maps[(key, 0)]
    lines[0] = "冬至の池袋駅前。8時から16時まで、どこに日が当たるかを、10分ごとに計算しました。"
    lines[1] = "一番長く日が当たるのは、東口を出て、明治通りに面した歩道です。"
    scenes[0] = lambda f, u, l: scene_map_day(f, full("池袋", "池袋"), u, l, title="池袋駅前")
    scenes[1] = lambda f, u, l: scene_map_pano(f, side("池袋", "池袋"), "池袋", "池袋駅前の 1 位", SUN, u, l, best=True)
    return lines, scenes


SUN3D = TRIAL / "out" / "sun3d"
_SUN3D = {}


def sun3d_layers(d):
    """color.png, the 10-minute sun images and eyes_px.json of trial/out/sun3d/<d> (sun3d_station.sh)."""
    if d not in _SUN3D:
        import sun3d as s3
        f = SUN3D / d
        _SUN3D[d] = (np.asarray(Image.open(f / "color.png").convert("RGB")).astype(float),
                     [np.asarray(Image.open(p).convert("L")).astype(float) / 255 for p in sorted(f.glob("light_*.png"))],
                     json.loads((f / "eyes_px.json").read_text()), s3)
    return _SUN3D[d]


def sun3d_frame(d, key, t, x0=480, w=960):
    """The 3D city of trial/out/sun3d/<d> at solar time t (8 to 16) with the walkway eyes of open_sky/<key>, the
    columns x0 to x0 + w of the 1920 wide image (the station stands in the middle)."""
    color, L, eyes, s3 = sun3d_layers(d)
    x = (t - 8) * 6
    i = min(int(x), len(L) - 2)
    w8 = min(x - i, 1.0)
    img = Image.fromarray(s3.tone(color, L[i] * (1 - w8) + L[i + 1] * w8).astype(np.uint8))
    lit = np.load(TRIAL / "out" / "open_sky" / key / "sunlit.npz")["lit"]
    s3.dots(__import__("PIL.ImageDraw", fromlist=["Draw"]).Draw(img), eyes, lit[:, min(int(round(x)), lit.shape[1] - 1)])
    return np.asarray(img)[:, x0:x0 + w]


WIDE = "_ortho_g0.6_960x1080_160_50_1100"   # sun3d_ortho_trial.sh with SUN3D_RES=960,1080 and the camera 1100 m out


def scene_3d_pair(fig, u, line, left=("池袋" + WIDE, "池袋", "池袋駅前", SUN),
                  right=("渋谷" + WIDE, "渋谷", "渋谷駅前", "#8fb4ff")):
    """Two stations' 3D cities side by side on one clock, 8 to 16 over the line, the walkway eyes yellow or navy."""
    t = float(np.interp(u, [0, 0.92], [8, 16 - 1e-6]))
    for k, (d, key, label, colour) in enumerate((left, right)):
        fig.figimage(sun3d_frame(d, key, t, x0=0 if "960x1080" in d else 480), xo=k * 960, yo=0, origin="upper", zorder=1)
        hours = json.loads((TRIAL / "out" / "open_sky" / key / "picks.json").read_text())[0]["winter_sun_h_pointcloud"]
        outline(fig.text(0.02 + k * 0.5, 0.93, label, color=colour, fontsize=52, weight="black", va="center"), 52)
        outline(fig.text(0.02 + k * 0.5, 0.85, f"1 位の歩道 {hours:.1f} 時間", color="white", fontsize=34,
                         weight="bold", va="center"), 34)
    fig.add_artist(plt.Line2D([0.5, 0.5], [0.035, 1], color="white", lw=4, zorder=3))
    fig.add_artist(plt.Rectangle((0, 0), 1, 0.035, color=BG, zorder=3))      # the credit bar's own band
    clock(fig, t, x=0.98, y=0.93, size=60)
    caption(fig, line)
    return "PLATEAU (国土交通省)、地理院タイル (全国最新写真) を加工、歩道: © OpenStreetMap contributors"


def variant_4_5(lines, scenes):
    """4-4 with a 5 to 6 second cut-in before the closing question: 池袋 and 渋谷 in 3D side by side on one clock
    (the owner, 2026-12-13: a digest that shows what the body can do)."""
    lines, scenes = variant_4_4(lines, scenes)
    lines.insert(3, "立体で並べると、池袋駅前と渋谷駅前の差は、ひと目で分かります。")
    scenes.insert(3, lambda f, u, l: scene_3d_pair(f, u, l))
    return lines, scenes


def main(argv):
    rows = stations()
    cands = {str(k): v for k, v in candidates(rows).items()}
    cands["4-1"] = variant_4_1(*cands["4"])
    cands["4-2"] = variant_4_2(*cands["4"])
    cands["4-3"] = variant_4_3(*cands["4"])
    cands["4-4"] = variant_4_4(*cands["4"])
    cands["4-5"] = variant_4_5(*cands["4"])
    rc = 0
    for n in argv or sorted(cands):
        rc |= render(n, *cands[n])
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
