"""9. あいまいな帯と結び (11 本とも灯ったまま).

    python render.py            # candidates/ch09.mp4
    python render.py --stills   # candidates/stills.jpg
    python render.py --at 12 40 # single frames

Scenes (times are voice.wav seconds; word times were read from silences in voice.wav):
  map    0.0-29.7  列島を 9 本のうち東と言う本数で塗る (凡例は左上)。左下に「どの線でも東/西」のカード、
                   「残りの2192万人」で中部へ寄り、帯に「線によって変わる 2192万人」
  photo 29.7-44.4  冒頭と同じ名駅通り。札「名古屋 9本のうち 東4本 西5本」、線の名前を呼ぶたびに線の色と名前が並ぶ
  card  44.4-57.5  帯の中の県の人口 (愛知、静岡、長野、岐阜、三重) を横棒で、呼んだ順に
  map   57.5-72.7  11 本すべてで西のメッシュ (大阪府と兵庫県) だけを灯す。福岡と広島に「エスカレーターの線では東日本」
  map   72.7-end   帯 (count9) と 11 本の線、帯が消えて 11 本の線の列島をゆっくり引く。最後に問いのカード
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403
from common import CACHE, LINES, BG, PROJ, BBOX, BASE_PPD, COSPHI  # noqa: E402

CHAP = 9
META = load_lines(CHAP)
LN = META["lines"]
TOTAL = META["total"]

LIT = list(ORDER)
MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
PHOTO = PROJ / "opening/assets/nagoya_meieki_16x9.jpg"
PHOTO_CREDIT = "写真: Umako / Wikimedia Commons (CC0)、切り抜き"

B9 = SPLIT["band9"]
EAST9, WEST9, AMB9 = B9["always_east"], B9["always_west"], B9["ambiguous"]
BAND_PREFS = [("愛知県", "愛知"), ("静岡県", "静岡"), ("長野県", "長野"), ("岐阜県", "岐阜"), ("三重県", "三重")]
WEST11 = SPLIT["band"]["pop_by_east_count"]["0.0"]

C_EAST, C_MID, C_WEST = (90, 170, 255), (255, 246, 159), (255, 120, 90)     # count9 layer colours (common)

# word times (from silencedetect on voice.wav)
T_E9, T_W9 = 12.85, 16.04                       # 「どの線でも東の人は」「どの線でも西の人は」
T_AMB, T_PCT = 20.39, 23.10                     # 「残りの2192万人」「日本の人の17%は」
T_AICHI, T_NAGOYA = 31.68, 34.69
T_NAG_E = {"jma": 36.92, "sangen": 37.97, "donbei": 38.86, "zoni": 39.76}
T_NAG_W = 42.03                                 # 「残りの5本で西日本でした」
T_PREF = {"愛知県": 44.40, "静岡県": 44.73, "長野県": 47.81, "岐阜県": 50.09, "三重県": 52.74}
T_OBI = 55.45                                   # 「この帯の中に」
T_ALL11, T_NISHI, T_OSAKA, T_1430 = 57.89, 60.19, 62.28, 64.35
T_FUKU, T_ESC = 67.32, 68.98
T_SAKAI, T_CHUBU, T_HABA = 73.24, 77.78, 79.55
T_MACHI, T_IHEN = 81.49, 86.97
T_LAST = 106.1                                  # 「ぜひコメント欄に」: the question card

CAM_JAPAN = (136.2, 37.6, 60)
CAM_BAND = (137.2, 35.9, 130)
CAM_WEST = (133.7, 34.75, 135)
CAM_END = (136.6, 37.4, 62)

NAG_WEST = ["freq", "istl", "dialect", "ntt", "meti"]


# ---------- helpers ----------

@lru_cache(None)
def west0_layer() -> Image.Image:
    """L mask of the mesh cells that all 11 lines call west (east_count == 0)."""
    import duckdb
    lon, lat = duckdb.connect().execute(
        f"select lon, lat from '{CACHE / 'mesh_eastcount.parquet'}' where east_count = 0").fetchnumpy().values()
    LW, LH = layer_size()
    w, s, e, n = BBOX
    x = ((lon - w) * BASE_PPD * COSPHI).astype(int)
    y = ((n - lat) * BASE_PPD).astype(int)
    ok = (x >= 0) & (x < LW) & (y >= 0) & (y < LH)
    a = np.zeros((LH, LW), np.uint8)
    a[y[ok], x[ok]] = 255
    return Image.fromarray(a).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))


def band_map(cam, alpha: float) -> Image.Image:
    """The night map with the count9 layer over it."""
    f = night(cam)
    if alpha > 0:
        c9 = view(layer("count9"), cam)
        a = c9.getchannel("A").point(lambda v: int(v * 0.82 * alpha))
        f.paste(c9.convert("RGB"), (0, 0), a)
    return f


@lru_cache(None)
def pref_polys() -> dict:
    gj = json.loads((CACHE / "land.geojson").read_text())
    out = {}
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out[f["properties"]["pref"]] = [p[0] for p in polys if len(p[0]) > 30]
    return out


def pref_outline(frame, cam, code, alpha, colour=(255, 255, 255)):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for ring in pref_polys()[code]:
        d.line([to_screen(cam, *c) for c in ring], fill=colour + (int(230 * alpha),), width=3, joint="curve")
    frame.paste(ov, (0, 0), ov)


def overlay(frame, fn, alpha=1.0):
    """Draw with fn(d) on a transparent layer and paste it with alpha."""
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov))
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def legend(frame, alpha=1.0):
    """Top left: what the count9 colours mean (they are not line colours)."""
    def fn(d):
        x0, y0 = 36, 30
        d.rounded_rectangle((x0, y0, x0 + 400, y0 + 222), radius=16, fill=(22, 22, 29, 215))
        d.text((x0 + 22, y0 + 46), "9本の線で数えると", font=font(32), fill=(255, 255, 255), anchor="ls")
        for i, (c, txt) in enumerate(((C_EAST, "9本とも東"), (C_MID, "線によって変わる"), (C_WEST, "9本とも西"))):
            cy = y0 + 92 + i * 48
            d.rounded_rectangle((x0 + 24, cy - 15, x0 + 64, cy + 15), radius=6, fill=c + (255,))
            d.text((x0 + 84, cy), txt, font=font(32, bold=True), fill=(255, 255, 255), anchor="lm")
    overlay(frame, fn, alpha)


def stat_box(d, x, y, text, colour, a=1.0, size=44):
    """A left-aligned box with a colour chip: the count9 colour, then the words."""
    f = font(size)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((x, y - 40, x + tw + 96, y + 40), radius=14, fill=(22, 22, 29, int(215 * a)))
    d.rounded_rectangle((x + 20, y - 16, x + 56, y + 16), radius=6, fill=colour + (int(255 * a),))
    d.text((x + 72, y), text, font=f, fill=(255, 255, 255, int(255 * a)), anchor="lm")


def count_up(n, t, t0, dur=1.2):
    u = ramp(t, t0, t0 + dur)
    return man(int(n * u)) if u > 0 else ""


@lru_cache(None)
def plain_bg() -> Image.Image:
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    r = np.sqrt(x ** 2 * 0.6 + (y - 0.45) ** 2)
    k = np.clip(1.25 - r, 0.5, 1.0)[..., None]
    top = np.array([22, 22, 29], np.float32)
    return Image.fromarray((np.ones((H, W, 1), np.float32) * top * k).astype(np.uint8))


# ---------- scenes ----------

def scene_band(t):
    cam = cam_lerp(CAM_JAPAN, CAM_BAND, ramp(t, T_AMB, T_AMB + 3.0))
    f = band_map(cam, ramp(t, 0.6, 2.6))
    draw_lines(f, cam, LIT, width=3, alpha=0.55)
    legend(f, ramp(t, 0.6, 1.4))

    def fn(d):
        x = 40
        ae, aw = ramp(t, T_E9, T_E9 + 0.3), ramp(t, T_W9, T_W9 + 0.3)
        out = 1 - ramp(t, T_AMB, T_AMB + 0.6)          # east/west step aside for the band's number
        if ae * out > 0:
            stat_box(d, x, 690, "どの線でも東 " + count_up(EAST9, t, T_E9), C_EAST, ae * out)
        if aw * out > 0:
            stat_box(d, x, 790, "どの線でも西 " + count_up(WEST9, t, T_W9), C_WEST, aw * out)
        am = ramp(t, T_AMB, T_AMB + 0.3)
        if am > 0:
            stat_box(d, x, 690, "線によって変わる " + count_up(AMB9, t, T_AMB), C_MID, am)
            ap = ramp(t, T_PCT, T_PCT + 0.3)
            if ap > 0:
                stat_box(d, x, 790, f"日本の人の {AMB9 / 126146099 * 100:.1f}%", C_MID, ap)
    overlay(f, fn)
    return f, MAP_CREDIT


def nagoya_tag(d, t):
    """「名古屋 9本のうち 東4本 西5本」 with each line's colour and name as it is said."""
    x0, y0 = 70, 150
    a = ramp(t, T_NAGOYA, T_NAGOYA + 0.3)
    if a <= 0:
        return
    al = lambda v: int(v * a)
    d.rounded_rectangle((x0, y0, x0 + 760, y0 + 560), radius=22, fill=(22, 22, 29, al(215)))
    d.text((x0 + 36, y0 + 76), "名古屋", font=font(64), fill=(255, 255, 255, al(255)), anchor="ls")
    d.text((x0 + 270, y0 + 76), "9本のうち", font=font(44), fill=(220, 225, 235, al(255)), anchor="ls")
    ue = ramp(t, T_NAG_E["jma"], T_NAG_E["jma"] + 0.3)
    uw = ramp(t, T_NAG_W, T_NAG_W + 0.3)
    d.text((x0 + 36, y0 + 160), "東 4本", font=font(56), fill=(255, 255, 255, int(255 * a * ue)), anchor="ls")
    d.text((x0 + 400, y0 + 160), "西 5本", font=font(56), fill=(255, 255, 255, int(255 * a * uw)), anchor="ls")
    for i, lid in enumerate(T_NAG_E):
        u = ramp(t, T_NAG_E[lid], T_NAG_E[lid] + 0.3)
        cy = y0 + 220 + i * 56
        col, short, _ = LINES[lid]
        d.rounded_rectangle((x0 + 36, cy - 6, x0 + 80, cy + 6), radius=3, fill=col + (int(255 * a * u),))
        d.text((x0 + 96, cy), short, font=font(34, bold=True), fill=(255, 255, 255, int(255 * a * u)), anchor="lm")
    for i, lid in enumerate(NAG_WEST):
        cy = y0 + 220 + i * 56
        col, short, _ = LINES[lid]
        d.rounded_rectangle((x0 + 400, cy - 6, x0 + 444, cy + 6), radius=3, fill=col + (int(255 * a * uw),))
        d.text((x0 + 460, cy), short, font=font(34, bold=True), fill=(255, 255, 255, int(255 * a * uw)),
               anchor="lm")


