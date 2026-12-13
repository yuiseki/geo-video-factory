"""Thumbnail drafts for the Yamanote "sunny spot" ranking: six patterns, each drawn only from what open_sky.py computed,
so the video can show the same thing the thumbnail promises.

    uv run --no-project --with numpy --with shapely --with pyproj --with matplotlib --with pillow python thumbs.py

Reads out/open_sky/<station>/picks.json (the best spot's winter-solstice sun hours), skylines.npz and eyes.csv.
Stations not yet computed get made-up hours, and the image says so in red ("仮データ"). Writes ../thumbnails/candidates/p1..p6.png
at 1280x720.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "thumbnails" / "candidates"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
W, H, DPI = 16, 9, 80                        # 1280x720, the YouTube thumbnail size (AGENTS.md)
BG = "#0e1630"
SUN = LinearSegmentedColormap.from_list("sun", ["#1b2a5c", "#4b3b8f", "#c0457a", "#f58a3c", "#ffd84a"])
HMIN, HMAX = 3.0, 7.5


TOP_HIDDEN = 2          # the video keeps 日暮里 and 原宿 (both 8.0 h) for the end; 上野 (3rd) is shown


def stations():
    feats = sorted(json.loads((HERE / "stations_n02.geojson").read_text())["features"], key=lambda f: f["properties"]["order"])
    keys = {v["label"]: k for k, v in json.loads((HERE / "stations.json").read_text()).items() if not k.startswith("_")}
    from shapely.geometry import shape
    rng = np.random.default_rng(7)
    rows = []
    for f in feats:
        name = f["properties"]["name"]
        c = shape(f["geometry"]).centroid
        d = HERE / "out" / "open_sky" / keys.get(name, name)
        real = (d / "picks.json").exists()
        pick = json.loads((d / "picks.json").read_text())[0] if real else {}
        hours = pick["winter_sun_h_pointcloud"] if real else round(float(rng.uniform(3.5, 6.8)) * 6) / 6
        rows.append(dict(name=name, lon=c.x, lat=c.y, hours=hours, svf=pick.get("svf_pointcloud", 0.0), real=real, dir=d))
    # ties on hours go to the wider sky at the pick (日暮里 0.96 over 原宿 0.59, 上野 0.86 over 目白 0.65)
    order = sorted(range(len(rows)), key=lambda i: (-rows[i]["hours"], -rows[i]["svf"]))
    for r, i in enumerate(order, 1):
        rows[i]["rank"] = r
    return rows


def canvas():
    fig = plt.figure(figsize=(W, H), dpi=DPI, facecolor=BG)
    return fig


def stamp(fig, rows):
    n = sum(r["real"] for r in rows)
    if n < len(rows):
        fig.text(0.995, 0.995, f"仮データ ({n} 駅だけ計算済み、残りは乱数)", color="#ff4040", fontsize=16, ha="right", va="top")


def big(fig, x, y, s, size=80, color="white", **kw):
    t = fig.text(x, y, s, color=color, fontsize=size, weight="black", **kw)
    import matplotlib.patheffects as pe
    t.set_path_effects([pe.withStroke(linewidth=size / 6, foreground="#000000")])
    return t


def hcol(h):
    return SUN((h - HMIN) / (HMAX - HMIN))


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=DPI, facecolor=fig.get_facecolor())
    plt.close(fig)


def place(fig, ax, labels, x, y, d=0.0035):
    """Put each station name next to its own dot: of 8 spots around the dot (outward first), the first whose box
    overlaps no name placed so far and no dot. A name with no free spot keeps the outward one. Names stay level."""
    fig.canvas.draw()                                 # the axes' limits settle only when drawn
    r = fig.canvas.get_renderer()
    dots = [ax.transData.transform((xi, yi)) for xi, yi in zip(x, y)]
    placed = []
    for t, xi, yi, dx, dy in labels:
        dirs = [(np.cos(a), np.sin(a)) for a in np.radians(np.arange(0, 360, 45))]
        dirs.sort(key=lambda v: -(v[0] * dx + v[1] * dy))
        best = None
        for vx, vy in dirs:
            t.set_position((xi + vx * d, yi + vy * d))
            t.set_ha("left" if vx > 0.3 else ("right" if vx < -0.3 else "center"))
            t.set_va("bottom" if vy > 0.3 else ("top" if vy < -0.3 else "center"))
            b = t.get_window_extent(r).expanded(1.04, 1.1)
            free = not any(b.overlaps(o) for o in placed) and not any(
                b.x0 - 10 < px < b.x1 + 10 and b.y0 - 10 < py < b.y1 + 10 for px, py in dots)
            if free:
                best = b
                break
        if best is None:                              # nothing free: back to the outward spot
            vx, vy = dirs[0]
            t.set_position((xi + vx * d, yi + vy * d))
            t.set_ha("left" if vx > 0.3 else ("right" if vx < -0.3 else "center"))
            t.set_va("bottom" if vy > 0.3 else ("top" if vy < -0.3 else "center"))
            best = t.get_window_extent(r)
        placed.append(best)


def p1_ring(rows):
    """The Yamanote loop drawn from the stations' places, each station coloured by its hours; the top TOP_HIDDEN hidden, so the
    neighbours' names do not give number 1 away."""
    fig = canvas()
    ax = fig.add_axes([0.0, 0.0, 0.56, 1.0])
    ax.set_facecolor(BG)
    lon = np.array([r["lon"] for r in rows]); lat = np.array([r["lat"] for r in rows])
    x, y = lon * np.cos(np.radians(35.7)), lat
    ax.plot(np.r_[x, x[0]], np.r_[y, y[0]], color="#9acd32", lw=14, alpha=0.55, solid_capstyle="round", zorder=1)
    labels = []
    for r, xi, yi in zip(rows, x, y):
        top = r["rank"] <= TOP_HIDDEN
        ax.scatter(xi, yi, s=1300 if top else 420, color="#ffd84a" if top else hcol(r["hours"]),
                   edgecolor="white", lw=3, zorder=3)
        if top:
            ax.text(xi, yi, "?", ha="center", va="center", fontsize=34, weight="black", color="#0e1630", zorder=4)
        else:
            ux, uy = xi - x.mean(), yi - y.mean()
            n = np.hypot(ux, uy)
            labels.append((ax.text(xi + ux / n * 0.0035, yi + uy / n * 0.0035, r["name"], ha="left" if ux > 0 else "right",
                                   va="center", fontsize=17, weight="bold", color="white", zorder=4), xi, yi, ux / n, uy / n))
    ax.set_aspect("equal"); ax.axis("off"); ax.margins(0.22)
    place(fig, ax, labels, x, y)
    big(fig, 0.56, 0.68, "山手線30駅", 78)
    big(fig, 0.56, 0.48, "日だまり", 104, "#ffd84a")
    big(fig, 0.56, 0.30, "1位の駅は？", 92)
    fig.text(0.57, 0.17, "冬至の日照を、東京都の点群で計算", color="#cfd8ff", fontsize=30, weight="bold")
    stamp(fig, rows); save(fig, "p1_ring.png")


