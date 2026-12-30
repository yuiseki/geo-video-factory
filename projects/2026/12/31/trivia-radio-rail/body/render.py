"""「線路のなぜ」50 話の画面を作る。1 話 1 枚の地図に、番号、題、場所、字幕を重ねる。

python3 render.py water         湖と川の形を集める (1 度だけ。画面の範囲を変えたらやり直す)
python3 render.py maps [話…]    地図の下絵 (out/maps)。地形は地理院タイル、線は国土数値情報
python3 render.py sheet         全 50 話の見本 (out/sheet.jpg)
python3 render.py video         字幕の画面を作り、声と合わせて out/video.mp4 にする
"""

import json
import math
import pickle
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
RADIO = REPO / "projects/_ideas/trivia-radio-rail/radio"
N02 = REPO / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
sys.path[:0] = [str(HERE), str(RADIO), str(REPO / "projects/2026/12/23/shinkansen-detours/trial")]
import make  # noqa: E402
from scenes import ONLY_BETWEEN, SCENES, TITLES  # noqa: E402

OUT = HERE / "out"
W, H = 1920, 1080
LEFT, SUB = 640, 820  # 左の題の幅、字幕の帯の上端
WATER = (25, 25, 33)  # 海と同じ色
BG, WHITE, SOFT, LINE, MINT = (22, 22, 29), (255, 254, 250), (178, 184, 186), (255, 96, 80), (101, 242, 204)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
STORIES = make.load((RADIO / "stories.txt").read_text())


@lru_cache(None)
def font(size, weight="Bold"):
    return ImageFont.truetype(FONT.format(weight), size)


@lru_cache(1)
def rails():
    return [(f["properties"]["N02_003"], f["properties"]["N02_004"], np.array(f["geometry"]["coordinates"]))
            for f in json.loads((N02 / "N02-25_RailroadSection.geojson").read_text())["features"]]


