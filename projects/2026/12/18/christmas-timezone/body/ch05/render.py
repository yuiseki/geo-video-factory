"""第5章: なぜ「45分」なのか、旧首位チャタム諸島の秘密 — 右にNZ本土とチャタム諸島の地図、左は語りに合わせて入れ替わる札。

画面の字は 28px 以上。左の札は「問い → 旧首位の名前 → 2つの仕組みの積み上げ → 新旧首位の差」の順に入れ替える。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402


def win(t: float, t_in: float, t_out: float | None = None) -> float:
    """t_in で現れ、t_out の手前で引っ込む札の濃さ (入れ替えで重ならない)。"""
    a = C.ramp(t, t_in - 0.2, 0.4)
    if t_out is not None:
        a *= 1.0 - C.ramp(t, t_out - 0.55, 0.3)
    return a


def rich(d: ImageDraw.ImageDraw, x: float, y: float, parts: list[tuple[str, int, tuple[int, int, int], str]], alpha: float = 1.0, center: bool = False) -> None:
    """色や大きさの違う字を 1 行に並べる (下端そろえ)。parts は (文字, 大きさ, 色, 字体)。"""
    widths = [C.get_font(k, sz).getlength(s) for s, sz, _, k in parts]
    cx = x - sum(widths) / 2 if center else x
    for (s, sz, col, k), w in zip(parts, widths):
        C.text(d, (cx, y), s, sz, fill=col, kind=k, anchor="ls", alpha=alpha)
        cx += w


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    ap.add_argument("--keyframes", action="store_true")
    args = ap.parse_args()

    ch = C.Chapter(5)
    earth = C.load_pacific_earth_dark()
    bg = C.dark_bg()

    # 右側: 南太平洋（NZ本土〜チャタム諸島〜日付変更線）
    map_x, map_y, map_w, map_h = 1000, 150, 866, 755
    vw = C.WorldView(earth, lon0=162.0, lon1=202.0, lat_max=-30.0, lat_min=-50.0, out_w=map_w, out_h=map_h)
    map_base = vw.draw_grid(vw.base, step_lon=5.0, step_lat=5.0)

    t_why = ch.at(1)
    t_chatham = ch.at(3)
    t_std = ch.at(5)
    t_std_val = ch.at(6)
    t_45 = ch.at(7)
    t_if = ch.at(8)
    t_but = ch.at(9)
    t_dst = ch.at(10)
    t_dst_val = ch.at(12)
    t_sum = ch.at(14)
    t_diff = ch.at(16)
    t_new = ch.at(17)
    t_gap = ch.at(18)

    LX0, LX1 = 54, 970
    LCX = (LX0 + LX1) / 2

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        im.paste(map_base, (map_x, map_y))
        d = ImageDraw.Draw(im, "RGBA")

        C.header(d, 5, "なぜ「45分」なのか、旧首位チャタム諸島の秘密", "標準時 UTC+12:45 ＋ 南半球の夏時間 +1:00 ＝ UTC+13:45", accent=C.ANOMALY_RED)

        # ---- 右: 地図 ----
        d.rectangle((map_x, map_y, map_x + map_w, map_y + map_h), outline=C.col_a(C.GRID_COL, 0.75), width=2)
        idl = [vw.xy(lat, 180.0 if lat < -45 else 187.5, map_x, map_y) for lat in (-30.0, -45.0, -50.0)]
        C.draw_dashed_polyline(d, idl, C.col_a(C.PAPER_WHITE, 0.7), width=3, dash=12.0, gap=8.0)
        C.text(d, (idl[0][0] + 16, map_y + 34), "日付変更線", 28, fill=C.PAPER_WHITE, anchor="lm", stroke=3)

        nzx, nzy = vw.xy(-41.29, 174.78, map_x, map_y)
        chx, chy = vw.xy(-43.95, -176.55, map_x, map_y)

        a_ch = C.ramp(t, t_chatham - 0.2, 0.4)
        a_off = C.ramp(t, t_std_val - 0.2, 0.4)
        a_45 = C.ramp(t, t_45 - 0.2, 0.4)
        summer = t >= t_sum - 0.2

        C.draw_target_ring(d, nzx, nzy, 13, C.SILVER, alpha=0.90)
        C.text(d, (nzx - 40, nzy - 96), "ニュージーランド本土", 32, fill=C.SILVER, anchor="mm", stroke=4)
        C.text(d, (nzx - 40, nzy - 48), "UTC+12:00", 40, fill=C.WHITE, kind="sans_xb", anchor="mm", stroke=4, alpha=a_45)

        # チャタム諸島 (1994年の先頭 = 赤)。輪の脈動は名前を明かした直後だけ
        pulse = (t - t_chatham) * 0.8 if t_chatham <= t < t_chatham + 5.0 else 0.0
        C.draw_target_ring(d, chx, chy, 18, C.ANOMALY_RED, alpha=a_ch, pulse_phase=pulse, crosshair=True)
        C.text(d, (chx + 36, chy + 62), "チャタム諸島", 42, fill=C.WHITE, kind="serif_b", anchor="rm", stroke=4, alpha=a_ch)
        C.text(d, (chx - 6, chy + 116), "UTC+13:45" if summer else "UTC+12:45", 40, fill=C.RED_BRIGHT if summer else C.WHITE, kind="sans_xb", anchor="rm", stroke=4, alpha=a_off)

        # 本土 → チャタムの 45分
        if a_45 > 0.01:
            d.line([(nzx + 18, nzy + 9), (chx - 46, chy - 22)], fill=C.col_a(C.PAPER_WHITE, 0.85 * a_45), width=4)
            C.text(d, ((nzx + chx) / 2 + 84, (nzy + chy) / 2 - 34), "45分 早い", 36, fill=C.PAPER_WHITE, kind="sans_xb", anchor="mm", stroke=4, alpha=a_45)

        # ---- 左 1: 問い「なぜ 48時間45分 なのか」 ----
        a_q = win(t, t_why, t_chatham)
        if a_q > 0.01:
            C.card(d, (LX0, 150, LX1, 905), fill=C.PANEL_DARK, outline=C.GRID_COL, alpha=a_q)
            C.text(d, (LCX, 330), "1994年のクリスマス", 44, fill=C.SILVER, anchor="mm", alpha=a_q)
            C.text(d, (LCX, 480), "48時間45分", 136, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a_q)
            C.text(d, (LCX, 710), "なぜ 45分 ？", 84, fill=C.RED_BRIGHT, kind="serif_b", anchor="mm", alpha=a_q)

        # ---- 左 2: 旧首位の名前 ----
        a_n = win(t, t_chatham, t_std)
        if a_n > 0.01:
            C.card(d, (LX0, 150, LX1, 905), fill=C.PANEL_DARK, outline=C.ANOMALY_RED, width=3, alpha=a_n)
            C.text(d, (LCX, 320), "1994年の先頭", 48, fill=C.SILVER, anchor="mm", alpha=a_n)
            C.text(d, (LCX, 500), "チャタム諸島", 128, fill=C.WHITE, kind="serif_b", anchor="mm", alpha=a_n)
            C.text(d, (LCX, 680), "ニュージーランド領", 52, fill=C.PAPER_WHITE, anchor="mm", alpha=a_n)

        # ---- 左 3: 2つの仕組みの積み上げ ----
        a_m = win(t, t_std, t_diff)
        if a_m > 0.01:
            # ① 標準時
            C.card(d, (LX0, 150, LX1, 385), fill=C.CARD_DARK, outline=C.GRID_COL, alpha=a_m)
            C.text(d, (90, 200), "① 標準時", 42, fill=C.SILVER, anchor="lm", alpha=a_m)
            C.text(d, (90, 300), "UTC+12:45", 104, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a_m * C.ramp(t, t_std_val - 0.2, 0.4))

            # 「標準時だけなら 夜8時15分」→「実際は 夜7時15分」→ ② 夏時間
            a_if = a_m * win(t, t_if, t_dst)
            if a_if > 0.01:
                C.card(d, (LX0, 405, LX1, 640), fill=C.PANEL_DARK, outline=C.GRID_COL, alpha=a_if)
                rich(d, 90, 500, [("標準時だけなら ", 40, C.SILVER, "sans_b"), ("夜8時15分", 64, C.SILVER, "sans_xb")], alpha=a_if)
                rich(d, 90, 600, [("実際の始まりは ", 40, C.PAPER_WHITE, "sans_b"), ("夜7時15分", 64, C.WHITE, "sans_xb")], alpha=a_if * C.ramp(t, t_but - 0.2, 0.4))
            a2 = a_m * C.ramp(t, t_dst - 0.2, 0.4)
            if a2 > 0.01:
                C.card(d, (LX0, 405, LX1, 640), fill=C.CARD_DARK, outline=C.GRID_COL, alpha=a2)
                C.text(d, (90, 455), "② 南半球の夏時間", 42, fill=C.SILVER, anchor="lm", alpha=a2)
                C.text(d, (90, 555), "＋1時間", 104, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a2 * C.ramp(t, t_dst_val - 0.2, 0.4))

            # 合計
            a3 = a_m * C.ramp(t, t_sum - 0.2, 0.4)
            if a3 > 0.01:
                C.card(d, (LX0, 660, LX1, 905), fill=C.CRIMSON_DARK, outline=C.RED_BRIGHT, width=3, alpha=a3)
                C.text(d, (90, 712), "12月のチャタム諸島", 42, fill=C.PAPER_WHITE, anchor="lm", alpha=a3)
                C.text(d, (90, 818), "UTC+13:45", 120, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a3)

        # ---- 左 4: 新旧首位の差 (数直線) ----
        a_d = win(t, t_diff)
        if a_d > 0.01:
            a_new = a_d * C.ramp(t, t_new - 0.2, 0.4)
            a_gap = a_d * C.ramp(t, t_gap - 0.2, 0.4)
            C.card(d, (LX0, 150, LX1, 905), fill=C.PANEL_DARK, outline=C.RED_BRIGHT if a_gap > 0.3 else C.GRID_COL, width=3, alpha=a_d)
            lx0, ly, per_h = 130, 520, 660.0
            x_old, x_new = lx0 + 0.75 * per_h, lx0 + 1.0 * per_h
            d.line([(lx0 - 30, ly), (900, ly)], fill=C.col_a(C.SILVER, 0.7 * a_d), width=4)
            # +13:00
            d.line([(lx0, ly - 16), (lx0, ly + 16)], fill=C.col_a(C.SILVER, a_d), width=3)
            C.text(d, (lx0, ly + 34), "+13:00", 34, fill=C.SILVER, anchor="ma", alpha=a_d)
            # 差の帯
            if a_gap > 0.01:
                d.rectangle((x_old, ly - 16, x_new, ly + 16), fill=C.col_a(C.ANOMALY_RED, a_gap))
            # 旧首位 チャタム諸島 +13:45
            d.line([(x_old, ly - 70), (x_old, ly + 18)], fill=C.col_a(C.WHITE, a_d), width=5)
            C.text(d, (x_old + 20, ly - 84), "チャタム諸島", 40, fill=C.WHITE, kind="serif_b", anchor="rs", alpha=a_d)
            C.text(d, (x_old, ly + 34), "+13:45", 34, fill=C.WHITE, kind="sans_xb", anchor="ma", alpha=a_d)
            # 新首位 キリティマティ島 +14:00
            if a_new > 0.01:
                d.line([(x_new, ly - 160), (x_new, ly + 18)], fill=C.col_a(C.WHITE, a_new), width=5)
                C.text(d, (936, ly - 174), "キリティマティ島", 40, fill=C.WHITE, kind="serif_b", anchor="rs", alpha=a_new)
                C.text(d, (x_new, ly + 34), "+14:00", 34, fill=C.WHITE, kind="sans_xb", anchor="ma", alpha=a_new)
            C.text(d, (LCX, 220), "先頭の時差", 40, fill=C.SILVER, anchor="mm", alpha=a_d)
            C.text(d, (LCX, 750), "差は 15分", 128, fill=C.RED_BRIGHT, kind="serif_b", anchor="mm", alpha=a_gap)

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
