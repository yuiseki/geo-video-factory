"""第5章: 雪国なのに、白くない街 — 北海道・東北太平洋側マップ、帯広パラドックス、小名浜0% vs 会津若松94cm。"""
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

    ch = C.Chapter(5)
    bg = C.dark_bg()

    # 北海道・北東北ズーム（定義B）
    v_north = C.MapView(860, 840, lon_min=138.2, lon_span=8.4, lat_max=45.6, lat0=42.0)
    map_north = C.build_map(v_north, "B", gsi_set="japan", snow_color=C.WHITE)

    # 東北ズーム（定義B）
    v_tohoku = C.MapView(760, 840, lon_min=138.2, lon_span=5.2, lat_max=41.5, lat0=38.8)
    map_tohoku = C.build_map(v_tohoku, "B", gsi_set="japan", snow_color=C.WHITE)

    t_h_sea = ch.at(2)
    t_h_pac = ch.at(4)
    t_obihiro = ch.at(5)
    t_ob_val = ch.at(6)
    t_ob_why = ch.at(7)
    t_tohoku = ch.at(8)
    t_lat = ch.at(9)
    t_onahama = ch.at(10)
    t_aizu = ch.at(11)
    t_aizu115 = ch.at(12)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")

        if t < t_obihiro:
            # --- Scene 1: 北海道 日本海側 vs 太平洋側 ---
            mx, my = 56, 152
            im.paste(map_north, (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((mx, my, mx + v_north.w, my + v_north.h), outline=C.col_a(C.WHITE, 0.5), width=2)

            C.header(d, "雪国なのに白くない？ 北海道の太平洋側", "同じ北海道でも、日本海側と太平洋側で大きく分かれる（定義B）", accent=C.CORAL)
            C.def_badge(d, "定義B：地面が白い", "25日の最深積雪 1cm以上", C.WHITE)

            def pin_n(name, val, ts, dx, dy, ar, col):
                a = C.ramp(t, ts, 0.35)
                if a <= 0.01:
                    return
                x, y = v_north.city_xy(name)
                x += mx
                y += my
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(0, 0, 0, int(220 * a)))
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=C.col_a(col, a))
                tx = x - abs(dx) if ar else x + dx
                C.text(d, (tx, y + dy), f"{name} {val}", 23, fill=col, anchor="rm" if ar else "lm", alpha=a, stroke=4)

            pin_n("留萌", "約100%", t_h_sea, -14, -10, True, C.CYAN)
            pin_n("旭川", "約100%", t_h_sea + 0.5, 14, -14, False, C.CYAN)
            pin_n("岩見沢", "約100%", t_h_sea + 1.0, -14, 14, True, C.CYAN)
            pin_n("倶知安", "約100%", t_h_sea + 1.6, -14, -8, True, C.CYAN)

            pin_n("苫小牧", "57%", t_h_pac, 14, 4, False, C.CORAL)
            pin_n("浦河", "43%", t_h_pac + 1.8, 14, 14, False, C.CORAL)
            pin_n("釧路", "60%", t_h_pac + 3.4, 14, -10, False, C.CORAL)

            # 右: 対比棒グラフ
            rx0, rx1 = 954, 1864
            C.card(d, (rx0, 152, rx1, 896), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 30, 180), "北海道 日本海側 vs 太平洋側（定義B 積雪確率）", 26, fill=C.WHITE)
            rows_h = [
                ("旭川（日本海側）", 100, C.CYAN),
                ("岩見沢（日本海側）", 100, C.CYAN),
                ("倶知安（日本海側）", 100, C.CYAN),
                ("留萌（日本海側）", 100, C.CYAN),
                ("釧路（太平洋側）", 60, C.CORAL),
                ("苫小牧（太平洋側）", 57, C.CORAL),
                ("浦河（太平洋側）", 43, C.CORAL),
            ]
            g1 = C.ease_out(C.clamp01((t - t_h_sea) / 1.0))
            g2 = C.ease_out(C.clamp01((t - t_h_pac) / 1.0))
            C.hbars(d, rx0 + 24, 244, rx1 - rx0 - 48, rows_h[:4], 100.0, row_h=74, size=26, grow=g1, label_w=270, val_w=120, sub_values=["ほぼ100%"] * 4)
            d.line([(rx0 + 30, 560), (rx1 - 30, 560)], fill=C.col_a(C.GRID, 0.9), width=2)
            C.hbars(d, rx0 + 24, 588, rx1 - rx0 - 48, rows_h[4:], 100.0, row_h=78, size=26, alpha=C.ramp(t, t_h_pac, 0.4), grow=g2, label_w=270, val_w=120)
            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_MAP)

        elif t < t_tohoku:
            # --- Scene 2: 帯広パラドックス（降らないのに白い） ---
            C.header(d, "十勝平野・帯広のパラドックス", "「当日は降らないのに、地面は白い」晴天の雪国", accent=C.CYAN)

            # 左: 青空と白い地面のビジュアルカード
            u_ob = C.ramp(t, t_obihiro, 0.45)
            C.card(d, (56, 166, 860, 884), alpha=u_ob, fill=C.CARD_DARK, outline=C.CYAN, width=2)
            # 晴れた冬の空（青）と白い雪原（白）のシンプルな模式図
            d.rounded_rectangle((96, 210, 820, 610), radius=14, fill=C.col_a(C.BLUE, 0.45 * u_ob))
            # 太陽（白＋薄青の光輪 — マスタード厳禁！）
            d.ellipse((650, 250, 750, 350), fill=C.col_a(C.PAPER, 0.92 * u_ob))
            d.ellipse((630, 230, 770, 370), outline=C.col_a(C.WHITE, 0.35 * u_ob), width=4)
            # 白い十勝平野の雪原
            d.rounded_rectangle((96, 510, 820, 626), radius=12, fill=C.col_a(C.WHITE, 0.95 * u_ob))
            C.text(d, (458, 568), "前に降った雪が厳しい冷え込みで解けずに残る", 24, fill=C.DARK, anchor="mm", alpha=C.ramp(t, t_ob_why, 0.4))
            C.text(d, (458, 690), "晴れた青空 × 白い地面", 44, fill=C.WHITE, anchor="mm", kind="serif_b", alpha=C.ramp(t, t_ob_why, 0.4))
            C.text(d, (458, 760), "帯広（北海道・十勝平野）", 28, fill=C.CYAN, anchor="mm", alpha=u_ob)
            C.text(d, (458, 816), "当日に雪が降るとは限らないのに、9割の年で地面が白い", 22, fill=C.PALE, anchor="mm", alpha=C.ramp(t, t_ob_why, 0.4))

            # 右: 帯広の3定義バー比較
            u_v = C.ramp(t, t_ob_val, 0.45)
            C.card(d, (900, 166, 1864, 884), alpha=u_v, fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (938, 200), "帯広の3定義比較（1991–2020年）", 30, fill=C.WHITE, alpha=u_v)
            rows_ob = [
                ("定義B（25日 地面が白い）", 90, C.WHITE),
                ("定義A（24・25日に降雪）", 63, C.CYAN),
                ("定義C（イブの夜に降雪）", 33, C.BLUE),
            ]
            g_ob = C.ease_out(C.clamp01((t - t_ob_val) / 1.2))
            C.hbars(d, 932, 290, 896, rows_ob, 100.0, row_h=120, size=27, alpha=u_v, grow=g_ob, label_w=340, val_w=120)
            C.card(d, (938, 690, 1824, 842), alpha=C.ramp(t, t_ob_why, 0.4), fill=C.CARD, outline=C.CYAN)
            C.text(d, (968, 720), "「地面が白い(90%)」が「当日降る(63%)」を 27ポイント上回る", 25, fill=C.CYAN, alpha=C.ramp(t, t_ob_why, 0.4))
            C.text(d, (968, 772), "北海道太平洋側特有の、乾いた厳寒が生む現象", 23, fill=C.PALE, alpha=C.ramp(t, t_ob_why, 0.4))
            C.credit_bar(d, C.CREDIT_JMA)

        else:
            # --- Scene 3: 東北の同緯度対比 ＋ 福島県 小名浜0% vs 会津若松94cm ---
            mx, my = 56, 152
            im.paste(map_tohoku, (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((mx, my, mx + v_tohoku.w, my + v_tohoku.h), outline=C.col_a(C.WHITE, 0.5), width=2)

            C.header(d, "脊梁山脈が分ける東北・福島の別世界", "同緯度の東西対比 と 2010年12月25日・会津若松の記録的大雪", accent=C.RED)

            def pin_t(name, val, ts, dx, dy, ar, col):
                a = C.ramp(t, ts, 0.35)
                if a <= 0.01:
                    return
                x, y = v_tohoku.city_xy(name)
                x += mx
                y += my
                d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(0, 0, 0, int(220 * a)))
                d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=C.col_a(col, a))
                tx = x - abs(dx) if ar else x + dx
                C.text(d, (tx, y + dy), f"{name} {val}", 21, fill=col, anchor="rm" if ar else "lm", alpha=a, stroke=4)

            pin_t("秋田", "50%", t_lat, -14, -8, True, C.WHITE)
            pin_t("山形", "50%", t_lat + 0.5, -14, 0, True, C.WHITE)
            pin_t("酒田", "40%", t_lat + 1.2, -14, 10, True, C.CYAN)
            pin_t("宮古", "28%", t_lat + 3.0, 14, -8, False, C.CORAL)
            pin_t("石巻", "20%", t_lat + 4.2, 14, -4, False, C.CORAL)
            pin_t("仙台", "20%", t_lat + 4.8, 14, 16, False, C.CORAL)
            pin_t("大船渡", "17%", t_lat + 5.6, 14, 10, False, C.CORAL)
            pin_t("小名浜", "B 0%", t_onahama, 14, 4, False, C.RED)
            pin_t("会津若松", "94cm!", t_aizu, -14, 6, True, C.CYAN)

            # 右上: 同緯度比較バー
            rx0, rx1 = 852, 1864
            C.card(d, (rx0, 152, rx1, 520), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 28, 174), "東北 日本海側 vs 太平洋側（定義B 積雪確率）", 26, fill=C.WHITE)
            rows_t = [
                ("秋田・山形（日本海側）", 50, C.WHITE),
                ("酒田（日本海側）", 40, C.CYAN),
                ("宮古（太平洋側）", 28, C.CORAL),
                ("石巻・仙台（太平洋側）", 20, C.CORAL),
                ("大船渡（太平洋側）", 17, C.CORAL),
                ("小名浜（福島・海沿い）", 0, C.RED),
            ]
            gt = C.ease_out(C.clamp01((t - t_lat) / 1.5))
            C.hbars(
                d, rx0 + 22, 222, rx1 - rx0 - 44, rows_t, 60.0,
                row_h=46, size=23, grow=gt, label_w=290, val_w=175,
                sub_values=["50%", "40%", "28%", "20%", "17%", "0%（降雪Aも6%）"],
            )

            # 右下: 同じ福島県の極端対比（小名浜 0% vs 会津若松 2010.12.25 1日94cm / 26日115cm）
            u_az = C.ramp(t, t_aizu, 0.45)
            C.card(d, (rx0, 544, rx1, 902), alpha=u_az, fill=C.CARD, outline=C.CYAN, width=3)
            C.text(d, (rx0 + 28, 568), "同じ福島県の極端対比：2010年12月25日 会津若松", 26, fill=C.CYAN, alpha=u_az)

            # アニメーション積雪柱（0 -> 94cm -> 115cm）
            u_94 = C.ease_out(C.clamp01((t - t_aizu) / 1.4))
            u_115 = C.ease_out(C.clamp01((t - t_aizu115) / 1.0))
            by1 = 856
            # 小名浜 0cm
            C.text(d, (rx0 + 130, by1 - 24), "0%", 40, fill=C.RED, anchor="mb", kind="serif_b", alpha=u_az)
            C.text(d, (rx0 + 130, by1 + 4), "小名浜（海沿い）", 22, fill=C.PALE, anchor="mt", alpha=u_az)
            # 会津若松 1日降雪 94cm
            h94 = int(146 * u_94)
            d.rounded_rectangle((rx0 + 310, by1 - h94, rx0 + 440, by1), radius=8, fill=C.col_a(C.CYAN, u_az))
            C.text(d, (rx0 + 375, by1 - h94 - 14), f"{int(round(94 * u_94))} cm", 34, fill=C.CYAN, anchor="mb", kind="serif_b", alpha=u_az)
            C.text(d, (rx0 + 375, by1 + 4), "25日 1日降雪", 22, fill=C.PALE, anchor="mt", alpha=u_az)
            # 翌26日 最深積雪 115cm
            h115 = int(178 * u_115)
            d.rounded_rectangle((rx0 + 540, by1 - h115, rx0 + 670, by1), radius=8, fill=C.col_a(C.WHITE, u_az))
            if u_115 > 0.05:
                C.text(d, (rx0 + 605, by1 - h115 - 14), f"{int(round(115 * u_115))} cm", 34, fill=C.WHITE, anchor="mb", kind="serif_b", alpha=u_az)
            C.text(d, (rx0 + 605, by1 + 4), "翌26日 最深積雪", 22, fill=C.PALE, anchor="mt", alpha=u_az)

            # 右端に 1位タイバッジ
            u_rank = C.ramp(t, t_aizu115 + 1.5, 0.4)
            C.card(d, (rx0 + 724, 650, rx1 - 28, 842), alpha=u_rank, fill=C.CARD_DARK, outline=C.RED, width=2)
            C.text(d, (rx0 + 854, 694), "観測史上", 24, fill=C.PALE, anchor="mm", alpha=u_rank)
            C.text(d, (rx0 + 854, 748), "1位タイ", 44, fill=C.RED, anchor="mm", kind="serif_b", alpha=u_rank)
            C.text(d, (rx0 + 854, 804), "金山・猪苗代・西会津も1位", 17, fill=C.PALE, anchor="mm", alpha=u_rank)

            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_FUKUSHIMA, C.CREDIT_MAP)

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch05.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
