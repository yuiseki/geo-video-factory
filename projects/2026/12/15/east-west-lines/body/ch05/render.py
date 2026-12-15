"""5. 天気と古代の関所の境目 (線 6/11 気象庁、7/11 三関).

    python render.py            # candidates/ch05.mp4
    python render.py --stills   # candidates/stills.jpg
    python render.py --at 20 50 # candidates/at_NNN.N.jpg

Scenes (times are voice.wav seconds; word times were read from silences in voice.wav):
  map    0.0-24.6  中部と近畿。前の 5 本を細く、「気象庁」で橙の線を北から引き、東側を橙で薄く塗る。
                   関東甲信・北陸・東海の札、富山から三重までの 6 県の県境を名前に合わせて灯す
  card  24.6-36.0  気象庁の線の東 8041万人、西 4574万人、東の割合 63.7%
  map   36.0-42.7  5 本の束を太くして「静岡」、関ヶ原へ矢印が走り、束が沈んで橙の線が太る (目が西へ動く)
  map   42.7-64.0  関ヶ原に寄る。紫の線を北から引き、不破関・鈴鹿関・愛発関の点、「三関」の札、県名を足す
  photo 64.0-72.0  不破関跡 (岐阜県関ケ原町)
  図    72.0-91.1  「関東」の範囲: 三関の東 (紫で塗る)、逢坂の関の東、箱根の関の東と東へ縮む。名古屋の点
  card  91.1-98.5  三関の線の東 8017万人、西 4597万人
  chart 98.5-end   東の割合の横棒 7 本。6 本目と 7 本目が伸び、2 本を括弧でくくる
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403
from common import CACHE, LINES, BG, _mesh, _grid  # noqa: E402

from shapely.geometry import LineString, box  # noqa: E402

CHAP = 5
META = load_lines(CHAP)
LN = META["lines"]
TOTAL = META["total"]
HERE = Path(__file__).resolve().parent

PREV = ["freq", "istl", "dialect", "ntt", "meti"]
LIT = PREV + ["jma", "sangen"]
MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
FIG_CREDIT = POP_CREDIT + " / 関東の範囲は模式図 (逢坂と箱根は経線で区切った)"
PHOTO = CACHE / "photos" / "ch05_fuwanoseki_crop.jpg"
PHOTO_META = json.loads((HERE / "credits.json").read_text())[0] if (HERE / "credits.json").exists() else None

GREY = (200, 206, 222)            # not a line colour: arrows, dashed meridians
KANTO = (120, 150, 210)           # not a line colour: the 関東 of 逢坂 and 箱根

# ---------- word times (silencedetect on voice.wav) ----------
T_JMA = LN[1]["start"]            # 「気象庁の季節の天気予報では…」 the line is named here
T_KANTOKOSHIN, T_HOKURIKU, T_TOKAI = 14.24, 15.79, 16.76
T_PREF = {"16": 17.89, "17": 18.62, "18": 19.52, "21": 20.42, "23": 21.07, "24": 21.96}
T_E1, T_W1, T_P1 = 27.02, 29.66, 32.62
T_SHIZ, T_SEKI, T_IKKI = 37.10, 38.78, 40.68
T_SANGEN = LN[5]["start"]         # 「7本目は、古代の関所の線です。」
T_FUWA, T_SUZUKA, T_ARACHI, T_SANKAN = 48.40, 49.60, 50.83, 54.41
T_FUWA2, T_SUZUKA2, T_ARACHI2 = 56.39, 59.48, 61.35
T_KANTO, T_EAST3, T_NAGOYA = 72.09, 74.81, 79.33
T_OSAKA, T_HAKONE, T_IMA = 83.90, 87.05, 88.81
T_E2, T_W2, T_P2, T_ONAJI = 93.45, 95.86, 98.85, 101.65

PREF_NAME = {"16": ("富山", 137.25, 36.62), "17": ("石川", 136.68, 36.45), "18": ("福井", 136.22, 35.95),
             "21": ("岐阜", 137.05, 35.80), "23": ("愛知", 137.22, 35.05), "24": ("三重", 136.40, 34.45)}
GATES = {  # name, lon, lat, place (said in the next line), label side
    "fuwa": ("不破関", 136.47, 35.36, "岐阜県関ケ原町", (1, 0)),
    "suzuka": ("鈴鹿関", 136.39, 34.86, "三重県亀山市", (1, 0)),
    "arachi": ("愛発関", 136.07, 35.55, "福井県", (-1, 0)),
}
OSAKA = (135.86, 35.00)
HAKONE = (139.02, 35.19)
NAGOYA = (136.88, 35.17)
SHIZUOKA = (138.38, 34.98)
SEKIGAHARA = (136.47, 35.36)

CAM_A = (137.15, 35.75, 205)
CAM_BUNDLE = (137.75, 35.55, 250)
CAM_JMA = (137.05, 35.45, 250)
CAM_SEKI = (136.35, 35.22, 430)
CAM_FIG = (137.75, 35.65, 190)


def round_man(n: int) -> str:
    """Rounded to 万 like the narration (common.man truncates: 80407611 -> 8040万人, said 8041万人)."""
    return f"{round(n / 10000)}万人"


# ---------- helpers ----------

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


def label(frame, cam, lon, lat, text, alpha=1.0, size=36, colour=(255, 255, 255), dx=0, dy=0, anchor="mm"):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x, y = to_screen(cam, lon, lat)
    text_box(d, (x + dx, y + dy), text, size=size, fill=colour, anchor=anchor)
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def dot(frame, cam, lon, lat, colour=(255, 255, 255), alpha=1.0, r=9):
    pin(frame, cam, lon, lat, None, colour=colour, alpha=alpha, r=r)


def arrow(frame, p0, p1, u, colour=GREY, width=12, alpha=1.0):
    """A screen-space arrow from p0 growing to p1 as u goes 0..1."""
    if u <= 0 or alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x1, y1 = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
    dx, dy = x1 - p0[0], y1 - p0[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    hl, hw = 46, 34
    bx, by = x1 - ux * hl, y1 - uy * hl
    a = int(255 * alpha)
    d.line((p0[0], p0[1], bx, by), fill=(0, 0, 0, int(150 * alpha)), width=width + 6)
    d.line((p0[0], p0[1], bx, by), fill=colour + (a,), width=width)
    tri = [(x1, y1), (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)]
    d.polygon(tri, fill=colour + (a,), outline=(0, 0, 0, int(150 * alpha)))
    frame.paste(ov, (0, 0), ov)


def vdash(frame, cam, lon, alpha, colour=GREY, width=4):
    """A dashed meridian across the screen."""
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x, _ = to_screen(cam, lon, 0)
    for y in range(0, 1050, 26):
        d.line((x, y, x, y + 14), fill=colour + (int(230 * alpha),), width=width)
    frame.paste(ov, (0, 0), ov)


def corner_box(frame, text, alpha=1.0, colour=(255, 255, 255), size=46):
    """Top left statement box (the panel is top right)."""
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    text_box(d, (60, 70), text, size=size, fill=colour, anchor="lm", pad=(24, 14))
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


@lru_cache(None)
def _plain() -> Image.Image:
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    r = np.sqrt(x ** 2 * 0.6 + (y - 0.45) ** 2)
    k = np.clip(1.25 - r, 0.5, 1.0)[..., None]
    top = np.array([16, 24, 44], np.float32)
    return Image.fromarray((np.ones((H, W, 1), np.float32) * top * k).astype(np.uint8))


def plain_bg() -> Image.Image:
    return _plain().copy()


@lru_cache(None)
def land_mask() -> Image.Image:
    """L mask of every populated 1 km cell (for the 関東 of 逢坂 and 箱根: cells east of a meridian)."""
    m = _mesh()
    acc = _grid(m["lon"], m["lat"], np.ones(len(m["lon"]), np.float32))
    img = Image.fromarray((np.clip(acc, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    return img.filter(ImageFilter.GaussianBlur(1.5))


def tint_east_of(frame, cam, lon, alpha, colour=KANTO):
    """Tint every populated cell east of a meridian (plate carrée: a meridian is a screen column)."""
    if alpha <= 0:
        return frame
    m = np.asarray(view(land_mask(), cam), np.float32)
    x, _ = to_screen(cam, lon, 0)
    m[:, : max(0, min(W, int(round(x))))] = 0
    mask = Image.fromarray((m * alpha * 0.30).astype(np.uint8))
    return Image.composite(Image.new("RGB", (W, H), colour), frame, mask)


# ---------- scenes ----------

def scene_jma(t):
    cam = cam_lerp(CAM_A, CAM_A, 0)
    f = night(cam)
    f = tint(f, cam, "jma", ramp(t, LN[2]["start"], LN[2]["start"] + 0.8))
    for lid in PREV:
        draw_line(f, cam, lid, width=3, alpha=0.55)
    draw_line(f, cam, "jma", width=6, draw=ramp(t, T_JMA + 0.4, T_JMA + 2.6))
    for code, tc in T_PREF.items():
        a = ramp(t, tc, tc + 0.3)
        pref_outline(f, cam, code, a)
    for code, tc in T_PREF.items():
        name, lon, lat = PREF_NAME[code]
        label(f, cam, lon, lat, name, alpha=ramp(t, tc, tc + 0.3), size=36)
    for text, tw, lon, lat in (("関東甲信", T_KANTOKOSHIN, 139.45, 36.05), ("北陸", T_HOKURIKU, 137.55, 37.25),
                               ("東海", T_TOKAI, 138.15, 34.70)):
        label(f, cam, lon, lat, text, alpha=ramp(t, tw, tw + 0.3) * (1 - 0.6 * ramp(t, 17.6, 18.0)), size=42,
              colour=LINES["jma"][0])
    return f, MAP_CREDIT


def scene_card_jma(t):
    f = plain_bg()
    e, w = SPLIT["jma"]["east"], SPLIT["jma"]["west"]
    ue, uw = ramp(t, T_E1, T_E1 + 1.4), ramp(t, T_W1, T_W1 + 1.2)
    rows = [("気象庁の線の東 " + (round_man(int(e * ue)) if ue > 0 else "　"), (255, 255, 255)),
            ("気象庁の線の西 " + (round_man(int(w * uw)) if uw > 0 else "　"), (255, 255, 255))]
    if t >= T_P1:
        rows.append((f"気象庁の線の東は {share('jma'):.1f}%", LINES["jma"][0]))
    else:
        rows.append(("　", (255, 255, 255)))
    card(f, rows, y=440, size=72, gap=120)
    return f, POP_CREDIT


def scene_jump(t):
    cam = cam_lerp(CAM_BUNDLE, CAM_JMA, ramp(t, T_SEKI, T_IKKI + 0.8))
    f = night(cam)
    up = ramp(t, T_SHIZ, T_SHIZ + 0.4)                  # the bundle lights up at 「静岡」
    down = ramp(t, T_IKKI, T_IKKI + 0.8)                # and sinks when the eye has moved west
    for lid in PREV:
        w = lerp(3, 6, up) if down == 0 else lerp(6, 3, down)
        a = lerp(0.55, 1.0, up) if down == 0 else lerp(1.0, 0.55, down)
        draw_line(f, cam, lid, width=w, alpha=a)
    draw_line(f, cam, "jma", width=lerp(4, 8, down), alpha=lerp(0.6, 1.0, down))
    pin(f, cam, *SHIZUOKA, "静岡", alpha=ramp(t, T_SHIZ, T_SHIZ + 0.3), offset=(0, 52))
    pin(f, cam, *SEKIGAHARA, "関ヶ原", alpha=ramp(t, T_SEKI, T_SEKI + 0.3), offset=(-10, -50))
    p0 = to_screen(cam, 137.75, 35.30)
    p1 = to_screen(cam, 136.62, 35.30)
    arrow(f, p0, p1, ramp(t, T_IKKI - 0.2, T_IKKI + 0.9), alpha=1 - ramp(t, 42.2, 42.7))
    return f, MAP_CREDIT


def scene_sangen(t):
    cam = cam_lerp(CAM_JMA, CAM_SEKI, ramp(t, 42.7, 44.2))
    f = night(cam)
    for lid in PREV:
        draw_line(f, cam, lid, width=3, alpha=0.55)
    draw_line(f, cam, "jma", width=3, alpha=0.55)
    draw_line(f, cam, "sangen", width=6, draw=ramp(t, T_SANGEN + 0.6, T_SANGEN + 2.8))
    col = LINES["sangen"][0]
    for key, tn, tp in (("fuwa", T_FUWA, T_FUWA2), ("suzuka", T_SUZUKA, T_SUZUKA2), ("arachi", T_ARACHI, T_ARACHI2)):
        name, lon, lat, place, (sx, _) = GATES[key]
        a = ramp(t, tn, tn + 0.3)
        dot(f, cam, lon, lat, alpha=a, r=11)
        text = f"{name} ({place})" if t >= tp else name
        label(f, cam, lon, lat, text, alpha=a, size=38, dx=sx * 28, anchor="lm" if sx > 0 else "rm")
    label(f, cam, 135.55, 34.75, "三関", alpha=ramp(t, T_SANKAN, T_SANKAN + 0.3), size=52, colour=col)
    return f, MAP_CREDIT


def scene_photo(t):
    t0, t1 = 63.6, 72.4
    if PHOTO.exists():
        f = photo_frame(PHOTO, t - t0, t1 - t0, zoom=(1.0, 1.08), focus=(0.5, 0.45))
        cap = f"写真: {PHOTO_META['author']} / Wikimedia Commons ({PHOTO_META['license']})"
        if PHOTO_META.get("edit"):
            cap += f"、{PHOTO_META['edit']}"
    else:
        f = plain_bg()
        cap = ""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    text_box(ImageDraw.Draw(ov), (60, 70), "不破関跡 (岐阜県関ケ原町)", size=40, anchor="lm", pad=(22, 12))
    f.paste(ov, (0, 0), ov)
    return f, cap


def scene_kanto(t):
    cam = CAM_FIG
    f = night(cam)
    s1 = ramp(t, T_EAST3, T_EAST3 + 0.8)                     # 三関の東
    s2 = ramp(t, T_OSAKA, T_OSAKA + 0.8)                     # 逢坂の関の東
    sweep = ramp(t, T_HAKONE, T_HAKONE + 1.4)                 # 逢坂 -> 箱根 (the boundary runs east)
    f = tint(f, cam, "sangen", s1 * (1 - s2))
    if s2 > 0:
        b = lerp(OSAKA[0], HAKONE[0], sweep)
        f = tint_east_of(f, cam, b, s2)
    for lid in PREV + ["jma"]:
        draw_line(f, cam, lid, width=3, alpha=0.35)
    draw_line(f, cam, "sangen", width=6, alpha=1 - 0.5 * s2)
    if s2 > 0:
        vdash(f, cam, lerp(OSAKA[0], HAKONE[0], sweep), s2)
    for key in GATES:
        name, lon, lat, *_ = GATES[key]
        dot(f, cam, lon, lat, alpha=1 - 0.5 * s2, r=9)
    pin(f, cam, *OSAKA, "逢坂の関", alpha=s2, offset=(-40, 52), size=34)
    pin(f, cam, *HAKONE, "箱根の関", alpha=ramp(t, T_HAKONE, T_HAKONE + 0.3), offset=(0, 52), size=34)
    pin(f, cam, *NAGOYA, "名古屋", alpha=ramp(t, T_NAGOYA, T_NAGOYA + 0.3), offset=(70, 50), size=36)
    # the statement in the top left changes with the stage
    if t < T_OSAKA:
        corner_box(f, "古代の関東 = 三関の東", alpha=ramp(t, T_EAST3, T_EAST3 + 0.3), colour=LINES["sangen"][0])
    elif t < T_HAKONE:
        corner_box(f, "のちの関東 = 逢坂の関の東")
    else:
        corner_box(f, "江戸時代の関東 = 箱根の関の東")
    return f, FIG_CREDIT if t >= T_OSAKA else MAP_CREDIT


def scene_card_sangen(t):
    f = plain_bg()
    e, w = SPLIT["sangen"]["east"], SPLIT["sangen"]["west"]
    ue, uw = ramp(t, T_E2, T_E2 + 1.4), ramp(t, T_W2, T_W2 + 1.2)
    rows = [("三関の線の東 " + (round_man(int(e * ue)) if ue > 0 else "　"), (255, 255, 255)),
            ("三関の線の西 " + (round_man(int(w * uw)) if uw > 0 else "　"), (255, 255, 255))]
    card(f, rows, y=460, size=72, gap=120)
    return f, POP_CREDIT


def scene_chart(t):
    f = plain_bg()
    chart(f, LIT, grow={"jma": ramp(t, 98.3, 99.3), "sangen": ramp(t, T_P2, T_P2 + 1.4)})
    # bracket the two bars at 「気象庁の線と、ほとんど同じ」
    u = ramp(t, T_ONAJI, T_ONAJI + 0.4)
    if u > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        rowh = min(74, 760 / len(LIT))
        y0, y1 = 150 + rowh * 5 + 10, 150 + rowh * 7 - 10
        x = 1170
        a = int(255 * u)
        d.line((x - 22, y0, x, y0, x, y1, x - 22, y1), fill=(255, 255, 255, a), width=5, joint="curve")
        f.paste(ov, (0, 0), ov)
    return f, POP_CREDIT


SCENES = [  # (start, function); each crossfades into the next over XF seconds before its start
    (0.0, scene_jma),
    (24.6, scene_card_jma),
    (36.0, scene_jump),
    (42.7, scene_sangen),
    (64.0, scene_photo),
    (72.0, scene_kanto),
    (91.1, scene_card_sangen),
    (98.5, scene_chart),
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
    on_photo = SCENES[i][1] is scene_photo
    panel(f, LIT if t >= T_SANGEN else PREV + ["jma"] if t >= T_JMA else PREV,
          {"jma": ramp(t, T_JMA, T_JMA + 0.4), "sangen": ramp(t, T_SANGEN, T_SANGEN + 0.4)},
          alpha=0.6 if on_photo else 1.0)
    subtitle(f, line_at(LN, t))
    credit(f, cred)
    return f


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills(CHAP, make_frame))
    elif "--at" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--at") + 1:]]
        for x in ts:
            p = HERE / "candidates" / f"at_{x:05.1f}.jpg"
            p.parent.mkdir(exist_ok=True)
            make_frame(x).save(p, quality=88)
            print(p)
    else:
        print(write_video(CHAP, make_frame))
