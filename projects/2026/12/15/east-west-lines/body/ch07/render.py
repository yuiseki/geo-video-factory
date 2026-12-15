"""7. 飛び地と、区域の無い線 (線 10/11、11/11).

    python render.py            # candidates/ch07.mp4
    python render.py --stills   # candidates/stills.jpg
    python render.py --at 12 50 # candidates/at_XXX.jpg

Scenes (times are voice.wav seconds; word times are estimated from the kana of lines.json):
  map    0.0-19.6   雑煮の線。庄内と一関、高知だけを白で灯す (丸餅、丸餅、角餅)。10 本目で列島へ引き、牛肉の線を北から引く
  illus 19.6-42.8   いらすとやの牛肉と豚肉。「西日本は牛肉」「東日本は豚肉」、全国の 1 年の支出を棒で
  map   42.8-83.8   県庁所在市 47 の点 (比の大きい町ほど明るい薄いピンク)。京都市と和歌山市、牛肉の西を塗る、
                    鳥取市・松江市・那覇市、東北へ寄って山形市と東京区部
  chart 83.8-100.8  東の割合の横棒 10 本目 (57.0%)、4666万人〜8604万人の幅を薄い帯で
  map  100.8-104.8  近畿。エスカレーターの線を北から引く
  photo 104.8-124.4 阪急梅田駅のエスカレーター (右に立つ列、CC0)
  map  124.4-133.2  大阪と兵庫を西、京都を両方として塗る
  chart 133.2-end   横棒 11 本がそろう
"""
from __future__ import annotations

import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403
from common import CACHE, LINES, REPO, BBOX, BASE_PPD, COSPHI, _mesh, _grid  # noqa: E402

CHAP = 7
META = load_lines(CHAP)
LN = META["lines"]
TOTAL = META["total"]

PREV = ORDER[:9]                      # freq .. zoni
LIT = ORDER[:11]
MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
KAKEI = json.loads((PROJ / "trial/out/kakei_beef_pork.json").read_text())
KAKEI_SRC = "家計調査 (二人以上の世帯) 2023〜2025年平均 (総務省統計局) を加工して作成"
ILLUS = REPO / "tmp/.cache/irasutoya"
PHOTO = CACHE / "photos/ch07_escalator_umeda.jpg"
PHOTO_CREDIT = "写真: Kyoww / Wikimedia Commons (CC0)"
PINK = LINES["beef"][0]
WHITE = (255, 255, 255)


# ---------- word times ----------

def _mora(s: str) -> int:
    return len(re.sub(r"[ '/_]", "", s))


def wt(i: int, sub: str, nth: int = 0) -> float:
    """Approximate time a substring of line i is said: the comma-separated segment from the kana,
    then the share of characters inside the segment."""
    r = LN[i]
    text = r["text"]
    pos = -1
    for _ in range(nth + 1):
        pos = text.index(sub, pos + 1)
    tsegs = re.split(r"(?<=[、。])", text)
    ksegs = [k for k in r["kana"].split("、")]
    acc, si = 0, 0
    for si, s in enumerate(tsegs):
        if acc + len(s) > pos:
            break
        acc += len(s)
    within = (pos - acc) / max(len(tsegs[si]), 1)
    if len(ksegs) == len([s for s in tsegs if s]):
        m = [_mora(k) for k in ksegs]
        tot = sum(m)
        u = (sum(m[:si]) + within * m[si]) / tot
    else:
        u = pos / len(text)
    return r["start"] + r["dur"] * u


T_SHONAI = wt(1, "山形県")
T_ICHI = wt(1, "岩手県")
T_MARU = wt(1, "丸餅")
T_KOCHI = wt(2, "高知県")
T_KAKU = wt(2, "角餅")
T_BEEF = LN[3]["start"]
T_SAY_BEEF, T_SAY_PORK = wt(4, "西日本"), wt(4, "東日本")
T_NAT_B, T_NAT_P = wt(5, "牛肉に"), wt(5, "豚肉は")
T_MORE = wt(5, "豚肉のほう")
T_DOTS = LN[6]["start"]
T_KYOTO, T_WAKA = wt(6, "京都市"), wt(6, "和歌山市")
T_WEST = wt(7, "牛肉の西")
T_SPREAD = wt(7, "近畿")
T_TOTTORI, T_MATSUE, T_NAHA = wt(8, "鳥取市"), wt(8, "松江市"), wt(8, "那覇市")
T_YAMA = wt(9, "山形市", 1)
T_TOKYO = wt(9, "東京")
T_PCT_B = wt(10, "東は")
T_RANGE = wt(10, "東の人口")
T_ESC = LN[11]["start"]
T_OSAKA = wt(14, "大阪と")
T_KYOTO_E = wt(14, "京都")
T_PCT_E = wt(15, "東は")

