"""Chapter 1: 電気の境目 (線 1/11).

    python render.py            # candidates/ch01.mp4
    python render.py --stills   # candidates/stills.jpg (every 2.5 s)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

CH = 1
LID = "freq"
META = load_lines(CH)
LN = META["lines"]
PHOTOS = CACHE / "photos"
IRASUTO = REPO / "tmp/.cache/irasutoya"

S = [r["start"] for r in LN]          # start of each spoken line
E = [r["start"] + r["dur"] for r in LN]

JAPAN = (137.0, 37.4, 56)
CHUBU = (138.2, 36.1, 150)
CHUBU0 = (137.9, 36.5, 95)

MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
HIST_CREDIT = "資料: 川崎市 市民講座「電気事業の始まりと電化の歴史」(東京電力 電気の史料館)"
LINK_CREDIT = "資料: 東京電力報 (東京電力、2021年)"

FUJI_PHOTO = PHOTOS / "ch01_fujikawa_crop.jpg"
FUJI_CREDIT = "写真: tomohisa suna / Wikimedia Commons (CC BY 2.0)、切り抜き"

XF = 0.4                              # crossfade


# ---------- helpers ----------

def dark(frame, k):
    return Image.eval(frame, lambda v: int(v * k))


def box(d, xy, fill=(22, 22, 29, 215), r=20, outline=None):
    d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=3 if outline else 0)


def overlay(frame, fn, alpha=1.0):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov))
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def pop(t, t0, d=0.35):
    """1 -> 1.15 -> 1 once, for the thing to look at."""
    u = (t - t0) / d
    return 1 + 0.15 * math.sin(math.pi * u) if 0 <= u <= 1 else 1


def fit(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)


# ---------- scenes ----------

def s_japan(t):
    """Map: the yellow line drawn from the north; 東日本 50ヘルツ / 西日本 60ヘルツ."""
    f = night(JAPAN)
    draw_line(f, JAPAN, LID, width=6, draw=ramp(t, S[0], S[0] + 2.0))
    a1, a2 = ramp(t, 6.3, 6.7), ramp(t, 8.6, 9.0)
    overlay(f, lambda d: text_box(d, to_screen(JAPAN, 141.6, 38.6), "東日本は 50ヘルツ", size=int(52 * pop(t, 6.3))), a1)
    overlay(f, lambda d: text_box(d, to_screen(JAPAN, 132.6, 35.2), "西日本は 60ヘルツ", size=int(52 * pop(t, 8.6))), a2)
    return f


def s_fuji(t):
    t0, t1 = 11.4, 14.6
    f = photo_frame(FUJI_PHOTO, t - t0, t1 - t0, zoom=(1.0, 1.06), focus=(0.5, 0.5))
    overlay(f, lambda d: text_box(d, (330, 140), "静岡県の富士川", size=56))
    return f


def s_chubu(t):
    cam = cam_lerp(CHUBU0, CHUBU, ramp(t, 14.4, 16.0))
    f = night(cam)
    draw_line(f, cam, LID, width=6)
    pin(f, cam, 138.62, 35.12, "静岡県の富士川", size=40, offset=(150, 50))
    pin(f, cam, 137.86, 37.04, "新潟県の糸魚川", size=40, offset=(-190, -40),
        alpha=ramp(t, 14.9, 15.2))
    return f


LAMP = None


def lamp():
    """いらすとや「白熱電球」: the lights the Meiji 電燈 companies sold, hanging from the top edge."""
    global LAMP
    if LAMP is None:
        LAMP = fit(Image.open(IRASUTO / "light_hakunetsu.png").convert("RGBA"), 400, 372)
    return LAMP


HIST = [  # (appears at, rows)
    (S[3] + 2.0, ["1895年", "東京電燈", "浅草の発電所", "ドイツの発電機"], "50ヘルツ"),
    (S[4] + 0.3, ["のちに", "大阪電燈", "", "アメリカの発電機"], "60ヘルツ"),
    (S[5] + 2.6, ["当時", "京都の", "蹴上発電所", ""], "133ヘルツ"),
]


def s_hist(t):
    """Cards: three Meiji frequencies, one by one, in fixed places."""
    f = dark(night(JAPAN), 0.35).filter(ImageFilter.GaussianBlur(6))
    g = lamp()
    f.paste(g, (150, 40), g)
    overlay(f, lambda d: d.text((640, 200), "明治時代、電気の周波数はまちまち", font=font(54), fill=(255, 255, 255),
                                anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0)), ramp(t, S[3] + 0.3, S[3] + 0.8))
    for i, (ta, rows, hz) in enumerate(HIST):
        a = ramp(t, ta, ta + 0.4)
        if a <= 0:
            continue
        cx = 360 + i * 600
        s = pop(t, ta + 0.1)

        def drw(d, cx=cx, rows=rows, hz=hz, s=s):
            box(d, (cx - 260, 500, cx + 260, 870))
            y = 550
            for j, r in enumerate(rows):
                if r:
                    d.text((cx, y), r, font=font(46 if j == 0 else 40), fill=(255, 255, 255) if j else (200, 205, 215),
                           anchor="mm")
                y += 62
            d.text((cx, 812), hz, font=font(int(76 * s)), fill=(255, 255, 255), anchor="mm")
        overlay(f, drw, a)
    return f


def s_link(t):
    """A moving diagram: 東の電気 50ヘルツ <-> 周波数を変える施設 <-> 西の電気 60ヘルツ, then 120 -> 210万キロワット."""
    f = dark(night(JAPAN), 0.35).filter(ImageFilter.GaussianBlur(6))
    flow = (t - S[7]) * 0.6

    def drw(d):
        L, M, R = (100, 140, 480, 400), (600, 140, 940, 400), (1060, 140, 1440, 400)
        box(d, L)
        box(d, R)
        box(d, M, fill=(40, 40, 47, 235), outline=(200, 205, 215, 255))
        d.text(((L[0] + L[2]) / 2, 225), "東の電気", font=font(50), fill=(255, 255, 255), anchor="mm")
        d.text(((L[0] + L[2]) / 2, 315), "50ヘルツ", font=font(62), fill=(255, 255, 255), anchor="mm")
        d.text(((R[0] + R[2]) / 2, 225), "西の電気", font=font(50), fill=(255, 255, 255), anchor="mm")
        d.text(((R[0] + R[2]) / 2, 315), "60ヘルツ", font=font(62), fill=(255, 255, 255), anchor="mm")
        d.text(((M[0] + M[2]) / 2, 235), "周波数を", font=font(46), fill=(255, 255, 255), anchor="mm")
        d.text(((M[0] + M[2]) / 2, 305), "変える施設", font=font(46), fill=(255, 255, 255), anchor="mm")
        # dots going both ways: the exchange
        for x0, x1 in ((480, 600), (940, 1060)):
            for k in range(4):
                u = (flow + k / 4) % 1
                d.ellipse((x0 + (x1 - x0) * u - 7, 235 - 7, x0 + (x1 - x0) * u + 7, 235 + 7), fill=(230, 235, 245, 255))
                v = 1 - u
                d.ellipse((x0 + (x1 - x0) * v - 7, 305 - 7, x0 + (x1 - x0) * v + 7, 305 + 7), fill=(150, 160, 180, 255))
    overlay(f, drw)

    # 2021: 120 -> 210 万キロワット
    a = ramp(t, S[7] + 0.8, S[7] + 1.2)
    g1, g2 = ramp(t, S[7] + 3.0, S[7] + 4.0), ramp(t, S[7] + 5.6, S[7] + 6.8)

    def bars(d):
        box(d, (100, 500, 1440, 820))
        X0, X1 = 400, 1000
        sc = (X1 - X0) / 210
        d.text((140, 560), "東と西でやりとりできる電気", font=font(44), fill=(200, 205, 215), anchor="lm")
        for j, (lab, v, g) in enumerate((("2021年まで", 120, g1), ("2021年から", 210, g2))):
            y = 660 + j * 90
            d.text((X0 - 24, y), lab, font=font(38), fill=(255, 255, 255), anchor="rm")
            if g > 0:
                d.rectangle((X0, y - 20, X0 + sc * v * g, y + 20), fill=(230, 235, 245, 255))
            if g > 0.6:
                d.text((X0 + sc * v * g + 16, y), f"{v}万キロワット", font=font(38), fill=(255, 255, 255), anchor="lm")
    overlay(f, bars, a)
    return f


def count_text(u, n):
    # rounded to 万 as the narration says it (6449万人); common.man() truncates
    return man(int(round(n * u / 10000)) * 10000)


def s_count(t):
    """Map: the east side tinted in the line's colour; the east and west populations count up."""
    f = night(JAPAN)
    f = tint(f, JAPAN, LID, ramp(t, S[8] + 0.5, S[8] + 2.0))
    draw_line(f, JAPAN, LID, width=6)
    ue, uw = ramp(t, 69.0, 71.0), ramp(t, 71.4, 73.2)
    sp = SPLIT[LID]
    overlay(f, lambda d: text_box(d, (1330, 760), "電気の線の東 " + count_text(ue, sp["east"]), size=50), ramp(t, 68.8, 69.1))
    overlay(f, lambda d: text_box(d, (560, 560), "電気の線の西 " + count_text(uw, sp["west"]), size=50), ramp(t, 71.2, 71.5))
    return f


