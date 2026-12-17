"""3. ことばの境目 (線 3/11).

    python render.py            # candidates/ch03.mp4
    python render.py --stills   # candidates/stills.jpg

Scenes (times are voice.wav seconds; word times were read from silences in voice.wav):
  map    0.0-17.1  中部。緑の線を北から引き、糸魚川と浜名湖の点、「糸魚川・浜名湖線」の札
  illus 17.1-26.4  いらすとや 2 組 (西と東)、吹き出しに「しあさって」「居る」「うろこ」、「この線を境に」で緑の線
  map   26.4-39.2  線の東を緑で薄く塗り、新潟・長野・山梨・静岡の県境を名前に合わせて灯す、浜名湖へ寄って湖西市
  card  39.2-45.8  ことばの線の東 6612万人、西 6002万人 (数え上がる)
  chart 45.8-48.9  東の割合の横棒 3 本目 (52.4%)
  map   48.9-end   電気、地面、ことばの 3 本を太くし、光が糸魚川から静岡県へ 3 本並んで南へ抜ける
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403
from common import CACHE, LINES, BG, REPO  # noqa: E402

from shapely.geometry import LineString, box  # noqa: E402

CHAP = 3
META = load_lines(CHAP)
LN = META["lines"]
TOTAL = META["total"]

PREV = ["freq", "istl"]
LIT = ["freq", "istl", "dialect"]
MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
ILLUS = REPO / "tmp/.cache/irasutoya"

CAM_CHUBU = (138.05, 35.95, 150)
CAM_HAMANA = (137.62, 34.95, 380)

# word times (from silencedetect on voice.wav)
T_NAME = LN[0]["start"]          # 「3本目は、ことばの境目です。」
T_ITOI, T_HAMA, T_SENNAME = 5.50, 7.54, 14.15
T_SHIA, T_IRU, T_UROKO, T_SAKAI = 18.24, 19.44, 20.30, 22.94
T_PREF = {"15": (29.75, "新潟"), "20": (30.65, "長野"), "19": (31.56, "山梨"), "22": (32.50, "静岡")}
T_SHIZ_KEN, T_KOSAI = 34.15, 35.53
T_EAST, T_WEST, T_PCT = 41.35, 44.16, 46.08
T_DENKI, T_JIMEN, T_KOTOBA, T_FROM, T_TO = 49.31, 50.27, 51.05, 52.54, 54.94

PLACES = {
    "糸魚川": (137.86, 37.04),
    "浜名湖": (137.60, 34.76),
    "湖西市": (137.53, 34.72),
}


# ---------- helpers ----------

def draw_cut(frame: Image.Image, cam, lid: str, top: float, bottom: float, width: float, alpha: float = 1.0,
             glow: bool = True, colour=None) -> None:
    """Draw the part of a line between latitudes bottom..top (reveals north to south as bottom falls)."""
    if alpha <= 0 or top <= bottom:
        return
    col = colour or LINES[lid][0]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    clip = box(120, bottom, 160, top)
    for pts in line_parts()[lid]:
        g = LineString(pts).intersection(clip)
        geoms = [g] if g.geom_type == "LineString" else list(getattr(g, "geoms", []))
        for gg in geoms:
            if gg.geom_type != "LineString" or gg.is_empty:
                continue
            sp = [to_screen(cam, *p) for p in gg.coords]
            if len(sp) > 1:
                if glow:
                    d.line(sp, fill=(0, 0, 0, int(150 * alpha)), width=int(width + 5), joint="curve")
                d.line(sp, fill=col + (int(255 * alpha),), width=int(round(width)), joint="curve")
    frame.paste(ov, (0, 0), ov)


N_TOP, S_BOT = 37.12, 34.55


def reveal(t, t0, t1):
    """Latitude of the south end of a line being drawn from the north, t0..t1."""
    return lerp(N_TOP, S_BOT, ramp(t, t0, t1))


@lru_cache(None)
def pref_polys() -> dict:
    gj = json.loads((CACHE / "land.geojson").read_text())
    out = {}
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out[f["properties"]["pref"]] = [p[0] for p in polys if len(p[0]) > 30]
    return out


def pref_outline(frame, cam, code, alpha):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for ring in pref_polys()[code]:
        d.line([to_screen(cam, *c) for c in ring], fill=(255, 255, 255, int(220 * alpha)), width=3, joint="curve")
    frame.paste(ov, (0, 0), ov)


def label(frame, cam, lon, lat, text, alpha=1.0, size=36, colour=(255, 255, 255)):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    text_box(d, to_screen(cam, lon, lat), text, size=size, fill=colour)
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def plain_bg() -> Image.Image:
    return _plain().copy()


@lru_cache(None)
def _plain() -> Image.Image:
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    r = np.sqrt(x ** 2 * 0.6 + (y - 0.45) ** 2)
    k = np.clip(1.25 - r, 0.5, 1.0)[..., None]
    top = np.array([22, 22, 29], np.float32)
    return Image.fromarray((np.ones((H, W, 1), np.float32) * top * k).astype(np.uint8))


@lru_cache(None)
def illus(name: str, width: int) -> Image.Image:
    im = Image.open(ILLUS / name).convert("RGBA")
    return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)


# ---------- scenes ----------

def scene_intro(t):
    cam = CAM_CHUBU
    f = night(cam)
    for lid in PREV:
        draw_line(f, cam, lid, width=3, alpha=0.55)
    draw_cut(f, cam, "dialect", N_TOP, reveal(t, T_NAME + 0.4, T_NAME + 2.6), 6)
    pin(f, cam, *PLACES["糸魚川"], "新潟県 糸魚川", alpha=ramp(t, T_ITOI, T_ITOI + 0.3), offset=(-60, -46))
    pin(f, cam, *PLACES["浜名湖"], "静岡県 浜名湖", alpha=ramp(t, T_HAMA, T_HAMA + 0.3), offset=(-40, 52))
    label(f, cam, 136.55, 35.95, "糸魚川・浜名湖線", alpha=ramp(t, T_SENNAME, T_SENNAME + 0.3), size=40,
          colour=LINES["dialect"][0])
    return f, MAP_CREDIT


def bubble(d: ImageDraw.ImageDraw, cx, top, words, t):
    """A speech bubble whose rows appear as the words are said."""
    shown = [(w, ramp(t, tw, tw + 0.25)) for w, tw in words if t >= tw]
    if not shown:
        return
    a = min(1.0, ramp(t, words[0][1] - 0.15, words[0][1] + 0.15))
    bw, rowh = 420, 74
    bh = rowh * len(words) + 36
    l, r, b = cx - bw / 2, cx + bw / 2, top + bh
    d.rounded_rectangle((l, top, r, b), radius=34, fill=(255, 255, 255, int(240 * a)))
    d.polygon([(cx - 26, b - 2), (cx + 26, b - 2), (cx, b + 34)], fill=(255, 255, 255, int(240 * a)))
    for i, (w, u) in enumerate(shown):
        d.text((cx, top + 18 + rowh * i + rowh / 2), w, font=font(56), fill=(22, 22, 29, int(255 * u)), anchor="mm")


def scene_illus(t):
    f = plain_bg()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    words = [("しあさって", T_SHIA), ("居る", T_IRU), ("うろこ", T_UROKO)]
    xl, xr, xline = 560, 1220, 890
    for cx, name in ((xl, "osyaberi_obaasan2.png"), (xr, "osyaberi_ojiisan.png")):
        im = illus(name, 470)
        ov.paste(im, (int(cx - im.width / 2), 862 - im.height), im)
        bubble(d, cx, 118, words, t)
    # the line drawn top to bottom at 「この線を境に」
    u = ramp(t, T_SAKAI, T_SAKAI + 0.9)
    if u > 0:
        col = LINES["dialect"][0]
        d.line((xline, 70, xline, 70 + (860 - 70) * u), fill=(0, 0, 0, 150), width=15)
        d.line((xline, 70, xline, 70 + (860 - 70) * u), fill=col + (255,), width=9)
        a = ramp(t, T_SAKAI + 0.5, T_SAKAI + 0.9)
        for cx, txt in ((xl, "ことばの線の西"), (xr, "ことばの線の東")):
            text_box(d, (cx, 70), txt, size=36, fill=(255, 255, 255, int(255 * a)), bg=(22, 22, 29, int(200 * a)))
    f.paste(ov, (0, 0), ov)
    return f, "イラスト: いらすとや"


def scene_pref(t):
    cam = cam_lerp(CAM_CHUBU, CAM_HAMANA, ramp(t, T_SHIZ_KEN, T_KOSAI))
    f = night(cam)
    f = tint(f, cam, "dialect", ramp(t, T_PREF["15"][0], T_PREF["15"][0] + 0.6))
    for lid in PREV:
        draw_line(f, cam, lid, width=3, alpha=0.55)
    draw_line(f, cam, "dialect", width=6)
    pos = {"15": (138.95, 37.45), "20": (138.05, 36.15), "19": (138.62, 35.62), "22": (138.30, 35.10)}
    zoomed = ramp(t, T_SHIZ_KEN, T_SHIZ_KEN + 0.5)
    for code, (tc, name) in T_PREF.items():
        a = ramp(t, tc, tc + 0.3)
        pref_outline(f, cam, code, a * (1 - 0.7 * zoomed) if code != "22" else a)
        label(f, cam, *pos[code], name, alpha=a * (1 - zoomed), size=40)
    pin(f, cam, *PLACES["浜名湖"], "浜名湖", alpha=ramp(t, T_KOSAI, T_KOSAI + 0.3), offset=(60, -50))
    pin(f, cam, *PLACES["湖西市"], "湖西市", alpha=ramp(t, T_KOSAI + 0.9, T_KOSAI + 1.2), offset=(-40, 56))
    return f, MAP_CREDIT


def scene_card(t):
    f = plain_bg()
    e = SPLIT["dialect"]["east"]
    w = SPLIT["dialect"]["west"]
    ue, uw = ramp(t, T_EAST, T_EAST + 1.4), ramp(t, T_WEST, T_WEST + 1.2)
    rows = [("ことばの線の東 " + (man(int(e * ue)) if ue > 0 else "　"), (255, 255, 255)),
            ("ことばの線の西 " + (man(int(w * uw)) if uw > 0 else "　"), (255, 255, 255))]
    card(f, rows, y=460, size=72, gap=120)
    return f, POP_CREDIT


def scene_chart(t):
    f = plain_bg()
    chart(f, LIT, grow={"dialect": ramp(t, T_PCT, T_PCT + 1.4)})
    return f, POP_CREDIT


def scene_three(t):
    cam = CAM_CHUBU
    f = night(cam)
    for lid, tn in (("freq", T_DENKI), ("istl", T_JIMEN)):
        u = ramp(t, tn, tn + 0.4)
        draw_line(f, cam, lid, width=lerp(3, 6, u), alpha=lerp(0.55, 1.0, u))
    draw_line(f, cam, "dialect", width=6)
    # a glow that runs down the three lines together, Itoigawa to Shizuoka
    if T_FROM <= t <= T_TO + 1.9:
        c = reveal(t, T_FROM, T_TO + 1.6)
        fade = 1 - ramp(t, T_TO + 1.4, T_TO + 1.9)
        for lid in LIT:
            draw_cut(f, cam, lid, c + 0.45, c, 16, alpha=0.45 * fade, glow=False)
            draw_cut(f, cam, lid, c + 0.25, c, 9, alpha=1.0 * fade, glow=False)
    for lid, tn, lon, lat in (("freq", T_DENKI, 139.05, 36.30), ("istl", T_JIMEN, 138.55, 35.75),
                              ("dialect", T_KOTOBA, 137.05, 36.10)):
        label(f, cam, lon, lat, LINES[lid][1], alpha=ramp(t, tn, tn + 0.3), size=36, colour=LINES[lid][0])
    pin(f, cam, *PLACES["糸魚川"], "新潟県 糸魚川", alpha=ramp(t, T_FROM + 0.4, T_FROM + 0.7), offset=(-60, -46))
    label(f, cam, 138.0, 34.45, "静岡県", alpha=ramp(t, T_TO, T_TO + 0.3), size=40)
    return f, MAP_CREDIT


SCENES = [  # (start, function); each crossfades into the next over XF seconds before its start
    (0.0, scene_intro),
    (17.1, scene_illus),
    (26.4, scene_pref),
    (39.2, scene_card),
    (45.8, scene_chart),
    (48.9, scene_three),
]
XF = 0.4


def make_frame(t: float) -> Image.Image:
    i = max(k for k, (s, _) in enumerate(SCENES) if s <= t)
    f, cred = SCENES[i][1](t)
    if i + 1 < len(SCENES) and t > SCENES[i + 1][0] - XF:
        u = ease((t - (SCENES[i + 1][0] - XF)) / XF)
        g, cred2 = SCENES[i + 1][1](t)
        f = Image.blend(f, g, u)
        if u >= 0.5:
            cred = cred2
    panel(f, LIT, {"dialect": ramp(t, T_NAME, T_NAME + 0.4)})
    subtitle(f, line_at(LN, t))
    credit(f, cred)
    return f


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills(CHAP, make_frame))
    elif "--at" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--at") + 1:]]
        for x in ts:
            p = Path(__file__).resolve().parent / "candidates" / f"at_{x:05.1f}.jpg"
            p.parent.mkdir(exist_ok=True)
            make_frame(x).save(p, quality=88)
            print(p)
    else:
        print(write_video(CHAP, make_frame))