# scene boundaries
# each scene starts 0.1-0.8 s before the line it belongs to (from lines.json, so a re-voiced line moves them)
S_ILLUS = LN[4]["start"] - 0.13
S_DOTS = LN[6]["start"] - 0.2
S_CHART1 = LN[10]["start"] - 0.26
S_ESCMAP = LN[11]["start"] - 0.28
S_PHOTO = LN[12]["start"] - 0.1
S_ESC2 = LN[14]["start"] - 0.25
S_CHART2 = LN[15]["start"] - 0.22

CAM_JAPAN = (136.4, 36.4, 60)
CAM_TOHOKU = (140.4, 38.75, 190)
CAM_KOCHI = (133.55, 33.65, 190)
CAM_DOTS = (133.6, 34.0, 44)
CAM_YAMA = (139.6, 37.1, 105)
CAM_KANSAI = (135.25, 34.85, 300)

CITY = {  # 県庁所在市の市役所のおおよその位置
    "01": (141.35, 43.06), "02": (140.74, 40.82), "03": (141.15, 39.70), "04": (140.87, 38.27),
    "05": (140.10, 39.72), "06": (140.36, 38.24), "07": (140.47, 37.75), "08": (140.45, 36.37),
    "09": (139.88, 36.57), "10": (139.06, 36.39), "11": (139.65, 35.86), "12": (140.12, 35.61),
    "13": (139.69, 35.69), "14": (139.64, 35.44), "15": (139.02, 37.90), "16": (137.21, 36.70),
    "17": (136.63, 36.56), "18": (136.22, 36.06), "19": (138.57, 35.66), "20": (138.18, 36.65),
    "21": (136.76, 35.42), "22": (138.38, 34.98), "23": (136.91, 35.18), "24": (136.51, 34.73),
    "25": (135.87, 35.00), "26": (135.77, 35.01), "27": (135.50, 34.69), "28": (135.18, 34.69),
    "29": (135.80, 34.69), "30": (135.17, 34.23), "31": (134.24, 35.50), "32": (133.05, 35.47),
    "33": (133.93, 34.66), "34": (132.46, 34.40), "35": (131.47, 34.19), "36": (134.56, 34.07),
    "37": (134.04, 34.34), "38": (132.77, 33.84), "39": (133.53, 33.56), "40": (130.40, 33.59),
    "41": (130.30, 33.25), "42": (129.87, 32.75), "43": (130.74, 32.80), "44": (131.61, 33.24),
    "45": (131.42, 31.91), "46": (130.56, 31.56), "47": (127.68, 26.21),
}


# ---------- layers of my own ----------

def _lpx(lon, lat):
    w, s, e, n = BBOX
    return int((lon - w) * BASE_PPD * COSPHI), int((n - lat) * BASE_PPD)


@lru_cache(None)
def region(name: str, box: tuple) -> Image.Image:
    """A cached common layer kept only inside box (west, south, east, north)."""
    src = layer(name)
    out = Image.new("L", src.size, 0)
    x0, y0 = _lpx(box[0], box[3])
    x1, y1 = _lpx(box[2], box[1])
    out.paste(src.crop((x0, y0, x1, y1)), (x0, y0))
    return out


SHONAI_BOX = (139.4, 38.2, 140.35, 39.25)
ICHI_BOX = (140.6, 38.6, 141.7, 39.2)
KOCHI_BOX = (132.3, 32.5, 134.6, 34.0)


