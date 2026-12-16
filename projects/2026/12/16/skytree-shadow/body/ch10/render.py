"""Chapter 10 of the body (../../script.md, ## 10.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch10.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)

Scenes (times from the narration, out/ch10/lines.json):
  map    line 0-1  the Kanto photo map: the geometric shadow's ends in the morning (65 km, the ridge in ときがわ町) and
                   the evening (80 km, 行方市, the last ground touch at 16:24:54) as white dashes, then the shadow one sees (black, 7:01 and
                   16:17, about 10 km) while the window closes in on the tower. Two labels only.
  city   line 2-3  the morning 3D at 8:03 (the opening's last image), a slow push; the two reasons as two cards, then
                   "634 m のてっぺん" at the top and a red ring on the observation deck (天望デッキ).
  cards  line 4-5  the 3D sinks dark; card 1 (subscribe and like), card 2 (the call for comments).
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

ch = C.Chapter(10)
LEAD = 0.25

T_CITY = ch.at(2) - LEAD           # the 3D after the map
T_CARDS = ch.at(4) - LEAD          # the dark cards after the 3D

MORNING_MIN, EVENING_MIN = 7 * 60 + 1, 16 * 60 + 17      # the farthest dark shadow (findings.md)
CITY_MIN = 8 * 60 + 3                                    # the opening's last morning image
# The observation deck in city("morning").at(8:03): read off the image on a 4x crop with a 10 px grid. The tower's
# foot is near (955, 990) and the top of the gain tower near (960, 482), 508 px for 634 m; two white discs sit on the
# shaft: the lower and larger one spans x 932-986, y 701-740 (350 m -> 990 - 350/634*508 = 710) = 天望デッキ, the upper
# one x 942-977, y 629-650 (450 m -> 629) = 天望回廊. So the deck is centred at (959, 720), 54 px across.
DECK = (959, 720)
TOP = (960, 486)
Z_CITY = 1.35                                            # push from 1.0 to this about the deck

MAP_FAR = ((139.88, 35.90), 160.0)                      # both ends in view
MAP_NEAR = ((139.81, 35.735), 44.0)                      # the tower and the two black bands

CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_TERRAIN, C.CREDIT_TOWER, C.CREDIT_SUN)
CR_CITY = C.credits(C.CREDIT_PP, C.CREDIT_TOWER, C.CREDIT_SUN)

_cache: dict = {}


def lerp(a, b, u):
    return a + (b - a) * u


# ---------------------------------------------------------------- map
def map_view(t):
    zin = C.ease((t - (ch.at(1) - 0.3)) / 1.8)
    key = round(zin, 4)
    if key not in _cache:
        if len([k for k in _cache if isinstance(k, float)]) > 4:
            _cache.pop(next(k for k in _cache if isinstance(k, float)))
        (c0, k0), (c1, k1) = MAP_FAR, MAP_NEAR
        _cache[key] = C.kanto().view((lerp(c0[0], c1[0], zin), lerp(c0[1], c1[1], zin)), lerp(k0, k1, zin))
    return zin, _cache[key]


def scene_map(d, t):
    zin, (bg, P, _) = map_view(t)
    st = P(*C.SKYTREE)
    mo = P(C.PLACES["ときがわ町の尾根"]["lon"], C.PLACES["ときがわ町の尾根"]["lat"])
    na = P(C.PLACES["行方市の端"]["lon"], C.PLACES["行方市の端"]["lat"])
    t1 = ch.at(1, "メニ")
    dash_w = int(round(lerp(8, 5, C.ease((t - t1) / 1.0))))
    # 1. the geometric shadow, morning then evening, drawn as the narration names them
    for (p, a0, a1, km) in ((mo, ch.at(0, "アサワ") - 0.2, ch.at(0, "ヤママデ") + 0.3, "65 km"),
                            (na, ch.at(0, "ユウガタワ") - 0.2, ch.at(0, "イバラキケンマデ") + 0.5, "80 km")):
        u = C.ease((t - a0) / (a1 - a0))
        if u <= 0:
            continue
        end = (lerp(st[0], p[0], u), lerp(st[1], p[1], u))
        C.dashed(d, st, end, C.WHITE, dash_w)
        if u >= 1:
            r = 11
            d.ellipse((p[0] - r - 4, p[1] - r - 4, p[0] + r + 4, p[1] + r + 4), fill=(0, 0, 0, 220))
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=C.WHITE + (255,))
        al = C.ramp(t, a1 - 0.6, 0.3) * (1 - zin)
        mx, my = lerp(st[0], p[0], 0.55), lerp(st[1], p[1], 0.55)
        C.text(d, (mx, my - 44), km, 92, fill=C.YELLOW, anchor="ms", alpha=al, stroke=7)
    # label 1: the geometric shadow's end (inside the V above the tower)
    la = C.ramp(t, ch.at(0, "ハチジュッキロサキノ"), 0.4)
    C.text(d, (st[0], st[1] - lerp(440, 300, zin)), "計算上の影の先", 64, anchor="ms", alpha=la, stroke=7)
    # 2. the shadow one sees: black bands at 7:01 and 16:17, growing out from the tower
    if t >= t1:
        g = C.ease((t - t1) / 1.4)
        C.seen_shadow(d, P, MORNING_MIN, length_m=16000 * g, width=int(lerp(18, 30, zin)))
        C.seen_shadow(d, P, EVENING_MIN, length_m=16000 * g, width=int(lerp(18, 30, zin)))
        a2 = C.ramp(t, ch.at(1, "クロイ"), 0.4)
        C.text(d, (st[0], st[1] + 120), "目に見える影", 64, anchor="ms", alpha=a2, stroke=7)
        C.text(d, (st[0], st[1] + 210), "約 10 km", 76, fill=C.YELLOW, anchor="ms",
               alpha=C.ramp(t, ch.at(1, "オヨソ"), 0.4), stroke=7)
    C.tower_mark(d, P, label=False)
    return bg


# ---------------------------------------------------------------- 3D
def city_base():
    if "city" not in _cache:
        _cache["city"] = C.city("morning").at(CITY_MIN).convert("RGBA")
    return _cache["city"]


def city_zoom(t):
    return 1 + (Z_CITY - 1) * C.ease((t - T_CITY) / (T_CARDS - T_CITY))


def scene_city(d, t):
    z = city_zoom(t)
    base = C.zoom_crop(city_base(), z, *DECK)
    # the two reasons, one card each, as the narration names them; gone before the deck
    gone = 1 - C.ramp(t, ch.at(3) - 0.1, 0.4)
    for s, cx, key in (("太陽は円盤", 560, "タイヨオガ"), ("塔の先は細い", 1360, "トオノ")):
        ta = ch.at(2, key)
        if t >= ta:
            al = C.ramp(t, ta, 0.2) * gone
            if al > 0.01:
                f = C.font(int(72 * C.pop(t, ta)))
                C.boxed(d, s, f, cx, 170, fill=C.CARD + (int(232 * al),), col=C.WHITE + (int(255 * al),),
                        outline=(120, 140, 180, int(255 * al)), ow=3)
    # 634 m at the top (white, then grey once the deck is named), the red ring on the deck
    tt, td = ch.at(3, "ロッピャク"), ch.at(3, "テンボオデッキダッタ")
    top = ((TOP[0] - DECK[0]) * z + DECK[0], (TOP[1] - DECK[1]) * z + DECK[1])
    if t >= tt:
        col = C.WHITE if t < td else C.GREY
        C.text(d, (top[0] + 40, top[1]), "634 m のてっぺん", 52, fill=col, alpha=C.ramp(t, tt, 0.3), stroke=6,
               ink_at="lm")
    if t >= td:
        C.ring(d, DECK[0], DECK[1], 50 * z * C.pop(t, td), alpha=C.ramp(t, td, 0.12))
        C.text(d, (DECK[0] + 50 * z + 34, DECK[1]), "天望デッキ", 64, alpha=C.ramp(t, td + 0.15, 0.25), stroke=7,
               ink_at="lm")
    return base


# ---------------------------------------------------------------- cards
def sunk():
    if "sunk" not in _cache:
        im = C.zoom_crop(city_base(), Z_CITY, *DECK).convert("RGB").filter(ImageFilter.GaussianBlur(6))
        _cache["sunk"] = Image.eval(im, lambda v: int(v * 0.22)).convert("RGBA")
    return _cache["sunk"]


def scene_cards(d, t):
    k = C.ramp(t, T_CARDS, 0.8)
    if k < 1:
        base = Image.blend(C.zoom_crop(city_base(), Z_CITY, *DECK).convert("RGBA"), sunk(), k)
    else:
        base = sunk().copy()
    t4, t5 = ch.at(4), ch.at(5)
    # card 1: subscribe and like
    if t >= t4:
        a1 = C.ramp(t, t4, 0.25) * (1 - 0.35 * C.ramp(t, t5, 0.4))
        C.card(d, (260, 120, C.W - 260, 400), a1)
        C.text(d, (C.W / 2, 200), "この動画が面白いと思ったら", 44, fill=C.PALE, anchor="mm", alpha=a1)
        ts = ch.at(4, "チャンネルトオロクト")
        C.text(d, (C.W / 2, 310), "チャンネル登録と高評価", int(100 * C.pop(t, ts)), anchor="mm",
               alpha=a1 * C.ramp(t, ts, 0.2))
    # card 2: the call for comments
    if t >= t5:
        a2 = C.ramp(t, t5, 0.25)
        C.card(d, (160, 450, C.W - 160, 880), a2)
        C.text(d, (C.W / 2, 545), "あなたの街の高い建物の影は", 64, anchor="mm", alpha=a2)
        C.text(d, (C.W / 2, 635), "どこまで届く？", 64, anchor="mm", alpha=a2)
        tc = ch.at(5, "シラベテホシイ")
        C.text(d, (C.W / 2, 745), "調べてほしい地理のアイデアと一緒に", 48, fill=C.PALE, anchor="mm",
               alpha=C.ramp(t, tc, 0.3))
        tk = ch.at(5, "コメントランデ")
        C.text(d, (C.W / 2, 822), "コメント欄で教えてください", int(56 * C.pop(t, tk)), anchor="mm",
               alpha=C.ramp(t, tk, 0.2))
    return base


def frame(t):
    lay = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if t < T_CITY:
        base, cr = scene_map(d, t), CR_MAP
    elif t < T_CARDS:
        base, cr = scene_city(d, t), CR_CITY
    else:
        base, cr = scene_cards(d, t), CR_CITY
    base = base.convert("RGBA")
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    a = ap.parse_args()
    if a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch10.mp4"))
