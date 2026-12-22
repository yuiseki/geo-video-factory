"""冒頭 (25 秒以内、1920x1080、30 fps) の合成 — christmas-timezone (地理異変探索室)。

最初の一声は題と同じ問い、「異変」のせりふと判子は 2 番目。約束は 2 つだけ (日付は 3 つ、全部で何時間か)。
画は第 1 章と同じ作りの時計の札 (パゴパゴ、東京、キリティマティ島) を大きく 3 枚並べる。
字は 28 px 以上、上端 y 0..34 は電飾 (body/decor.py) の場所なので空ける。
色は 1 色 1 意味: 赤 = 12月25日、青 = 12月24日、緑 = 12月26日。部品は body/common.py の物を使う。

    /usr/bin/python3 opening/narration.py       # out/lines.json、out/voice.wav
    /usr/bin/python3 opening/compose.py          # candidates/opening.mp4
    /usr/bin/python3 opening/compose.py --stills 1.0   # out/stills.jpg (1 秒おきの一覧)
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "body"))
import common as C  # noqa: E402

W, H = C.W, C.H
DAY_COL = {
    24: (C.DATA_BLUE, C.ICE_BLUE),
    25: (C.ANOMALY_RED, C.RED_BRIGHT),
    26: (C.PINE_GREEN, C.MINT_BRIGHT),
}
JST_7PM = datetime(2026, 12, 25, 19, 0, tzinfo=timezone(timedelta(hours=9)))
# 左から、日付が遅い順 (24日、25日、26日)
PLACES = [
    ("パゴパゴ", "アメリカ領サモア", -11.0),
    ("東京", "日本", 9.0),
    ("キリティマティ島", "キリバス", 14.0),
]
CARD_X = [84, 680, 1276]
CARD_W, CARD_Y0, CARD_Y1 = 560, 150, 540


def big_clock(d: ImageDraw.ImageDraw, x0: float, name: str, country: str, off_h: float, reveal: float, alpha: float) -> None:
    """地点の時計の札 (1 枚に 1 地点)。日付は reveal が 0 のあいだ伏せ、1 でその日付の色になる。"""
    if alpha <= 0.01:
        return
    dt = JST_7PM.astimezone(timezone(timedelta(hours=off_h)))
    fill_c, hi = DAY_COL[dt.day]
    x1 = x0 + CARD_W
    on = reveal > 0.5
    C.card(d, (x0, CARD_Y0, x1, CARD_Y1), fill=C.PANEL_DARK, outline=hi if on else C.GRID_COL, width=4 if on else 2, alpha=alpha)
    if on:
        d.rectangle((x0 + 4, CARD_Y0 + 4, x1 - 4, CARD_Y0 + 22), fill=C.col_a(fill_c, alpha))
    C.text(d, (x0 + 36, CARD_Y0 + 34), name, 46, fill=C.WHITE, alpha=alpha)
    C.text(d, (x0 + 36, CARD_Y0 + 96), country, 30, fill=C.SILVER, alpha=alpha)
    C.text(d, (x0 + 36, CARD_Y0 + 232), "12月？日", 84, fill=C.SILVER, kind="sans_xb", anchor="ls", alpha=alpha * (1.0 - reveal))
    k = C.pop(1.0, 1.0 - reveal * 0.28) if 0.0 < reveal < 1.0 else 1.0
    C.text(d, (x0 + 36, CARD_Y0 + 232), f"12月{dt.day}日", int(84 * k), fill=hi, kind="sans_xb", anchor="ls", alpha=alpha * reveal)
    C.text(d, (x1 - 32, CARD_Y1 - 26), dt.strftime("%H:%M"), 132, fill=C.WHITE, kind="sans_xb", anchor="rs", alpha=alpha)


def stamp(d: ImageDraw.ImageDraw, cx: float, cy: float, t: float, t0: float) -> None:
    """「地理異変探索室」の判子。t0 で押す。"""
    if t < t0:
        return
    sa = C.ramp(t, t0, 0.22)
    ks = C.pop(t, t0)
    bw, bh = 700 * ks, 150 * ks
    d.rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), fill=C.col_a(C.CRIMSON_DARK, 0.95 * sa),
                outline=C.col_a(C.RED_BRIGHT, sa), width=5)
    d.rectangle((cx - bw / 2 + 10, cy - bh / 2 + 10, cx + bw / 2 - 10, cy + bh / 2 - 10), outline=C.col_a(C.PAPER_WHITE, 0.55 * sa), width=2)
    C.text(d, (cx, cy - 2), "地理異変探索室", int(80 * ks), fill=C.WHITE, kind="serif_b", anchor="mm", alpha=sa)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    args = ap.parse_args()

    ch = C.Chapter(0, HERE / "out")
    bg = C.dark_bg()
    locs = sorted(C.load_zone_locations(), key=lambda l: (-l["off26_h"], l["key"]))
    assert len(locs) == 418, len(locs)

    t_ask = ch.at(0, "イマ")
    t_three = ch.at(1, "ミッツ")
    t_eve = ch.at(1, "マダ")
    t_26 = ch.at(1, "モオ")
    t_stamp = ch.at(1, "アル")
    t_hours = ch.at(2)
    t_24 = ch.at(2, "ニジュウ")
    t_24x = ch.at(2, "ヨジカンデモ") + 0.45
    t_48 = ch.at(2, "ヨンジュウ")
    t_48x = ch.at(2, "アリマセン")
    t_418 = ch.at(3)

    def scene_dates(im: Image.Image, t: float) -> None:
        """問い「日付はいくつ」と答え「3つ」。3 つの時計は日本時間の 12月25日 夜7時 で止めてある。"""
        d = ImageDraw.Draw(im, "RGBA")
        C.text(d, (W / 2, 92), "日本時間 12月25日 夜7時、同じ瞬間の時計", 48, fill=C.SILVER, kind="serif_b", anchor="mm",
               alpha=C.ramp(t, 0.1))
        reveals = [C.ramp(t, t_eve - 0.1, 0.3), 1.0, C.ramp(t, t_26 - 0.1, 0.3)]
        for i, (name, country, off) in enumerate(PLACES):
            big_clock(d, CARD_X[i], name, country, off, reveals[i], C.ramp(t, 0.15 + 0.12 * i, 0.3))
        a_q = C.ramp(t, t_ask - 0.15) * (1.0 - C.ramp(t, t_three - 0.3, 0.25))
        C.text(d, (W / 2, 730), "いま、地球に日付はいくつ？", 108, fill=C.WHITE, kind="serif_b", anchor="mm", alpha=a_q)
        a_3 = C.ramp(t, t_three - 0.1, 0.25)
        if a_3 > 0.01:
            C.text(d, (84, 650), "同じ瞬間の日付", 52, fill=C.SILVER, anchor="lm", alpha=a_3)
            k = C.pop(t, t_three - 0.1)
            C.text(d, (84, 856), "3つ", int(190 * k), fill=C.WHITE, kind="sans_xb", anchor="ls", alpha=a_3)
        stamp(d, 1340, 750, t, t_stamp)

    def scene_hours(im: Image.Image, t: float) -> None:
        """問い「全部で何時間」。24時間でも 48時間でもない。"""
        d = ImageDraw.Draw(im, "RGBA")
        C.text(d, (W / 2, 240), "地球のクリスマスは", 92, fill=C.WHITE, kind="serif_b", anchor="mm")
        C.text(d, (W / 2, 392), "全部で何時間？", 132, fill=C.RED_BRIGHT, kind="serif_b", anchor="mm",
               alpha=C.ramp(t, ch.at(2, "ゼンブデ") - 0.15))
        px_h = 26.0  # 1 時間 = 26 px
        for y0, hours, t_in, t_x in ((520, 24, t_24, t_24x), (690, 48, t_48, t_48x)):
            a = C.ramp(t, t_in - 0.15, 0.3)
            if a <= 0.01:
                continue
            x_out = C.ramp(t, t_x - 0.05, 0.25)
            x0, x1, y1 = 240, 240 + hours * px_h, y0 + 130
            d.rounded_rectangle((x0, y0, x1, y1), radius=12, fill=C.col_a(C.ANOMALY_RED, a * C.lerp(0.92, 0.30, x_out)),
                                outline=C.col_a(C.RED_BRIGHT, a * C.lerp(1.0, 0.45, x_out)), width=3)
            C.text(d, (x0 + 40, (y0 + y1) / 2), f"{hours}時間", 96, fill=C.WHITE, kind="sans_xb", anchor="lm",
                   alpha=a * C.lerp(1.0, 0.55, x_out))
            if x_out > 0.01:  # 違う、の印
                d.line([(x0 + 28, (y0 + y1) / 2 + 4), (x0 + 28 + 420 * x_out, (y0 + y1) / 2 + 4)], fill=C.col_a(C.WHITE, a), width=10)
                C.text(d, (x1 + 40, (y0 + y1) / 2), "ではない", 60, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a * x_out)

    def scene_418(im: Image.Image, t: float) -> None:
        """世界の 418 地点の時計。1 地点 1 枚の札で、色は夜7時 の日付 (協定世界時との差が大きい順に並べる)。"""
        d = ImageDraw.Draw(im, "RGBA")
        C.text(d, (84, 236), "418地点", 150, fill=C.WHITE, kind="sans_xb", anchor="ls")
        C.text(d, (720, 228), "の時計で確かめる", 64, fill=C.SILVER, kind="serif_b", anchor="ls")
        cols, pitch, size = 38, 46, 38
        gx0, gy0 = (W - (cols * pitch - (pitch - size))) / 2, 300
        n_vis = int(round(len(locs) * C.ease_out(C.clamp01((t - t_418 + 0.3) / 1.2))))
        for i, loc in enumerate(locs[:n_vis]):
            lh = 10.0 + loc["off26_h"]  # 日本時間 夜7時 = 協定世界時 10時
            day = 24 if lh < 0.0 else (26 if lh >= 24.0 else 25)
            x0, y0 = gx0 + (i % cols) * pitch, gy0 + (i // cols) * pitch
            d.rounded_rectangle((x0, y0, x0 + size, y0 + size), radius=6, fill=C.col_a(DAY_COL[day][0], 0.95),
                                outline=C.col_a(DAY_COL[day][1], 0.9), width=2)

    scenes = [(0.0, scene_dates), (t_hours, scene_hours), (t_418, scene_418)]

    def frame(t: float) -> Image.Image:
        k = max(i for i, (t0, _) in enumerate(scenes) if t >= t0 - 0.3 or i == 0)
        im = bg.copy()
        scenes[k][1](im, t)
        u = C.ramp(t, scenes[k][0] - 0.3, 0.4)
        if k > 0 and u < 1.0:  # 場面の入れ替え
            prev = bg.copy()
            scenes[k - 1][1](prev, t)
            im = Image.blend(prev, im, u)
        d = ImageDraw.Draw(im, "RGBA")
        C.subtitles(d, t, ch)
        C.credit_bar(d, "時差データ: IANA Time Zone Database (2026f / zone.tab 418地点) を加工")
        return im

    if args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "opening.mp4"))


if __name__ == "__main__":
    main()
