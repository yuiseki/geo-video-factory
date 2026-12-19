"""第5章: なぜ「45分」なのか、旧首位チャタム諸島の秘密 — NZ本土・チャタム諸島マップと2段積み上げ夏時間ゲージ。"""
from __future__ import annotations

import argparse
import sys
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

    ch = C.Chapter(5)
    earth = C.load_pacific_earth_dark()
    bg = C.dark_bg()

    # 右側: 南太平洋（NZ本土〜チャタム諸島〜日付変更線）
    map_x, map_y, map_w, map_h = 980, 152, 886, 754
    vw = C.WorldView(earth, lon0=162.0, lon1=202.0, lat_max=-30.0, lat_min=-50.0, out_w=map_w, out_h=map_h)
    map_base = vw.draw_grid(vw.base, step_lon=5.0, step_lat=5.0)

    t_chatham = ch.at(3)
    t_std = ch.at(5)
    t_dst = ch.at(10)
    t_sum = ch.at(14)
    t_diff = ch.at(16)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        im.paste(map_base, (map_x, map_y))
        d = ImageDraw.Draw(im, "RGBA")

        C.header(d, 5, "なぜ「45分」なのか、旧首位チャタム諸島の秘密", "標準時 UTC+12:45 ＋ 南半球の夏時間 +1:00 ＝ UTC+13:45", accent=C.ANOMALY_RED)

        # 右側マップ
        d.rectangle((map_x, map_y, map_x + map_w, map_y + map_h), outline=C.col_a(C.GRID_COL, 0.75), width=2)
        idl = [vw.xy(lat, 180.0 if lat < -45 else 187.5, map_x, map_y) for lat in (-30.0, -45.0, -50.0)]
        C.draw_dashed_polyline(d, idl, C.col_a(C.PAPER_WHITE, 0.7), width=3, dash=12.0, gap=8.0)

        # NZ本土（ウェリントン付近）とチャタム諸島
        nzx, nzy = vw.xy(-41.29, 174.78, map_x, map_y)
        chx, chy = vw.xy(-43.95, -176.55, map_x, map_y)

        C.draw_target_ring(d, nzx, nzy, 13, C.SILVER, alpha=0.90, pulse_phase=t * 0.5)
        C.text(d, (nzx - 16, nzy - 28), "NZ本土\nUTC+12:00", 20, fill=C.SILVER, anchor="rm", stroke=3)

        a_ch = C.ramp(t, t_chatham - 0.2, 0.4)
        C.draw_target_ring(d, chx, chy, 18, C.ANOMALY_RED, alpha=a_ch, pulse_phase=t * 0.8, crosshair=True)
        C.text(d, (chx, chy - 46), "チャタム諸島", 26, fill=C.WHITE, kind="serif_b", anchor="mm", stroke=4, alpha=a_ch)
        tz_lbl = "12月: UTC+13:45 (夏時間)" if t >= t_sum - 0.2 else "標準時: UTC+12:45"
        C.text(d, (chx, chy + 42), tz_lbl, 21, fill=C.RED_BRIGHT if t >= t_sum - 0.2 else C.ICE_BLUE, anchor="mm", stroke=3, alpha=a_ch)

        # NZ→チャタムの45分矢印
        d.line([(nzx + 16, nzy + 4), (chx - 20, chy - 2)], fill=C.col_a(C.ICE_BLUE, 0.85 * a_ch), width=3)
        C.text(d, ((nzx + chx) / 2, (nzy + chy) / 2 - 22), "＋45分", 22, fill=C.ICE_BLUE, anchor="mm", stroke=3, alpha=a_ch)

        # 左側上段: 旧首位カード
        C.card(d, (54, 152, 944, 300), fill=C.PANEL_DARK, outline=C.ANOMALY_RED, width=2)
        C.text(d, (88, 174), "1994年に世界でいちばん早く25日を迎えていた旧首位", 22, fill=C.SILVER)
        C.text(d, (88, 214), "ニュージーランド領 チャタム諸島", 42, fill=C.WHITE, kind="serif_b", alpha=max(0.2, a_ch))

        # 左側中段: 2段積み上げメカニズムゲージ
        C.card(d, (54, 324, 944, 650), fill=C.CARD_DARK, outline=C.ICE_BLUE, width=2)
        C.text(d, (88, 348), "「45分」と「1時間」が重なる2つの仕組み", 26, fill=C.WHITE, kind="serif_b")

        # ステップ1: 標準時 +12:45
        a1 = C.ramp(t, t_std - 0.2, 0.4)
        d.rounded_rectangle((88, 404, 910, 488), radius=10, fill=C.col_a(C.PANEL_DARK, max(0.25, a1)), outline=C.col_a(C.ICE_BLUE, 0.9 * max(0.25, a1)), width=2)
        C.text(d, (116, 422), "仕組み① 標準時そのもののずれ", 21, fill=C.ICE_BLUE, alpha=max(0.25, a1))
        C.text(d, (116, 452), "NZ本土 (UTC+12:00) より45分早い → UTC+12:45", 24, fill=C.WHITE, alpha=max(0.25, a1))

        # ステップ2: 南半球の夏時間 +1:00
        a2 = C.ramp(t, t_dst - 0.2, 0.4)
        d.rounded_rectangle((88, 506, 910, 590), radius=10, fill=C.col_a(C.PANEL_DARK, max(0.2, a2)), outline=C.col_a(C.ANOMALY_RED, 0.9 * max(0.2, a2)), width=2)
        C.text(d, (116, 524), "仕組み② 12月は南半球の夏（サマータイム）", 21, fill=C.RED_BRIGHT, alpha=max(0.2, a2))
        C.text(d, (116, 554), "1994年も10月〜翌3月に時計を ＋1時間 進める規則", 24, fill=C.WHITE, alpha=max(0.2, a2))

        if t >= t_sum - 0.2:
            asum = C.ramp(t, t_sum - 0.2, 0.35)
            C.text(d, (499, 620), "UTC+12:45 ＋ 夏時間 1:00 ＝ UTC+13:45（日本時間 19:15開始）", 24, fill=C.MINT_BRIGHT, kind="sans_xb", anchor="mm", alpha=asum)

        # 左側下段: 新旧首位の数直線対決（差 15分）
        ad = C.ramp(t, t_diff - 0.2, 0.4)
        C.card(d, (54, 676, 944, 906), fill=C.PANEL_DARK, outline=C.RED_BRIGHT if t >= t_diff - 0.2 else C.GRID_COL, width=3 if t >= t_diff - 0.2 else 1, alpha=max(0.18, ad))
        C.text(d, (88, 702), "新旧首位の差は、もともと15分しかなかった", 26, fill=C.WHITE, kind="serif_b", alpha=max(0.25, ad))

        # 数直線（UTC+12:00 .. UTC+14:00）
        lx0, lx1, ly = 118, 860, 792
        d.line([(lx0, ly), (lx1, ly)], fill=C.col_a(C.SILVER, 0.7 * max(0.25, ad)), width=4)
        for off_v, lbl_v in [(12.0, "+12:00"), (13.0, "+13:00"), (13.75, "+13:45\n旧首位"), (14.0, "+14:00\n新首位")]:
            xx = lx0 + ((off_v - 12.0) / 2.0) * (lx1 - lx0)
            is_hi = off_v >= 13.75
            c_m = C.MINT_BRIGHT if off_v == 14.0 else (C.ICE_BLUE if off_v == 13.75 else C.SILVER)
            d.line([(xx, ly - 12), (xx, ly + 12)], fill=C.col_a(c_m, max(0.25, ad)), width=4 if is_hi else 2)
            dx_lbl = -8 if off_v == 13.75 else (8 if off_v == 14.0 else 0)
            anc_b = "ra" if off_v == 13.75 else ("la" if off_v == 14.0 else "ma")
            anc_t = "rm" if off_v == 13.75 else ("lm" if off_v == 14.0 else "mm")
            C.text(d, (xx + dx_lbl, ly + 22), lbl_v.split("\n")[0], 19, fill=c_m, anchor=anc_b, alpha=max(0.25, ad))
            if "\n" in lbl_v:
                C.text(d, (xx + dx_lbl, ly - 30), lbl_v.split("\n")[1], 19, fill=c_m, anchor=anc_t, alpha=max(0.25, ad))

        # 13:45..14:00 の15分帯
        x_old = lx0 + (1.75 / 2.0) * (lx1 - lx0)
        d.rectangle((x_old, ly - 8, lx1, ly + 8), fill=C.col_a(C.ANOMALY_RED, 0.95 * ad))
        C.text(d, ((x_old + lx1) / 2, ly + 62), "差 15分", 26, fill=C.RED_BRIGHT, kind="sans_xb", anchor="mm", alpha=ad)

        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_CHATHAM)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.18, 0.55, 0.88]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch05.mp4"))


if __name__ == "__main__":
    main()
