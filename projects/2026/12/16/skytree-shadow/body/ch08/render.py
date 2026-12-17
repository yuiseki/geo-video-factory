"""Chapter 8 of the body (../../script.md, ## 8.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch08.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)

Scenes (the times come from the narration's accent phrases):
  A  head - 31.5   model turntable (LOD3 alone, dark): cyan sizes 68 m, 6 m, then 48 m; white names on the left
  B  - 46.5        chart: how far the umbra reaches (gain tower 640 m, top 1.4 km, Tembo Deck 5.1 km)
  C  - 63.1        3D morning from the south-east: push to the blurred end, red ring on the deck's dark bulge
  D  - 89.7        Kanto map: the 7:01 and 16:17 black bands (about 10 km), then out to the 65 / 80 km dashes, card 1/6-1/8
  E  - 100.4       3D noon from above (11:40): the shadow joined to the tower's tip
  F  - T_G         photo: the shadow of Mount Fuji on the clouds
  G  - end         card: the black shadow that reaches far is made by thickness, not height
  The tag 理由 2/2 stands the whole chapter, unmoved. No clock (times are written in cards).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

ch = C.Chapter(8)
W, H = C.W, C.H

# ---------------------------------------------------------------- times
T_B = ch.lines[3]["start"] - 0.2
T_C = ch.lines[5]["start"] - 0.2
T_D = ch.lines[7]["start"] - 0.2
T_E = ch.lines[10]["start"] - 0.2
T_F = ch.lines[11]["start"] - 0.2
T_G = ch.at(11, "フジサンガ") + 0.2

CR_MODEL = C.credits(C.CREDIT_TOWER, "寸法: 根元 68 m Wikipedia、ゲイン塔 6 m 読売新聞 2010-12-18、天望デッキ 48 m 日本経済新聞 2011-03-06")
CR_SHADOW = C.credits(C.CREDIT_TOWER, C.CREDIT_SUN)
CR_3D = C.credits(C.CREDIT_PP, C.CREDIT_TOWER, C.CREDIT_SUN)
CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_TOWER, C.CREDIT_SUN, C.CREDIT_TERRAIN)
CR_FUJI = C.credits("写真: Syced / Wikimedia Commons (CC0)、切り抜き")


def subtitles(d, t):
    """common.subtitles, but a long line is cut at the 、 or 。 nearest its middle, so neither row runs off the frame
    (common's cut, the last mark before the middle, leaves line 2's second row wider than 1920 px)."""
    for l in ch.lines:
        if not (l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25):
            continue
        s = l["text"]
        if len(s) <= 46:
            C.subtitles(d, t, ch)
            return
        marks = [i for i, c in enumerate(s[:-1]) if c in "、。"]
        cut = min(marks, key=lambda i: abs(i + 1 - len(s) / 2))
        rows = [s[:cut + 1], s[cut + 1:]]
        size = 40
        while max(C.font(size).getlength(r) for r in rows) > W - 80:
            size -= 2
        C.text(d, (W / 2, 958), rows[0], size, anchor="ms", stroke=5)
        C.text(d, (W / 2, 1008), rows[1], size, anchor="ms", stroke=5)


def time_card(d, title, hhmm, alpha=1.0):
    """Top-left card for the time of a 3D scene (no clock in chapters 7 and 8; the corner on the right is the tag's)."""
    C.card(d, (48, 40, 600, 170), alpha)
    C.text(d, (74, 105), title, 40, alpha=alpha, ink_at="lm", bold=True)
    C.text(d, (574, 105), hhmm, 64, fill=C.YELLOW, alpha=alpha, ink_at="rm", bold=True)


# ---------------------------------------------------------------- A: the model turning
TT_S = 0.84                 # the turntable frame scaled so the foot stays above the subtitles
TT_X = 640                  # where the tower's axis goes (the right side keeps the cyan sizes)
TT_BG = (22, 22, 29)        # Eigengrau behind the transparent turntable
MARKS_JSON = HERE / "out" / "turntable_marks.json"
# bands of rows in the original 1920x1080 turntable frame (read off a row-by-row width profile of frame 0):
# the foot's widest rows, the Tembo Deck's bulge, the gain tower's shaft, the Tembo Galleria's bulge
BANDS = {"base": (1015, 1040), "deck": (455, 480), "gain": (100, 140), "gallery": (322, 342), "column": (690, 710)}


def silhouette(k):
    frame = C.turntable(k)
    if frame.getpixel((0, 0))[3] == 0:
        return np.asarray(frame.getchannel("A")) > 40
    a = np.asarray(frame.convert("RGB")).astype(int)
    return np.abs(a - np.array(TT_BG)).sum(2) > 40


def measure_marks():
    """The silhouette's widest extent in each band over all 240 frames (pixels of the original frame): the cyan
    brackets stand still while the model turns and never fall inside it."""
    if MARKS_JSON.exists():
        return json.loads(MARKS_JSON.read_text())
    ext = {k: [9999, -1] for k in BANDS}
    axis = []
    for k in range(240):
        m = silhouette(k)
        for name, (y0, y1) in BANDS.items():
            xs = np.where(m[y0:y1].any(0))[0]
            ext[name] = [min(ext[name][0], int(xs.min())), max(ext[name][1], int(xs.max()))]
        xs = np.where(m[600:700].any(0))[0]
        axis.append((xs.min() + xs.max()) / 2)
    ys = np.where(silhouette(0).any(1))[0]
    out = {"ext": ext, "axis": float(np.mean(axis)), "top": int(ys.min()), "foot": int(ys.max())}
    MARKS_JSON.parent.mkdir(parents=True, exist_ok=True)
    MARKS_JSON.write_text(json.dumps(out, indent=1))
    return out


MK = measure_marks()
TT_DX = TT_X - MK["axis"] * TT_S


def tt_x(x):
    return TT_DX + x * TT_S


def tt_y(y):
    return y * TT_S


def turntable_bg(t):
    k = int(t * C.FPS) % 240                    # one turn in 8 s
    im = C.turntable(k).resize((int(W * TT_S), int(H * TT_S)), Image.BILINEAR)
    base = Image.new("RGBA", (W, H), TT_BG + (255,))
    base.alpha_composite(im, (int(round(TT_DX)), 0))
    return base


def size_mark(d, t, band, y_orig, label, alpha, t_pop):
    """A cyan bracket across the widest extent of a band, carried right to its label."""
    if alpha <= 0.01:
        return
    x0, x1 = (tt_x(v) for v in MK["ext"][band])
    x0, x1 = x0 - 6, x1 + 6
    y = tt_y(y_orig)
    a = int(255 * alpha)
    col = C.CYAN + (a,)
    d.line([(x0, y), (x1, y)], fill=(0, 0, 0, a), width=9)
    d.line([(x0, y), (x1, y)], fill=col, width=4)
    for x in (x0, x1):
        d.line([(x, y - 14), (x, y + 14)], fill=col, width=4)
    lx = TT_X + 150
    d.line([(x1 + 4, y), (lx - 16, y)], fill=col, width=3)
    C.text(d, (lx, y), label, int(48 * C.pop(t, t_pop)), fill=C.CYAN, alpha=alpha, ink_at="lm", stroke=6)


def name_mark(d, y_orig, x_orig, label, alpha):
    """A white name on the left of the model with a short leader to the part."""
    if alpha <= 0.01:
        return
    y = tt_y(y_orig)
    x = tt_x(x_orig)
    lx = TT_X - 190
    a = int(255 * alpha)
    d.line([(lx + 14, y), (x - 8, y)], fill=C.WHITE + (a,), width=3)
    C.text(d, (lx, y), label, 46, alpha=alpha, ink_at="rm", stroke=6)


T_68 = ch.at(1, "ロクジュウ")
T_6 = ch.at(1, "ロクメエトルシカ")
T_MODEL = ch.at(2, "リッタイモケエオ")
T_COL, T_DECK, T_GAIN = ch.at(2, "テッコツノ"), ch.at(2, "テンボオダイ"), ch.at(2, "ゲイントオマデ")


def scene_a(t, lay, d):
    base = turntable_bg(t)
    ex = MK["ext"]
    size_mark(d, t, "base", MK["foot"] - 8, "根元の三角形 一辺 68 m", C.ramp(t, T_68, 0.3), T_68)
    size_mark(d, t, "gain", 120, "ゲイン塔 直径 6 m", C.ramp(t, T_6, 0.3), T_6)
    size_mark(d, t, "deck", 467, "天望デッキ 直径 約 48 m", C.ramp(t, T_DECK, 0.3), T_DECK)
    a = C.ramp(t, T_MODEL, 0.4)
    C.text(d, (TT_X + 150, 250), "公開資料から作った", 52, alpha=a, ink_at="lm", bold=True)
    C.text(d, (TT_X + 150, 325), "スカイツリーの立体模型", 52, alpha=a, ink_at="lm", bold=True)
    name_mark(d, 700, ex["column"][0], "鉄骨の柱", C.ramp(t, T_COL, 0.3))
    name_mark(d, 467, ex["deck"][0], "天望デッキ", C.ramp(t, T_DECK, 0.3))
    name_mark(d, 332, ex["gallery"][0], "天望回廊", C.ramp(t, T_DECK + 0.4, 0.3))
    name_mark(d, 120, ex["gain"][0], "ゲイン塔", C.ramp(t, T_GAIN, 0.3))
    return base, CR_MODEL


# ---------------------------------------------------------------- B: how far the umbra reaches
B_X0, B_X1, B_KM = 700, 1700, 5.5
B_ROWS = [("ゲイン塔", "幅 6 m", 0.64, "640 m"), ("頂部の機械室", "幅 約 13 m", 1.4, "1.4 km"),
          ("天望デッキ", "直径 約 48 m", 5.1, "5.1 km")]
B_Y0, B_ROW = 330, 170
T_B1 = ch.at(3, "オヨソ")
T_B2 = ch.at(4, "イッポオ")
T_B3 = ch.at(4, "ゴキロサキマデ") - 0.5


def scene_b(t, lay, d):
    base = C.dark_bg()
    a = C.ramp(t, T_B, 0.4)
    C.text(d, (120, 200), "真っ暗な影 (本影) が届く長さ", 60, alpha=a, ink_at="lm", bold=True)
    sx = (B_X1 - B_X0) / B_KM
    yb = B_Y0 + 3 * B_ROW - 20
    d.line([(B_X0, B_Y0 - 30), (B_X0, yb)], fill=C.PALE + (int(255 * a),), width=3)
    for km in range(0, 6):
        x = B_X0 + km * sx
        d.line([(x, yb), (x, yb + 14)], fill=C.PALE + (int(255 * a),), width=3)
        C.text(d, (x, yb + 56), f"{km} km", 34, fill=C.PALE, anchor="ms", alpha=a)
    grows = [C.ease((t - T_B1) / 0.7), C.ease((t - T_B2) / 0.6), C.ease((t - T_B3) / 1.0)]
    on = 2 if t >= T_B3 else 0
    for k, (name, width, km, s) in enumerate(B_ROWS):
        y = B_Y0 + k * B_ROW
        al = a if k != 1 else C.ramp(t, T_B2, 0.4)
        C.text(d, (B_X0 - 30, y + 30), name, 50, alpha=al, ink_at="rm", bold=True)
        C.text(d, (B_X0 - 30, y + 92), width, 40, fill=C.CYAN, alpha=al, ink_at="rm")
        g = grows[k]
        if g <= 0:
            continue
        col = C.YELLOW if k == on else C.GREY
        bw = max(3.0, km * sx * g)
        d.rectangle((B_X0, y + 6, B_X0 + bw, y + 116), fill=col + (int(255 * al),))
        size = int(64 * (C.pop(t, T_B3 + 1.0) if k == 2 else 1.0))
        C.text(d, (B_X0 + bw + 24, y + 61), s, size, fill=col, alpha=al * min(1.0, g * 1.5), ink_at="lm", bold=True)
    return base, CR_SHADOW


# ---------------------------------------------------------------- C: the 3D morning, the deck's dark bulge
T_RING_C = ch.at(6, "テンボオデッキノ")
T_GONE = ch.at(5, "トオノ")
C_END = 7 * 60 + 40
C_DST = (820, 400)               # the blurred end slides here while pushing in (out of the tag's and card's way)
C_FOOT = (960, 990)              # the tower's foot in the morning frames (read off the 7:25 frame)


def morning_min(t):
    return 7 * 60 + 25 + 15 * C.ease((t - T_C) / (T_GONE + 1.5 - T_C))


def scene_c(t, lay, d):
    jm = morning_min(t)
    M = C.city("morning")
    cx, cy = M.point(C_END, 0)
    u = C.ease((t - T_C) / (ch.lines[6]["start"] - T_C))
    z = 1 + 0.9 * u
    ox, oy = cx + (C_DST[0] - cx) * u, cy + (C_DST[1] - cy) * u      # where (cx, cy) lands on the screen
    base = M.at(jm).transform((W, H), Image.AFFINE, (1 / z, 0, cx - ox / z, 0, 1 / z, cy - oy / z),
                              resample=Image.BICUBIC).convert("RGBA")
    time_card(d, "冬至の朝", f"{int(jm // 60)}:{int(jm % 60):02d}", C.ramp(t, T_C, 0.3))

    def S(p):
        return ox + (p[0] - cx) * z, oy + (p[1] - cy) * z
    px, py = S(M.point(jm, 0))
    # where the tower tip's shadow would go: the geometric shadow, white dashes on toward the horizon, unseen
    ag = C.ramp(t, T_GONE, 0.4) * (1 - C.ramp(t, T_RING_C - 1.0, 0.4))
    if ag > 0:
        fx, fy = S(C_FOOT)
        ux, uy = px - fx, py - fy
        L = math.hypot(ux, uy)
        ux, uy = ux / L, uy / L
        C.dashed(d, (px + ux * 30, py + uy * 30), (px + ux * 150, py + uy * 150), C.WHITE, 5, dash=18, gap=12, alpha=ag)
        C.text(d, (px + 60, py - 110), "塔の先の影は 見えない", 48, alpha=ag, ink_at="lm", stroke=6)
    if t >= T_RING_C:
        C.ring(d, px, py, 52 * min(1.0, C.pop(t, T_RING_C)), alpha=C.ramp(t, T_RING_C, 0.15))
        C.text(d, (px + 80, py + 10), "天望デッキの影", 56, alpha=C.ramp(t, T_RING_C + 0.2, 0.3), ink_at="lm", stroke=7)
        C.text(d, (px + 80, py + 80), "高さ 340 m の部分", 44, alpha=C.ramp(t, T_RING_C + 0.2, 0.3), ink_at="lm",
               stroke=6)
    return base, CR_3D


# ---------------------------------------------------------------- D: the map, about 10 km, then out to 65 / 80 km
M_NEAR = ((139.812, 35.738), 27.0)
M_FAR = ((139.88, 35.80), 175.0)
T_MB = ch.at(7, "テンボオデッキノ")
T_MB1 = ch.at(7, "ジュッキロサキ")
T_JU = ch.at(7, "ジュウジョオエキノ")
T_EB = ch.at(8, "ユウガタニワ")
T_YA = ch.at(8, "ヤギリエキノ")
T_OUT = ch.lines[9]["start"]
T_65, T_80 = ch.at(9, "ロクジュウ"), ch.at(9, "ハチジュッキロニ")
T_FR = ch.at(9, "ソノ")
T_FR1 = ch.at(9, "ロクブンノ")
_map_cache: dict = {}


def map_view(u):
    key = round(u, 3)
    if key not in _map_cache:
        if len(_map_cache) > 4:
            _map_cache.pop(next(iter(_map_cache)))
        (a, b), ka = M_NEAR
        (c, e), kb = M_FAR
        km = ka * (kb / ka) ** u                     # zoom evenly in scale, not in km
        w = (km - ka) / (kb - ka)
        _map_cache[key] = C.kanto().view((a + (c - a) * w, b + (e - b) * w), km)
    return _map_cache[key]


def scene_d(t, lay, d):
    u = C.ease((t - T_OUT) / 2.2)
    bg, P, mpp = map_view(u)
    base = bg.convert("RGBA")
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    wid = int(22 - 8 * u)
    gm = C.ease((t - T_MB) / (T_MB1 - T_MB))
    if gm > 0:
        C.seen_shadow(bd, P, 421, length_m=200 + 12000 * gm, width=wid)
    ge = C.ease((t - T_EB) / (T_YA - 0.6 - T_EB))
    if ge > 0:
        C.seen_shadow(bd, P, 977, length_m=200 + 12000 * ge, width=wid)
    base.alpha_composite(band)
    st = P(*C.SKYTREE)
    # the geometric tips, thin white dashes (only once the view is out)
    for tt, key, km, off in ((T_65, "ときがわ町の尾根", "65 km", (-30, -40)), (T_80, "行方市の端", "80 km", (30, -40))):
        g = C.ease((t - tt + 0.6) / 1.0)
        if g > 0:
            tip = P(C.PLACES[key]["lon"], C.PLACES[key]["lat"])
            C.dashed(d, st, (st[0] + (tip[0] - st[0]) * g, st[1] + (tip[1] - st[1]) * g), C.WHITE, 4, dash=20, gap=14)
            mx, my = (st[0] + tip[0]) / 2 + off[0], (st[1] + tip[1]) / 2 + off[1]
            C.text(d, (mx, my), km, 60, fill=C.YELLOW, anchor="ms", alpha=C.ramp(t, tt + 0.3, 0.3), stroke=7)
            C.text(d, (tip[0], tip[1] + 60), "計算上の影の先", 38, anchor="ms", alpha=C.ramp(t, tt + 0.3, 0.3), stroke=5)
    # the black shadow's ends, the reveal: names first, then the km
    near = 1 - C.ramp(t, T_OUT, 0.5)
    for key, ta in (("十条駅のあたり", T_JU), ("矢切駅のあたり", T_YA)):
        if t >= ta:
            C.place(d, P, key, alpha=C.ramp(t, ta, 0.25) * near, size=int(50 * C.pop(t, ta)))
    for ta, key in ((T_MB1, "十条駅のあたり"), (T_YA + 0.6, "矢切駅のあたり")):
        if t >= ta:
            p = C.PLACES[key]
            q = P(p["lon"], p["lat"])
            mx, my = (st[0] + q[0]) / 2, (st[1] + q[1]) / 2
            C.text(d, (mx, my + 80), "黒い影 約 10 km", int(54 * C.pop(t, ta)), fill=C.YELLOW, anchor="ms",
                   alpha=C.ramp(t, ta, 0.25) * near, stroke=7)
    C.tower_mark(d, P, label=u < 0.5)
    # the card: the black shadow against the geometric one
    if t >= T_FR:
        a = C.ramp(t, T_FR, 0.35)
        C.card(d, (560, 60, 1400, 300), a)
        C.text(d, (W / 2 + 20, 125), "黒い影は、計算上の影の先の", 44, anchor="ms", alpha=a, bold=True)
        C.text(d, (W / 2 + 20, 255), "約 6分の1〜8分の1", int(96 * C.pop(t, T_FR1)), anchor="ms",
               alpha=C.ramp(t, T_FR1, 0.25), bold=True)
    return base, CR_MAP


# ---------------------------------------------------------------- E: the 3D noon from above
E_MIN = 11 * 60 + 40
E_C = (985, 420)                 # zoom centre: between the deck's shadow and the tip's (read off the 11:40 frame)
E_DECK = (975, 450)              # the deck's dark bulge in the 11:40 frame (read off a gridded crop)
E_TIP = (1012, 298)              # where the thin shadow of the tower's tip ends in the 11:40 frame
T_TIP = ch.at(10, "テッペンマデ")
_noon: dict = {}


def scene_e(t, lay, d):
    if "img" not in _noon:
        _noon["img"] = C.city("day").at(E_MIN)
    z = 1 + 0.9 * C.ease((t - T_E) / (T_TIP - T_E))
    base = C.zoom_crop(_noon["img"], z, *E_C).convert("RGBA")

    def S(p):
        return E_C[0] + (p[0] - E_C[0]) * z, E_C[1] + (p[1] - E_C[1]) * z
    time_card(d, "冬至の正午ごろ", "11:40", C.ramp(t, T_E, 0.3))
    dx, dy = S(E_DECK)
    a = C.ramp(t, ch.at(10, "トオカラ"), 0.3)
    C.text(d, (dx - 90, dy + 30), "天望デッキの影", 50, alpha=a, ink_at="rm", stroke=7)
    d.line([(dx - 80, dy + 30), (dx - 20, dy + 5)], fill=C.WHITE + (int(255 * a),), width=4)
    if t >= T_TIP:
        tx, ty = S(E_TIP)
        C.ring(d, tx, ty, 46 * min(1.0, C.pop(t, T_TIP)), alpha=C.ramp(t, T_TIP, 0.15))
        C.text(d, (tx + 70, ty), "塔の先の影", 56, alpha=C.ramp(t, T_TIP + 0.2, 0.3), ink_at="lm", stroke=7)
        C.text(d, (tx + 70, ty + 70), "ここまでつながる", 46, alpha=C.ramp(t, ch.at(10, "ツナガッテ"), 0.3), ink_at="lm",
               stroke=6)
    return base, CR_3D


# ---------------------------------------------------------------- F: the shadow of Mount Fuji
FUJI = C.photo("kagefuji_syced_2007_cc0.jpg").crop((0, 400, 3072, 2128))   # 16:9 from the 4:3 original (sky trimmed)


def scene_f(t, lay, d):
    base = C.photo_frame(FUJI, t, T_F, T_G + 0.5, zoom=(1.0, 1.08), focus=(0.15, 0.4))
    a = C.ramp(t, T_F + 0.4, 0.4)
    s = "富士山の影 (富士山頂から見た雲の海)"
    f = C.font(48, True)
    x0, y0, x1, y1 = C.ink(s, f)
    bw = x1 - x0 + 60
    cx = 120 + bw / 2
    d.rounded_rectangle((cx - bw / 2, 210, cx + bw / 2, 300), 16, fill=C.CARD + (int(225 * a),))
    C.text(d, (cx, 255), s, 48, ink_at="mm", alpha=a, bold=True)
    return base, CR_FUJI


# ---------------------------------------------------------------- G: the closing card
def scene_g(t, lay, d):
    base = C.dark_bg()
    a = C.ramp(t, T_G, 0.35)
    C.card(d, (300, 220, 1620, 840), a)
    C.text(d, (W / 2, 350), "遠くまで黒く届く影を作るのは", 72, anchor="ms", alpha=a, bold=True)
    ta = ch.at(11, "タカイカラデワナク")
    ah = C.ramp(t, ta, 0.3)
    C.text(d, (620, 680), "高さ", 130, fill=C.GREY, anchor="ms", alpha=ah, bold=True)
    sk = C.ease((t - ta - 0.5) / 0.4)
    if sk > 0:
        d.line([(480, 632), (480 + 280 * sk, 632)], fill=C.GREY + (int(255 * ah),), width=12)
    tb = ch.at(11, "フトイカラナ")
    C.text(d, (1260, 720), "太さ", int(200 * C.pop(t, tb)), anchor="ms", alpha=C.ramp(t, tb, 0.2), bold=True)
    return base, C.credits()


# ---------------------------------------------------------------- the frame
def frame(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if t < T_B:
        base, cr = scene_a(t, lay, d)
    elif t < T_C:
        base, cr = scene_b(t, lay, d)
    elif t < T_D:
        base, cr = scene_c(t, lay, d)
    elif t < T_E:
        base, cr = scene_d(t, lay, d)
    elif t < T_F:
        base, cr = scene_e(t, lay, d)
    elif t < T_G:
        base, cr = scene_f(t, lay, d)
    else:
        base, cr = scene_g(t, lay, d)
    C.proof_tag(d, 2)
    subtitles(d, t)
    C.credit_bar(d, cr)
    base = base.convert("RGBA")
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    a = ap.parse_args()
    if a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch08.mp4"))
