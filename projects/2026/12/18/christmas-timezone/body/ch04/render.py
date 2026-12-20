"""第4章: 丸一日進めたのに、クリスマスが延びたのは何分か — 1995年と1994年の横棒、伏せ札「非公開」の解禁、2026年の1行除外の検算。

画面の字は 28px 以上。語りの進みに合わせて下段の札を入れ替える。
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

    ch = C.Chapter(4)
    bg = C.dark_bg()

    t_island = ch.at(1)
    t_ask = ch.at(2)
    t_1995 = ch.at(3)
    t_1995_span = ch.at(4)
    t_1994 = ch.at(6)
    t_1994_span = ch.at(7)
    t_15m = ch.at(8)
    t_drop = ch.at(12)
    t_drop_ans = ch.at(13)

    bar_r = 1850
    bar_l_95 = 380
    bar_l_94 = 520   # 15分ぶんを見えるように広げてある (棒の途中に省略の切れ目を入れる)
    cut_x = 1560

    def bar_row(d: ImageDraw.ImageDraw, y0: float, x0: float, year: str, val: str, a_val: float, start: str, a_span: float) -> None:
        y1 = y0 + 110
        C.text(d, (70, (y0 + y1) / 2), year, 52, fill=C.WHITE, kind="sans_xb", anchor="lm")
        fill = tuple(int(C.lerp(c0, c1, a_val)) for c0, c1 in zip(C.CARD_DARK, C.CRIMSON_DARK))
        d.rounded_rectangle((x0, y0, bar_r, y1), radius=10, fill=fill + (245,), outline=C.col_a(C.RED_BRIGHT, 0.35 + 0.6 * a_val), width=3)
        # 省略の切れ目 (棒は時間の比率どおりではない)
        d.polygon([(cut_x, y0 - 8), (cut_x + 22, y0 - 8), (cut_x + 6, y1 + 8), (cut_x - 16, y1 + 8)], fill=C.BG_DARK + (255,))
        mid = (x0 + cut_x) / 2
        C.text(d, (mid, (y0 + y1) / 2), "？", 64, fill=C.MUTED, kind="sans_xb", anchor="mm", alpha=1.0 - a_val)
        C.text(d, (mid, (y0 + y1) / 2), val, 68, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a_val)
        if a_span > 0.01:
            rich(d, x0, y1 + 44, [("12月24日", 32, C.ICE_BLUE, "sans_b"), (f" {start}", 32, C.WHITE, "sans_b")], alpha=a_span)
            wr = C.get_font("sans_b", 32).getlength("12月26日 夜8時")
            rich(d, bar_r - wr, y1 + 44, [("12月26日", 32, C.MINT_BRIGHT, "sans_b"), (" 夜8時", 32, C.WHITE, "sans_b")], alpha=a_span)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 4, "丸一日進めたのに、クリスマスが延びたのは何分か", "1994年（変更前） vs 1995年（変更後） 418地点実測比較", accent=C.ANOMALY_RED)

        # 上段: 12月25日の長さ。1995年 (変更後) と 1994年 (変更前)
        a95 = C.ramp(t, t_1995 - 0.2, 0.4)
        a94 = C.ramp(t, t_1994 - 0.2, 0.4)
        a15 = C.ramp(t, t_15m - 0.15, 0.35)
        bar_row(d, 160, bar_l_95, "1995年", "49時間", a95, "夜7時", C.ramp(t, t_1995_span - 0.2, 0.4))
        bar_row(d, 345, bar_l_94, "1994年", "48時間45分", a94, "夜7時15分", C.ramp(t, t_1994_span - 0.2, 0.4))
        if a15 > 0.01:
            d.rounded_rectangle((bar_l_95, 160, bar_l_94, 270), radius=10, fill=C.col_a(C.ANOMALY_RED, a15), outline=C.col_a(C.WHITE, a15), width=3)
            C.text(d, ((bar_l_95 + bar_l_94) / 2, 215), "15分", 46, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a15)

        # 下段 (前半): 島が進めた暦 と 世界のクリスマスが延びた長さ (伏せ札 → 15分)
        a_l = win(t, t_island, t_drop)
        if a_l > 0.01:
            C.card(d, (54, 540, 880, 905), fill=C.PANEL_DARK, outline=C.GRID_COL, alpha=a_l)
            C.text(d, (467, 592), "島が進めた暦", 38, fill=C.SILVER, anchor="mm", alpha=a_l)
            C.text(d, (467, 750), "＋24時間", 132, fill=C.WHITE, kind="serif_b", anchor="mm", alpha=a_l)

        a_r = win(t, t_ask, t_drop)
        if a_r > 0.01:
            u_rev = C.ramp(t, t_15m - 0.1, 0.55)
            C.card(d, (910, 540, 1866, 905), fill=C.CRIMSON_DARK if u_rev > 0.3 else C.CARD_DARK, outline=C.RED_BRIGHT, width=3, alpha=a_r)
            C.text(d, (1388, 592), "世界のクリスマスが延びた長さ", 38, fill=C.PAPER_WHITE, anchor="mm", alpha=a_r)
            if u_rev > 0.0:
                C.text(d, (1388, 750), "＋15分", 150, fill=C.WHITE, kind="serif_b", anchor="mm", stroke=4, stroke_col=C.CRIMSON_DARK, alpha=a_r)
            # 伏せ札 (答えを明かすまで下の字を描かない。明かすときは左から右へめくる)
            if u_rev < 0.99:
                sx = 980 + int(816 * u_rev)
                d.rectangle((sx, 650, 1796, 850), fill=C.col_a(C.PANEL_DARK, a_r), outline=C.col_a(C.PAPER_WHITE, 0.7 * a_r), width=2)
                if u_rev < 0.3:
                    C.text(d, (1388, 750), "非 公 開", 84, fill=C.RED_BRIGHT, kind="serif_b", anchor="mm", alpha=a_r * (1.0 - u_rev * 3.0))

        # 下段 (後半): 2026年の418地点からキリティマティ島を外す検算
        a_dr = win(t, t_drop)
        if a_dr > 0.01:
            a_ans = C.ramp(t, t_drop_ans - 0.2, 0.4)
            C.card(d, (54, 540, 1866, 905), fill=C.PANEL_DARK, outline=C.RED_BRIGHT if a_ans > 0.3 else C.GRID_COL, width=3, alpha=a_dr)
            C.text(d, (960, 592), "2026年の418地点から キリティマティ島を外すと", 40, fill=C.PAPER_WHITE, anchor="mm", alpha=a_dr)
            rich(d, 960, 772, [
                ("49時間", 104, C.WHITE, "sans_xb"),
                ("  →  ", 80, C.SILVER, "sans_b"),
                ("48時間45分", 104, C.WHITE, "sans_xb"),
            ], alpha=a_dr * a_ans, center=True)
            C.text(d, (960, 846), "15分 短くなる", 58, fill=C.RED_BRIGHT, kind="sans_xb", anchor="mm", alpha=a_dr * a_ans)

        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_TZ_ONLY)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.22, 0.60, 0.88]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch04.mp4"))


if __name__ == "__main__":
    main()