@lru_cache(None)
def west_mask(kind: str) -> Image.Image:
    """'beef': cells whose prefecture spends at least 2/3 as much on beef as on pork; 'esc': Osaka and Hyogo."""
    m = _mesh()
    pref = np.array([c[:2] for c in m["code5"]])
    if kind == "beef":
        ratio = {k: v["ratio"] for k, v in KAKEI["by_pref"].items()}
        sel = np.array([ratio[p] >= 2 / 3 for p in pref], np.float32)
    else:
        sel = np.isin(pref, ["27", "28"]).astype(np.float32)
    acc = _grid(m["lon"], m["lat"], sel)
    img = Image.fromarray((np.clip(acc, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    return img.filter(ImageFilter.GaussianBlur(1.5))


def glow_mask(frame, cam, mask_layer, alpha, colour=WHITE, k=0.85):
    if alpha <= 0:
        return frame
    m = view(mask_layer, cam).point(lambda v: int(v * alpha * k))
    return Image.composite(Image.new("RGB", (W, H), colour), frame, m)


def tint_mask(frame, cam, mask_layer, alpha, colour):
    if alpha <= 0:
        return frame
    m = view(mask_layer, cam).point(lambda v: int(v * alpha * 0.30))
    return Image.composite(Image.new("RGB", (W, H), colour), frame, m)


# ---------- small drawing helpers ----------

def label(frame, cam, lon, lat, text, alpha=1.0, size=36, colour=WHITE, dy=0, dx=0):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x, y = to_screen(cam, lon, lat)
    text_box(d, (x + dx, y + dy), text, size=size, fill=colour)
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def corner_note(frame, rows, alpha=1.0):
    """Top-left legend box: [(text, colour)]."""
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = font(32)
    wmax = max(d.textlength(t, font=f) for t, _ in rows)
    d.rounded_rectangle((40, 36, 40 + wmax + 48, 36 + 52 * len(rows) + 24), radius=14, fill=(5, 7, 14, 200))
    for i, (t, c) in enumerate(rows):
        d.text((64, 36 + 12 + 52 * i + 26), t, font=f, fill=c, anchor="lm")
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


@lru_cache(None)
def illus(name: str, width: int) -> Image.Image:
    im = Image.open(ILLUS / name).convert("RGBA")
    return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)


def base_map(cam, thick=(), draw=None):
    """Night map with earlier lines thin; lines in `thick` wide (draw: {lid: u})."""
    f = night(cam)
    draw = draw or {}
    for lid in PREV:
        if lid not in thick:
            draw_line(f, cam, lid, width=3, alpha=0.55)
    return f


# ---------- scenes ----------

def scene_zoni(t):
    if t < T_SHONAI - 0.3:
        cam = cam_lerp(CAM_JAPAN, CAM_TOHOKU, ramp(t, LN[0]["start"] + 2.5, T_SHONAI - 0.3))
    elif t < T_KOCHI - 0.6:
        cam = CAM_TOHOKU
    elif t < T_BEEF:
        cam = cam_lerp(CAM_TOHOKU, CAM_KOCHI, ramp(t, T_KOCHI - 0.9, T_KOCHI + 0.3))
    else:
        cam = cam_lerp(CAM_KOCHI, CAM_JAPAN, ramp(t, T_BEEF, T_BEEF + 1.6))
    f = base_map(cam, thick=("zoni",))
    out = ramp(t, T_BEEF + 0.2, T_BEEF + 1.6)          # the enclaves dim as the beef line comes
    a_sh = ramp(t, T_SHONAI, T_SHONAI + 0.5) * (1 - 0.6 * out)
    a_ic = ramp(t, T_ICHI, T_ICHI + 0.5) * (1 - 0.6 * out)
    a_ko = ramp(t, T_KOCHI, T_KOCHI + 0.5) * (1 - 0.6 * out)
    f = glow_mask(f, cam, region("west_zoni", SHONAI_BOX), a_sh)
    f = glow_mask(f, cam, region("west_zoni", ICHI_BOX), a_ic)
    f = glow_mask(f, cam, region("side_zoni", KOCHI_BOX), a_ko)
    draw_line(f, cam, "zoni", width=lerp(5, 3, out), alpha=lerp(1.0, 0.55, out))
    draw_line(f, cam, "beef", width=6, draw=ramp(t, T_BEEF + 0.4, T_BEEF + 2.6))
    la = 1 - ramp(t, T_BEEF, T_BEEF + 0.8)
    label(f, cam, 139.85, 38.75, "丸餅", alpha=ramp(t, T_MARU, T_MARU + 0.3) * la, size=40, dx=-110)
    label(f, cam, 141.15, 38.92, "丸餅", alpha=ramp(t, T_MARU, T_MARU + 0.3) * la, size=40, dx=110)
    label(f, cam, 133.4, 33.5, "角餅", alpha=ramp(t, T_KAKU, T_KAKU + 0.3) * la, size=40, dy=110)
    label(f, cam, 135.6, 37.2, "お雑煮の線", alpha=(1 - ramp(t, 2.6, 3.2)) * ramp(t, 0.4, 0.8), size=40,
          colour=WHITE)
    return f, MAP_CREDIT


def scene_meat(t):
    f = _plain().copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    xl, xr = 520, 1180
    for cx, name, ts, say in ((xl, "niku_gyu.png", T_SAY_BEEF, "西日本は牛肉"),
                              (xr, "niku_buta.png", T_SAY_PORK, "東日本は豚肉")):
        im = illus(name, 400)
        a = ramp(t, ts - 0.2, ts + 0.3) if t < T_NAT_B - 0.5 else 1.0
        im2 = im.copy()
        im2.putalpha(im.getchannel("A").point(lambda v: int(v * (0.35 + 0.65 * a))))
        ov.paste(im2, (int(cx - im.width / 2), 170), im2)
        u = ramp(t, ts, ts + 0.3) * (1 - ramp(t, T_NAT_B - 0.8, T_NAT_B - 0.3))
        if u > 0:
            text_box(d, (cx, 110), say, size=48, fill=(255, 255, 255, int(255 * u)), bg=(5, 7, 14, int(200 * u)))
    # national spending per year, as two bars
    nb, npk = KAKEI["national"]
    ua = ramp(t, T_NAT_B - 0.6, T_NAT_B - 0.1)
    if ua > 0:
        text_box(d, ((xl + xr) / 2, 110), "全国の1世帯が1年に使うお金", size=44, fill=(255, 255, 255, int(255 * ua)),
                 bg=(5, 7, 14, int(200 * ua)))
    f.paste(ov, (0, 0), ov)
    d2 = ImageDraw.Draw(f, "RGBA")
    for cx, val, ts, name in ((xl, nb, T_NAT_B, "牛肉"), (xr, npk, T_NAT_P, "豚肉")):
        u = ramp(t, ts, ts + 1.0)
        if u <= 0:
            continue
        d2.text((cx, 560), f"{name} {int(val * ease(u))}円", font=font(56), fill=(255, 255, 255, 255), anchor="mm")
        wbar = 520 * val / npk * ease(u)
        d2.rounded_rectangle((cx - 260, 620, cx - 260 + wbar, 676), radius=8, fill=(235, 238, 245, 235))
    if t >= T_MORE:
        a = ramp(t, T_MORE, T_MORE + 0.4)
        d2.text((xr, 740), "豚肉のほうが多い", font=font(46), fill=(255, 214, 120, int(255 * a)), anchor="mm")
    return f, "イラスト: いらすとや / " + KAKEI_SRC


def dot_colour(ratio):
    u = min(max((ratio - 0.25) / (1.06 - 0.25), 0), 1) ** 1.2
    return tuple(int(v) for v in lerp((70, 52, 64), (255, 214, 228), u))


def scene_dots(t):
    if t < T_YAMA - 1.0:
        cam = CAM_DOTS
    else:
        cam = cam_lerp(CAM_DOTS, CAM_YAMA, ramp(t, T_YAMA - 1.0, T_YAMA + 0.6))
    f = night(cam)
    f = Image.blend(f, Image.new("RGB", (W, H), BG), 0.35)           # dim so the dots read
    tw = ramp(t, T_WEST, T_WEST + 0.8)
    f = tint_mask(f, cam, west_mask("beef"), tw * 1.4, PINK)
    for lid in PREV:
        draw_line(f, cam, lid, width=3, alpha=0.4)
    draw_line(f, cam, "beef", width=lerp(3, 6, tw), alpha=lerp(0.55, 1.0, tw))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    items = sorted(KAKEI["by_pref"].items(), key=lambda kv: kv[1]["ratio"])
    for i, (code, v) in enumerate(items):
        a = ramp(t, T_DOTS + 0.02 * i, T_DOTS + 0.02 * i + 0.4)
        if a <= 0:
            continue
        x, y = to_screen(cam, *CITY[code])
        r = 8 if cam[2] < 80 else 11
        col = dot_colour(v["ratio"])
        d.ellipse((x - r - 2, y - r - 2, x + r + 2, y + r + 2), fill=(0, 0, 0, int(220 * a)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * a),))
    f.paste(ov, (0, 0), ov)

    def ring(code, t0):
        u = (t - t0) / 0.8
        if 0 <= u <= 1:
            x, y = to_screen(cam, *CITY[code])
            rr = 12 + 30 * u
            dd = ImageDraw.Draw(f, "RGBA")
            dd.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 255, 255, int(255 * (1 - u))), width=4)

    zoomed = ramp(t, T_YAMA - 1.0, T_YAMA)
    fade = 1 - zoomed
    for code, t0, txt, off in (("26", T_KYOTO, "京都市", (40, -52)), ("30", T_WAKA, "和歌山市", (-30, 52))):
        ring(code, t0)
        label(f, cam, *CITY[code], txt, alpha=ramp(t, t0, t0 + 0.3) * fade * (1 - ramp(t, T_TOTTORI - 0.6, T_TOTTORI)),
              size=32, dx=off[0], dy=off[1])
    for code, t0, txt, off in (("31", T_TOTTORI, "鳥取市", (20, -50)), ("32", T_MATSUE, "松江市", (-90, -40)),
                               ("47", T_NAHA, "那覇市", (0, -48))):
        ring(code, t0)
        label(f, cam, *CITY[code], txt, alpha=ramp(t, t0, t0 + 0.3) * fade, size=32, dx=off[0], dy=off[1])
    ring("06", T_YAMA + 0.3)
    label(f, cam, *CITY["06"], "山形市の牛肉 24808円", alpha=ramp(t, T_YAMA + 0.3, T_YAMA + 0.6), size=38,
          dx=-60, dy=-56, colour=dot_colour(0.696))
    ring("13", T_TOKYO)
    label(f, cam, *CITY["13"], "東京区部の牛肉 23918円", alpha=ramp(t, T_TOKYO, T_TOKYO + 0.3), size=38,
          dx=40, dy=60, colour=dot_colour(0.627))
    corner_note(f, [("点は県庁所在市", WHITE), ("明るいほど牛肉にお金を使う", dot_colour(1.0))],
                alpha=ramp(t, T_DOTS, T_DOTS + 0.4))
    label(f, CAM_DOTS, 135.6, 31.7, "牛肉の西", alpha=ramp(t, T_WEST + 0.3, T_WEST + 0.7) * fade, size=40,
          colour=PINK)
    return f, KAKEI_SRC + " / " + LINE_CREDIT


