"""第1章: 夜7時の食卓に並ぶ、3つの日付 — 18:59→19:00→19:59→20:00 JST 実時刻同期マップ。

画面の字は 28px 以上、主役の数字は 56px 以上。前半は「3 地点の時計 + 地図 + 日付の数」だけ、
後半 (語り 10 行目から) は地図をしまって「先頭と最後尾の 12月25日 は重ならない」帯だけを出す。
色は 1 色 1 意味: 赤 = 12月25日、青 = 12月24日、緑 = 12月26日。
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

# 日付 → (塗りの色, 明るい字の色)
DAY_COL = {
    24: (C.DATA_BLUE, C.ICE_BLUE),
    25: (C.ANOMALY_RED, C.RED_BRIGHT),
    26: (C.PINE_GREEN, C.MINT_BRIGHT),
}


def place_clock(d: ImageDraw.ImageDraw, box, name: str, dt: datetime, alpha: float) -> None:
    """地点の時計の札 (1 枚に 1 地点)。地名 34px、日付 52px、時刻 80px。色は日付の色。"""
    if alpha <= 0.01:
        return
    x0, y0, x1, y1 = box
    fill_c, hi = DAY_COL[dt.day]
    C.card(d, box, fill=C.PANEL_DARK, outline=hi, width=3, alpha=alpha)
    d.rectangle((x0 + 3, y0 + 3, x0 + 18, y1 - 3), fill=C.col_a(fill_c, alpha))
    C.text(d, (x0 + 40, y0 + 16), name, 34, fill=C.SILVER, alpha=alpha)
    C.text(d, (x0 + 40, y1 - 26), f"12月{dt.day}日", 52, fill=hi, kind="sans_xb", anchor="ls", alpha=alpha)
    C.text(d, (x1 - 28, y1 - 20), dt.strftime("%H:%M"), 80, fill=C.WHITE, kind="sans_xb", anchor="rs", alpha=alpha)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    ap.add_argument("--keyframes", action="store_true")
    args = ap.parse_args()

    ch = C.Chapter(1)
    locs = C.load_zone_locations()
    earth = C.load_pacific_earth_dark()

    # 右側に太平洋全域マップ (経度と緯度の縮尺をそろえる)
    map_x, map_y, map_w, map_h = 726, 140, 1140, 765
    lat_max = 62.0
    lat_min = lat_max - map_h * 180.0 / map_w
    vw = C.WorldView(earth, lon0=95.0, lon1=275.0, lat_max=lat_max, lat_min=lat_min, out_w=map_w, out_h=map_h)
    map_base = vw.draw_grid(vw.base, step_lon=15.0, step_lat=15.0)
    bg = C.dark_bg()
    idl_pts = [(lat_max, 187.86)] + [p for p in C.IDL_1995_PTS if lat_min <= p[0] <= lat_max] + [(lat_min, 180.0)]

    # 冒頭で見せた夜7時 (日付が 3 つ) から始め、「1分だけ戻して」で 18:59 (日付が 2 つ) に戻す
    t_1859 = ch.at(1) + 0.9
    t_pp = ch.at(2)
    t_ki = ch.at(3)
    t_1900 = ch.at(5, "ヨル")
    t_1959 = ch.at(7)
    t_2000 = ch.at(8)
    t_gap = ch.at(9)
    t_head = ch.at(10)
    t_tail = ch.at(11)
    t_shift = ch.at(12)
    t_zero = ch.at(13)

    def scene_map(im: Image.Image, t: float) -> None:
        """前半: 3 地点の時計、地図、地球の上にある日付の数。"""
        im.paste(map_base, (map_x, map_y))
        d = ImageDraw.Draw(im, "RGBA")

        # 時刻進行 (2026-12-25 JST)。19:00 は語りが 3 地点を読み終えるまで止め、
        # 「夜7時59分まで1時間続きます」の行で 19:59 まで進める。
        if t < t_1859:
            jst_min = 19 * 60.0
        elif t < t_1900:
            jst_min = 18 * 60 + 59.0
        elif t < t_1959:
            jst_min = 19 * 60.0
        elif t < t_2000:
            jst_min = 19 * 60 + 59.0 * C.ease((t - t_1959) / max(t_2000 - t_1959 - 1.2, 1.0))
        else:
            jst_min = 20 * 60.0

        hh = int(jst_min // 60)
        mm = int(jst_min % 60)
        jst_dt = datetime(2026, 12, 25, hh, mm, tzinfo=timezone(timedelta(hours=9)))
        pp_dt = jst_dt.astimezone(timezone(timedelta(hours=-11)))
        ki_dt = jst_dt.astimezone(timezone(timedelta(hours=14)))
        utc_h = (hh - 9) + mm / 60.0
        dates_set = sorted({pp_dt.day, jst_dt.day, ki_dt.day})

        # 地図枠・模式日付変更線・418地点
        d.rectangle((map_x, map_y, map_x + map_w, map_y + map_h), outline=C.col_a(C.GRID_COL, 0.75), width=2)
        idl = [vw.xy(lat, l360, map_x, map_y) for lat, l360 in idl_pts]
        C.draw_dashed_polyline(d, idl, C.col_a(C.PAPER_WHITE, 0.75), width=3, dash=12.0, gap=8.0)
        C.text(d, (idl[0][0] + 16, map_y + 34), "日付変更線", 28, fill=C.SILVER, anchor="lm", stroke=4)

        for loc in locs:
            if not (95.5 <= loc["lon360"] <= 274.5 and lat_min + 1.0 <= loc["lat"] <= lat_max - 1.0):
                continue
            px, py = vw.xy(loc["lat"], loc["lon"], map_x, map_y)
            lh = utc_h + loc["off26_h"]
            day = 24 if lh < 0.0 else (26 if lh >= 24.0 else 25)
            r = 5
            d.ellipse((px - r, py - r, px + r, py + r), fill=C.col_a(DAY_COL[day][0] if day != 26 else DAY_COL[26][1], 0.9))

        # 3地点のピンと地名 (30px)
        tx, ty = vw.xy(35.68, 139.77, map_x, map_y)
        px_p, py_p = vw.xy(-14.27, -170.70, map_x, map_y)
        kx, ky = vw.xy(1.87, -157.33, map_x, map_y)
        a_tk = a_pp = a_ki = C.ramp(t, 0.1)
        # 語りがその地点を読んでいるあいだ、札と地図の印を白い枠で示す
        f_pp = C.ramp(t, t_pp - 0.2) * (1.0 - C.ramp(t, t_ki - 0.4))
        f_ki = C.ramp(t, t_ki - 0.2) * (1.0 - C.ramp(t, ch.at(4) - 0.4))

        C.draw_target_ring(d, tx, ty, 16, DAY_COL[jst_dt.day][0], alpha=a_tk, pulse_phase=t * 0.7)
        C.text(d, (tx + 28, ty), "東京", 30, fill=C.WHITE, anchor="lm", stroke=4, alpha=a_tk)
        C.draw_target_ring(d, px_p, py_p, 16, DAY_COL[pp_dt.day][0], alpha=a_pp, pulse_phase=t * 0.7 + 0.3)
        C.text(d, (px_p + 24, py_p + 40), "パゴパゴ", 30, fill=DAY_COL[pp_dt.day][1], anchor="lm", stroke=4, alpha=a_pp)
        C.draw_target_ring(d, kx, ky, 16, DAY_COL[ki_dt.day][1], alpha=a_ki, pulse_phase=t * 0.8)
        C.text(d, (kx + 8, ky - 52), "キリティマティ島", 30, fill=DAY_COL[ki_dt.day][1], anchor="lm", stroke=4, alpha=a_ki)

        # 左の列: 3 地点の時計 (先に日付が進む順に上から)
        place_clock(d, (54, 140, 694, 320), "キリティマティ島（キリバス）", ki_dt, a_ki)
        place_clock(d, (54, 336, 694, 516), "東京（日本時間）", jst_dt, a_tk)
        place_clock(d, (54, 532, 694, 712), "パゴパゴ（アメリカ領サモア）", pp_dt, a_pp)
        for f, box in ((f_ki, (46, 132, 702, 328)), (f_pp, (46, 524, 702, 720))):
            if f > 0.01:
                d.rounded_rectangle(box, radius=18, outline=C.col_a(C.WHITE, f), width=4)

        # 地球の上にある日付の数
        a_n = C.ramp(t, 0.1)
        if a_n > 0.01:
            C.text(d, (58, 764), "地球の上にある日付", 34, fill=C.SILVER, anchor="lm", alpha=a_n)
            C.text(d, (694, 762), f"{len(dates_set)}つ", 68, fill=C.WHITE, kind="sans_xb", anchor="rm", alpha=a_n)
            for i, day_n in enumerate((24, 25, 26)):
                active = day_n in dates_set
                x0 = 54 + i * 220
                d.rounded_rectangle(
                    (x0, 808, x0 + 200, 902),
                    radius=12,
                    fill=C.col_a(DAY_COL[day_n][0] if active else C.CARD_DARK, 0.95 * a_n),
                    outline=C.col_a(C.WHITE if active else C.GRID_COL, (0.9 if active else 0.4) * a_n),
                    width=3 if active else 1,
                )
                C.text(d, (x0 + 100, 853), f"{day_n}日", 52, fill=C.WHITE if active else C.GRID_COL,
                       kind="sans_xb", anchor="mm", alpha=a_n)

    def scene_gap(im: Image.Image, t: float) -> None:
        """後半: 先頭と最後尾の 12月25日 を日本時間の帯で並べ、1時間のずれと重なり 0 秒を見せる。"""
        d = ImageDraw.Draw(im, "RGBA")
        bx0, bx1 = 84, 1836

        def x_of(h: float) -> float:  # h = 12/24 19:00 JST からの時間 (0..49)
            return bx0 + (h / 49.0) * (bx1 - bx0)

        C.text(d, (bx0, 190), "日本時間でみる 12月25日", 36, fill=C.SILVER, anchor="lm")

        def seg(h0: float, h1: float, y0: float, y1: float, day: int, label: str, a: float) -> None:
            d.rectangle((x_of(h0), y0, x_of(h1), y1), fill=C.col_a(DAY_COL[day][0], 0.92 * a))
            C.text(d, ((x_of(h0) + x_of(h1)) / 2, (y0 + y1) / 2), label, 40, fill=C.WHITE, anchor="mm", alpha=a)

        # 先頭: キリティマティ島 (25日は 12/24 19:00 〜 12/25 19:00 JST)
        a_h = C.ramp(t, t_head - 0.2, 0.45)
        seg(0, 24, 250, 370, 25, "キリティマティ島の12月25日", a_h)
        seg(24, 49, 250, 370, 26, "キリティマティ島の26日", a_h)
        d.line([(x_of(24), 216), (x_of(24), 250)], fill=C.col_a(C.WHITE, a_h), width=3)
        C.text(d, (x_of(24) - 14, 190), "25日 夜7時", 36, fill=C.WHITE, anchor="rm", alpha=a_h)

        # 最後尾: パゴパゴ (25日は 12/25 20:00 〜 12/26 20:00 JST)
        a_t = C.ramp(t, t_tail - 0.2, 0.45)
        seg(0, 25, 410, 530, 24, "パゴパゴの24日", a_t)
        seg(25, 49, 410, 530, 25, "パゴパゴの12月25日", a_t)
        d.line([(x_of(25), 530), (x_of(25), 564)], fill=C.col_a(C.WHITE, a_t), width=3)
        C.text(d, (x_of(25) + 14, 586), "25日 夜8時", 36, fill=C.WHITE, anchor="lm", alpha=a_t)
        C.text(d, (bx0, 586), "24日 夜7時", 30, fill=C.SILVER, anchor="lm", alpha=a_h)
        C.text(d, (bx1, 586), "26日 夜8時", 30, fill=C.SILVER, anchor="rm", alpha=a_t)

        # 1時間のずれ
        a_s = C.ramp(t, t_shift - 0.2, 0.45)
        if a_s > 0.01:
            d.rectangle((x_of(24), 236, x_of(25), 544), fill=C.col_a(C.WHITE, 0.16 * a_s),
                        outline=C.col_a(C.WHITE, a_s), width=3)
            C.card(d, (84, 634, 940, 900), fill=C.PANEL_DARK, outline=C.WHITE, width=3, alpha=a_s)
            C.text(d, (116, 656), "先頭が25日を終えてから", 34, fill=C.SILVER, alpha=a_s)
            C.text(d, (116, 702), "最後尾が25日に入るまで", 34, fill=C.SILVER, alpha=a_s)
            C.text(d, (908, 880), "1時間", 124, fill=C.WHITE, kind="sans_xb", anchor="rs", alpha=a_s)

        # 全員が同時に 25日 の瞬間は 0 秒
        a_z = C.ramp(t, t_zero - 0.2, 0.45)
        if a_z > 0.01:
            C.card(d, (980, 634, 1836, 900), fill=C.PANEL_DARK, outline=C.RED_BRIGHT, width=3, alpha=a_z)
            C.text(d, (1012, 656), "世界中が同時に", 34, fill=C.SILVER, alpha=a_z)
            C.text(d, (1012, 702), "12月25日である時間", 34, fill=C.RED_BRIGHT, alpha=a_z)
            C.text(d, (1804, 880), "0秒", 124, fill=C.WHITE, kind="sans_xb", anchor="rs", alpha=a_z)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        u = C.ramp(t, t_gap - 0.25, 0.5)
        if u <= 0.0:
            scene_map(im, t)
        elif u >= 1.0:
            scene_gap(im, t)
        else:  # 場面の入れ替え (地図をしまって帯を出す)
            scene_map(im, t)
            im2 = bg.copy()
            scene_gap(im2, t)
            im = Image.blend(im, im2, u)
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 1, "夜7時の食卓に並ぶ、3つの日付", "2026年12月25日 日本時間 18:59 → 19:00 → 20:00 の実測同期", accent=C.ANOMALY_RED)
        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_DEFAULT)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.15, 0.48, 0.85]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch01.mp4"))


if __name__ == "__main__":
    main()
