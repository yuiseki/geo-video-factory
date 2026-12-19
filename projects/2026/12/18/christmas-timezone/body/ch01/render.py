"""第1章: 夜7時の食卓に並ぶ、3つの日付 — 18:59→19:00→19:59→20:00 JST 実時刻同期マップ。"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    ap.add_argument("--keyframes", action="store_true")
    args = ap.parse_args()

    ch = C.Chapter(1)
    locs = C.load_zone_locations()
    earth = C.load_pacific_earth_dark()

    # 右側に太平洋全域マップ（幅 1180 x 高さ 760）
    map_x, map_y, map_w, map_h = 684, 152, 1182, 760
    vw = C.WorldView(earth, lon0=95.0, lon1=275.0, lat_max=58.0, lat_min=-54.0, out_w=map_w, out_h=map_h)
    map_base = vw.draw_grid(vw.base, step_lon=15.0, step_lat=15.0)
    bg = C.dark_bg()

    t_1859 = ch.at(1)
    t_pp = ch.at(2)
    t_ki = ch.at(3)
    t_1900 = ch.at(5)
    t_1959 = ch.at(9)
    t_2000 = ch.at(10)
    t_gap = ch.at(11)
    t_zero = ch.at(15)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        im.paste(map_base, (map_x, map_y))
        d = ImageDraw.Draw(im, "RGBA")

        # 時刻進行 (2026-12-25 JST)
        if t < t_1900:
            jst_min = 18 * 60 + 59.0
        elif t < t_1959:
            u = C.ease((t - t_1900) / max(t_1959 - t_1900, 1.0))
            jst_min = 19 * 60 + 59.0 * u
        elif t < t_2000:
            jst_min = 19 * 60 + 59.0
        else:
            u = C.ease((t - t_2000) / 1.0)
            jst_min = 19 * 60 + 59.0 + 1.0 * u

        hh = int(jst_min // 60)
        mm = int(jst_min % 60)
        jst_dt = datetime(2026, 12, 25, hh, mm, tzinfo=timezone(timedelta(hours=9)))
        utc_h = (hh - 9) + mm / 60.0

        # 日付集合判定
        if jst_min < 19 * 60:
            dates_set = [24, 25]
        elif jst_min < 20 * 60:
            dates_set = [24, 25, 26]
        else:
            dates_set = [25, 26]

        C.header(d, 1, "夜7時の食卓に並ぶ、3つの日付", "2026年12月25日 日本時間 18:59 → 19:00 → 20:00 の実測同期", accent=C.ANOMALY_RED)

        # 地図枠・模式日付変更線・418地点リアルタイム点灯
        d.rectangle((map_x, map_y, map_x + map_w, map_y + map_h), outline=C.col_a(C.GRID_COL, 0.75), width=2)
        idl = [vw.xy(lat, l360, map_x, map_y) for lat, l360 in C.IDL_1995_PTS if -54.0 <= lat <= 58.0]
        C.draw_dashed_polyline(d, idl, C.col_a(C.PAPER_WHITE, 0.75), width=2, dash=10.0, gap=7.0)

        for loc in locs:
            if not (95.0 <= loc["lon360"] <= 275.0 and -54.0 <= loc["lat"] <= 58.0):
                continue
            px, py = vw.xy(loc["lat"], loc["lon"], map_x, map_y)
            lh = utc_h + loc["off26_h"]
            if lh < 0.0:
                col, r = C.DATA_BLUE, 4
            elif lh >= 24.0:
                col, r = C.MINT_BRIGHT, 6
            else:
                col, r = C.ANOMALY_RED, 4
            d.ellipse((px - r, py - r, px + r, py + r), fill=C.col_a(col, 0.88))

        # 3地点ターゲットピン
        tx, ty = vw.xy(35.68, 139.77, map_x, map_y)
        px_p, py_p = vw.xy(-14.27, -170.70, map_x, map_y)
        kx, ky = vw.xy(1.87, -157.33, map_x, map_y)

        C.draw_target_ring(d, tx, ty, 14, C.ANOMALY_RED, alpha=C.ramp(t, t_1859 - 0.2), pulse_phase=t * 0.7)
        C.text(d, (tx + 22, ty - 6), "東京 (UTC+9)", 20, fill=C.WHITE, stroke=3, alpha=C.ramp(t, t_1859 - 0.2))

        if t >= t_pp - 0.2:
            a_pp = C.ramp(t, t_pp - 0.2)
            pp_col = C.DATA_BLUE if jst_min < 20 * 60 else C.ANOMALY_RED
            C.draw_target_ring(d, px_p, py_p, 15, pp_col, alpha=a_pp, pulse_phase=t * 0.7 + 0.3)
            C.text(d, (px_p + 24, py_p - 6), "パゴパゴ (UTC-11)", 20, fill=C.ICE_BLUE if jst_min < 20 * 60 else C.RED_BRIGHT, stroke=3, alpha=a_pp)

        if t >= t_ki - 0.2:
            a_ki = C.ramp(t, t_ki - 0.2)
            ki_col = C.MINT_BRIGHT if jst_min >= 19 * 60 else C.ANOMALY_RED
            C.draw_target_ring(d, kx, ky, 16, ki_col, alpha=a_ki, pulse_phase=t * 0.8, crosshair=jst_min >= 19 * 60)
            C.text(d, (kx + 24, ky - 8), "キリティマティ島 (UTC+14)", 20, fill=C.MINT_BRIGHT if jst_min >= 19 * 60 else C.WHITE, stroke=3, alpha=a_ki)

        # 左側カラム: ライブ日本時間 + 3地点同期時計カード
        C.card(d, (54, 152, 650, 324), fill=C.PANEL_DARK, outline=C.ANOMALY_RED if len(dates_set) == 3 else C.ICE_BLUE, width=2)
        C.text(d, (80, 170), "日本時間（JST / 基準時刻）", 21, fill=C.SILVER)
        badge_txt = "3日付 同時存在！" if len(dates_set) == 3 else f"2日付（{dates_set[0]}日・{dates_set[1]}日）"
        C.text(d, (624, 170), badge_txt, 21, fill=C.RED_BRIGHT if len(dates_set) == 3 else C.ICE_BLUE, anchor="ra")
        C.text(d, (80, 206), jst_dt.strftime("2026-12-25  %H:%M"), 46, fill=C.WHITE, kind="sans_xb")

        # 3日付インジケータピル
        for i, (day_n, col_d) in enumerate([(24, C.DATA_BLUE), (25, C.ANOMALY_RED), (26, C.PINE_GREEN)]):
            active = day_n in dates_set
            x0 = 80 + i * 182
            d.rounded_rectangle(
                (x0, 268, x0 + 168, 308),
                radius=8,
                fill=C.col_a(col_d, 0.92 if active else 0.16),
                outline=C.col_a(C.WHITE if active else C.GRID_COL, 0.85 if active else 0.35),
                width=2 if active else 1,
            )
            C.text(d, (x0 + 84, 288), f"12月{day_n}日", 21, fill=C.WHITE if active else C.MUTED, anchor="mm")

        # 3地点の同期デジタル時計
        pp_dt = jst_dt.astimezone(timezone(timedelta(hours=-11)))
        ki_dt = jst_dt.astimezone(timezone(timedelta(hours=14)))

        C.clock_card(d, 352, 412, "キリティマティ島 (UTC+14)", ki_dt.strftime("%m/%d"), ki_dt.strftime("%H:%M"),
                     "26日へ！" if ki_dt.day == 26 else "あと1分", C.MINT_BRIGHT if ki_dt.day == 26 else C.ANOMALY_RED,
                     alpha=C.ramp(t, t_ki - 0.2), w_c=596, h_c=112)
        C.clock_card(d, 352, 544, "東京・日本 (UTC+9)", jst_dt.strftime("%m/%d"), jst_dt.strftime("%H:%M"),
                     "クリスマス", C.ANOMALY_RED, alpha=C.ramp(t, t_1859 - 0.2), w_c=596, h_c=112)
        C.clock_card(d, 352, 676, "パゴパゴ・米領サモア (UTC-11)", pp_dt.strftime("%m/%d"), pp_dt.strftime("%H:%M"),
                     "まだイブ" if pp_dt.day == 24 else "25日開始", C.ICE_BLUE if pp_dt.day == 24 else C.ANOMALY_RED,
                     alpha=C.ramp(t, t_pp - 0.2), w_c=596, h_c=112)

        # 後半（line 11〜15）: 下部オーバーレイで「1時間のずれ・重なりゼロ」を強調
        if t >= t_gap - 0.1:
            ga = C.ramp(t, t_gap - 0.1, 0.45)
            C.card(d, (54, 748, 1866, 912), fill=C.PANEL_DARK, outline=C.ANOMALY_RED, width=2, alpha=ga)
            C.text(d, (84, 764), "先頭と最後尾の「12月25日」は1秒も重ならない", 26, fill=C.WHITE, kind="serif_b", alpha=ga)
            # ミニタイムライン（12/24 19:00 .. 12/26 20:00 = 49h）
            bx0, bx1 = 440, 1820
            def x_of(h: float) -> float:
                return bx0 + (h / 49.0) * (bx1 - bx0)

            # 先頭: 0..24h
            C.text(d, (84, 816), "先頭 キリティマティ島", 20, fill=C.MINT_BRIGHT, alpha=ga)
            d.rounded_rectangle((x_of(0), 810, x_of(24), 838), radius=6, fill=C.col_a(C.MINT_BRIGHT, 0.85 * ga))
            C.text(d, ((x_of(0) + x_of(24)) / 2, 824), "12/24 19:00 〜 12/25 19:00 JST", 17, fill=C.PANEL_DARK, anchor="mm", alpha=ga)

            # 最後尾: 25..49h
            C.text(d, (84, 862), "最後尾 パゴパゴ等", 20, fill=C.ICE_BLUE, alpha=ga)
            d.rounded_rectangle((x_of(25), 856, x_of(49), 884), radius=6, fill=C.col_a(C.ICE_BLUE, 0.85 * ga))
            C.text(d, ((x_of(25) + x_of(49)) / 2, 870), "12/25 20:00 〜 12/26 20:00 JST", 17, fill=C.PANEL_DARK, anchor="mm", alpha=ga)

            # 24..25h の 1時間ギャップ強調
            d.rectangle((x_of(24), 806, x_of(25), 888), fill=C.col_a(C.ANOMALY_RED, 0.45 * ga), outline=C.col_a(C.RED_BRIGHT, ga), width=2)
            if t >= t_zero - 0.1:
                za = C.ramp(t, t_zero - 0.1, 0.35)
                C.text(d, (x_of(24.5), 780), "1時間ずれ（重なり0秒）", 21, fill=C.RED_BRIGHT, anchor="mm", alpha=za)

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
