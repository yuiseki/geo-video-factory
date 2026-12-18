"""第10章: あなたの街の聖夜と、異変の正体 — 冒頭8都市の全開示、定義C（イブの夜）ランキング、シリーズ結び。"""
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

    ch = C.Chapter(10)
    bg = C.dark_bg()

    v_map = C.MapView(820, 840, lon_min=127.6, lon_span=18.8, lat_max=45.9, lat0=36.0)
    map_b = C.build_map(v_map, "B", gsi_set="japan", snow_color=C.WHITE)
    v_full = C.MapView(C.W, C.H, lon_min=125.0, lon_span=25.5, lat_max=46.6, lat0=36.0)
    map_bg_end = C.build_map(v_full, "B", gsi_set="japan", snow_color=C.WHITE)

    t_defC = ch.at(1)
    t_topC = ch.at(2)
    t_lowC = ch.at(3)
    t_scene2 = ch.at(4)
    t_reason = ch.at(5)
    t_belt = ch.at(6)
    t_cta = ch.at(7)
    t_comment = ch.at(8)

    # 冒頭8都市の全開示（A / B / C）
    cities8 = [
        ("札幌", "A97/B100/C70%", -14, -12, True, C.CYAN),
        ("仙台", "A53 / B20 / C20%", 14, 0, False, C.ICE),
        ("新潟", "A67 / B27 / C33%", -14, -14, True, C.ICE),
        ("東京", "A3 / B0 / C0%", 14, 4, False, C.CORAL),
        ("名古屋", "A17 / B7%", 14, 18, False, C.PALE),
        ("大阪", "A13 / B0 / C0%", -14, 16, True, C.CORAL),
        ("広島", "A30 / B3%", -14, -14, True, C.PALE),
        ("福岡", "A20 / B0%", -14, 10, True, C.CORAL),
    ]

    # 降る雪片パーティクル（決定的シード）
    flakes = [((k * 173 + 41) % C.W, (k * 97 + 19) % C.H, 2 + (k % 4), 28 + (k % 5) * 12) for k in range(55)]

    def frame(t: float) -> Image.Image:
        if t < t_scene2:
            # --- Scene 1: 冒頭8都市の ?% 全開示 ＋ 定義C（イブの夜に雪）ランキング ---
            im = bg.copy()
            mx, my = 48, 152
            im.paste(map_b, (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((mx, my, mx + v_map.w, my + v_map.h), outline=C.col_a(C.BLUE, 0.65), width=2)

            C.header(d, "主要8都市の全データ と「イブの夜」の確率", "定義C：12月24日18時〜25日6時の天気概況（1991–2020年）", accent=C.BLUE)
            C.def_badge(d, "定義C：イブの夜に雪", "24日18時〜25日6時 概況に雪・みぞれ", C.BLUE)

            for idx, (cname, stats, dx, dy, ar, col) in enumerate(cities8):
                a = C.ramp(t, 0.4 + idx * 0.28, 0.35)
                if a <= 0.01:
                    continue
                x, y = v_map.city_xy(cname)
                x += mx
                y += my
                d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(0, 0, 0, int(220 * a)))
                d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=C.col_a(col, a))
                tx = x - abs(dx) if ar else x + dx
                C.text(d, (tx, y + dy), f"{cname} {stats}", 19, fill=col, anchor="rm" if ar else "lm", alpha=a, stroke=4)

            # 右パネル: 定義C（イブの夜）ランキング
            rx0, rx1 = 906, 1864
            C.card(d, (rx0, 152, rx1, 900), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 30, 180), "定義C「クリスマスイブの夜に雪が降る確率」", 28, fill=C.WHITE)
            C.text(d, (rx0 + 30, 222), "24日18時〜25日6時（1991–2020年）", 21, fill=C.BLUE)

            rows_c = [
                ("札幌", 70, C.CYAN),
                ("青森", 60, C.CYAN),
                ("秋田", 57, C.CYAN),
                ("山形", 47, C.BLUE),
                ("盛岡", 40, C.BLUE),
                ("新潟", 33, C.ICE),
                ("仙台", 20, C.ICE),
                ("東京・横浜・大阪・鹿児島・那覇", 0, C.RED),
            ]
            gc1 = C.ease_out(C.clamp01((t - t_topC) / 1.5))
            gc2 = C.ease_out(C.clamp01((t - t_lowC) / 1.0))
            C.hbars(d, rx0 + 24, 274, rx1 - rx0 - 48, rows_c[:5], 80.0, row_h=72, size=27, alpha=max(0.25, C.ramp(t, t_defC, 0.45)), grow=gc1, label_w=200, val_w=105)
            C.hbars(d, rx0 + 24, 640, rx1 - rx0 - 48, rows_c[5:7], 80.0, row_h=66, size=26, alpha=C.ramp(t, t_lowC, 0.4), grow=gc2, label_w=200, val_w=105)
            # 最下段ゼロ都市カード
            u_z = C.ramp(t, t_lowC + 3.2, 0.45)
            C.card(d, (rx0 + 28, 782, rx1 - 28, 872), alpha=u_z, fill=C.CARD, outline=C.RED, width=2)
            C.text(d, (rx0 + 54, 827), "東京・横浜・大阪・鹿児島・那覇", 25, fill=C.WHITE, anchor="lm", alpha=u_z)
            C.text(d, (rx1 - 54, 827), "すべて 0 %", 34, fill=C.RED, anchor="rm", kind="serif_b", alpha=u_z)

            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_MAP)

        else:
            # --- Scene 2: 異変の正体 3要素 ＋ シリーズ締めプレート ---
            im = map_bg_end.copy()
            d = ImageDraw.Draw(im, "RGBA")
            # 背景地図を落ち着かせて文字の視認性を確保
            d.rectangle((0, 0, C.W, C.H), fill=(22, 22, 29, 178))

            # 静かに舞う雪片
            for fx0, fy0, rad, spd in flakes:
                fx = (fx0 + math.sin(t * 0.7 + fy0 * 0.02) * 18) % C.W
                fy = (fy0 + (t - t_scene2) * spd) % C.H
                d.ellipse((fx - rad, fy - rad, fx + rad, fy + rad), fill=(245, 247, 250, 95))

            u_r = C.ramp(t, t_reason, 0.5)
            if t < t_cta:
                C.text(d, (C.W / 2, 168), "今回の異変の正体", 34, fill=C.CORAL, anchor="mm", alpha=max(0.3, u_r))
                C.text(d, (C.W / 2, 246), "同じ12月25日でも、日本の空は地形で割れている", 48, fill=C.WHITE, anchor="mm", kind="serif_b", stroke=3)

                factors = [
                    ("01", "雪を運ぶ風の向き", "北西の季節風が日本海と対馬海峡から雪雲を運ぶ", C.CYAN, t_reason),
                    ("02", "列島を分ける山", "脊梁山脈と日本アルプスが太平洋側を冬晴れに変える", C.WHITE, t_reason + 2.2),
                    ("03", "12月25日という季節の早さ", "南岸低気圧の本番は1〜2月。海も街もまだ冷え切らない", C.CORAL, t_reason + 4.4),
                ]
                cw, gap = 556, 46
                for idx, (num, head, desc, col, ts) in enumerate(factors):
                    a = C.ramp(t, ts, 0.5)
                    x0 = 80 + idx * (cw + gap)
                    C.card(d, (x0, 344, x0 + cw, 678), alpha=a, fill=C.CARD_DARK, outline=col, width=3)
                    C.text(d, (x0 + 34, 376), num, 40, fill=col, kind="serif_b", alpha=a)
                    C.text(d, (x0 + 34, 444), head, 34, fill=C.WHITE, kind="serif_b", alpha=a)
                    d.line([(x0 + 34, 506), (x0 + cw - 34, 506)], fill=C.col_a(col, 0.6 * a), width=2)
                    lines_d = [desc[i : i + 20] for i in range(0, len(desc), 20)]
                    for li, ln in enumerate(lines_d):
                        C.text(d, (x0 + 34, 536 + li * 42), ln, 24, fill=C.PALE, kind="sans_r", alpha=a)

                # 下段: 6割以上の人が暮らす太平洋ベルトの総括帯
                u_b = C.ramp(t, t_belt, 0.5)
                C.card(d, (210, 728, C.W - 210, 862), alpha=u_b, fill=C.CARD, outline=C.PINK, width=2)
                C.text(d, (C.W / 2, 795), "6割以上が暮らす太平洋ベルトの地形が、日本独特のホワイトクリスマス地図を作っていた", 28, fill=C.WHITE, anchor="mm", alpha=u_b)
            else:
                # 締めプレート（地理異変探索室 × 北欧クリスマスツリー＆柊の聖夜フィナーレ）
                u_c = C.ramp(t, t_cta, 0.55)
                # 左右に端正な北欧モミの木シルエット
                C.draw_nordic_tree(d, 210, 820, 320, alpha=0.88 * u_c, ornaments=True)
                C.draw_nordic_tree(d, 316, 820, 210, alpha=0.68 * u_c, ornaments=False)
                C.draw_nordic_tree(d, C.W - 210, 820, 320, alpha=0.88 * u_c, ornaments=True)
                C.draw_nordic_tree(d, C.W - 316, 820, 210, alpha=0.68 * u_c, ornaments=False)

                C.card(d, (460, 196, C.W - 460, 568), alpha=u_c, fill=C.CARD_DARK, outline=C.RED, radius=20, width=3)
                # 柊のワンポイント
                C.draw_holly(d, C.W / 2, 232, scale=1.2, alpha=u_c)
                d.rectangle((C.W / 2 - 120, 264, C.W / 2 + 120, 310), fill=C.col_a(C.RED, u_c))
                C.text(d, (C.W / 2, 287), "その日だけ起きる異変", 22, fill=C.WHITE, anchor="mm", alpha=u_c)
                C.text(d, (C.W / 2, 392), "地理異変探索室", 82, fill=C.WHITE, anchor="mm", kind="serif_b", alpha=u_c, stroke=3)
                C.text(d, (C.W / 2, 476), "地図とデータに潜む異変を探しています", 27, fill=C.PALE, anchor="mm", alpha=u_c)
                C.text(d, (C.W / 2, 526), "12月25日 — よいクリスマスを", 25, fill=C.GREEN, anchor="mm", kind="serif_b", alpha=u_c)

                # 登録・高評価・コメントチップ
                u_cm = C.ramp(t, t_comment, 0.45)
                C.card(d, (430, 610, 935, 780), alpha=u_c, fill=C.CARD, outline=C.HOLLY, width=2)
                C.text(d, (682, 668), "チャンネル登録・高評価", 34, fill=C.GREEN, anchor="mm", alpha=u_c)
                C.text(d, (682, 726), "次回の地理異変探索もお楽しみに", 23, fill=C.PALE, anchor="mm", alpha=u_c)

                C.card(d, (985, 610, 1490, 780), alpha=max(0.3, u_cm), fill=C.CARD, outline=C.RED, width=2)
                C.text(d, (1238, 668), "コメントで教えてください", 34, fill=C.WHITE, anchor="mm", alpha=max(0.3, u_cm))
                C.text(d, (1238, 726), "あなたの街のクリスマスの雪の記憶は？", 23, fill=C.PALE, anchor="mm", alpha=max(0.3, u_cm))

            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_POP, C.CREDIT_MAP)

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch10.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