def scene_photo(t):
    t0, t1 = 29.7, 44.4
    f = photo_frame(PHOTO, t - t0, t1 - t0, zoom=(1.0, 1.08), focus=(0.5, 0.45))

    def fn(d):
        aa = ramp(t, T_AICHI, T_AICHI + 0.3) * (1 - ramp(t, T_NAGOYA - 0.3, T_NAGOYA))
        if aa > 0:
            text_box(d, (70, 190), "線によって変わる人が いちばん多い 愛知県 754万人", size=44,
                     fill=(255, 255, 255, int(255 * aa)), bg=(22, 22, 29, int(215 * aa)), anchor="lm", pad=(24, 14))
        nagoya_tag(d, t)
    overlay(f, fn)
    return f, PHOTO_CREDIT


def scene_prefs(t):
    f = plain_bg().copy()

    def fn(d):
        d.rounded_rectangle((200, 70, 1490, 860), radius=22, fill=(22, 22, 29, 215))
        d.text((250, 150), "線によって東にも西にもなる人", font=font(48), fill=(255, 255, 255), anchor="ls")
        d.rounded_rectangle((250, 178, 290, 202), radius=6, fill=C_MID + (255,))
        d.text((306, 190), "帯の中に住む人の数 (県ごと)", font=font(32, bold=True), fill=(200, 205, 215), anchor="lm")
        mx = SPLIT["band9"]["ambiguous_by_pref"]["愛知県"]["pop"]
        X0, X1 = 520, 1220
        for i, (pk, short) in enumerate(BAND_PREFS):
            cy = 290 + i * 120
            u = ramp(t, T_PREF[pk], T_PREF[pk] + 0.8)
            if pk == "愛知県":
                u = 1.0
            if u <= 0:
                continue
            pop = SPLIT["band9"]["ambiguous_by_pref"][pk]["pop"]
            d.text((X0 - 30, cy), pk, font=font(52), fill=(255, 255, 255, int(255 * min(1, u * 2))), anchor="rm")
            xe = X0 + (X1 - X0) * pop / mx * u
            d.rectangle((X0, cy - 30, xe, cy + 30), fill=C_MID + (255,))
            d.text((xe + 22, cy), man(int(pop * u)), font=font(48), fill=(255, 255, 255), anchor="lm")
    overlay(f, fn)
    return f, POP_CREDIT


