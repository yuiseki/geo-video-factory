"""第3章: 「雪が降った」で見る47都市の地図 — 定義A日本地図 + 47県庁所在地ランキング & 65年ゼロ回比較。"""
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
    args = ap.parse_args()

    ch = C.Chapter(3)
    bg = C.dark_bg()

    # 左半分の実測定義A日本地図（900x880）
    v_map = C.MapView(840, 860, lon_min=127.6, lon_span=18.8, lat_max=45.9, lat0=36.0)
    map_a = C.build_map(v_map, "A", gsi_set="japan", snow_color=C.CYAN, snow_boost=1.08)

    top10 = [
        ("札幌", 97, C.CYAN),
        ("青森", 97, C.CYAN),
        ("秋田", 90, C.CYAN),
        ("盛岡", 80, C.CYAN),
        ("長野", 80, C.CYAN),
        ("山形", 77, C.CYAN),
        ("新潟", 67, C.ICE),
        ("福島", 60, C.ICE),
        ("仙台", 53, C.ICE),
        ("金沢", 53, C.ICE),
    ]
    bottom = [
        ("東京", 3, C.CORAL),
        ("横浜", 3, C.CORAL),
        ("静岡", 3, C.CORAL),
        ("高知", 3, C.CORAL),
        ("千葉 ※", 0, C.RED),
        ("宮崎", 0, C.RED),
        ("那覇", 0, C.RED),
    ]

    t_top = ch.at(3)
    t_mid = ch.at(4)
    t_ten = ch.at(5)
    t_low = ch.at(6)
    t_zero3 = ch.at(7)
    t_65y = ch.at(8)
    t_uk65 = ch.at(10)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        # 左に実測定義A地図を配置
        mx, my = 48, 150
        im.paste(map_a, (mx, my))
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((mx, my, mx + v_map.w, my + v_map.h), outline=C.col_a(C.CYAN, 0.55), width=2)

        C.header(d, "定義A「雪が降った」47県庁所在地ランキング", "平年期間 1991–2020年（30年間）※埼玉は熊谷、滋賀は彦根で代表", accent=C.CYAN)
        C.def_badge(d, "定義A：雪が降った", "24・25日 降雪1cm以上 / 概況に雪", C.CYAN)

        # 地図上のピン（セリフ同期）
        map_pins_top = [
            ("札幌", "97%", t_top, 14, -12, False, C.CYAN),
            ("青森", "97%", t_top + 0.6, 14, -14, False, C.CYAN),
            ("秋田", "90%", t_mid, -14, -8, True, C.CYAN),
            ("盛岡", "80%", t_mid + 1.2, 14, 0, False, C.CYAN),
            ("長野", "80%", t_mid + 2.0, -14, -14, True, C.CYAN),
            ("新潟", "67%", t_ten, -14, -10, True, C.ICE),
            ("仙台", "53%", t_ten + 2.2, 14, 6, False, C.ICE),
            ("金沢", "53%", t_ten + 3.0, -14, 12, True, C.ICE),
        ]
        map_pins_low = [
            ("東京", "3%", t_low, 14, 0, False, C.CORAL),
            ("静岡", "3%", t_low + 1.4, 14, 16, False, C.CORAL),
            ("高知", "3%", t_low + 2.2, 12, 14, False, C.CORAL),
            ("宮崎", "0%", t_zero3 + 1.2, 14, 10, False, C.RED),
        ]

        # 地図オフセット付きピン描画
        def draw_map_pin(name, val, ts, dx, dy, ar, col, dim=1.0):
            a = C.ramp(t, ts, 0.35) * dim
            if a <= 0.01:
                return
            x, y = v_map.city_xy(name)
            x += mx
            y += my
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(0, 0, 0, int(210 * a)))
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=C.col_a(col, a))
            tx = x - abs(dx) if ar else x + dx
            C.text(d, (tx, y + dy), f"{name} {val}", 22, fill=col, anchor="rm" if ar else "lm", alpha=a, stroke=4)

        dim_top = 0.35 if t >= t_low else 1.0
        for p in map_pins_top:
            draw_map_pin(*p, dim=dim_top)
        if t >= t_low - 0.1:
            for p in map_pins_low:
                draw_map_pin(*p, dim=1.0)

        # 地図左下に確率凡例
        C.card(d, (mx + 18, my + v_map.h - 86, mx + 360, my + v_map.h - 18), fill=C.CARD_DARK, outline=C.GRID, radius=10)
        C.text(d, (mx + 34, my + v_map.h - 72), "定義A 確率（1kmメッシュ）", 18, fill=C.PALE)
        for k in range(28):
            frac = k / 27.0
            c_bar = (
                int(C.lerp(C.DARK[0], C.CYAN[0], frac)),
                int(C.lerp(C.DARK[1], C.CYAN[1], frac)),
                int(C.lerp(C.DARK[2], C.CYAN[2], frac)),
            )
            d.rectangle((mx + 34 + k * 9, my + v_map.h - 44, mx + 44 + k * 9, my + v_map.h - 30), fill=c_bar)
        C.text(d, (mx + 294, my + v_map.h - 38), "0% → 100%", 16, fill=C.CYAN, anchor="lm")

        # 右パネル: 前半＝上位10都市、後半＝下位＆65年ゼロ回比較
        rx0, rx1 = 924, 1864
        if t < t_low:
            C.card(d, (rx0, 150, rx1, 906), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 30, 174), "50%以上の県庁所在地：全10都市（1991–2020年）", 27, fill=C.WHITE)
            # 50%基準線
            bar_x0 = rx0 + 180
            bar_max = (rx1 - rx0 - 30) - 180 - 105
            x50 = bar_x0 + bar_max * 0.5
            d.line([(x50, 224), (x50, 862)], fill=C.col_a(C.CORAL, 0.65), width=2)
            C.text(d, (x50, 872), "50%ライン", 19, fill=C.CORAL, anchor="mt")

            # 段階的に成長
            row_starts = [t_top, t_top + 0.4, t_mid, t_mid + 0.9, t_mid + 1.4, t_mid + 2.4, t_ten, t_ten + 1.0, t_ten + 2.0, t_ten + 2.5]
            for k, (city, val, col) in enumerate(top10):
                yy = 232 + k * 62
                g = C.ease_out(C.clamp01((t - row_starts[k]) / 0.55))
                a = max(0.18, C.ramp(t, row_starts[k], 0.35))
                C.text(d, (rx0 + 162, yy + 30), city, 28, fill=C.WHITE, anchor="rm", alpha=a)
                d.rounded_rectangle((bar_x0, yy + 10, bar_x0 + bar_max, yy + 50), radius=6, fill=C.col_a(C.BAR_BG, 0.8))
                bw = max(4.0, bar_max * (val / 100.0) * g)
                d.rounded_rectangle((bar_x0, yy + 10, bar_x0 + bw, yy + 50), radius=6, fill=C.col_a(col, a))
                C.text(d, (bar_x0 + bw + 14, yy + 30), f"{val}%", 28, fill=col, anchor="lm", alpha=a)
        else:
            # 後半: 下位都市 + 65年ゼロ回比較
            u_l = C.ramp(t, t_low, 0.45)
            C.card(d, (rx0, 150, rx1, 560), alpha=u_l, fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 30, 174), "定義A 下位の県庁所在地（1991–2020年・30年間）", 26, fill=C.WHITE, alpha=u_l)
            g_l = C.ease_out(C.clamp01((t - t_low) / 0.8))
            C.hbars(
                d, rx0 + 26, 224, rx1 - rx0 - 52, bottom, 100.0,
                row_h=44, size=24, alpha=u_l, grow=g_l, label_w=140, val_w=240,
                sub_values=[
                    "3%（30年で1回）", "3%（30年で1回）", "3%（30年で1回）", "3%（30年で1回）",
                    "0%（概況欠測年あり）", "0%（ゼロ回）", "0%（ゼロ回）",
                ],
            )

            # 下段: 65年間でゼロ回の比較カード
            u_65 = C.ramp(t, t_65y, 0.5)
            C.card(d, (rx0, 586, rx0 + 454, 906), alpha=u_65, fill=C.CARD, outline=C.CYAN, width=3)
            C.text(d, (rx0 + 28, 610), "定義A（65年間：1961–2025）", 23, fill=C.CYAN, alpha=u_65)
            C.text(d, (rx0 + 28, 650), "ゼロ回は わずか", 26, fill=C.PALE, alpha=u_65)
            C.text(d, (rx0 + 28, 692), "3 都市だけ", 60, fill=C.WHITE, kind="serif_b", alpha=u_65)
            C.text(d, (rx0 + 28, 792), "千葉（※）・宮崎・那覇", 26, fill=C.CORAL, alpha=u_65)
            C.text(d, (rx0 + 28, 842), "全国の大半で一度は降雪観測", 20, fill=C.PALE, alpha=u_65)

            u_uk = C.ramp(t, t_uk65, 0.5)
            C.card(d, (rx0 + 480, 586, rx1, 906), alpha=u_uk, fill=C.CARD, outline=C.GREEN, width=3)
            C.text(d, (rx0 + 508, 610), "参考 UK式（65年間）", 23, fill=C.GREEN, alpha=u_uk)
            C.text(d, (rx0 + 508, 650), "ゼロ回は", 26, fill=C.PALE, alpha=u_uk)
            C.text(d, (rx0 + 508, 692), "4 都市だけ", 60, fill=C.WHITE, kind="serif_b", alpha=u_uk)
            C.text(d, (rx0 + 508, 792), "熊谷・千葉・宮崎・那覇", 25, fill=C.GREEN, alpha=u_uk)
            C.text(d, (rx0 + 508, 842), "「降った」だけなら珍しくない", 20, fill=C.PALE, alpha=u_uk)

        C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_MAP)
        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch03.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