# chart geometry (same numbers as common.chart)
X0, X1, Y0 = 430, 1300, 150
BEEF_LO, BEEF_HI = 4666, 8604          # 万人


def band(frame, n, a):
    if a <= 0:
        return
    rowh = min(74, 620 / n)          # as common.chart
    i = ORDER.index("beef")
    cy = Y0 + rowh * i + rowh / 2
    tot = SPLIT["beef"]["east"] + SPLIT["beef"]["west"] + SPLIT["beef"]["mixed"] + SPLIT["beef"]["undefined"]
    lo, hi = BEEF_LO * 1e4 / tot * 100, BEEF_HI * 1e4 / tot * 100
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    xa, xb = X0 + (X1 - X0) * lo / 100, X0 + (X1 - X0) * hi / 100
    d.rounded_rectangle((xa, cy - rowh * 0.46, xb, cy + rowh * 0.46), radius=6, fill=PINK + (int(80 * a),),
                        outline=PINK + (int(170 * a),), width=2)
    # the legend for the band, in the chart's title row
    lx = 640
    d.rounded_rectangle((lx, 92, lx + 56, 122), radius=5, fill=PINK + (int(80 * a),), outline=PINK + (int(170 * a),),
                        width=2)
    d.text((lx + 72, 107), f"牛肉の線の東は、引き方で {BEEF_LO}万人〜{BEEF_HI}万人", font=font(30),
           fill=(255, 255, 255, int(255 * a)), anchor="lm")
    frame.paste(ov, (0, 0), ov)
    return lo, hi


