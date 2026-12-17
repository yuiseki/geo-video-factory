"""Put the opening together: the map half (rendered), the Earth and the Moon to scale (drawn here), everything that
runs across both (the counters, the four kinds of road, subtitles, the credit bar) and the narration.

    python3 compose.py [--stills 2]     # --stills: a contact sheet every N seconds instead of the video

Reads out/timeline.json (make_opening_shot.py), out/map/frames/*.jpg (the renderer, --layer map), the narration in
out/voice/, assets/earth_bluemarble_4096.jpg, assets/moon_lroc_color_1k.jpg and assets/roads/*.png.
Writes candidates/opening.mp4 (1920x1080, 30 fps, H.264 + MP3 so VS Code can play it).

The Earth and the Moon are to one scale: 6,371 km and 1,737 km radii, 384,400 km apart (the mean distance).
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, FPS = 1920, 1080, 30
R_EARTH, R_MOON, MOON_KM, EXPRESSWAY_KM = 6371.0, 1737.4, 384_400, 9_201
# the first part's tower: the 23 wards' buildings stacked (stack-tokyo-buildings, PLATEAU 2025, counted by part; by
# record it is 17,137 km, the same to the eye at this scale). Never written on screen.
BUILDINGS_KM = 17_755
CORAL = (255, 102, 85)                  # the tower from the first part
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
COLOURS = {"expressway": (255, 122, 26), "national": (79, 195, 255), "prefectural": (123, 224, 123),
           "municipal": (240, 240, 240)}
KINDS = [("expressway", "高速道路"), ("national", "国道"), ("prefectural", "都道府県道"), ("municipal", "市町村道")]
# the distance to the Moon is used for the scale only, never shown (the owner, 2026-12-15)
CREDIT = ("建物: 国土交通省 PLATEAU (2025 年度)、道路: © OpenStreetMap contributors (2026-08-31)、延長: 国土交通省「道路統計年報 2025」、"
          "空中写真・標高: 国土地理院、衛星画像: NASA Blue Marble (NASA GIBS)、月: NASA SVS「CGI Moon Kit」、"
          "VOICEVOX:四国めたん")
# where the map's last frame puts the globe (measured on out/map-handoff): centre, radius, and the latitude at its
# centre (MapLibre's low-zoom globe sits Japan above the centre)
GLOBE_C, GLOBE_R, GLOBE_LAT = (957.0, 538.5), 155.5, -12.3

_fonts: dict = {}


def font(size, bold=False):
    k = (size, bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT, size, index=0)
    return _fonts[k]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ramp(t, a, d=0.35):
    return ease((t - a) / d)


# ---------------------------------------------------------------- the Earth and the Moon
class Space:
    def __init__(self, tl):
        self.tl = tl
        tex = Image.open(HERE / "assets" / "earth_bluemarble_4096.jpg").convert("RGBA")
        meta = json.loads((HERE.parent / "trial" / "out" / "road_raster" / "layers.json").read_text())
        w0, s0, e0, n0 = meta["bbox"]
        box = (round((w0 + 180) / 360 * tex.width), round((90 - n0) / 180 * tex.height),
               round((e0 + 180) / 360 * tex.width), round((90 - s0) / 180 * tex.height))
        for name in ["prefectural", "municipal", "national", "expressway"]:
            layer = Image.open(HERE / "assets" / "roads" / f"{name}.png").resize((box[2] - box[0], box[3] - box[1]),
                                                                                 Image.BOX)
            a = np.asarray(layer).astype(np.float32)
            a[..., 3] = np.clip(a[..., 3] * 2.2, 0, 255)        # thin lines fade when shrunk; keep Japan glowing
            tex.alpha_composite(Image.fromarray(a.astype(np.uint8)), box[:2])
        t = np.asarray(tex.convert("RGB")).astype(np.float32) / 255
        self.earth = t * 0.42 + np.array([22, 22, 29]) / 255 * 0.58     # the map's dark veil
        self.moon = np.asarray(Image.open(HERE / "assets" / "moon_lroc_color_1k.jpg").convert("RGB")).astype(
            np.float32) / 255

    @staticmethod
    def sphere(img, tex, cx, cy, r, lon0, lat0, light=(-0.55, -0.25, 0.8), amb=0.35):
        """An orthographic sphere of radius r px at (cx, cy) facing (lon0, lat0), drawn into img (float HxWx3)."""
        if r < 0.5:
            return
        x0, x1 = max(0, int(cx - r - 2)), min(W, int(cx + r + 3))
        y0, y1 = max(0, int(cy - r - 2)), min(H, int(cy + r + 3))
        if x0 >= x1 or y0 >= y1:
            return
        ss = 3                                                    # supersample the edge
        yy, xx = np.mgrid[y0:y1:1 / ss, x0:x1:1 / ss]
        nx, ny = (xx + 0.5 / ss - cx) / r, -(yy + 0.5 / ss - cy) / r
        rho2 = nx * nx + ny * ny
        inside = rho2 <= 1
        nz = np.sqrt(np.clip(1 - rho2, 0, 1))
        p0, l0 = math.radians(lat0), math.radians(lon0)
        lat = np.arcsin(np.clip(nz * math.sin(p0) + ny * math.cos(p0), -1, 1))
        lon = l0 + np.arctan2(nx, nz * math.cos(p0) - ny * math.sin(p0))
        th, tw = tex.shape[:2]
        u = ((np.degrees(lon) + 180) % 360 / 360 * tw).astype(int) % tw
        v = np.clip(((90 - np.degrees(lat)) / 180 * th).astype(int), 0, th - 1)
        col = tex[v, u]
        lx, ly, lz = light
        n = math.sqrt(lx * lx + ly * ly + lz * lz)
        shade = amb + (1 - amb) * np.clip((nx * lx + ny * -ly + nz * lz) / n, 0, 1)
        col = col * shade[..., None] * inside[..., None]
        cov = inside.astype(np.float32)
        hh, ww = (y1 - y0), (x1 - x0)
        col = col.reshape(hh, ss, ww, ss, 3).mean((1, 3))
        cov = cov.reshape(hh, ss, ww, ss).mean((1, 3))
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - cov[..., None]) + col

    def frame(self, t):
        """The Earth handed over from the map, pulling back until the Moon is in frame, all to one scale."""
        tl = self.tl
        t0 = tl["handoff"]
        # before the map: the first part's last picture, already pulled back (u = 1)
        u = 1.0 if t < tl["map_start"] else ease((t - t0 - 0.1) / 2.4)
        s0 = GLOBE_R / R_EARTH                                    # px per km at the hand-off
        ex_end, mx_end, y_end = 250.0, 1700.0, 640.0
        s1 = (mx_end - ex_end) / MOON_KM
        s = math.exp(math.log(s0) + (math.log(s1) - math.log(s0)) * u)
        s *= 1 + 0.03 * ease((t - tl["promise"]) / 6)          # a slow push in under the last line
        ex = GLOBE_C[0] + (ex_end - GLOBE_C[0]) * u
        ey = GLOBE_C[1] + (y_end - GLOBE_C[1]) * u
        lat = GLOBE_LAT + (20 - GLOBE_LAT) * u                    # turns Japan toward us as it shrinks
        img = np.zeros((H, W, 3), np.float32)
        lift = 1 + 1.3 * u                                        # tiny far spheres need light to be seen
        self.sphere(img, np.clip(self.earth * lift, 0, 1), ex, ey, R_EARTH * s, 136.6, lat)
        mx = ex + MOON_KM * s
        self.sphere(img, np.clip(self.moon * (1 + 0.5 * u), 0, 1), mx, ey, R_MOON * s, 0, 0, amb=0.45)
        return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)), (ex, ey, s, mx)


# ---------------------------------------------------------------- drawing helpers
def text(d, xy, s, size, fill=(255, 255, 255), anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    f = font(size, bold)
    fill = tuple(fill[:3]) + (int(255 * alpha),)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke,
           stroke_fill=(0, 0, 0, int(220 * alpha)) if stroke else None)


def kms(v):
    return f"{v:,.0f}"


def hud(t, tl, space_geo):
    """Everything that is not the map: a transparent RGBA layer."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    L = {l["key"]: l for l in tl["lines"]}
    at = lambda k, kana=None: L[k]["start"] + (0 if kana is None else next(x for a, x in L[k]["phrases"] if a.startswith(kana)))
    legend_on = at("but", "ニホンノ") + 0.3
    gone = 1 - ramp(t, legend_on - 0.4, 0.4)                   # the first-half panel hands over to the legend

    # where we are (the opening's first seconds)
    m0 = tl["map_start"]
    a = ramp(t, m0 + 0.6) * (1 - ramp(t, m0 + 4.4, 0.5))
    text(d, (72, 70), "吹田ジャンクション", 54, alpha=a, stroke=4)
    text(d, (76, 140), "大阪府吹田市", 30, fill=(220, 228, 240), alpha=a, bold=True, stroke=3)

    # the expressways' total, counted up as the peeled line runs out (it stops short before "あれ？")
    a0, a1 = tl["arc"]
    a = ramp(t, a0 - 0.2) * gone
    if a > 0:
        v = EXPRESSWAY_KM * min(max((t - a0) / (a1 - a0), 0), 1)
        text(d, (72, 66), "高速道路 (高速自動車国道)", 30, fill=COLOURS["expressway"], alpha=a, bold=True, stroke=3)
        text(d, (68, 104), kms(v), 108, alpha=a, stroke=5)
        text(d, (72 + font(108).getlength(kms(EXPRESSWAY_KM)) + 14, 166), "km", 48, alpha=a, stroke=4)
    # laps of the Earth: the drop, said as a number
    l0 = at("lap", "チキュウオ")
    a = ramp(t, l0) * gone
    if a > 0:
        laps = tl["lap_frac"] * ease((t - l0) / 0.8)
        text(d, (72, 270), "地球を", 40, alpha=a, stroke=4)
        text(d, (200, 250), f"{laps:.2f}", 72, fill=COLOURS["expressway"], alpha=a, stroke=5)
        text(d, (200 + font(72).getlength("0.00") + 12, 270), "周", 40, alpha=a, stroke=4)

    # the four kinds of road: a row each, lit on its word; the lengths stay hidden
    if t >= legend_on:
        for i, (k, name) in enumerate(KINDS):
            y = 70 + i * 74
            on = ramp(t, tl["lit"][k], 0.5) if k != "expressway" else 1
            rowa = ramp(t, legend_on + i * 0.12, 0.4)
            c = COLOURS[k]
            d.rounded_rectangle((72, y + 8, 112, y + 48), 6, outline=c + (int(255 * rowa),), width=3,
                                fill=c + (int(255 * rowa * on),))
            grey = tuple(int(150 + (255 - 150) * on) for _ in range(3))
            text(d, (132, y + 2), name, 44, fill=grey, alpha=rowa, stroke=4)
            val = f"{kms(EXPRESSWAY_KM)} km" if k == "expressway" else "？"
            text(d, (470, y + 6), val, 40, fill=c if on > 0.5 else (170, 170, 170), alpha=rowa, stroke=4)

    # the Earth and the Moon
    if space_geo is not None:
        ex, ey, s, mx = space_geo
        r = R_EARTH * s
        x0 = ex + r + 2
        yb = ey - 14                                            # the buildings' tower, just above the road line
        if t < tl["map_start"]:
            # where the first part ended: its tower of buildings stops far short of the Moon; then "道路なら？"
            pa = ramp(t, 0.2, 0.6) * (1 - ramp(t, tl["map_start"] - 0.6, 0.5))
            g0 = at("recap", "トオキョオノ")
            grow = ease((t - g0) / 2.2)
            xb = x0 + BUILDINGS_KM * s * grow
            if grow > 0:
                d.line((x0, yb, xb, yb), fill=CORAL + (int(255 * pa),), width=7)
                text(d, (x0 - 6, ey + 34), "東京の建物を積んだ塔 (前編)", 30, fill=CORAL, alpha=pa * grow, bold=True,
                     stroke=3)
            xs = np.arange(x0 + BUILDINGS_KM * s + 18, mx - R_MOON * s - 14, 22)
            dots = ease((t - g0 - 2.2) / 1.0)
            for x in xs:
                if dots > 0 and (x - xs[0]) / max(1, xs[-1] - xs[0]) <= dots:
                    d.ellipse((x - 3, yb - 3, x + 3, yb + 3), fill=(200, 210, 230, int(200 * pa)))
            text(d, (mx, ey - 46), "月", 44, alpha=pa, anchor="ms", stroke=4)
            text(d, (ex, ey - 46), "地球", 44, alpha=pa, anchor="ms", stroke=4)
            tq = at("roads", "ドオロナラ")
            qa = ramp(t, tq, 0.3) * pa
            if qa > 0:
                k = 0.8 + 0.2 * ease((t - tq) / 0.45)
                text(d, ((x0 + mx) / 2, ey - 70), "道路なら？", int(120 * k), fill=COLOURS["expressway"], alpha=qa,
                     anchor="ms", stroke=6)
        else:
            # back from the map: the line of expressways from the Earth beside the buildings' tower, the gap to the
            # Moon, the question
            sa = ramp(t, tl["handoff"] + 2.0, 0.6)
            if sa > 0:
                d.line((x0, yb, x0 + BUILDINGS_KM * s, yb), fill=CORAL + (int(255 * sa),), width=7)
                grow = ease((t - tl["handoff"] - 2.1) / 0.8)
                x1 = x0 + EXPRESSWAY_KM * s * grow
                d.line((x0, ey + 2, x1, ey + 2), fill=COLOURS["expressway"] + (int(255 * sa),), width=7)
                text(d, (x0 - 6, ey + 38), f"高速道路 {kms(EXPRESSWAY_KM)} km", 30, fill=COLOURS["expressway"],
                     alpha=sa * grow, bold=True, stroke=3)
                text(d, (x0 - 6, ey + 76), "東京の建物を積んだ塔 (前編)", 26, fill=CORAL, alpha=sa, bold=True, stroke=3)
                # the rest of the way, dotted
                xs = np.arange(x1 + 18, mx - R_MOON * s - 14, 22)
                for i, x in enumerate(xs):
                    if (x - x1) / max(1, mx - x1) <= ease((t - tl["handoff"] - 2.6) / 1.0):
                        d.ellipse((x - 3, ey - 1, x + 3, ey + 5), fill=(200, 210, 230, int(200 * sa)))
                text(d, (mx, ey - 46), "月", 44, alpha=sa, anchor="ms", stroke=4)
                text(d, (ex, ey - 46), "地球", 44, alpha=sa, anchor="ms", stroke=4)
                tq = max(at("where", "トドクデショオカ"), tl["handoff"] + 3.0)   # after the dots have reached the Moon
                qa = ramp(t, tq, 0.3)
                if qa > 0:
                    k = 0.7 + 0.3 * ease((t - tq) / 0.45)
                    text(d, ((x1 + mx) / 2, ey - 40), "？", int(190 * k), fill=(255, 255, 255), alpha=qa,
                         anchor="ms", stroke=6)

    # what was counted, on the words that name it
    if "promise" in L:
        for j, (kana, head, sub) in enumerate([("クニノ", "国の統計", "国土交通省「道路統計年報 2025」"),
                                                ("オオプン", "OpenStreetMap", "2026年8月31日の日本の地図")]):
            ca = ramp(t, at("promise", kana), 0.4)
            if ca > 0:
                x = W / 2 - 430 + j * 460
                y = 800 - 16 * (1 - ca)
                d.rounded_rectangle((x, y, x + 400, y + 120), 14, fill=(22, 22, 29, int(230 * ca)),
                                    outline=(120, 140, 180, int(255 * ca)), width=2)
                text(d, (x + 200, y + 50), head, 40, anchor="ms", alpha=ca)
                text(d, (x + 200, y + 96), sub, 22, fill=(190, 200, 222), anchor="ms", alpha=ca, bold=True)
    # subtitles
    for l in tl["lines"]:
        if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
            rows = [l["text"]]
            if font(46).getlength(l["text"]) > W - 160:        # too wide: two rows
                cuts = [i + 1 for i, ch in enumerate(l["text"][:-1]) if ch == "。"] or \
                    [i + 1 for i, ch in enumerate(l["text"]) if ch == "、"]       # a full stop first, else a comma
                k = min(cuts, key=lambda i: abs(i - len(l["text"]) / 2))
                rows = [l["text"][:k], l["text"][k:]]
            for j, row in enumerate(rows):
                text(d, (W / 2, 1000 - 56 * (len(rows) - 1 - j)), row, 46, anchor="ms", stroke=5)
    # the credit bar, always at the bottom
    d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
    f = font(15, True)
    size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
    text(d, (W / 2, H - 9), CREDIT, size, fill=(160, 172, 196), anchor="ms", bold=True)
    return im