def p2_list(rows):
    """A ranking table: 1 to 3 hidden, the bottom shown."""
    fig = canvas()
    big(fig, 0.04, 0.70, "冬に日が当たる", 64)
    big(fig, 0.04, 0.53, "駅前ランキング", 64, "#ffd84a")
    fig.text(0.045, 0.38, "山手線 全30駅", color="white", fontsize=44, weight="bold")
    fig.text(0.045, 0.28, "冬至 8〜16時のうち、\n日の当たる時間", color="#cfd8ff", fontsize=28)
    ax = fig.add_axes([0.53, 0.04, 0.45, 0.92]); ax.set_facecolor(BG); ax.axis("off")
    by = sorted(rows, key=lambda r: r["rank"])
    show = by[:5] + [None] + by[-3:]
    for k, r in enumerate(show):
        yy = len(show) - k
        if r is None:
            ax.text(0.5, yy, "︙", ha="center", va="center", fontsize=40, color="white"); continue
        hide = r["rank"] <= TOP_HIDDEN
        ax.barh(yy, r["hours"] / 8 * 0.75, left=0.27, height=0.72, color="#ffd84a" if hide else hcol(r["hours"]))
        ax.text(0.0, yy, f"{r['rank']}位", va="center", fontsize=36, weight="black", color="white")
        ax.text(0.29, yy, "？？？" if hide else r["name"], va="center", fontsize=34 if len(r["name"]) <= 4 else 22, weight="black",
                color="#0e1630" if hide else "white")
        ax.text(1.33, yy, "?時間" if hide else f"{r['hours']:.1f}時間", va="center", ha="right", fontsize=30, weight="bold", color="white")
    ax.set_xlim(0, 1.35); ax.set_ylim(0.4, len(show) + 0.6)
    stamp(fig, rows); save(fig, "p2_list.png")