def s_chart(t):
    f = s_count(t)
    f = dark(f, 0.55)
    chart(f, [LID], grow={LID: ramp(t, 75.3, 76.6)})
    return f


CONV_PHOTO = PHOTOS / "ch01_shinshinano_crop.jpg"
CONV_CREDIT = "写真: くろふね / Wikimedia Commons (CC BY 3.0)、切り抜き"


def s_conv(t):
    t0, t1 = 44.8, 51.8
    f = photo_frame(CONV_PHOTO, t - t0, t1 - t0, zoom=(1.0, 1.07), focus=(0.5, 0.5))
    overlay(f, lambda d: text_box(d, (520, 130), "長野県の新信濃変電所", size=56))
    overlay(f, lambda d: text_box(d, (520, 220), "この変電所に、周波数を変える施設", size=40), ramp(t, 46.8, 47.2))
    return f


SCENES = [  # (t0, t1, fn, credit, kind)
    (0.0, 11.6, s_japan, MAP_CREDIT, "map"),
    (11.6, 14.6, s_fuji, FUJI_CREDIT, "photo"),
    (14.6, 17.6, s_chubu, MAP_CREDIT, "map"),
    (17.6, 44.8, s_hist, HIST_CREDIT + " / イラスト: いらすとや", "card"),
    (44.8, 51.8, s_conv, CONV_CREDIT, "photo"),
    (51.8, 61.2, s_link, LINK_CREDIT, "diagram"),
    (61.2, 74.8, s_count, MAP_CREDIT, "map"),
    (74.8, 1e9, s_chart, POP_CREDIT, "chart"),
]


def make_frame(t):
    i = max(k for k, s in enumerate(SCENES) if s[0] <= t)
    t0, _, fn, cred, kind = SCENES[i]
    f = fn(t)
    if i > 0 and t < t0 + XF:               # crossfade from the previous scene
        prev = SCENES[i - 1][2](t)
        f = Image.blend(prev, f, ease((t - t0) / XF))
    lit = [LID] if t >= S[0] else []
    panel(f, lit, {LID: ramp(t, S[0], S[0] + 0.4)}, alpha=0.6 if kind == "photo" else 1.0)
    subtitle(f, line_at(LN, t))
    credit(f, cred)
    return f


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills(CH, make_frame))
    else:
        print(write_video(CH, make_frame))
