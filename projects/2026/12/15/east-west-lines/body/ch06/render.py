"""6. 食べ物の境目 (線 8/11 どん兵衛、9/11 お雑煮).

    python render.py            # candidates/ch06.mp4
    python render.py --stills   # candidates/stills.jpg
    python render.py --at 20 30 # candidates/at_*.jpg

Scenes (times are voice.wav seconds; word times were read from silences in voice.wav):
  illus  0.0-14.9  いらすとやのうどん 2 杯。西 (左) は薄いつゆ、東 (右) は濃いつゆ、間にどん兵衛の線
  map   14.9-35.9  中部と近畿。どん兵衛の線を北から引き、関ヶ原の点、販売区域の 6 県を名前に合わせて灯す
  card  35.9-47.3  どん兵衛の線の東 7747万人、西 4867万人、東の割合 61.4%
  photo 47.3-58.4  角餅と丸餅のお雑煮 (2 枚を左右に。西の丸餅が左、東の角餅が右)
  map   58.4-65.6  お雑煮の線、両方の県 (岐阜、石川、福井、三重、和歌山) を白く
  card  65.6-81.0  角餅 7507万人、丸餅 4303万人、両方の県 657万人、沖縄 147万人
  chart 81.0-92.0  東の割合の横棒 9 本、60% の線を越える 4 本を囲む
  map   92.0-end   関ヶ原に集まる 4 本 (天気予報、古代の関所、どん兵衛、お雑煮)
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403
from common import CACHE, LINES, REPO  # noqa: E402

CHAP = 6
HERE6 = Path(__file__).resolve().parent
META = load_lines(CHAP)
LN = META["lines"]

PREV = ["freq", "istl", "dialect", "ntt", "meti", "jma", "sangen"]
LIT = PREV + ["donbei", "zoni"]
FOUR = ["jma", "sangen", "donbei", "zoni"]
MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
ILLUS = REPO / "tmp/.cache/irasutoya"
PHOTOS = REPO / "tmp/.cache/east-west-lines/photos"
CREDITS = json.loads((HERE6 / "credits.json").read_text()) if (HERE6 / "credits.json").exists() else []

T_DONBEI = LN[0]["start"]          # 「8本目は、どん兵衛です。」
T_ZONI = LN[5]["start"]            # 「9本目は、お雑煮のお餅の形です。」
# word times (silencedetect on voice.wav)
T_TSUYU_E, T_TSUYU_W = 9.25, 11.81
T_1976, T_SEKI = 14.92, 20.26
T_DB_PREF = {"21": 28.58, "23": 29.23, "24": 30.11, "16": 32.05, "17": 32.78, "18": 33.66}
T_DB_EASTGRP, T_DB_WESTGRP = 30.6, 34.1
T_DB_E, T_DB_W, T_DB_PCT = 37.93, 41.15, 45.44
T_KAKU, T_MARU = 53.30, 56.15
T_MIX = {"21": 58.89, "17": 59.63, "18": 60.54, "24": 61.46, "30": 62.37}
T_Z_KAKU, T_Z_MARU, T_Z_MIX, T_Z_OKI = 67.57, 70.41, 73.28, 76.16
T_Z_PCT, T_60 = 81.11, 90.13
T_NAMES = {"jma": 84.32, "sangen": 85.36, "donbei": 86.25, "zoni": 87.15}
T_FOUR, T_SEKI2 = 92.2, 93.43

SEKIGAHARA = (136.467, 35.365)
CAM_DB0 = (136.75, 35.75, 175)
CAM_DB1 = (136.70, 35.70, 205)
CAM_ZONI = (136.25, 35.25, 165)
CAM_SEKI0 = (136.55, 35.55, 150)
CAM_SEKI1 = (136.50, 35.42, 250)

PREF_NAME = {"16": "富山", "17": "石川", "18": "福井", "21": "岐阜", "23": "愛知", "24": "三重", "30": "和歌山"}
PREF_POS = {"16": (137.22, 36.62), "17": (136.62, 36.42), "18": (136.20, 35.93), "21": (137.05, 35.78),
            "23": (137.20, 35.05), "24": (136.40, 34.55), "30": (135.45, 33.95)}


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


def pref_outline(frame, cam, code, alpha, colour=(255, 255, 255), width=3):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for ring in pref_polys()[code]:
        d.line([to_screen(cam, *c) for c in ring], fill=colour + (int(220 * alpha),), width=width, joint="curve")
    frame.paste(ov, (0, 0), ov)


def label(frame, cam, lon, lat, text, alpha=1.0, size=36, colour=(255, 255, 255), outline=None, xy=None):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    text_box(d, xy or to_screen(cam, lon, lat), text, size=size, fill=colour, outline=outline)
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


@lru_cache(None)
def _plain() -> Image.Image:
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    r = np.sqrt(x ** 2 * 0.6 + (y - 0.45) ** 2)
    k = np.clip(1.25 - r, 0.5, 1.0)[..., None]
    top = np.array([22, 22, 29], np.float32)
    return Image.fromarray((np.ones((H, W, 1), np.float32) * top * k).astype(np.uint8))


def plain_bg() -> Image.Image:
    return _plain().copy()


@lru_cache(None)
def udon(kind: str, width: int) -> Image.Image:
    """いらすとやのかけうどん。つゆ (茶色の画素) を東は濃く、西は薄く塗り直す。"""
    im = Image.open(ILLUS / "food_udon_kake.png").convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1)
    w = np.clip((sat - 0.12) / 0.25, 0, 1) * ((r >= g) & (g >= b - 5) & (r - b > 25))
    mul, add = ((0.55, 0.42, 0.32), (0, 0, 0)) if kind == "east" else ((1, 1, 1), (25, 45, 40))
    o = a.copy()
    for c in range(3):
        o[..., c] = a[..., c] * (1 - w) + np.clip(a[..., c] * mul[c] + add[c], 0, 255) * w
    out = Image.fromarray(o.astype(np.uint8))
    return out.resize((width, int(out.height * width / out.width)), Image.LANCZOS)


@lru_cache(None)
def illus(name: str, width: int) -> Image.Image:
    im = Image.open(ILLUS / name).convert("RGBA")
    return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)


def prev_lines(f, cam, skip=()):
    for lid in PREV:
        if lid not in skip:
            draw_line(f, cam, lid, width=3, alpha=0.55)


# ---------- scenes ----------

def scene_udon(t):
    f = plain_bg()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    xl, xr, xline = 560, 1220, 890
    a0 = ramp(t, 0.0, 0.5)
    for cx, kind, tk in ((xr, "east", T_TSUYU_E), (xl, "west", T_TSUYU_W)):
        im = udon(kind, 520)
        bob = 1 + 0.05 * math.sin(math.pi * ramp(t, tk, tk + 0.5))     # each bowl once, when its broth is said
        if bob != 1:
            im = im.resize((int(im.width * bob), int(im.height * bob)), Image.LANCZOS)
        if a0 < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a0)))
        ov.paste(im, (int(cx - im.width / 2), int(560 - im.height / 2)), im)
    # the donbei line between the bowls, from the top, as its name is said
    u = ramp(t, T_DONBEI + 0.4, T_DONBEI + 2.2)
    if u > 0:
        col = LINES["donbei"][0]
        d.line((xline, 60, xline, 60 + (850 - 60) * u), fill=(0, 0, 0, 150), width=15)
        d.line((xline, 60, xline, 60 + (850 - 60) * u), fill=col + (255,), width=9)
    for cx, side, broth, tk in ((xr, "どん兵衛の線の東", "かつおだしの濃いつゆ", T_TSUYU_E),
                                (xl, "どん兵衛の線の西", "昆布だしの薄いつゆ", T_TSUYU_W)):
        a = ramp(t, tk, tk + 0.3)
        if a > 0:
            text_box(d, (cx, 140), side, size=36, fill=(255, 255, 255, int(255 * a)), bg=(22, 22, 29, int(200 * a)))
            text_box(d, (cx, 210), broth, size=40, fill=(255, 255, 255, int(255 * a)), bg=(22, 22, 29, int(200 * a)))
    f.paste(ov, (0, 0), ov)
    return f, "イラスト: いらすとや (つゆの色を加工)"


def scene_donbei(t):
    cam = cam_lerp(CAM_DB0, CAM_DB1, ramp(t, 25.9, 28.4))
    f = night(cam)
    f = tint(f, cam, "donbei", ramp(t, T_DB_PREF["21"], T_DB_PREF["21"] + 0.8))
    prev_lines(f, cam)
    for code, tc in T_DB_PREF.items():
        east = code in ("21", "23", "24")
        pref_outline(f, cam, code, ramp(t, tc, tc + 0.3), colour=LINES["donbei"][0] if east else (255, 255, 255))
    draw_line(f, cam, "donbei", width=6, draw=ramp(t, 15.0, 17.2))
    label(f, cam, 0, 0, "1976年 発売のときの調査", alpha=ramp(t, T_1976, T_1976 + 0.3) * (1 - ramp(t, 25.4, 25.9)),
          size=40, xy=(560, 120))
    pin(f, cam, *SEKIGAHARA, "関ヶ原", alpha=ramp(t, T_SEKI, T_SEKI + 0.3), offset=(-110, 0))
    for code, tc in T_DB_PREF.items():
        label(f, cam, *PREF_POS[code], PREF_NAME[code], alpha=ramp(t, tc, tc + 0.3), size=34)
    label(f, cam, 0, 0, "どん兵衛の東日本向け  岐阜 愛知 三重", alpha=ramp(t, T_DB_EASTGRP, T_DB_EASTGRP + 0.3),
          size=38, colour=LINES["donbei"][0], xy=(1340, 770))
    label(f, cam, 0, 0, "どん兵衛の西日本向け  富山 石川 福井", alpha=ramp(t, T_DB_WESTGRP, T_DB_WESTGRP + 0.3),
          size=38, xy=(600, 200))
    return f, MAP_CREDIT


def count_rows(rows, t):
    """[(prefix, value, t0, colour)] -> card rows whose numbers count up from t0."""
    out = []
    for pre, val, t0, col in rows:
        u = ramp(t, t0, t0 + 1.3)
        out.append((pre + (man(int(val * u)) if u > 0 else "　"), col))
    return out


def scene_db_card(t):
    f = plain_bg()
    s = SPLIT["donbei"]
    rows = count_rows([("どん兵衛の線の東 ", s["east"], T_DB_E, (255, 255, 255)),
                       ("どん兵衛の線の西 ", s["west"], T_DB_W, (255, 255, 255))], t)
    a = ramp(t, T_DB_PCT, T_DB_PCT + 0.3)
    rows.append((f"東の割合 {s['east_share_pct']:.1f}%" if a > 0 else "　", LINES["donbei"][0]))
    card(f, rows, y=430, size=72, gap=120)
    return f, POP_CREDIT


def mochi_side(kind: str):
    """(image, credit text) for 'kaku' or 'maru': the Commons photo if credits.json has it, else いらすとや."""
    for c in CREDITS:
        if c.get("kind") == kind and (PHOTOS / c["file"]).exists():
            return Image.open(PHOTOS / c["file"]).convert("RGB"), c
    return None, None


@lru_cache(None)
def mochi_panel(kind: str, pw: int, ph: int) -> Image.Image:
    im, c = mochi_side(kind)
    if im is None:
        bg = Image.new("RGBA", (pw, ph), (39, 39, 46, 255))
        il = illus("mochi_shikaku.png" if kind == "kaku" else "mochi_maru.png", int(pw * 0.8))
        bg.paste(il, ((pw - il.width) // 2, (ph - il.height) // 2), il)
        return bg.convert("RGB")
    fx, fy = c.get("focus", (0.5, 0.5))
    s = max(pw / im.width, ph / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - pw) * fx, (im.height - ph) * fy
    return im.crop((int(x), int(y), int(x) + pw, int(y) + ph))


def scene_mochi(t):
    f = Image.new("RGB", (W, H), (22, 22, 29))
    pw, ph = 950, 1080
    z = 1 + 0.05 * ramp(t, 47.0, 58.6)
    for i, kind in enumerate(("maru", "kaku")):
        p = mochi_panel(kind, pw, ph)
        if z != 1:
            p2 = p.resize((int(pw * z), int(ph * z)), Image.LANCZOS)
            p = p2.crop(((p2.width - pw) // 2, (p2.height - ph) // 2, (p2.width - pw) // 2 + pw,
                         (p2.height - ph) // 2 + ph))
        f.paste(p, (i * (pw + 20), 0))
    for cx, txt, tk in ((1445, "関ケ原より東  四角い角餅", T_KAKU), (475, "関ケ原より西  丸い丸餅", T_MARU)):
        label(f, None, 0, 0, txt, alpha=ramp(t, tk, tk + 0.3), size=44, xy=(cx, 780))
    used = [c for c in (mochi_side("maru")[1], mochi_side("kaku")[1]) if c]
    if used:
        cred = "写真: " + " / ".join(f"{c['author']} / Wikimedia Commons ({c['license']}){'、切り抜き' if c.get('cropped') else ''}"
                                     for c in used)
        if len(used) < 2:
            cred += " / イラスト: いらすとや"
    else:
        cred = "イラスト: いらすとや"
    return f, cred


def scene_zoni_map(t):
    cam = CAM_ZONI
    f = night(cam)
    f = tint(f, cam, "zoni", 3.0 * ramp(t, T_MIX["21"], T_MIX["21"] + 0.6), side="mixed")
    prev_lines(f, cam)
    draw_line(f, cam, "donbei", width=3, alpha=0.55)
    draw_line(f, cam, "zoni", width=6, draw=ramp(t, 58.2, 60.4))
    for code, tc in T_MIX.items():
        a = ramp(t, tc, tc + 0.3)
        pref_outline(f, cam, code, a)
        label(f, cam, *PREF_POS[code], PREF_NAME[code], alpha=a, size=36)
    label(f, cam, 0, 0, "お雑煮のお餅  両方を使う県", alpha=ramp(t, T_MIX["21"], T_MIX["21"] + 0.3), size=40,
          xy=(560, 120))
    return f, MAP_CREDIT


def scene_zoni_card(t):
    f = plain_bg()
    s = SPLIT["zoni"]
    rows = count_rows([("お雑煮の角餅 ", s["east"], T_Z_KAKU, (255, 255, 255)),
                       ("お雑煮の丸餅 ", s["west"], T_Z_MARU, (255, 255, 255)),
                       ("両方の県 ", s["mixed"], T_Z_MIX, (200, 205, 215))], t)
    a = ramp(t, T_Z_OKI, T_Z_OKI + 0.3)
    rows.append((f"沖縄 {man(s['undefined'])} は数えない" if a > 0 else "　", (150, 158, 176)))
    card(f, rows, y=420, size=64, gap=104)
    return f, POP_CREDIT


def scene_chart(t):
    f = plain_bg()
    chart(f, LIT, grow={"zoni": ramp(t, T_Z_PCT, T_Z_PCT + 1.4)})
    # 60 % line, and the four bars past it, each boxed as it is named
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    X0, X1, Y0, rowh = 430, 1300, 150, chart_rowh(len(LIT))
    a = ramp(t, T_60, T_60 + 0.4)
    if a > 0:
        x60 = X0 + (X1 - X0) * 0.6
        yb = Y0 + rowh * len(LIT) + 10
        for y in range(int(Y0 - 10), int(yb), 14):
            d.line((x60, y, x60, y + 7), fill=(255, 255, 255, int(255 * a)), width=3)
        d.text((x60, yb + 34), "60%", font=font(26), fill=(255, 255, 255, int(255 * a)), anchor="mm")
    for lid, tn in T_NAMES.items():
        u = ramp(t, tn, tn + 0.3)
        if u > 0:
            i = LIT.index(lid)
            cy = Y0 + rowh * i + rowh / 2
            d.rounded_rectangle((X0 - 210, cy - rowh / 2 + 4, 1250, cy + rowh / 2 - 4), radius=10,
                                outline=LINES[lid][0] + (int(230 * u),), width=3)
    f.paste(ov, (0, 0), ov)
    return f, POP_CREDIT


def scene_four(t):
    cam = cam_lerp(CAM_SEKI0, CAM_SEKI1, ramp(t, T_SEKI2, T_SEKI2 + 2.2))
    f = night(cam)
    for lid in PREV:
        if lid not in FOUR:
            draw_line(f, cam, lid, width=3, alpha=0.4)
    for lid in FOUR:
        draw_line(f, cam, lid, width=6)
    pin(f, cam, *SEKIGAHARA, "関ヶ原", alpha=ramp(t, T_SEKI2, T_SEKI2 + 0.3), offset=(-110, 0))
    return f, MAP_CREDIT


SCENES = [
    (0.0, scene_udon),
    (14.9, scene_donbei),
    (35.9, scene_db_card),
    (47.3, scene_mochi),
    (58.4, scene_zoni_map),
    (65.6, scene_zoni_card),
    (81.0, scene_chart),
    (92.0, scene_four),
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
    photo = SCENES[i][1] is scene_mochi
    panel(f, LIT, {"donbei": ramp(t, T_DONBEI, T_DONBEI + 0.4), "zoni": ramp(t, T_ZONI, T_ZONI + 0.4)},
          alpha=0.6 if photo else 1.0)
    subtitle(f, line_at(LN, t))
    credit(f, cred)
    return f


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills(CHAP, make_frame))
    elif "--at" in sys.argv:
        for x in [float(v) for v in sys.argv[sys.argv.index("--at") + 1:]]:
            p = HERE6 / "candidates" / f"at_{x:05.1f}.jpg"
            p.parent.mkdir(exist_ok=True)
            make_frame(x).save(p, quality=88)
            print(p)
    else:
        print(write_video(CHAP, make_frame))
