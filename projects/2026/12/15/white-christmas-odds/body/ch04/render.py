"""第4章: 「地面が白い」に切り替えた瞬間、列島が変わる — A→Bライブワイプ、落差比較、21都市ゼロ表、JPCZ断面図。"""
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

    ch = C.Chapter(4)
    bg = C.dark_bg()

    v_map = C.MapView(820, 840, lon_min=127.8, lon_span=18.6, lat_max=45.9, lat0=36.0)
    map_a = C.build_map(v_map, "A", gsi_set="japan", snow_color=C.CYAN, snow_boost=1.08)
    map_b = C.build_map(v_map, "B", gsi_set="japan", snow_color=C.WHITE, snow_boost=1.08)

    # JPCZ インセット地図（日本海〜北陸・東北）
    v_jpcz = C.MapView(840, 680, lon_min=128.5, lon_span=14.2, lat_max=43.2, lat0=38.0)
    map_jpcz = C.build_map(v_jpcz, "B", gsi_set="japan", snow_color=C.WHITE)

    t_flip = ch.at(0)
    t_top5 = ch.at(1)
    t_list5 = ch.at(2)
    t_scene2 = ch.at(3)
    t_niigata = ch.at(4)
    t_kanazawa = ch.at(5)
    t_takada = ch.at(6)
    t_zero24 = ch.at(7)
    t_zero21 = ch.at(8)
    t_7x = ch.at(9)
    t_scene3 = ch.at(10)
    t_jpcz = ch.at(11)
    t_warm = ch.at(12)

    zero_21 = [
        "水戸", "熊谷", "千葉", "東京", "横浜", "静岡", "大阪",
        "和歌山", "岡山", "徳島", "高松", "松山", "高知", "福岡",
        "佐賀", "長崎", "熊本", "大分", "宮崎", "鹿児島", "那覇",
    ]

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")

        if t < t_scene2:
            # --- Scene 1: 定義A → 定義B ライブ切替 + 上位5都市 ---
            mx, my = 48, 152
            u_wipe = C.ease(C.clamp01((t - (t_flip + 1.8)) / 2.2))
            cut_x = int(v_map.w * u_wipe)
            im.paste(map_a, (mx, my))
            if cut_x > 0:
                im.paste(map_b.crop((0, 0, cut_x, v_map.h)), (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            if 0.01 < u_wipe < 0.99:
                d.line([(mx + cut_x, my), (mx + cut_x, my + v_map.h)], fill=C.col_a(C.RED, 1.0), width=4)
            d.rectangle((mx, my, mx + v_map.w, my + v_map.h), outline=C.col_a(C.WHITE, 0.55), width=2)

            C.header(d, "定義B「地面が白い」へ切り替えた日本列島", "25日の最深積雪 1cm以上（1991–2020年）", accent=C.WHITE)
            C.def_badge(d, "定義B：地面が白い", "25日の最深積雪 1cm以上", C.WHITE)

            # 右パネル: 10都市→5都市 + 上位7都市バー
            rx0, rx1 = 908, 1864
            u5 = C.ramp(t, t_top5, 0.45)
            C.card(d, (rx0, 152, rx1, 316), alpha=u5, fill=C.CARD, outline=C.CORAL, width=3)
            C.text(d, (rx0 + 30, 174), "50%以上の県庁所在地が 半減", 26, fill=C.PALE, alpha=u5)
            C.text(d, (rx0 + 30, 214), "10都市", 54, fill=C.CYAN, kind="serif_b", alpha=u5)
            C.text(d, (rx0 + 235, 222), "→", 46, fill=C.CORAL, alpha=u5)
            C.text(d, (rx0 + 300, 214), "わずか 5都市", 54, fill=C.WHITE, kind="serif_b", alpha=u5)

            C.card(d, (rx0, 344, rx1, 902), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 30, 368), "定義B 上位都市（1991–2020年）", 26, fill=C.WHITE)
            top_b = [
                ("札幌", 100, C.WHITE),
                ("青森", 80, C.WHITE),
                ("盛岡", 60, C.WHITE),
                ("秋田", 50, C.WHITE),
                ("山形", 50, C.WHITE),
                ("長野", 47, C.MUTED),
                ("富山", 37, C.MUTED),
            ]
            g_b = C.ease_out(C.clamp01((t - t_list5) / 1.4))
            C.hbars(d, rx0 + 26, 424, rx1 - rx0 - 52, top_b, 100.0, row_h=64, size=28, alpha=C.ramp(t, t_list5, 0.35), grow=g_b, label_w=140, val_w=110)
            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_MAP)

        elif t < t_scene3:
            # --- Scene 2: 雪国の落差比較 & 65年ゼロ回 3→21都市（7倍） ---
            C.header(d, "雪国で起きる急落 と「65年ゼロ回」21都市", "「降る（定義A）」と「地面が白い（定義B）」の決定的な差", accent=C.RED)
            C.def_badge(d, "定義A → 定義B 比較", "降雪あり vs 25日積雪 1cm以上", C.CORAL)

            # 左: 落差比較（新潟・金沢・仙台・福井・高田）
            C.card(d, (56, 156, 940, 898), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (88, 182), "北陸・東北の「降る」→「積もる」落差", 29, fill=C.WHITE)
            C.text(d, (88, 224), "■ 水色：定義A（降った）    ■ 白：定義B（地面が白い）", 21, fill=C.PALE)

            drops = [
                ("新潟", 67, 27, t_niigata),
                ("金沢", 53, 27, t_kanazawa),
                ("仙台", 53, 20, t_kanazawa + 2.6),
                ("福井", 43, 33, t_kanazawa + 4.8),
                ("上越(高田)", 95, 57, t_takada),
            ]
            for idx, (city, va, vb, ts) in enumerate(drops):
                yy = 276 + idx * 116
                a = max(0.2, C.ramp(t, ts, 0.4))
                g = C.ease_out(C.clamp01((t - ts) / 0.7))
                C.text(d, (88, yy + 6), city, 30, fill=C.WHITE, alpha=a)
                bx0, bmax = 264, 490
                if city != "上越(高田)":
                    wa = max(4.0, bmax * (va / 100.0) * g)
                    d.rounded_rectangle((bx0, yy + 6, bx0 + wa, yy + 36), radius=5, fill=C.col_a(C.CYAN, a))
                    C.text(d, (bx0 + wa + 12, yy + 21), f"{va}%", 24, fill=C.CYAN, anchor="lm", alpha=a)
                else:
                    C.text(d, (bx0, yy + 20), "豪雪地帯でも 12月25日積雪は…", 22, fill=C.PALE, anchor="lm", alpha=a)
                wb = max(4.0, bmax * (vb / 100.0) * g)
                d.rounded_rectangle((bx0, yy + 44, bx0 + wb, yy + 74), radius=5, fill=C.col_a(C.WHITE, a))
                C.text(d, (bx0 + wb + 12, yy + 59), f"{vb}%", 26, fill=C.WHITE if city == "上越(高田)" else C.CORAL, anchor="lm", alpha=a)

            # 右: ゼロ回都市の跳ね上がり（24都市 / 降雪 59 年で 3、積雪 65 年で 21）
            u24 = C.ramp(t, t_zero24, 0.45)
            u21 = C.ramp(t, t_zero21, 0.45)
            u7x = C.ramp(t, t_7x, 0.45)
            C.card(d, (972, 156, 1864, 434), alpha=u24, fill=C.CARD, outline=C.RED, width=3)
            C.text(d, (1004, 180), "積雪ゼロ回の県庁所在地", 26, fill=C.PALE, alpha=u24)
            C.text(d, (1004, 224), "30年間ゼロ：24 都市", 40, fill=C.CORAL, kind="serif_b", alpha=u24)
            if u21 > 0.02:
                C.text(d, (1004, 294), "長い記録（降雪59年・積雪65年）でも", 24, fill=C.PALE, alpha=u21)
                C.text(d, (1004, 330), "3都市 → 21都市", 58, fill=C.WHITE, kind="serif_b", alpha=u21)
                if u7x > 0.02:
                    d.rounded_rectangle((1560, 332, 1824, 404), radius=12, fill=C.col_a(C.RED, u7x))
                    C.text(d, (1692, 368), "一気に 7倍", 34, fill=C.WHITE, anchor="mm", alpha=u7x)

            # 65年ゼロ回 21都市チップ一覧
            C.card(d, (972, 460, 1864, 898), alpha=u21, fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (1004, 484), "65年間 12月25日 積雪ゼロの21県庁所在地", 25, fill=C.WHITE, alpha=u21)
            for idx, cname in enumerate(zero_21):
                col_i, row_i = idx % 7, idx // 7
                cx0 = 1000 + col_i * 120
                cy0 = 546 + row_i * 102
                ca = C.ramp(t, t_zero21 + 0.15 + idx * 0.08, 0.25)
                C.card(d, (cx0, cy0, cx0 + 108, cy0 + 76), alpha=ca, fill=C.CARD, outline=C.RED_DARK, radius=10, width=2)
                C.text(d, (cx0 + 54, cy0 + 38), cname, 24, fill=C.PAPER, anchor="mm", alpha=ca)
            C.credit_bar(d, C.CREDIT_JMA)

        else:
            # --- Scene 3: JPCZ（水平約1000km）＋ 暖かい日本海と平野部の断面図 ---
            C.header(d, "なぜ12月の日本海側平野部はまだ積もりきらないのか", "日本海寒帯気団収束帯（JPCZ）と 12月下旬の暖かい日本海", accent=C.CYAN)

            # 左: 日本海JPCZ地図 + 動く収束帯バンド
            mx, my = 56, 166
            im.paste(map_jpcz, (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((mx, my, mx + v_jpcz.w, my + v_jpcz.h), outline=C.col_a(C.CYAN, 0.7), width=2)

            u_j = C.ramp(t, t_jpcz, 0.6)
            if u_j > 0.02:
                # 朝鮮半島北部付近(40.5, 129.5) → 若狭湾・北陸(36.3, 136.5) への収束帯
                p0 = v_jpcz.xy(40.6, 129.8)
                p1 = v_jpcz.xy(36.5, 136.6)
                x0, y0 = mx + float(p0[0]), my + float(p0[1])
                x1, y1 = mx + float(p1[0]), my + float(p1[1])
                # 動く雲の玉（収束帯）
                for k in range(14):
                    frac = ((k / 14.0) + (t - t_jpcz) * 0.12) % 1.0
                    cx = C.lerp(x0, x1, frac)
                    cy = C.lerp(y0, y1, frac) + math.sin(frac * 6.0) * 10
                    rad = 22 + 12 * math.sin(frac * math.pi)
                    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=C.col_a(C.CYAN, 0.42 * u_j))
                d.line([(x0, y0), (x1, y1)], fill=C.col_a(C.WHITE, 0.85 * u_j), width=4)
                C.card(d, (mx + 22, my + 22, mx + 468, my + 126), alpha=u_j, fill=C.CARD_DARK, outline=C.CYAN, radius=12)
                C.text(d, (mx + 42, my + 38), "JPCZ（日本海寒帯気団収束帯）", 24, fill=C.CYAN, alpha=u_j)
                C.text(d, (mx + 42, my + 78), "水平およそ 1,000 km の雪雲の帯", 22, fill=C.WHITE, alpha=u_j)

            # 右: 海沿い平野部 vs 内陸山地の断面図
            u_w = C.ramp(t, t_warm, 0.5)
            C.card(d, (932, 166, 1864, 846), alpha=max(0.25, u_w), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (968, 194), "12月下旬：海沿い平野部と内陸山地の断面", 28, fill=C.WHITE, alpha=max(0.3, u_w))

            # 海面（暖かい日本海）
            d.rectangle((968, 660, 1280, 792), fill=C.col_a(C.BLUE, 0.55))
            C.text(d, (1124, 712), "12月の日本海", 24, fill=C.WHITE, anchor="mm")
            C.text(d, (1124, 748), "まだ水温が高い", 22, fill=C.CORAL, anchor="mm", alpha=u_w)

            # 平野部（新潟・金沢など）
            d.polygon([(1280, 660), (1500, 646), (1500, 792), (1280, 792)], fill=C.col_a(C.CARD, 1.0))
            d.line([(1280, 660), (1500, 646)], fill=C.col_a(C.PALE, 0.9), width=3)
            C.text(d, (1390, 704), "海沿い平野部", 23, fill=C.WHITE, anchor="mm")
            C.text(d, (1390, 742), "氷点下に下がりきらず", 19, fill=C.CORAL, anchor="mm", alpha=u_w)
            C.text(d, (1390, 768), "雪が解けやすい", 19, fill=C.CORAL, anchor="mm", alpha=u_w)

            # 山地（内陸・豪雪地帯）
            d.polygon([(1500, 646), (1660, 412), (1828, 520), (1828, 792), (1500, 792)], fill=C.col_a(C.GRID, 1.0))
            # 山頂の雪キャップ
            d.polygon([(1590, 514), (1660, 412), (1735, 460), (1660, 496)], fill=C.col_a(C.WHITE, 0.95))
            C.text(d, (1680, 680), "山沿い・内陸", 24, fill=C.WHITE, anchor="mm")
            C.text(d, (1680, 718), "氷点下で一気に積雪", 20, fill=C.CYAN, anchor="mm", alpha=u_w)

            # 流れる雪雲＋落下する雪片アニメ
            for k in range(8):
                sx = 1040 + ((k * 95 + int(t * 60)) % 680)
                sy = 330 + int(16 * math.sin(k + t * 2.0))
                d.ellipse((sx - 34, sy - 18, sx + 34, sy + 18), fill=C.col_a(C.PALE, 0.35))
            for k in range(18):
                fx = 1290 + (k * 31) % 490
                fy = 360 + ((k * 47 + int(t * 110)) % 270)
                col_f = C.CORAL if (fx < 1495 and fy > 560) else C.WHITE
                d.ellipse((fx - 4, fy - 4, fx + 4, fy + 4), fill=C.col_a(col_f, 0.85 * u_w))

            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_JMA_DOC, C.CREDIT_MAP)

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch04.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