def skyline_of(r):
    f = r["dir"] / "skylines.npz"
    if not f.exists():
        return None
    z = np.load(f)
    return z["skyline"][0], z["sun_az"], z["sun_el"]


def fisheye(ax, sky, az, el):
    """Looking straight up, north at the top, east to the LEFT (as seen from below). Buildings black, the winter sun
    yellow where it is seen, grey where a building hides it."""
    th = np.radians((np.arange(len(sky)) + 0.5) * 360 / len(sky))
    s = np.nan_to_num(sky)
    ax.set_theta_zero_location("N"); ax.set_theta_direction(1)
    ax.set_ylim(0, 90); ax.axis("off")
    full = np.linspace(0, 2 * np.pi, 361)
    ax.fill_between(full, 0, 90, color="#5fb0ff", zorder=1)
    ax.fill_between(np.r_[th, th[0]], 90 - np.r_[s, s[0]], 90, color="#111111", zorder=2)
    k = (np.floor(np.asarray(az) % 360 / (360 / len(sky)))).astype(int)
    lit = (el > 0) & (el > s[k])
    ax.scatter(np.radians(az[lit]), 90 - el[lit], s=160, color="#ffd84a", edgecolor="white", lw=1, zorder=3)
    ax.scatter(np.radians(az[~lit & (el > 0)]), 90 - el[~lit & (el > 0)], s=90, color="#777777", zorder=3)
    ax.add_artist(plt.Circle((0, 0), 90, transform=ax.transData._b, fill=False, lw=6, color="white"))


def p3_fisheye(rows):
    by = sorted([r for r in rows if r["real"] and skyline_of(r)], key=lambda r: r["rank"])
    if len(by) < 2:
        print("p3: needs skylines.npz for two stations", file=sys.stderr); return
    a, b = by[0], by[-1]
    fig = canvas()
    for k, (r, lab, col) in enumerate([(a, "日だまりの駅", "#ffd84a"), (b, "日陰の駅", "#8fb4ff")]):
        ax = fig.add_axes([0.04 + k * 0.5, 0.10, 0.42, 0.62], projection="polar")
        fisheye(ax, *skyline_of(r))
        big(fig, 0.25 + k * 0.5, 0.80, lab, 66, col, ha="center")
        big(fig, 0.25 + k * 0.5, 0.025, f"{r['hours']:.1f}時間", 60, "white", ha="center")
    big(fig, 0.5, 0.45, "VS", 70, "white", ha="center")
    ratio = a["hours"] / b["hours"]
    times = f"{int(ratio)} 倍" if ratio % 1 < 0.1 else ("倍近く" if ratio < 2 else f"{int(ratio)} 倍以上")
    fig.text(0.5, 0.94, f"同じ山手線の駅前で、冬の日照が{times}ちがう", color="white", fontsize=34, weight="bold", ha="center")
    stamp(fig, rows); save(fig, "p3_fisheye.png")