def scene_chart1(t):
    f = _plain().copy()
    lids = ORDER[:10]
    chart(f, lids, grow={"beef": ramp(t, T_PCT_B, T_PCT_B + 1.4)})
    band(f, 10, ramp(t, T_RANGE, T_RANGE + 0.6))
    return f, POP_CREDIT + " / " + KAKEI_SRC


def scene_escmap(t):
    cam = cam_lerp((135.6, 35.2, 120), CAM_KANSAI, ramp(t, S_ESCMAP - 0.4, T_ESC + 1.2))
    f = base_map(cam)
    draw_line(f, cam, "beef", width=3, alpha=0.55)
    draw_line(f, cam, "escalator", width=6, draw=ramp(t, T_ESC + 0.4, T_ESC + 2.6))
    return f, MAP_CREDIT


def scene_photo(t):
    f = photo_frame(PHOTO, t - S_PHOTO, S_ESC2 - S_PHOTO, zoom=(1.0, 1.06), focus=(0.5, 0.4))
    return f, PHOTO_CREDIT


def scene_esc2(t):
    cam = CAM_KANSAI
    f = base_map(cam)
    draw_line(f, cam, "beef", width=3, alpha=0.55)
    a = ramp(t, T_OSAKA, T_OSAKA + 0.6)
    f = tint_mask(f, cam, west_mask("esc"), a * 2.4, LINES["escalator"][0])
    ak = ramp(t, T_KYOTO_E, T_KYOTO_E + 0.6)
    f = tint(f, cam, "escalator", ak * 0.6, side="mixed")
    draw_line(f, cam, "escalator", width=6)
    label(f, cam, 135.52, 34.55, "大阪府 右に立つ", alpha=a, size=36)
    label(f, cam, 134.85, 35.05, "兵庫県 右に立つ", alpha=ramp(t, T_OSAKA + 0.3, T_OSAKA + 0.9), size=36)
    label(f, cam, 135.6, 35.3, "京都府 両方", alpha=ak, size=36)
    return f, MAP_CREDIT