@lru_cache(1)
def stations():
    out = {}
    for f in json.loads((N02 / "N02-25_Station.geojson").read_text())["features"]:
        q, c = f["properties"], f["geometry"]["coordinates"]
        out.setdefault((q["N02_005"], q["N02_003"]), []).append(c[len(c) // 2])
    return out


def box(slug):
    """画面に入る範囲 (西、南、東、北)。"""
    x0, y0, s, k = camera(slug)
    return x0 - (W + LEFT) / 2 / (k * s), y0 - (H - SUB / 2) / s, x0 + (W - LEFT) / 2 / (k * s), y0 + SUB / 2 / s


def water():
    """話ごとに、画面で 3 px より広い湖と川の輪を、OpenStreetMap の水面から集めて out/water.pkl に置く。"""
    boxes = {s: (box(s), camera(s)[2]) for s in SCENES if SCENES[s][2]}
    got = {s: [] for s in boxes}
    for row in open(REPO / "tmp/.cache/across-river-leftovers/osm/water.geojsonseq"):
        if len(row) < 700:
            continue
        g = json.loads(row.strip("\x1e\n"))["geometry"]
        polys = {"Polygon": [g["coordinates"]], "MultiPolygon": g["coordinates"]}.get(g["type"], [])
        for poly in polys:
            c = np.array(poly[0])[:, :2]
            (w, s), (e, n) = c.min(axis=0), c.max(axis=0)
            for slug, (b, scale) in boxes.items():
                if w < b[2] and e > b[0] and s < b[3] and n > b[1] and max(e - w, n - s) * scale > 40:
                    got[slug].append([np.array(r)[:, :2].astype(np.float64) for r in poly])
    (OUT / "water.pkl").write_bytes(pickle.dumps(got))


@lru_cache(1)
def waters():
    return pickle.loads((OUT / "water.pkl").read_bytes())


def spots(slug):
    """印の (名前, 経度, 緯度)。同じ名前の駅が離れて 2 つあれば止まる。"""
    out = []
    for name, a, b in SCENES[slug][2]:
        if isinstance(a, str):
            c = np.array(stations()[a, b])
            assert np.ptp(c, axis=0).max() < 0.05, (slug, a, b)
            a, b = c.mean(axis=0)
        out.append((name, float(a), float(b)))
    return out


def camera(slug):
    """(経度の中心, 緯度の中心, 1 度あたりの px)。印を、題と字幕に隠れない右上の範囲に収める。倍率が 1 以下で印が 1 つなら、その度数を縦の幅にする。"""
    p, zoom = np.array([s[1:] for s in spots(slug)]), SCENES[slug][3]
    lo, hi = p.min(axis=0), p.max(axis=0)
    mid = (lo + hi) / 2
    k = math.cos(math.radians(mid[1]))
    if len(p) == 1:
        scale = (SUB - 80) / zoom
    else:
        scale = min((W - LEFT) / max((hi[0] - lo[0]) * k, 1e-6), (SUB - 60) / max(hi[1] - lo[1], 1e-6)) / zoom
    return mid[0], mid[1], scale, k


def xy(cam, p):
    x0, y0, s, k = cam
    p = np.atleast_2d(np.asarray(p, float))[:, :2]
    return np.stack([(W + LEFT) / 2 + (p[:, 0] - x0) * k * s, SUB / 2 - (p[:, 1] - y0) * s], 1)


def terrain(cam):
    import terrain as t

    x0, y0, s, k = cam
    lon = x0 + (np.arange(W) - (W + LEFT) / 2) / (k * s)
    lat = y0 - (np.arange(H) - SUB / 2) / s
    z = int(np.clip(round(math.log2(360 * k * s / 256)), 5, 14))
    d = t.Dem(z)
    pad = 3 / (k * s)
    g, _, _ = d.grid(lon[0] - pad, lat[-1] - pad, lon[-1] + pad, lat[0] + pad)
    ox, oy = (math.floor(v) for v in d.px(lon[0] - pad, lat[0] + pad))
    n = 2**z * 256
    mx = (lon + 180) / 360 * n - 0.5 - ox
    my = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n - 0.5 - oy
    X, Y = (v.astype(np.float32) for v in np.meshgrid(mx, my))
    sea = cv2.remap(np.isnan(g).astype(np.float32), X, Y, cv2.INTER_LINEAR, borderValue=1)
    h = cv2.GaussianBlur(cv2.remap(np.nan_to_num(g).astype(np.float32), X, Y, cv2.INTER_LINEAR), (0, 0), 1.2)
    gy, gx = np.gradient(h, 111000 / s)
    up = 2.5 if s < 1500 else 1.6
    light = np.clip(1 + up * (gx + gy) / np.sqrt(1 + (up * gx) ** 2 + (up * gy) ** 2) * 0.55, 0.45, 1.5)
    t_ = np.clip(h / 1800, 0, 1)[..., None] ** 0.6
    land = (np.array([58, 74, 66]) * (1 - t_) + np.array([142, 146, 138]) * t_) * light[..., None]
    a = land * (1 - sea[..., None]) + np.array(BG) * 1.15 * sea[..., None]
    return np.clip(a, 0, 255).astype(np.uint8)


def blank():
    """場所の無い話の背景。線路を思わせる、遠くへ延びる 2 本の線だけ。"""
    a = np.full((H, W, 3), BG, np.uint8)
    cx = (W + LEFT) // 2
    for i in range(13):
        v = (i / 12) ** 1.8
        y, w = int(170 + 640 * v), 26 + 400 * v
        cv2.line(a, (int(cx - w * 1.35), y), (int(cx + w * 1.35), y), (70, 74, 74), max(2, int(22 * v)), cv2.LINE_AA)
    for sgn in (-1, 1):
        q = np.array([[cx + sgn * 20, 160], [cx + sgn * 26, 160], [cx + sgn * 446, 820], [cx + sgn * 410, 820]], np.int32)
        cv2.fillPoly(a, [q], SOFT, cv2.LINE_AA)
    return a


def lights(x, name, owner, c):
    """目立たせる線か。3 つ目に (西, 南, 東, 北) があれば、その中だけ。"""
    inside = len(x) < 3 or (c.min(axis=0) >= x[2][:2]).all() and (c.max(axis=0) <= x[2][2:]).all()
    return name == x[0] and owner.startswith(x[1]) and inside


def between(slug):
    """目立たせる線のうち、最初の印から最後の印までの、いちばん短い道のり。"""
    import networkx as nx

    g = nx.Graph()
    for name, owner, c in rails():
        if any(lights(x, name, owner, c) for x in SCENES[slug][1]):
            p = [tuple(v) for v in c[:, :2].round(5)]
            for a, b in zip(p, p[1:]):
                g.add_edge(a, b, w=math.hypot((a[0] - b[0]) * 0.81, a[1] - b[1]))
    ends = [min(g, key=lambda n: math.hypot((n[0] - x) * 0.81, n[1] - y)) for _, x, y in (spots(slug)[0], spots(slug)[-1])]
    return np.array(nx.shortest_path(g, *ends, weight="w"))


def base(slug):
    if not SCENES[slug][2]:
        return Image.fromarray(blank())
    cam = camera(slug)
    a = terrain(cam)
    lit = SCENES[slug][1]
    for poly in waters()[slug]:
        cv2.fillPoly(a, [np.round(xy(cam, r) * 16).astype(np.int32) for r in poly], WATER, cv2.LINE_AA, 4)
    thin, bold = [], []
    for name, owner, c in rails():
        q = xy(cam, c)
        if q[:, 0].max() < 0 or q[:, 0].min() > W or q[:, 1].max() < 0 or q[:, 1].min() > H:
            continue
        (bold if any(lights(x, name, owner, c) for x in lit) else thin).append(np.round(q * 16).astype(np.int32))
    if slug in ONLY_BETWEEN:
        thin, bold = thin + bold, [np.round(xy(cam, between(slug)) * 16).astype(np.int32)]
    cv2.polylines(a, thin, False, (150, 156, 154), 2, cv2.LINE_AA, 4)
    cv2.polylines(a, bold, False, BG, 15, cv2.LINE_AA, 4)
    cv2.polylines(a, bold, False, LINE, 8, cv2.LINE_AA, 4)
    return Image.fromarray(a)


def pins(im, slug):
    if not SCENES[slug][2]:
        return
    d, boxes = ImageDraw.Draw(im), []
    got = [(n, *xy(camera(slug), (x, y))[0]) for n, x, y in spots(slug)]
    for n, x, y in got:
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=WHITE, outline=BG, width=4)
        boxes.append((x - 16, y - 16, x + 16, y + 16))
    for n, x, y in got:
        w = d.textlength(n, font=font(44))
        for dx, dy in ((-w / 2, -76), (-w / 2, 20), (26, -32), (-w - 26, -32), (26, -80), (26, 16), (-w - 26, -80), (-w - 26, 16)):
            b = (x + dx, y + dy + 6, x + dx + w, y + dy + 58)
            if b[0] > LEFT + 10 and b[2] < W - 20 and b[1] > 10 and b[3] < SUB - 10 and not any(b[0] < q[2] and b[2] > q[0] and b[1] < q[3] and b[3] > q[1] for q in boxes):
                break
        else:
            raise SystemExit(f"{slug}: {n} の名前を置く所が無い")
        boxes.append(b)
        d.text((x + dx, y + dy), n, WHITE, font(44), stroke_width=6, stroke_fill=BG)


def wrap(msg, f, width):
    """句読点の後ろで折る。それでも長ければ字で折る。"""
    rows, row = [], ""
    for i, ch in enumerate(msg):
        if f.getlength(row + ch) > width and ch not in "、。」』？":
            cut = max(row.rfind("、"), row.rfind("。")) + 1
            cut = cut if cut > len(row) * 0.45 else len(row)
            rows.append(row[:cut])
            row = row[cut:]
        row += ch
    return rows + [row]


def shown(line):
    """字幕の字。読みの指定を外し、声のための読点を少し減らす。"""
    import re

    return re.sub(r"\{([^|{}]+)\|[^{}]+\}", r"\1", line)


@lru_cache(1)
def shade():
    a = np.zeros((H, W), np.float32)
    a[:, :LEFT] = 0.86
    a[:, LEFT : LEFT + 90] = np.linspace(0.86, 0, 90)
    a[SUB:] = np.maximum(a[SUB:], 0.9)
    return Image.fromarray((a * 255).astype(np.uint8))


def credit(slug):
    return "地形：地理院タイル ／ 線路：国土数値情報 ／ 川と湖：© OpenStreetMap contributors"


def frame(slug, hidden=False):
    """字幕の無い画面。hidden なら、答えになる場所の名前と印を隠す。"""
    i = make.ALL.index(slug)
    im = Image.open(OUT / f"maps/{slug}.png").convert("RGB") if not hidden else Image.fromarray(blank())
    im.paste(Image.new("RGB", (W, H), BG), mask=shade())
    if not hidden:
        pins(im, slug)
    d = ImageDraw.Draw(im)
    d.text((70, 60), f"{i + 1}", MINT, font(150, "Black"))
    d.text((80 + d.textlength(f"{i + 1}", font=font(150, "Black")), 150), "/ 50", SOFT, font(56))
    y = 290
    for row in TITLES.get(slug, STORIES[slug][0]).split("|"):
        assert font(60).getlength(row) <= LEFT - 80, (slug, row)
        d.text((70, y), row, WHITE, font(60))
        y += 84
    if not hidden:
        size = 34
        while font(size).getlength(SCENES[slug][0]) > LEFT - 100:
            size -= 1
        d.text((72, y + 22), SCENES[slug][0], SOFT, font(size))
    if SCENES[slug][2] and not hidden:
        d.text((W - 24, SUB - 16), credit(slug), SOFT, font(22), anchor="rs", stroke_width=3, stroke_fill=BG)
    for j in range(50):  # 何話目かを示す点
        x = 72 + j * (W - 144) / 49
        r = 9 if j == i else 5
        d.ellipse((x - r, 1050 - r, x + r, 1050 + r), fill=MINT if j == i else SOFT if j < i else (74, 76, 80))
    return im


def subtitle(im, line):
    im, msg = im.copy(), shown(line)
    d = ImageDraw.Draw(im)
    size = 58
    while len(rows := wrap(msg, font(size), W - 200)) > 2 or len(rows) == 2 and len(rows[1]) < 5:  # 2 行目に「た。」だけを残さない
        size -= 2
    for k, row in enumerate(rows):
        d.text((W / 2, (SUB + 1024) / 2 + (k - (len(rows) - 1) / 2) * size * 1.42), row, WHITE, font(size), anchor="mm")
    return im


HIDE = {"ibaraki": "答えは、茨城県です。"}  # この台詞までは、場所を見せない


def timeline():
    """(話, 台詞か None, 秒)。make.py が声をつないだ長さと同じになる。"""
    speed, stretch = make.SPEEDS["normal"]
    out = []
    for n, slug in enumerate(make.ALL):
        for row in STORIES[slug][1]:
            if isinstance(row, float):
                out[-1][2] += row * stretch
                continue
            wav = make.voice(row, speedScale=speed, pauseLengthScale=stretch**0.5, prePhonemeLength=0.05, postPhonemeLength=0.1, outputSamplingRate=make.RATE, outputStereo=False)
            out.append([slug, row, len(wav) / make.RATE + make.GAP * stretch])
        if n < len(make.ALL) - 1:
            out[-1][2] += 0.4  # 区切りの音の始めまでは、最後の字幕を残す
            out.append([make.ALL[n + 1], None, len(make.chime()) / make.RATE - 0.4])
    return out


def video():
    d = OUT / "frames"
    d.mkdir(parents=True, exist_ok=True)
    rows, items, last = timeline(), [], None
    for i, (slug, line, sec) in enumerate(rows):
        if slug != last:
            hidden, last = slug in HIDE, slug
            plain = frame(slug, hidden)
        if hidden and line == HIDE[slug]:
            hidden, plain = False, frame(slug)
        f = d / f"{i:04d}.jpg"
        (plain if line is None else subtitle(plain, line)).save(f, quality=93)
        items.append((f, sec))
    total, at, lst = sum(s for _, s in items), 0, []
    for f, sec in items:  # コマの切れ目に丸めて、ずれを溜めない
        a, at = round(at * 30), at + sec
        lst.append(f"file '{f}'\nduration {(round(at * 30) - a) / 30:.6f}")
    (OUT / "list.txt").write_text("\n".join(lst) + f"\nfile '{items[-1][0]}'\n")
    print(f"{len(items)} 枚、{total:.2f} 秒", flush=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "list.txt"), "-i", str(RADIO / "out/all-all-normal.mp3"),
                    "-vf", "fps=30,format=yuv420p", "-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT / "video.mp4")], check=True, stdin=subprocess.DEVNULL)


def sheet():
    im = Image.new("RGB", (5 * 480, 10 * 270), BG)
    for i, s in enumerate(make.ALL):
        line = next(r for r in STORIES[s][1] if isinstance(r, str))
        im.paste(subtitle(frame(s), line).resize((480, 270), Image.LANCZOS), (i % 5 * 480, i // 5 * 270))
    im.save(OUT / "sheet.jpg", quality=90)


if __name__ == "__main__":
    what, *slugs = sys.argv[1:]
    (OUT / "maps").mkdir(parents=True, exist_ok=True)
    if what == "water":
        water()
    elif what == "maps":
        for s in slugs or make.ALL:
            base(s).save(OUT / f"maps/{s}.png")
            print(s, flush=True)
    else:
        {"sheet": sheet, "video": video}[what]()
