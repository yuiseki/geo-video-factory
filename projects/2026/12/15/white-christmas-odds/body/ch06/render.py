"""第6章: 南なのに、東京より5倍降る街 — 西日本緯度逆転マップ、59年約5倍・12月雪日数10倍、北西季節風経路、降るが積もらない対比。"""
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

    ch = C.Chapter(6)
    bg = C.dark_bg()

    # 西日本〜関東ズーム（GSI z7 + 定義A）
    v_west = C.MapView(880, 740, lon_min=128.4, lon_span=13.2, lat_max=38.6, lat0=34.8)
    map_west = C.build_map(v_west, "A", gsi_set="west", snow_color=C.CYAN, snow_boost=1.18)

    t_30y = ch.at(2)
    t_65y = ch.at(3)
    t_5x = ch.at(4)
    t_scene2 = ch.at(5)
    t_10x = ch.at(6)
    t_2025 = ch.at(7)
    t_scene3 = ch.at(8)
    t_wind = ch.at(9)
    t_alps = ch.at(10)
    t_tsushima = ch.at(11)
    t_catch = ch.at(12)
    t_b0 = ch.at(13)
    t_1917 = ch.at(14)
    t_summary = ch.at(15)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")

        if t < t_scene2:
            # --- Scene 1: 緯度逆転マップ ＋ 30年・59年定義A比較（約5倍） ---
            mx, my = 48, 162
            im.paste(map_west, (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((mx, my, mx + v_west.w, my + v_west.h), outline=C.col_a(C.RED, 0.6), width=2)

            C.header(d, "北の東京より 南の福岡・広島のほうが降る", "定義A「雪が降った」確率で起きる緯度逆転", accent=C.RED)
            C.def_badge(d, "定義A：雪が降った", "24・25日 降雪1cm以上 / 概況に雪", C.CYAN)

            # 北緯35.7° 東京ライン と 北緯33.6° 福岡ライン
            y_tyo = my + float(v_west.xy(35.689, 139.692)[1])
            y_fuk = my + float(v_west.xy(33.590, 130.402)[1])
            for xx in range(mx + 12, mx + v_west.w - 12, 22):
                d.line([(xx, y_tyo), (min(xx + 12, mx + v_west.w - 12), y_tyo)], fill=C.col_a(C.PALE, 0.55), width=2)
                d.line([(xx, y_fuk), (min(xx + 12, mx + v_west.w - 12), y_fuk)], fill=C.col_a(C.RED, 0.8), width=2)
            C.text(d, (mx + 18, y_tyo - 14), "北緯 35.7°（東京ライン）", 20, fill=C.PALE, anchor="lb", stroke=3)
            C.text(d, (mx + v_west.w - 14, y_fuk + 14), "北緯 33.6°（福岡ライン）", 20, fill=C.RED, anchor="rt", stroke=3)

            def wpin(name, val, ts, dx, dy, ar, col):
                a = C.ramp(t, ts, 0.35)
                if a <= 0.01:
                    return
                x, y = v_west.city_xy(name)
                x += mx
                y += my
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(0, 0, 0, int(220 * a)))
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=C.col_a(col, a))
                tx = x - abs(dx) if ar else x + dx
                C.text(d, (tx, y + dy), f"{name} {val}", 23, fill=col, anchor="rm" if ar else "lm", alpha=a, stroke=4)

            wpin("東京", "3%", ch.at(1), -14, -14, True, C.PALE)
            wpin("広島", "30%", t_30y + 4.5, 0, -26, False, C.RED)
            wpin("福岡", "20%", t_30y + 7.5, -14, -12, True, C.RED)
            wpin("下関", "23%", t_30y + 6.0, -14, -22, True, C.CORAL)
            wpin("長崎", "17%", t_30y + 9.5, -14, 16, True, C.CORAL)
            wpin("熊本", "17%", t_30y + 10.2, 14, 14, False, C.CORAL)

            # 右パネル: 上段 30年定義A、下段 59年定義A（約5倍）
            rx0, rx1 = 958, 1864
            C.card(d, (rx0, 162, rx1, 566), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 28, 186), "定義A 確率比較（1991–2020年・30年間）", 26, fill=C.WHITE)
            rows_30 = [
                ("広島", 30, C.RED),
                ("下関", 23, C.CORAL),
                ("福岡・佐賀", 20, C.RED),
                ("長崎・熊本", 17, C.CORAL),
                ("東京・横浜・静岡・高知", 3, C.MUTED),
            ]
            C.hbars(d, rx0 + 24, 240, rx1 - rx0 - 48, rows_30, 35.0, row_h=60, size=24, grow=C.ease_out(C.clamp01((t - t_30y) / 1.5)), label_w=275, val_w=95)

            u65 = C.ramp(t, t_65y, 0.45)
            C.card(d, (rx0, 592, rx1, 902), alpha=u65, fill=C.CARD, outline=C.RED, width=3)
            C.text(d, (rx0 + 28, 616), "59年間（1967–2025年）の定義Aで比べると", 26, fill=C.WHITE, alpha=u65)
            rows_65 = [
                ("広島（59年）", 29, C.RED),
                ("福岡（59年）", 27, C.RED),
                ("東京（59年）", 5, C.MUTED),
            ]
            C.hbars(d, rx0 + 24, 674, rx1 - rx0 - 250, rows_65, 35.0, row_h=68, size=26, alpha=u65, grow=C.ease_out(C.clamp01((t - t_65y) / 1.2)), label_w=190, val_w=90)

            u5x = C.ramp(t, t_5x, 0.45)
            C.card(d, (rx1 - 224, 678, rx1 - 24, 868), alpha=u5x, fill=C.RED, outline=C.WHITE, radius=14, width=2)
            C.text(d, (rx1 - 124, 722), "東京の", 24, fill=C.WHITE, anchor="mm", alpha=u5x)
            C.text(d, (rx1 - 124, 782), "約 5 倍", 50, fill=C.WHITE, anchor="mm", kind="serif_b", alpha=u5x)
            C.text(d, (rx1 - 124, 836), "雪が降る", 23, fill=C.PAPER, anchor="mm", alpha=u5x)
            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_MAP)

        elif t < t_scene3:
            # --- Scene 2: 12月全体の雪日数平年値（福岡 6.1日 vs 東京 0.6日 = 10倍！） ---
            C.header(d, "12月の雪日数平年値では「ちょうど10倍」", "気象庁 1991–2020年 平年値（12月1か月間に雪が観測される平均日数）", accent=C.CYAN)

            C.card(d, (56, 166, 1260, 888), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (92, 198), "主要6都市の「12月の雪日数」平年値", 30, fill=C.WHITE)
            rows_dec = [
                ("札幌（参考）", 27.9, C.CYAN),
                ("新潟（参考）", 19.5, C.ICE),
                ("仙台（参考）", 17.6, C.ICE),
                ("福岡", 6.1, C.RED),
                ("大阪", 1.8, C.PALE),
                ("東京", 0.6, C.MUTED),
            ]
            g_d = C.ease_out(C.clamp01((t - t_scene2) / 1.4))
            C.hbars(
                d, 86, 268, 1136, rows_dec, 30.0,
                row_h=94, size=30, fmt="{:.1f} 日", grow=g_d, label_w=230, val_w=160,
            )

            # 右: 10倍インパクトカード + 2025年直近実績
            u10 = C.ramp(t, t_10x + 2.5, 0.45)
            C.card(d, (1300, 166, 1864, 578), alpha=max(0.25, u10), fill=C.CARD, outline=C.RED, width=3)
            C.text(d, (1582, 224), "福岡 6.1日  ÷  東京 0.6日", 28, fill=C.PALE, anchor="mm", alpha=max(0.3, u10))
            C.text(d, (1582, 344), "10 倍", 112, fill=C.RED, anchor="mm", kind="serif_b", alpha=u10)
            C.text(d, (1582, 464), "南の九州・福岡は 12月に", 26, fill=C.WHITE, anchor="mm", alpha=u10)
            C.text(d, (1582, 508), "5日に1回のペースで雪が舞う", 26, fill=C.CORAL, anchor="mm", alpha=u10)

            u25 = C.ramp(t, t_2025, 0.45)
            C.card(d, (1300, 610, 1864, 888), alpha=u25, fill=C.CARD_DARK, outline=C.CYAN, width=2)
            C.text(d, (1340, 646), "福岡の直近の定義A（降雪）", 25, fill=C.CYAN, alpha=u25)
            C.text(d, (1340, 704), "2025年", 66, fill=C.WHITE, kind="serif_b", alpha=u25)
            C.text(d, (1340, 804), "つい最近のクリスマスにも雪を観測", 24, fill=C.PALE, alpha=u25)
            C.credit_bar(d, C.CREDIT_JMA)

        else:
            # --- Scene 3: 北西季節風の通り道（山脈ブロック vs 対馬海峡）＋「降るが積もらない」 ---
            mx, my = 48, 160
            im.paste(map_west, (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((mx, my, mx + v_west.w, my + v_west.h), outline=C.col_a(C.CYAN, 0.6), width=2)

            C.header(d, "北西の季節風と「降るけれど積もらない」西日本", "日本アルプスの壁 vs 対馬海峡からの直通ルート", accent=C.CYAN)

            # 動く北西季節風矢印（対馬海峡→福岡・広島 / 日本海→日本アルプスで停止）
            u_w = C.ramp(t, t_wind, 0.5)
            if u_w > 0.02:
                # 福岡へ直通するルート（3本の流れる線）
                for idx, (lat0, lon0, lat1, lon1) in enumerate([
                    (36.8, 128.8, 33.7, 130.5),
                    (37.4, 129.6, 34.4, 132.4),
                    (37.8, 130.8, 35.1, 133.4),
                ]):
                    x0, y0 = v_west.xy(lat0, lon0)
                    x1, y1 = v_west.xy(lat1, lon1)
                    x0, y0, x1, y1 = mx + float(x0), my + float(y0), mx + float(x1), my + float(y1)
                    d.line([(x0, y0), (x1, y1)], fill=C.col_a(C.CYAN, 0.5 * u_w), width=5)
                    # 流れるパルス点
                    frac = ((t - t_wind) * 0.55 + idx * 0.31) % 1.0
                    px = C.lerp(x0, x1, frac)
                    py = C.lerp(y0, y1, frac)
                    d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=C.col_a(C.WHITE, 0.95 * u_w))

                # 関東手前の山脈（日本アルプス・三国山脈）の壁
                u_al = C.ramp(t, t_alps, 0.45)
                if u_al > 0.02:
                    alps_pts = [
                        v_west.xy(37.2, 138.8),
                        v_west.xy(36.6, 137.8),
                        v_west.xy(35.8, 137.6),
                    ]
                    apts = [(mx + float(x), my + float(y)) for x, y in alps_pts]
                    d.line(apts, fill=C.col_a(C.CORAL, 0.95 * u_al), width=14)
                    # 跳ね返される雪雲矢印
                    ax0, ay0 = v_west.xy(38.2, 136.5)
                    ax1, ay1 = v_west.xy(36.7, 137.8)
                    d.line([(mx + float(ax0), my + float(ay0)), (mx + float(ax1), my + float(ay1))], fill=C.col_a(C.CYAN, 0.75 * u_al), width=6)
                    C.text(d, (apts[1][0] - 18, apts[1][1] + 24), "2,000〜3,000m級の壁", 21, fill=C.CORAL, anchor="rm", alpha=u_al, stroke=4)

                u_ts = C.ramp(t, t_tsushima, 0.45)
                if u_ts > 0.02:
                    tx, ty = v_west.xy(34.6, 129.6)
                    C.text(d, (mx + float(tx) + 12, my + float(ty) - 20), "対馬海峡から雪雲が直通", 22, fill=C.CYAN, alpha=u_ts, stroke=4)

            # 右側パネル: 仕組み説明 + 福岡B=0% + 2分類まとめ
            rx0, rx1 = 964, 1864
            u_b0 = C.ramp(t, t_b0, 0.45)
            C.card(d, (rx0, 160, rx1, 488), alpha=max(0.25, C.ramp(t, t_catch, 0.45)), fill=C.CARD_DARK, outline=C.CORAL, width=2)
            C.text(d, (rx0 + 30, 188), "ただし、西日本の雪には決定的な特徴がある", 26, fill=C.CORAL, alpha=C.ramp(t, t_catch, 0.4))
            C.text(d, (rx0 + 30, 242), "福岡 定義B（25日に積雪）：", 28, fill=C.PALE, alpha=u_b0)
            C.text(d, (rx0 + 430, 224), "0 %", 64, fill=C.RED, kind="serif_b", alpha=u_b0)
            C.text(d, (rx0 + 30, 326), "・1991年以降の30年間で積雪ゼロ", 24, fill=C.WHITE, alpha=u_b0)
            C.text(d, (rx0 + 30, 372), "・1916年以降、25日の積雪は 1917年の1回のみ", 24, fill=C.PALE, alpha=C.ramp(t, t_1917, 0.4))
            C.text(d, (rx0 + 30, 418), "・24・25日合計でも 4回（1917, 1926, 1973, 1975）", 23, fill=C.PALE, alpha=C.ramp(t, t_1917 + 3.0, 0.4))

            # 下段: 2枚の対比カード
            u_sum = C.ramp(t, t_summary, 0.45)
            C.card(d, (rx0, 520, rx0 + 436, 900), alpha=u_sum, fill=C.CARD, outline=C.CYAN, width=3)
            C.text(d, (rx0 + 28, 550), "西日本の日本海側寄り", 24, fill=C.CYAN, alpha=u_sum)
            C.text(d, (rx0 + 28, 594), "福岡・広島など", 28, fill=C.WHITE, alpha=u_sum)
            C.text(d, (rx0 + 28, 672), "降るけれど", 42, fill=C.CYAN, kind="serif_b", alpha=u_sum)
            C.text(d, (rx0 + 28, 732), "積もらない", 42, fill=C.CORAL, kind="serif_b", alpha=u_sum)
            C.text(d, (rx0 + 28, 822), "A 20〜30%  /  B 0〜3%", 23, fill=C.PALE, alpha=u_sum)

            C.card(d, (rx0 + 464, 520, rx1, 900), alpha=u_sum, fill=C.CARD, outline=C.RED, width=3)
            C.text(d, (rx0 + 492, 550), "関東〜東海の太平洋側", 24, fill=C.CORAL, alpha=u_sum)
            C.text(d, (rx0 + 492, 594), "東京・横浜・静岡", 28, fill=C.WHITE, alpha=u_sum)
            C.text(d, (rx0 + 492, 672), "降らないし", 42, fill=C.RED, kind="serif_b", alpha=u_sum)
            C.text(d, (rx0 + 492, 732), "積もらない", 42, fill=C.RED, kind="serif_b", alpha=u_sum)
            C.text(d, (rx0 + 492, 822), "A 3%  /  B 0%", 23, fill=C.PALE, alpha=u_sum)

            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_MAP)

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch06.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
