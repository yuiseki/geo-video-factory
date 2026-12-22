"""第6章: 45分間だった三日付と、日本の26日に続く20時間 — 3つの場面を語りに合わせて入れ替える。

場面1: 3つの日付が同時に並ぶ時間 (1994年 45分間 → 1995年から 1時間)。
場面2: クリスマスの最後尾 6地点 → 3地点。終わる時刻は変わらない。
場面3: 日本の25日が終わってから、さらに20時間。
画面の字は 28px 以上。色は 青 = 12月24日、赤 = 12月25日、緑 = 12月26日。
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

    ch = C.Chapter(6)
    bg = C.dark_bg()

    t_94w = ch.at(1)
    t_95w = ch.at(2)
    t_tail = ch.at(3)
    t_names = ch.at(4)
    t_2026 = ch.at(6)
    t_same = ch.at(7)
    t_end = ch.at(8)
    t_20h = ch.at(9)
    t_plus20 = ch.at(10)
    t_close = ch.at(11)

    # 場面1 の横軸: 18:45 .. 20:15 (90分幅)
    tx0, tx1 = 420, 1800

    def x_min(m_from_1845: float) -> float:
        return tx0 + (m_from_1845 / 90.0) * (tx1 - tx0)

    def tri_bar(d: ImageDraw.ImageDraw, x0: float, x1: float, y0: float, y1: float, a: float) -> None:
        """24日 (青)・25日 (赤)・26日 (緑) が同時にあることを 3 段の帯で示す。"""
        h = (y1 - y0) / 3.0
        for k, col in enumerate((C.DATA_BLUE, C.ANOMALY_RED, C.PINE_GREEN)):
            d.rectangle((x0, y0 + h * k, x1, y0 + h * (k + 1)), fill=C.col_a(col, 0.92 * a))
        d.rectangle((x0, y0, x1, y1), outline=C.col_a(C.WHITE, 0.9 * a), width=3)

    leavers = [("アピア", "サモア"), ("ファカオフォ", "トケラウ"), ("カントン", "キリバス")]
    stayers = [("パゴパゴ", "アメリカ領サモア"), ("ニウエ", ""), ("ミッドウェー", "")]

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 6, "45分間だった三日付と、日本の26日に続く20時間", "三日付ウィンドウの変化と、最後尾 6地点→3地点の変遷", accent=C.ANOMALY_RED)

        # ---- 場面1: 3つの日付が同時に並ぶ時間 ----
        a1 = win(t, 0.2, t_tail)
        if a1 > 0.01:
            C.card(d, (54, 150, 1866, 905), fill=C.PANEL_DARK, outline=C.GRID_COL, alpha=a1)
            rich(d, 96, 222, [
                ("24日", 48, C.ICE_BLUE, "serif_b"), ("・", 48, C.WHITE, "serif_b"),
                ("25日", 48, C.RED_BRIGHT, "serif_b"), ("・", 48, C.WHITE, "serif_b"),
                ("26日", 48, C.MINT_BRIGHT, "serif_b"), (" が同時に並ぶ時間", 48, C.WHITE, "serif_b"),
            ], alpha=a1)
            for mv, lbl in [(15, "19:00"), (30, "19:15"), (75, "20:00")]:
                xx = x_min(mv)
                d.line([(xx, 270), (xx, 790)], fill=C.col_a(C.GRID_COL, 0.55 * a1), width=2)
                C.text(d, (xx, 800), lbl, 40, fill=C.SILVER, kind="sans_xb", anchor="ma", alpha=a1)
            C.text(d, (96, 800), "日本時間", 34, fill=C.SILVER, anchor="la", alpha=a1)

            a94 = a1 * C.ramp(t, t_94w - 0.2, 0.4)
            C.text(d, (96, 370), "1994年", 56, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a94)
            if a94 > 0.01:
                tri_bar(d, x_min(30), x_min(75), 310, 430, a94)
                C.text(d, ((x_min(30) + x_min(75)) / 2, 370), "45分間", 76, fill=C.WHITE, kind="sans_xb", anchor="mm", stroke=6, alpha=a94)

            a95 = a1 * C.ramp(t, t_95w - 0.2, 0.4)
            C.text(d, (96, 650), "1995年から", 56, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a95)
            if a95 > 0.01:
                tri_bar(d, x_min(15), x_min(75), 590, 710, a95)
                C.text(d, ((x_min(15) + x_min(75)) / 2, 650), "1時間", 76, fill=C.WHITE, kind="sans_xb", anchor="mm", stroke=6, alpha=a95)
                # 広がった 15分
                bx0, bx1 = x_min(15), x_min(30)
                d.line([(bx0, 572), (bx0, 552), (bx1, 552), (bx1, 572)], fill=C.col_a(C.WHITE, a95), width=4)
                C.text(d, ((bx0 + bx1) / 2, 512), "＋15分", 52, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a95)

        # ---- 場面2: 最後尾 6地点 → 3地点 ----
        a2 = win(t, t_tail, t_20h)
        if a2 > 0.01:
            a_nm = a2 * C.ramp(t, t_names - 0.2, 0.4)
            a26 = C.ramp(t, t_2026 - 0.2, 0.4)
            C.text(d, (70, 200), "クリスマスの最後尾", 52, fill=C.WHITE, kind="serif_b", anchor="lm", alpha=a2)
            rich(d, 590, 226, [("6地点", 76, C.WHITE, "sans_xb")], alpha=a_nm)
            rich(d, 830, 226, [(" →  ", 60, C.SILVER, "sans_b"), ("3地点", 76, C.RED_BRIGHT, "sans_xb")], alpha=a_nm * a26)

            for col_i, (x0, x1, group) in enumerate(((54, 945, leavers), (975, 1866, stayers))):
                gone = col_i == 0 and a26 > 0.3
                keep = col_i == 1 and a26 > 0.3
                C.card(d, (x0, 262, x1, 690), fill=C.CARD_DARK, outline=C.RED_BRIGHT if keep else C.GRID_COL, width=3 if keep else 2, alpha=a_nm)
                head = "日付変更線の西へ" if col_i == 0 else "2026年も最後尾"
                C.text(d, (x0 + 40, 312), head, 38, fill=C.SILVER if col_i == 0 else C.RED_BRIGHT, anchor="lm", alpha=a_nm * a26)
                for k, (nm, region) in enumerate(group):
                    yy = 410 + k * 100
                    C.text(d, (x0 + 40, yy), nm, 56, fill=C.MUTED if gone else C.WHITE, kind="sans_xb", anchor="lm", alpha=a_nm)
                    if region:
                        C.text(d, (x1 - 40, yy + 4), region, 34, fill=C.MUTED if gone else C.SILVER, anchor="rm", alpha=a_nm)
                    if gone:
                        w_nm = C.get_font("sans_xb", 56).getlength(nm)
                        d.line([(x0 + 32, yy + 4), (x0 + 48 + w_nm, yy + 4)], fill=C.col_a(C.SILVER, a_nm * a26), width=5)

            a_s = a2 * C.ramp(t, t_same - 0.2, 0.4)
            if a_s > 0.01:
                C.card(d, (54, 712, 1866, 905), fill=C.PANEL_DARK, outline=C.GRID_COL, alpha=a_s)
                C.text(d, (96, 808), "終わる時刻は", 44, fill=C.SILVER, anchor="lm", alpha=a_s)
                C.text(d, (96 + 44 * 6 + 20, 808), "1994年と同じ", 56, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a_s)
                rich(d, 1826 - C.get_font("sans_xb", 84).getlength("12月26日 夜8時"), 838, [
                    ("12月26日", 84, C.MINT_BRIGHT, "sans_xb"), (" 夜8時", 84, C.WHITE, "sans_xb"),
                ], alpha=a_s * C.ramp(t, t_end - 0.2, 0.4))

        # ---- 場面3: 日本の25日が終わってから、さらに20時間 ----
        a3 = win(t, t_20h)
        if a3 > 0.01:
            u_prog = C.ease((t - t_20h) / max(t_close - t_20h + 2.0, 1.0)) if t >= t_20h else 0.0
            cur_h = int(round(20 * u_prog))
            pp_h = (cur_h + 4) % 24
            pp_day = 25 if cur_h < 20 else 26
            clocks = [
                (54, 945, "東京", "12月26日", C.MINT_BRIGHT, f"{cur_h:02d}:00"),
                (975, 1866, "パゴパゴ", f"12月{pp_day}日", C.RED_BRIGHT if pp_day == 25 else C.MINT_BRIGHT, f"{pp_h:02d}:00"),
            ]
            for x0, x1, nm, day, col, hhmm in clocks:
                C.card(d, (x0, 150, x1, 560), fill=C.PANEL_DARK, outline=col, width=3, alpha=a3)
                C.text(d, (x0 + 44, 215), nm, 60, fill=C.WHITE, kind="serif_b", anchor="lm", alpha=a3)
                C.text(d, (x1 - 44, 215), day, 64, fill=col, kind="sans_xb", anchor="rm", alpha=a3)
                C.text(d, ((x0 + x1) / 2, 410), hhmm, 190, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a3)

            bx0, bx1, by0, by1 = 96, 1824, 600, 680
            d.rounded_rectangle((bx0, by0, bx1, by1), radius=12, fill=C.col_a(C.BAR_BG, a3), outline=C.col_a(C.GRID_COL, 0.6 * a3), width=2)
            if u_prog > 0.01:
                if (bx1 - bx0) * u_prog >= 28:  # 幅が角の丸みより狭いと PIL が落ちる
                    d.rounded_rectangle((bx0, by0, bx0 + (bx1 - bx0) * u_prog, by1), radius=12, fill=C.col_a(C.ANOMALY_RED, 0.92 * a3))
            C.text(d, (bx0, 700), "日本の25日が終わる", 34, fill=C.SILVER, alpha=a3)
            C.text(d, (bx1, 700), "地球の25日が終わる", 34, fill=C.RED_BRIGHT, anchor="ra", alpha=a3)
            C.text(d, (960, 825), "さらに 20時間", 120, fill=C.WHITE, kind="serif_b", anchor="mm", alpha=a3 * C.ramp(t, t_plus20 - 0.2, 0.4))

        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_TZ_ONLY)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.18, 0.54, 0.88]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch06.mp4"))


if __name__ == "__main__":
    main()