def p4_map(rows, key="池袋", label="池袋", hour=12):
    """The opening's map (池袋: a station many people use, not the top station, which the video keeps for the end): each walkway eye yellow if the
    sun reaches it at `hour`, navy if not (sunlit.npz), the station's best spot pinned."""
    r = next(r for r in rows if r["name"] == label)
    eyes = list(csv.DictReader(open(r["dir"] / "eyes.csv")))
    z = np.load(r["dir"] / "sunlit.npz")
    xy = np.array([[float(eyes[i]["east"]), float(eyes[i]["north"])] for i in z["rows"]])
    on = z["lit"][:, int((hour - 8) * 6)]
    pk = json.loads((r["dir"] / "picks.json").read_text())[0]
    fig = canvas()
    ax = fig.add_axes([0.40, 0.0, 0.60, 1.0]); ax.set_facecolor("#111827")
    sys.path.insert(0, str(HERE))
    from open_sky import station_polygon, tr
    st = json.loads((HERE / "stations.json").read_text())
    origin = (st[key]["lon"], st[key]["lat"]) if key in st else (round(r["lon"], 7), round(r["lat"], 7))
    osm = max(r["dir"].glob("osm_*.json"), key=lambda f: f.stat().st_size)
    for w in json.loads(osm.read_text())["elements"]:
        g = w.get("geometry")
        if w["type"] != "way" or not g:
            continue
        p = tr.to_enu([q["lon"] for q in g], [q["lat"] for q in g], origin)[:, :2]
        t = w.get("tags", {})
        if "building" in t:
            ax.fill(p[:, 0], p[:, 1], color="#2a3245", lw=0, zorder=0)
        elif "highway" in t:
            ax.plot(p[:, 0], p[:, 1], color="#3d4660", lw=2.5 if t["highway"] in ("footway", "path", "pedestrian") else 5,
                    solid_capstyle="round", zorder=0)
    ax.scatter(xy[~on, 0], xy[~on, 1], s=40, color="#2b3d8f", lw=0, zorder=2)
    ax.scatter(xy[on, 0], xy[on, 1], s=70, color="#ffd84a", lw=0, zorder=3)
    poly = station_polygon(label, origin)
    if poly.geom_type == "Polygon":
        xs, ys = poly.exterior.xy
        ax.fill(xs, ys, color="#9acd32", alpha=0.8)
    else:                                              # N02 gives 目白 as a line along the platform
        for g in getattr(poly, "geoms", [poly]):
            ax.plot(*g.xy, color="#9acd32", alpha=0.8, lw=22, solid_capstyle="round")
    ax.text(poly.centroid.x, poly.centroid.y, f"{label}駅", fontsize=36, weight="black", color="white", ha="center",
            va="center")
    ax.scatter(pk["east"], pk["north"], s=2600, marker="v", color="#ff3b3b", edgecolor="white", lw=4, zorder=5)
    ax.set_aspect("equal"); ax.axis("off")
    # fill the frame (0.60 x 1.0 of 1280 x 720): widen the shorter side around the walkways' middle
    x0, x1 = xy[:, 0].min() - 20, xy[:, 0].max() + 20
    y0, y1 = xy[:, 1].min() - 20, xy[:, 1].max() + 20
    want = 0.60 * 1280 / 720
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    w, h = max(w, h * want), max(h, w / want)
    ax.set_xlim(cx - w / 2, cx + w / 2); ax.set_ylim(cy - h / 2, cy + h / 2)
    big(fig, 0.03, 0.70, "駅を出て", 70)
    big(fig, 0.03, 0.50, f"{max(1, int(np.ceil((pk.get('gate_on_foot_m') or pk['from_station_m']) / 80)))}分の", 84, "#ffd84a")
    big(fig, 0.03, 0.30, "日だまり", 96, "#ffd84a")
    fig.text(0.035, 0.15, f"冬至の正午、黄は日なた、紺は日陰", color="#cfd8ff", fontsize=28, weight="bold")
    stamp(fig, rows); save(fig, "p4_map.png")


