"""第7章: なぜ東京のクリスマスには雪が積もらないのか — 月別雪日数、南岸低気圧＆1〜2℃の壁、東京12月積雪年表。"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    args = ap.parse_args()

    ch = C.Chapter(7)
    bg = C.dark_bg()

    # 関東・南岸ズーム地図（南岸低気圧アニメ用）
    v_kanto = C.MapView(840, 680, lon_min=132.0, lon_span=11.0, lat_max=38.8, lat0=35.0)
    map_kanto = C.build_map(v_kanto, None, gsi_set="west")

    t_reason1 = ch.at(1)
    t_nangan = ch.at(2)
    t_after = ch.at(3)
    t_months = ch.at(4)
    t_scene2 = ch.at(5)
    t_mm_cm = ch.at(6)
    t_rain = ch.at(7)
    t_scene3 = ch.at(8)
    t_2021 = ch.at(9)
    t_1917 = ch.at(10)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")

        if t < t_scene2:
            # --- Scene 1: 東京の冬のカレンダー（12月0.6日 → 1月2.8日 → 2月3.5日） ---
            C.header(d, "東京の雪の本番は「クリスマスの後」に来る", "冬晴れの関東平野 と 南岸低気圧の季節ズレ", accent=C.BLUE)

            # 左: 2つの理由カード
            C.card(d, (56, 166, 820, 500), alpha=C.ramp(t, t_reason1, 0.45), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (92, 198), "理由 1：冬型の雪雲は山に阻まれる", 30, fill=C.WHITE, alpha=C.ramp(t, t_reason1, 0.4))
            C.text(d, (92, 258), "北陸・群馬の山脈で雪を落とし切った風が", 24, fill=C.PALE, alpha=C.ramp(t, t_reason1, 0.4))
            C.text(d, (92, 298), "乾いた冬晴れとして関東平野へ吹き下ろす。", 24, fill=C.PALE, alpha=C.ramp(t, t_reason1, 0.4))
            C.card(d, (92, 366, 780, 464), alpha=C.ramp(t, t_reason1 + 2.5, 0.4), fill=C.CARD, outline=C.CYAN)
            C.text(d, (436, 415), "冬型が強まるほど、東京は晴れやすい", 27, fill=C.CYAN, anchor="mm", alpha=C.ramp(t, t_reason1 + 2.5, 0.4))

            u_n = C.ramp(t, t_nangan, 0.45)
            C.card(d, (56, 532, 820, 888), alpha=u_n, fill=C.CARD_DARK, outline=C.BLUE, width=2)
            C.text(d, (92, 564), "理由 2：東京の雪を運ぶ「南岸低気圧」", 30, fill=C.BLUE, alpha=u_n)
            C.text(d, (92, 624), "本州の南の海上を通過する低気圧が、", 24, fill=C.PALE, alpha=u_n)
            C.text(d, (92, 664), "関東に湿った雪をもたらす主役。", 24, fill=C.PALE, alpha=u_n)
            C.card(d, (92, 740, 780, 846), alpha=C.ramp(t, t_after, 0.4), fill=C.CARD, outline=C.CORAL, width=2)
            C.text(d, (436, 793), "しかし本番の季節は 1月〜2月（クリスマスの後）", 27, fill=C.CORAL, anchor="mm", alpha=C.ramp(t, t_after, 0.4))

            # 右: 東京の月別雪日数平年値（12月 0.6日 / 1月 2.8日 / 2月 3.5日）
            u_m = max(0.25, C.ramp(t, t_months, 0.45))
            C.card(d, (860, 166, 1864, 888), alpha=u_m, fill=C.CARD_DARK, outline=C.WHITE)
            C.text(d, (904, 198), "東京の月別「雪日数」平年値（1991–2020年）", 30, fill=C.WHITE, alpha=u_m)

            gx0, gy0, gx1, gy1 = 950, 310, 1790, 768
            d.line([(gx0, gy1), (gx1, gy1)], fill=C.col_a(C.PALE, 0.85 * u_m), width=2)
            for tick in (1.0, 2.0, 3.0):
                ty = gy1 - (gy1 - gy0) * (tick / 4.0)
                d.line([(gx0, ty), (gx1, ty)], fill=C.col_a(C.GRID, 0.7 * u_m), width=1)
                C.text(d, (gx0 - 14, ty), f"{tick:.0f}日", 20, fill=C.MUTED, anchor="rm", alpha=u_m)

            months_data = [
                ("12月", 0.6, C.RED, t_months + 1.5),
                ("1月", 2.8, C.ICE, t_months + 5.2),
                ("2月", 3.5, C.CYAN, t_months + 7.2),
            ]
            for idx, (mlab, days, col, ts) in enumerate(months_data):
                bx = gx0 + 86 + idx * 255
                g = C.ease_out(C.clamp01((t - ts) / 0.85))
                bh = (gy1 - gy0) * (days / 4.0) * g
                d.rounded_rectangle((bx, gy1 - bh, bx + 150, gy1), radius=10, fill=C.col_a(col, u_m))
                C.text(d, (bx + 75, gy1 + 28), mlab, 32, fill=C.WHITE, anchor="mm", alpha=u_m)
                if g > 0.1:
                    C.text(d, (bx + 75, gy1 - bh - 18), f"{days:.1f} 日", 36, fill=col, anchor="mb", kind="serif_b", alpha=u_m)

            # 12/25 マーカー
            x25 = gx0 + 188
            d.line([(x25, 320), (x25, gy1)], fill=C.col_a(C.CORAL, 0.9 * u_m), width=3)
            C.card(d, (x25 - 92, 274, x25 + 92, 324), alpha=u_m, fill=C.RED, outline=C.WHITE, radius=8)
            C.text(d, (x25, 299), "12月25日", 22, fill=C.WHITE, anchor="mm", alpha=u_m)
            C.text(d, (1362, 842), "東京では 2月の雪日数が12月の約6倍にのぼる", 24, fill=C.CYAN, anchor="mm", alpha=C.ramp(t, t_months + 8.0, 0.4))
            C.credit_bar(d, C.CREDIT_JMA)

        elif t < t_scene3:
            # --- Scene 2: 南岸低気圧の軌跡アニメ ＋ 0℃「1〜2℃の壁」温度計 ---
            mx, my = 56, 166
            im.paste(map_kanto, (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((mx, my, mx + v_kanto.w, my + v_kanto.h), outline=C.col_a(C.BLUE, 0.7), width=2)

            C.header(d, "東京の雨と雪を分ける「1〜2℃の壁」", "南岸低気圧の進路と 気象庁が指摘する予報の難しさ", accent=C.CORAL)

            # 動く南岸低気圧（九州沖 → 本州南岸 → 関東沖）
            path_ll = [(31.5, 132.5), (32.4, 135.2), (33.3, 137.8), (34.3, 140.4), (35.5, 142.2)]
            pts_px = [(mx + float(v_kanto.xy(la, lo)[0]), my + float(v_kanto.xy(la, lo)[1])) for la, lo in path_ll]
            d.line(pts_px, fill=C.col_a(C.BLUE, 0.8), width=6)
            # 低気圧シンボル「L」の移動
            prog = ((t - t_scene2) * 0.14) % 1.0
            seg = prog * (len(pts_px) - 1)
            i0 = min(len(pts_px) - 2, int(seg))
            fr = seg - i0
            lx = C.lerp(pts_px[i0][0], pts_px[i0 + 1][0], fr)
            ly = C.lerp(pts_px[i0][1], pts_px[i0 + 1][1], fr)
            for rr, al in ((62, 0.22), (42, 0.38)):
                d.ellipse((lx - rr, ly - rr, lx + rr, ly + rr), outline=C.col_a(C.CYAN, al), width=3)
            d.ellipse((lx - 24, ly - 24, lx + 24, ly + 24), fill=C.col_a(C.RED, 0.95), outline=C.col_a(C.WHITE, 1.0), width=2)
            C.text(d, (lx, ly), "L", 28, fill=C.WHITE, anchor="mm", kind="serif_b")
            C.text(d, (mx + 24, my + 24), "南岸低気圧の通過ルート", 26, fill=C.WHITE, stroke=4)
            # 東京ピン
            tx, ty = v_kanto.city_xy("東京")
            d.ellipse((mx + tx - 10, my + ty - 10, mx + tx + 10, my + ty + 10), fill=C.col_a(C.RED, 1.0), outline=C.col_a(C.WHITE, 1.0), width=2)
            C.text(d, (mx + tx + 16, my + ty - 12), "東京（0℃付近）", 24, fill=C.WHITE, stroke=4)

            # 右パネル: 0℃付近 温度計ゲージ（+2℃ 雨 ⇔ 0℃ 雪）
            rx0, rx1 = 936, 1864
            C.card(d, (rx0, 166, rx1, 846), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 34, 198), "南岸低気圧時の東京：地上気温の境界", 29, fill=C.WHITE)

            # 縦型温度計ゲージ
            gx = rx0 + 140
            gy_top, gy_bot = 288, 760
            # 上半分(暖かい・雨: CORAL/BLUE), 下半分(0℃以下・雪: CYAN/WHITE)
            y_zero = 560
            d.rounded_rectangle((gx - 28, gy_top, gx + 28, y_zero), radius=12, fill=C.col_a(C.CORAL, 0.35), outline=C.col_a(C.CORAL, 0.8), width=2)
            d.rounded_rectangle((gx - 28, y_zero, gx + 28, gy_bot), radius=12, fill=C.col_a(C.CYAN, 0.45), outline=C.col_a(C.CYAN, 0.9), width=2)
            # 揺れる現在値ポインタ（+2℃〜-0.5℃）
            temp_c = 1.0 + 1.1 * math.sin((t - t_scene2) * 1.1)
            if t >= t_rain:
                temp_c = 1.8 + 0.3 * math.sin(t * 2.0)  # 12月下旬は雨ゾーン寄り
            py = y_zero - temp_c * 68
            d.line([(gx - 48, py), (gx + 54, py)], fill=C.col_a(C.WHITE, 1.0), width=5)
            d.ellipse((gx - 12, py - 12, gx + 12, py + 12), fill=C.col_a(C.RED if temp_c > 0.5 else C.CYAN, 1.0))

            C.text(d, (gx - 56, y_zero - 136), "+2℃", 24, fill=C.CORAL, anchor="rm")
            C.text(d, (gx - 56, y_zero), "0℃", 28, fill=C.WHITE, anchor="rm")
            C.text(d, (gx - 56, y_zero + 136), "-2℃", 24, fill=C.CYAN, anchor="rm")

            # 右側解説カード群
            C.card(d, (rx0 + 236, 286, rx1 - 36, 444), fill=C.CARD, outline=C.CORAL, width=2)
            C.text(d, (rx0 + 266, 312), "+1〜+2℃：冷たい雨", 30, fill=C.CORAL)
            C.text(d, (rx0 + 266, 366), "12月下旬は海水温も都市気温も高く", 22, fill=C.PALE)
            C.text(d, (rx0 + 266, 400), "圧倒的に「雨」で終わる", 23, fill=C.WHITE)

            C.card(d, (rx0 + 236, 476, rx1 - 36, 634), fill=C.CARD, outline=C.CYAN, width=2)
            C.text(d, (rx0 + 266, 502), "0℃付近：大雪へ急変", 30, fill=C.CYAN)
            C.text(d, (rx0 + 266, 556), "わずか1〜2℃の差が雨と雪を分け、", 22, fill=C.PALE)
            C.text(d, (rx0 + 266, 590), "数ミリの降水差が 数センチの積雪差に直結", 22, fill=C.WHITE, alpha=max(0.3, C.ramp(t, t_mm_cm, 0.4)))

            C.card(d, (rx0 + 236, 666, rx1 - 36, 804), alpha=C.ramp(t, t_rain, 0.45), fill=C.CARD_DARK, outline=C.RED)
            C.text(d, (rx0 + 266, 696), "結論：12月25日の東京は「早すぎる」", 27, fill=C.RED, alpha=C.ramp(t, t_rain, 0.45))
            C.text(d, (rx0 + 266, 744), "南岸低気圧が来ても、まだ積もる条件が整わない", 22, fill=C.PALE, alpha=C.ramp(t, t_rain, 0.45))

            C.credit_bar(d, C.CREDIT_TOKYO, C.CREDIT_JMA, C.CREDIT_MAP)

        else:
            # --- Scene 3: 東京の12月積雪アーカイブ & 異例の 1917–1918年 ---
            C.header(d, "東京の12月積雪アーカイブ と 異例の「1917–1918年」", "12月全体で見ても極めてまれな東京の積雪", accent=C.WHITE)

            cards3 = [
                (t_scene3, "12月中の積雪（全日）", "わずか 15 回", "12月25日に限らず、12月のどこか1日でも積雪した年は記録全体で15回だけ。", "最後の積雪：2004年", C.CORAL),
                (t_2021, "25日に雪が降った最後（定義A）", "2021年 夜", "12月25日の夜（18時以降）に「曇後一時雪」を記録。地面には積もらず。", "1991–2020年の30年では1回のみ", C.CYAN),
                (t_1917, "異例の2年連続クリスマス積雪", "1917 & 1918", "1917年は大阪と福岡で25日に積雪。翌1918年は東京で115年唯一の積雪を記録。", "日本の気象史でも異例の冬", C.RED),
            ]
            cw = 576
            gap = 40
            for idx, (ct, sub, big, desc, foot, col) in enumerate(cards3):
                a = C.ramp(t, ct, 0.5)
                x0 = 56 + idx * (cw + gap)
                C.card(d, (x0, 178, x0 + cw, 876), alpha=a, fill=C.CARD if a > 0.4 else C.CARD_DARK, outline=col, width=3)
                C.text(d, (x0 + 34, 218), sub, 26, fill=col, alpha=a)
                C.text(d, (x0 + 34, 280), big, 66, fill=C.WHITE, kind="serif_b", alpha=a)
                d.line([(x0 + 34, 388), (x0 + cw - 34, 388)], fill=C.col_a(col, 0.6 * a), width=2)
                # 簡易折り返し（22文字）
                lines_d = [desc[i : i + 21] for i in range(0, len(desc), 21)]
                for li, ln in enumerate(lines_d):
                    C.text(d, (x0 + 34, 434 + li * 48), ln, 25, fill=C.PALE, kind="sans_r", alpha=a)
                C.card(d, (x0 + 30, 740, x0 + cw - 30, 836), alpha=a, fill=C.CARD_DARK, outline=C.GRID, radius=10)
                C.text(d, (x0 + cw / 2, 788), foot, 24, fill=col, anchor="mm", alpha=a)

            C.credit_bar(d, C.CREDIT_JMA)

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch07.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