def scene_west(t):
    cam = CAM_WEST
    full = night(cam)
    dim = Image.eval(full, lambda v: int(v * 0.45))
    lit_a = ramp(t, T_OSAKA, T_OSAKA + 0.8)
    m = view(west0_layer(), cam).point(lambda v: int(v * lit_a))
    if lit_a > 0:
        glow = Image.eval(full, lambda v: min(255, int(v * 1.6 + 30)))
        f = Image.composite(glow, dim, m)
    else:
        f = dim
    draw_lines(f, cam, LIT, width=3, alpha=0.55)
    pref_outline(f, cam, "27", ramp(t, T_OSAKA, T_OSAKA + 0.4))
    pref_outline(f, cam, "28", ramp(t, T_OSAKA + 0.5, T_OSAKA + 0.9))

    def fn(d):
        a = ramp(t, T_1430, T_1430 + 0.3)
        if a > 0:
            text_box(d, to_screen(cam, 135.4, 36.75), "11本どの線でも西", size=40,
                     fill=(255, 255, 255, int(255 * a)), bg=(22, 22, 29, int(215 * a)))
            text_box(d, to_screen(cam, 135.4, 36.75 - 0.55), "大阪府と兵庫県 " + count_up(WEST11, t, T_1430), size=48,
                     fill=(255, 255, 255, int(255 * a)), bg=(22, 22, 29, int(215 * a)))
    overlay(f, fn)
    esc = LINES["escalator"][0]
    for name, lon, lat, tt, off in (("福岡", 130.40, 33.59, T_FUKU, (0, -50)), ("広島", 132.46, 34.40, T_FUKU + 0.7,
                                                                                (0, -50))):
        pin(f, cam, lon, lat, name, alpha=ramp(t, tt, tt + 0.3), size=38, offset=off)

    def fn2(d):
        a = ramp(t, T_ESC, T_ESC + 0.3)
        if a > 0:
            x, y = to_screen(cam, 131.4, 32.75)
            text_box(d, (x, y), "福岡と広島は エスカレーターの線では東日本", size=36,
                     fill=(255, 255, 255, int(255 * a)), bg=(22, 22, 29, int(215 * a)), outline=esc + (int(255 * a),))
    overlay(f, fn2)
    return f, MAP_CREDIT


