"""Chapter 5 (サンタを追いかける軍). Script: ../../script.md, section "5."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch05.mp4
    python3 render.py --stills 2   # out/stills.jpg

The skeleton draws the subtitles and the credit bar on the night background; the chapter's pictures go in frame().
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402

ch = c.Chapter(5)
W, H = c.W, c.H
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402
import math  # noqa: E402

REF_SHOUP = "commons:The_Santa_Colonel,_US_Air_Force_Colonel_Harry_Shoup.jpg"
REF_OPS = "commons:NORAD_Tracks_Santa_2007_Ops_Center.jpg"
REF_CHEY = "commons:Cheyenne_Mountain_NORAD_entrance_1968.jpg"
CR_PD = "写真: 米国空軍 / Wikimedia Commons (パブリックドメイン)"
CR_WAR = "地図: NASA Blue Marble (NASA GIBS) を加工"
LINE = (70, 110, 150)       # the war-room map's grid (not a meaning colour)

_cache: dict = {}


def cached(k, f):
    if k not in _cache:
        _cache[k] = f()
    return _cache[k]


def over(im, layer, xy=(0, 0)):
    im.alpha_composite(layer, xy)


# ---- the cold-war war-room map: dark North America, grid, range rings, a sweeping radar line
HQ = (-104.8, 38.8)       # Colorado Springs
NA = None


def na():
    global NA
    if NA is None:
        NA = c.FlatMap(-100.0, 52.0, 7200.0, veil=0.72)
    return NA


def warmap():
    def mk():
        m = na()
        b = m.base()
        tint = Image.new("RGBA", (W, H), (33, 109, 134, 70))
        b.alpha_composite(tint)
        d = ImageDraw.Draw(b, "RGBA")
        for lon in range(-180, -20, 10):
            xs, ys = m.xy([lon, lon], [10, 85])
            d.line(list(zip(xs.tolist(), ys.tolist())), fill=LINE + (110,), width=1)
        for lat in range(10, 90, 10):
            xs, ys = m.xy([-180, -20], [lat, lat])
            pts = [m.xy(lo, lat) for lo in range(-180, -19, 4)]
            d.line([(float(x), float(y)) for x, y in pts], fill=LINE + (110,), width=1)
        hx, hy = [float(v) for v in m.xy(*HQ)]
        for r in range(1, 6):
            rr = r * 330
            d.ellipse((hx - rr, hy - rr, hx + rr, hy + rr), outline=LINE + (150,), width=2)
        d.ellipse((hx - 9, hy - 9, hx + 9, hy + 9), fill=c.WHITE + (255,))
        return b, (hx, hy)
    return cached("war", mk)


def sweep(im, t):
    b, (hx, hy) = warmap()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    a0 = (t * 70) % 360
    for k in range(24):
        a = math.radians(a0 - k * 2.2)
        d.line((hx, hy, hx + 1700 * math.cos(a), hy + 1700 * math.sin(a)), fill=c.HILITE + (int(70 * (1 - k / 24)),), width=6)
    im.alpha_composite(lay)


def sled_pos(u):
    """a gentle arc from the north-east of the map to the west"""
    m = na()
    lon = -40 + (-135 + 40) * u
    lat = 66 - 12 * math.sin(math.pi * u)
    x, y = m.xy(lon, lat)
    return float(x), float(y)


def draw_trail(d, u):
    pts = [sled_pos(v / 40 * u) for v in range(41)]
    for i in range(0, len(pts) - 1, 2):
        d.line((pts[i], pts[i + 1]), fill=c.HILITE + (230,), width=5)


def headline(d, t, s, a, y=70, size=60, alpha=1.0):
    al = c.ramp(t, a) * alpha
    c.text(d, (W / 2, y), s, size, anchor="ma", bold=True, alpha=al, stroke=5)


def chip(d, xy, s, t, a, size=52, outline=c.HILITE):
    al = c.ramp(t, a, 0.3)
    if al <= 0.01:
        return
    x, y = xy
    w = c.font(size, True).getlength(s) + 70
    d.rounded_rectangle((x, y, x + w, y + size + 36), 16, fill=(36, 36, 44, int(240 * al)),
                        outline=outline + (int(255 * al),), width=3)
    c.text(d, (x + w / 2, y + (size + 36) / 2), s, size, anchor="mm", bold=True, alpha=al)
    return w


def bubble(d, box, s, t, a, solid, tag, size=54, tag_a=None):
    al = c.ramp(t, a, 0.4)
    if al <= 0.01:
        return
    x0, y0, x1, y1 = box
    sc = c.pop(t, a)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2 * sc, (y1 - y0) / 2 * sc
    col = c.HILITE if solid else c.GREY
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 40, fill=(14, 28, 25, int(240 * al)))
    if solid:
        d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 40, outline=col + (int(255 * al),), width=6)
    else:
        n = 36
        for k in range(n):       # dashed outline, a story that is only told
            if k % 2:
                continue
            pass
        d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), 40, outline=col + (int(200 * al),), width=3)
    c.text(d, (cx, cy - 14), s, size, anchor="mm", bold=True, alpha=al)
    if tag:
        c.text(d, (cx, cy + hh - 34), tag, 36, fill=c.PALE, anchor="mm", alpha=al * (c.ramp(t, tag_a, 0.4) if tag_a else 1))


def phone_scene(im, d, t, t0):
    ph = cached("phone", lambda: c.irasutoya("phone_kurodenwa_call.png", 420))
    boy = cached("boy", lambda: c.irasutoya("pajama_boy.png", 620))
    shake = 0
    if t0 <= t < 24.3:
        shake = int(10 * math.sin((t - t0) * 40))
    pa = c.ramp(t, t0, 0.3)
    im.alpha_composite(c.fade(ph, pa), (330 + shake, 330))
    # ringing marks
    if t0 <= t < 24.3 and int((t - t0) * 4) % 2 == 0:
        for k in range(3):
            d.arc((300 - k * 30, 300 - k * 30, 780 + k * 30, 800 + k * 30), 200, 250, fill=c.WHITE + (200,), width=6)
    ba = c.ramp(t, 22.4, 0.4)
    im.alpha_composite(c.fade(boy, ba), (1150, 220 + c.bob(t, 0.3)))
    bubble(d, (900, 150, 1760, 290), "サンタクロースですか？", t, 24.3, True, None, size=58)
    c.text(d, (480, 240), "ハリー・ショウプ大佐の机の電話", 44, anchor="ma", alpha=c.ramp(t, 20.4), stroke=4)


def photo_scene(t, ref, t0, t1, zoom=(1.0, 1.08), focus=(0.5, 0.5), key=None):
    img = cached("img" + ref, lambda: c.photo(ref))
    return c.photo_frame(img, t, t0, t1, zoom, focus)


def frame(t: float):
    im, d = c.canvas()
    cr = [c.CREDIT_IRASUTOYA]
    if t < 6.3:                                   # 0: the organisation that follows Santa
        b, _ = warmap()
        im.alpha_composite(b)
        sweep(im, t)
        d = ImageDraw.Draw(im, "RGBA")
        u = c.ease((t - 0.5) / 5.5)
        draw_trail(d, u)
        x, y = sled_pos(u)
        s = c.santa(240)
        im.alpha_composite(s, (int(x - 120), int(y - 100 + c.bob(t))))
        headline(d, t, "サンタの居場所を、毎年追いかける組織", 2.1, size=62)
        cr = [CR_WAR, c.CREDIT_IRASUTOYA]
    elif t < 12.4:                                # 1: NORAD
        im.alpha_composite(photo_scene(t, REF_CHEY, 6.3, 12.4, (1.0, 1.1), (0.5, 0.78)))
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((0, 0, W, 190), fill=(14, 28, 25, 150))
        headline(d, t, "北アメリカの空を守る", 6.4, y=30, size=62)
        if t >= 8.3:
            card_a = c.ramp(t, 8.3)
            d.rounded_rectangle((330, 700, 1590, 860), 20, fill=(36, 36, 44, int(235 * card_a)), outline=c.WHITE + (int(255 * card_a),), width=3)
            c.text(d, (960, 750), "北米航空宇宙防衛司令部", 60, anchor="mm", bold=True, alpha=card_a)
            c.text(d, (960, 822), "NORAD (ノーラッド)", 44, anchor="mm", fill=c.PALE, alpha=c.ramp(t, 11.0))
        cr = [CR_PD]
    elif t < 17.0:                                # 2: the date
        sc = c.pop(t, 15.2, 0.4)
        c.text(d, (W / 2, 470), "1955年11月30日", int(130 * sc), anchor="mm", bold=True, alpha=c.ramp(t, 13.6, 0.5), stroke=6)
        c.text(d, (W / 2, 640), "アメリカの防空司令部", 58, anchor="mm", fill=c.PALE, alpha=c.ramp(t, 16.0, 0.5), stroke=4)
        cr = []
    elif t < 20.9:                                # 3: Colonel Shoup
        im.alpha_composite(photo_scene(t, REF_SHOUP, 17.0, 20.9, (1.0, 1.06), (0.5, 0.25)))
        d = ImageDraw.Draw(im, "RGBA")
        al = c.ramp(t, 19.2)
        d.rounded_rectangle((60, 620, 760, 760), 20, fill=(36, 36, 44, int(235 * al)), outline=c.WHITE + (int(255 * al),), width=3)
        c.text(d, (410, 690), "ハリー・ショウプ大佐", 54, anchor="mm", bold=True, alpha=al)
        cr = [CR_PD]
    elif t < 27.45:                               # 4: the phone call
        phone_scene(im, d, t, 20.9)
    elif t < 37.8:                                # 5: the sleigh on the air defense map
        b, (hx, hy) = warmap()
        im.alpha_composite(b)
        sweep(im, t)
        d = ImageDraw.Draw(im, "RGBA")
        c.text(d, (hx + 20, hy + 26), "司令部", 44, bold=True, stroke=4, alpha=c.ramp(t, 29.1))
        u = c.ease((t - 32.2) / 2.6) if t >= 32.2 else 0
        if u > 0:
            draw_trail(d, u)
            x, y = sled_pos(u)
            sa = c.pop(t, 32.2, 0.5)
            s = c.santa(int(260 * sa))
            im.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2 + c.bob(t))))
        headline(d, t, "防空用の地図に、サンタのそりを描き足す", 30.1, size=60)
        if t >= 35.4:
            chip(d, (560, 730), "報道陣に発表", t, 35.4, size=58, outline=c.WHITE)
        cr = [CR_WAR, c.CREDIT_IRASUTOYA]
    elif t < 54.7:                                # 6: the story grows
        ph = cached("phone2", lambda: c.irasutoya("phone_kurodenwa_call.png", 300))
        boy = cached("boy2", lambda: c.irasutoya("pajama_boy.png", 460))
        headline(d, t, "語られるたびに、話は大きくなった", 38.2, y=60, size=62)
        im.alpha_composite(c.fade(boy, c.ramp(t, 38.4)), (110, 230 + c.bob(t, 0.3)))
        im.alpha_composite(c.fade(ph, c.ramp(t, 38.4)), (330, 470))
        solid_a = 50.0
        bubble(d, (740, 170, 1830, 320), "電話が殺到した", t, 42.7, False, "とも語られる話", 62, 46.3)
        bubble(d, (740, 350, 1830, 500), "新聞の印刷ミスだった", t, 44.2, False, "とも語られる話", 62, 46.3)
        bubble(d, (740, 540, 1830, 730), "間違い電話をかけてきた、1人の子ども", t, 50.0, True, "当時の記録に近い話では、そうだったようです", 56, 51.4)
        cr = [c.CREDIT_IRASUTOYA]
    elif t < 61.8:                                # 7: NORAD today
        im.alpha_composite(photo_scene(t, REF_OPS, 54.7, 61.8, (1.0, 1.1), (0.5, 0.4)))
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((0, 0, W, 170), fill=(14, 28, 25, 150))
        headline(d, t, "いまの NORAD の追いかけ方", 55.0, y=30, size=62)
        chip(d, (200, 760), "レーダー", t, 56.3)
        chip(d, (760, 760), "衛星", t, 57.0)
        chip(d, (1180, 760), "戦闘機", t, 57.6)
        cr = [CR_PD]
    else:                                         # 8: NORAD tells where, not how far
        jp = cached("jp", c.japan)
        base = cached("jpbase", lambda: jp.base())
        left = base.copy()
        dl = ImageDraw.Draw(left, "RGBA")
        sx, sy = [float(v) for v in jp.xy(139.7, 35.7)]
        pa = c.ramp(t, 63.4, 0.5)
        pulse = 1 + 0.25 * math.sin(t * 5)
        for r, a in ((70, 50), (45, 90), (22, 255)):
            rr = r * pulse
            dl.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=c.HILITE + (int(a * pa),))
        right = cached("jpright", lambda: _right(jp))
        pw, ph_ = 900, 506
        for (px, im_) in ((40, left), (980, right)):
            small = im_.resize((pw, ph_), Image.LANCZOS)
            im.alpha_composite(small, (px, 200))
            d.rectangle((px, 200, px + pw, 200 + ph_), outline=(120, 160, 146, 255), width=2)
        c.text(d, (490, 160), "NORADが伝えるもの", 54, anchor="mm", bold=True, alpha=c.ramp(t, 62.7), stroke=4)
        c.text(d, (490, 775), "サンタの、いまの居場所", 56, anchor="mm", fill=c.HILITE, bold=True, alpha=c.ramp(t, 65.1), stroke=4)
        c.text(d, (1430, 160), "こちらが引いた道", 54, anchor="mm", bold=True, alpha=c.ramp(t, 66.4), stroke=4)
        c.text(d, (1430, 775), "一晩で、何キロ？", 56, anchor="mm", fill=c.WHITE, bold=True, alpha=c.ramp(t, 67.5), stroke=4)
        cr = [c.CREDIT_EARTH, c.CREDIT_ROUTE]
    c.subtitles(d, t, ch)
    c.credit_bar(d, c.credits(*cr) if cr else "")
    return im


def _right(jp):
    r = jp.base()
    r.alpha_composite(jp.children())
    d = ImageDraw.Draw(r, "RGBA")
    jp.road(d, width=7)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch05.mp4"))


if __name__ == "__main__":
    main()