def scene_chart2(t):
    f = _plain().copy()
    chart(f, ORDER, grow={"escalator": ramp(t, T_PCT_E, T_PCT_E + 1.4)})
    band(f, 11, 1.0)
    return f, POP_CREDIT + " / " + KAKEI_SRC


SCENES = [
    (0.0, scene_zoni),
    (S_ILLUS, scene_meat),
    (S_DOTS, scene_dots),
    (S_CHART1, scene_chart1),
    (S_ESCMAP, scene_escmap),
    (S_PHOTO, scene_photo),
    (S_ESC2, scene_esc2),
    (S_CHART2, scene_chart2),
]
XF = 0.4


def sub(frame: Image.Image, text: str) -> None:
    """common.subtitle, unless its rows would run off the screen: then two rows cut near the middle
    (at a comma if one is close, else between characters) and a smaller font so both fit."""
    if not text:
        return
    f = font(46)
    rows, cur = [], ""
    for ch in text:
        cur += ch
        if len(cur) >= 26 and ch in "、。":
            rows.append(cur)
            cur = ""
    if cur:
        rows.append(cur)
    if len(rows) <= 2 and max(f.getlength(r) for r in rows) <= 1800:
        subtitle(frame, text)
        return
    mid = len(text) // 2
    commas = [i for i, ch in enumerate(text) if ch in "、。" and abs(i - mid) <= 6]
    cut = min(commas, key=lambda i: abs(i - mid)) + 1 if commas else mid
    rows = [text[:cut], text[cut:]]
    size = 46
    while size > 36 and max(font(size).getlength(r) for r in rows) > 1800:
        size -= 2
    d = ImageDraw.Draw(frame)
    y = 1006
    for row in reversed(rows):
        d.text((W / 2, y), row, font=font(size), fill=(255, 255, 255), anchor="md", stroke_width=6,
               stroke_fill=(0, 0, 0))
        y -= size + 14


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
    panel(f, LIT, {"beef": ramp(t, T_BEEF, T_BEEF + 0.4), "escalator": ramp(t, T_ESC, T_ESC + 0.4)},
          alpha=0.6 if on_photo else 1.0)
    sub(f, line_at(LN, t))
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