def scene_end(t):
    t0 = 72.7
    if t < T_MACHI:
        cam = CAM_BAND
    else:
        cam = cam_lerp(CAM_BAND, CAM_END, min(1.0, (t - T_MACHI) / (TOTAL - 1.0 - T_MACHI)) ** 0.9)
    band_a = 1 - ramp(t, T_IHEN - 0.6, T_IHEN + 0.6)
    f = band_map(cam, band_a)
    up = ramp(t, T_IHEN - 0.6, T_IHEN + 0.6)
    draw_lines(f, cam, LIT, width=lerp(3, 4, up), alpha=lerp(0.55, 1.0, up))
    legend(f, band_a)

    def fn(d):
        a = ramp(t, T_HABA, T_HABA + 0.3) * band_a
        if a > 0:
            text_box(d, to_screen(cam, 136.0, 34.25), "中部地方を横切る 幅のある帯", size=40,
                     fill=C_MID + (int(255 * a),), bg=(22, 22, 29, int(215 * a)))
    overlay(f, fn)
    q = ramp(t, T_LAST, T_LAST + 0.6)
    if q > 0:
        card(f, [("あなたの町は 11本のうち", (255, 255, 255)), ("何本で東日本？", (255, 240, 25))],
             alpha=q, y=270, size=72, gap=110)
    return f, MAP_CREDIT


SCENES = [  # (start, function); each crossfades into the next over XF seconds before its start
    (0.0, scene_band),
    (29.7, scene_photo),
    (44.4, scene_prefs),
    (57.5, scene_west),
    (72.7, scene_end),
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
    panel(f, LIT, alpha=0.6 if on_photo else 1.0)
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
