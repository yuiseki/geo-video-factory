"""第2章: そもそも何を「ホワイトクリスマス」と呼ぶのか — UK Met Office 基準 & 3つの定義ダッシュボード。"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402


def draw_snowflake(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color, alpha: float, angle: float = 0.0) -> None:
    if alpha <= 0.01:
        return
    col = C.col_a(color, alpha)
    for k in range(6):
        a = angle + k * math.pi / 3.0
        x1 = cx + math.cos(a) * r
        y1 = cy + math.sin(a) * r
        d.line([(cx, cy), (x1, y1)], fill=col, width=5)
        for frac in (0.48, 0.76):
            bx = cx + math.cos(a) * r * frac
            by = cy + math.sin(a) * r * frac
            blen = r * 0.24
            for side in (-0.65, 0.65):
                d.line([(bx, by), (bx + math.cos(a + side) * blen, by + math.sin(a + side) * blen)], fill=col, width=3)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    args = ap.parse_args()

    ch = C.Chapter(2)
    bg = C.dark_bg()

    t_uk = ch.at(2)
    t_flake = ch.at(3)
    t_2023 = ch.at(5)
    t_4times = ch.at(6)
    t_years = ch.at(7)
    t_scene2 = ch.at(8)
    t_data = ch.at(9)
    t_defA = ch.at(10)
    t_defB = ch.at(11)
    t_defC = ch.at(12)
    t_defUK = ch.at(13)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")

        if t < t_scene2:
            # --- Scene 1: UK Met Office の定義 & 1960年以降の4回 ---
            C.header(d, "ホワイトクリスマスの「公式な定義」", "日本の気象庁に定義なし vs イギリス気象庁（Met Office）の基準", accent=C.BLUE)

            # 左上: 雪片1つルール
            u_uk = C.ramp(t, t_uk, 0.45)
            C.card(d, (56, 158, 920, 496), alpha=max(0.25, u_uk), fill=C.CARD, outline=C.BLUE)
            draw_snowflake(d, 198, 326, 78, C.CYAN, max(0.3, C.ramp(t, t_flake, 0.5)), angle=t * 0.35)
            C.text(d, (320, 192), "イギリス気象庁（Met Office）の定義", 26, fill=C.BLUE, alpha=u_uk)
            C.text(d, (320, 240), "25日の24時間に", 32, fill=C.WHITE, alpha=C.ramp(t, t_flake, 0.4))
            C.text(d, (320, 290), "雪片が 1 つでも降る", 48, fill=C.CYAN, kind="serif_b", alpha=C.ramp(t, t_flake, 0.4))
            C.text(d, (320, 368), "・公式観測者 または 自動観測所で確認", 23, fill=C.PALE, alpha=C.ramp(t, t_flake, 0.4))
            C.text(d, (320, 408), "・地面に積もる必要はない", 26, fill=C.CORAL, alpha=C.ramp(t, ch.at(4), 0.35))

            # 左下: 2023年イギリスの実例
            u_23 = C.ramp(t, t_2023, 0.45)
            C.card(d, (56, 526, 920, 888), alpha=u_23, fill=C.CARD_DARK, outline=C.CORAL)
            C.text(d, (92, 554), "実例：2023年のイギリス", 30, fill=C.WHITE, alpha=u_23)
            # 2指標 + 判定スタンプ
            C.card(d, (92, 616, 390, 774), alpha=u_23, fill=C.CARD, outline=C.CYAN)
            C.text(d, (118, 636), "雪が降った観測所", 22, fill=C.PALE, alpha=u_23)
            C.text(d, (118, 678), "11%", 64, fill=C.CYAN, kind="serif_b", alpha=u_23)

            C.card(d, (414, 616, 712, 774), alpha=u_23, fill=C.CARD, outline=C.RED)
            C.text(d, (440, 636), "地面に積もった場所", 22, fill=C.PALE, alpha=u_23)
            C.text(d, (440, 678), "0%", 64, fill=C.RED, kind="serif_b", alpha=u_23)

            # 判定スタンプ
            u_st = C.ramp(t, t_2023 + 4.8, 0.4)
            C.card(d, (92, 798, 884, 864), alpha=u_st, fill=C.CARD, outline=C.WHITE)
            C.text(d, (488, 831), "判定：ホワイトクリスマス成立（積雪ゼロでも該当）", 26, fill=C.WHITE, anchor="mm", alpha=u_st)

            # 右: 1960年以降「一面の銀世界（朝9時40%超）」わずか4回
            u_4 = C.ramp(t, t_4times, 0.5)
            C.card(d, (956, 158, 1864, 888), alpha=u_4, fill=C.CARD_DARK, outline=C.WHITE)
            C.text(d, (996, 190), "朝9時に観測所の40%超で積雪した年", 30, fill=C.WHITE, alpha=u_4)
            C.text(d, (996, 232), "1960年以降（60年以上）で たった4回だけ", 26, fill=C.CORAL, alpha=u_4)

            # 4本柱チャート（1981, 1995, 2009, 2010年 83%）
            gx0, gy0, gx1, gy1 = 1030, 320, 1810, 770
            d.line([(gx0, gy1), (gx1, gy1)], fill=C.col_a(C.PALE, 0.8 * u_4), width=2)
            # 40% 基準線
            y40 = gy1 - (gy1 - gy0) * 0.40
            for xx in range(gx0, gx1, 20):
                d.line([(xx, y40), (min(xx + 10, gx1), y40)], fill=C.col_a(C.RED, 0.8 * u_4), width=2)
            C.text(d, (gx0 - 10, y40), "40%", 20, fill=C.RED, anchor="rm", alpha=u_4)
            C.text(d, (gx0 + 10, gy0 - 10), "--- 40%ライン（一面の銀世界）", 21, fill=C.RED, anchor="lm", alpha=u_4)

            bars_uk = [
                ("1981年", 50, "40%超", C.PALE),
                ("1995年", 46, "40%超", C.PALE),
                ("2009年", 48, "40%超", C.PALE),
                ("2010年", 83, "83%（記録上最多）", C.CYAN),
            ]
            u_y = C.ramp(t, t_years, 0.7)
            for idx, (yr_s, pct, cap, col) in enumerate(bars_uk):
                bx = gx0 + 70 + idx * 180
                bh = (gy1 - gy0) * (pct / 100.0) * C.ease_out(C.clamp01((t - (t_years + idx * 0.55)) / 0.65))
                d.rounded_rectangle((bx, gy1 - bh, bx + 98, gy1), radius=8, fill=C.col_a(col, u_4))
                C.text(d, (bx + 49, gy1 + 26), yr_s, 26, fill=C.WHITE, anchor="mm", alpha=u_4)
                if bh > 12:
                    C.text(d, (bx + 49, gy1 - bh - 18), cap if idx < 3 else "83%", 22 if idx < 3 else 32, fill=col, anchor="mb", alpha=u_y)
            C.text(d, (1420, 842), "2010年は英国観測所の83%で地面に積雪（史上最多）", 22, fill=C.CYAN, anchor="mm", alpha=C.ramp(t, t_years + 3.0, 0.5))
            C.credit_bar(d, C.CREDIT_UK)
        else:
            # --- Scene 2: 今回の検証に使う 3つの定義 ＋ UK式参考 ---
            C.header(d, "日本列島を数え直す 3つの定義（＋イギリス式）", "気象庁 158地点（1991–2025年）＋ 47県庁所在地（積雪 1961–2025年・降雪 1967–2025年）", accent=C.CYAN)

            # 上部データ規模帯
            u_d = C.ramp(t, t_data, 0.45)
            C.card(d, (56, 152, 1864, 240), alpha=u_d, fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (96, 196), "使用データ：", 25, fill=C.MUTED, anchor="lm", alpha=u_d)
            C.text(d, (240, 196), "気象庁「過去の気象データ検索」日別値  158地点（平年期間 1991–2020）× 47県庁所在地（積雪65年間・降雪59年間）", 25, fill=C.WHITE, anchor="lm", alpha=u_d)

            defs = [
                (t_defA, "定義 A", "雪が降った", C.CYAN, [
                    "対象：12月24日 または 25日",
                    "条件：降雪 1cm以上",
                    "または 天気概況（昼・夜）に",
                    "「雪」「みぞれ」の記録",
                ], "もっとも条件がゆるい基準"),
                (t_defB, "定義 B", "地面が白い", C.WHITE, [
                    "対象：12月25日",
                    "条件：最深積雪 1cm以上",
                    "※日別値に9時積雪がないため",
                    "　その日の最大値で代用",
                ], "白い景色を測る本命の基準"),
                (t_defC, "定義 C", "イブの夜に雪", C.BLUE, [
                    "対象：12月24日 18時〜25日 6時",
                    "条件：24日夜の天気概況に",
                    "「雪」「みぞれ」の記録",
                    "（ロマンチックな聖夜の夜）",
                ], "イブ当夜の降雪に特化"),
                (t_defUK, "参考 UK式", "イギリス気象庁ふう", C.GREEN, [
                    "対象：12月25日 0時〜24時",
                    "条件：24日夜・25日昼概況に雪",
                    "または 25日降雪 1cm以上",
                    "※短い雪は拾えないため下限値",
                ], "海外基準との比較用"),
            ]

            cw = 426
            gap = 26
            for idx, (ct, tag, title, col, bullets, foot) in enumerate(defs):
                a_show = max(0.18, C.ramp(t, ct, 0.45))
                active = t >= ct - 0.1
                x0 = 56 + idx * (cw + gap)
                y0, y1 = 276, 884
                C.card(d, (x0, y0, x0 + cw, y1), alpha=a_show, fill=C.CARD if active else C.CARD_DARK, outline=col if active else C.GRID, width=3 if active else 2)
                d.rounded_rectangle((x0 + 24, y0 + 24, x0 + 186, y0 + 74), radius=8, fill=C.col_a(col, a_show))
                C.text(d, (x0 + 105, y0 + 49), tag, 28, fill=C.DARK, anchor="mm", alpha=a_show)
                C.text(d, (x0 + 24, y0 + 106), title, 36, fill=C.WHITE, kind="serif_b", alpha=a_show)
                d.line([(x0 + 24, y0 + 162), (x0 + cw - 24, y0 + 162)], fill=C.col_a(col, 0.5 * a_show), width=2)
                for bi, btxt in enumerate(bullets):
                    C.text(d, (x0 + 26, y0 + 194 + bi * 52), btxt, 22, fill=C.PALE, kind="sans_r", alpha=a_show)
                C.card(d, (x0 + 22, y1 - 88, x0 + cw - 22, y1 - 24), alpha=a_show, fill=C.CARD_DARK, outline=C.GRID, radius=10, width=1)
                C.text(d, (x0 + cw / 2, y1 - 56), foot, 21, fill=col, anchor="mm", alpha=a_show)

            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_UK)

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch02.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