def panorama(ax, sky, az, el, lo=90, hi=270, picture=None):
    """The skyline as a silhouette, or the composed picture (compose_panorama.py) where there is one."""
    deg = (np.arange(len(sky)) + 0.5) * 360 / len(sky)
    m = (deg >= lo) & (deg <= hi)
    s = np.nan_to_num(sky)
    ax.axhspan(0, 90, color="#5fb0ff", zorder=1)
    if picture is not None and picture.exists():
        from PIL import Image
        ax.imshow(np.asarray(Image.open(picture)), extent=(90, 270, 0, 62), aspect="auto", interpolation="bilinear",
                  zorder=2)
    else:
        ax.fill_between(deg[m], 0, s[m], color="#111111", step="mid", zorder=2)
    k = (np.floor(np.asarray(az) % 360 / (360 / len(sky)))).astype(int)
    lit = (el > 0) & (el > s[k])
    ax.scatter(az[lit], el[lit], s=150, color="#ffd84a", edgecolor="white", lw=1, zorder=3)
    ax.scatter(az[~lit & (el > 0)], el[~lit & (el > 0)], s=110, color="#2b3d8f", edgecolor="white", lw=1.2, zorder=3)
    ax.set_xlim(lo, hi); ax.set_ylim(0, 62); ax.axis("off")


def p5_panorama(rows, pair=("池袋", "渋谷")):
    """The opening's two stations as an eye at their best spot sees them: PLATEAU++ walls, point cloud where it has none,
    the winter-solstice sun lit (yellow) or behind the buildings (navy, as in the opening)."""
    by = {r["name"]: r for r in rows}
    fig = canvas()
    for k, (name, col) in enumerate(zip(pair, ("#ffd84a", "#8fb4ff"))):
        r = by[name]
        ax = fig.add_axes([0.03, 0.47 - k * 0.42, 0.94, 0.36])
        panorama(ax, *skyline_of(r), picture=r["dir"] / "panorama_composed.png")
        big(fig, 0.05, 0.75 - k * 0.42, f"{name}駅前", 48, col)
        big(fig, 0.95, 0.75 - k * 0.42, f"{r['hours']:.1f}時間", 54, "white", ha="right")
    big(fig, 0.5, 0.88, "冬至の太陽、ビルに隠れる駅前", 58, "white", ha="center")
    fig.text(0.5, 0.005, "南を向いて、東から西へ。黄は日が当たる、紺はビルに隠れる", color="#cfd8ff", fontsize=24, ha="center")
    stamp(fig, rows); save(fig, "p5_panorama.png")


def p6_grid(rows):
    """All 30 station names as tiles, each with its hours; a few hidden."""
    fig = canvas()
    big(fig, 0.5, 0.86, "あなたの駅は、冬に何時間？", 70, "white", ha="center")
    by = rows                                  # in loop order, so people find their own station
    for i, r in enumerate(by):
        c, rr = i % 6, i // 6
        x0, y0, w, h = 0.03 + c * 0.1575, 0.64 - rr * 0.15, 0.148, 0.135
        hide = r["rank"] <= TOP_HIDDEN
        ax = fig.add_axes([x0, y0, w, h]); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, color="#ffd84a" if hide else hcol(r["hours"]), transform=ax.transAxes))
        tc = "#0e1630" if (hide or r["hours"] > 5.5) else "white"
        ax.text(0.5, 0.66, r["name"], ha="center", va="center", fontsize=30 if len(r["name"]) <= 5 else 19, weight="black", color=tc, transform=ax.transAxes)
        ax.text(0.5, 0.24, "？" if hide else f"{r['hours']:.1f}h", ha="center", va="center", fontsize=28, weight="bold",
                color=tc, transform=ax.transAxes)
    stamp(fig, rows); save(fig, "p6_grid.png")


def main():
    rows = stations()
    for f in (p1_ring, p2_list, p3_fisheye, p4_map, p5_panorama, p6_grid):
        f(rows)
    print("\n".join(str(p) for p in sorted(OUT.glob("p*.png"))))


if __name__ == "__main__":
    main()