def audio(tl, out: Path):
    """The narration on one track, each line at its start."""
    rate, total = 24000, tl["total"]
    track = np.zeros(int(rate * (total + 1)), np.float32)
    for l in tl["lines"]:
        with wave.open(str(HERE / l["wav"])) as w:
            rate = w.getframerate()
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
        i = int(l["start"] * rate)
        track[i:i + len(a)] += a[: len(track) - i]
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.clip(track, -32768, 32767).astype(np.int16).tobytes())


RIM = np.array([150, 200, 255], np.float32)            # a pale sky blue: the Earth's outline glows faintly (owner)


def rim_glow(base: Image.Image) -> Image.Image:
    """A soft glow round the globe of the map half, so the dark (veiled) Earth still reads against space.
    The map layer's space is pure black; the globe is every pixel that is not. Nothing is added while the map fills
    the frame (no space is seen)."""
    from PIL import ImageFilter
    a = np.asarray(base).astype(np.float32)
    small = Image.fromarray(((a.max(axis=2) > 8) * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX)
    m = np.asarray(small, np.float32) / 255
    if m.mean() > 0.97 or m.mean() < 0.002:
        return base
    wide = np.asarray(small.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
    near = np.asarray(small.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    halo = wide * (1 - m) * 1.4 + (1 - near) * m * 0.9      # outside the limb, and its inner edge, with no gap
    halo = np.asarray(Image.fromarray((np.clip(halo, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                      np.float32)[..., None] / 255
    out = a + (RIM - a) * halo * 0.55
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    tl["promise"] = next(l["start"] for l in tl["lines"] if l["key"] == "promise")
    frames = sorted((HERE / "out" / "map" / "frames").glob("*.jpg"))
    space = Space(tl)
    n = int(round(tl["total"] * FPS))
    fade0, fade1 = tl["handoff"], tl["handoff"] + 0.8
    m0 = tl["map_start"]
    in0 = m0 - 0.6                                       # the first part's picture cross-fades into the junction
    j0 = int(round(m0 * FPS))

    def frame(i):
        t = i / FPS
        geo, base = None, None
        if in0 <= t < fade1:
            j = min(max(i - j0, 0), len(frames) - 1)
            base = rim_glow(Image.open(frames[j]).convert("RGB"))
        if t < m0 or t >= fade0:
            sp, geo = space.frame(t)
            if base is None:
                base = sp
            elif t < m0:
                base = Image.blend(sp, base, ease((t - in0) / (m0 - in0)))
            else:
                base = Image.blend(base, sp, ease((t - fade0) / (fade1 - fade0)))
        im = base.convert("RGBA")
        im.alpha_composite(hud(t, tl, geo))
        return im.convert("RGB")

    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    if args.stills:
        ts = np.arange(0, tl["total"], args.stills)
        sheet = Image.new("RGB", (4 * 480, math.ceil(len(ts) / 4) * 270))
        for k, t in enumerate(ts):
            sheet.paste(frame(int(t * FPS)).resize((480, 270), Image.LANCZOS), ((k % 4) * 480, (k // 4) * 270))
        sheet.save(HERE / "out" / "compose-stills.jpg", quality=88)
        print(HERE / "out" / "compose-stills.jpg")
        return
    wav = HERE / "out" / "narration.wav"
    audio(tl, wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-shortest", str(out / "opening.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    p.wait()
    print(out / "opening.mp4", n / FPS)


if __name__ == "__main__":
    main()
