"""第8章: 人口1億2,614万人に重ねると見える「6割の壁」 — 1kmメッシュ人口地図、937万人内訳、61.7%解禁＆100マスグリッド。"""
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

    ch = C.Chapter(8)
    bg = C.dark_bg()

    # 実測定義B + 太平洋ベルト人口クラスター強調マップ
    v_map = C.MapView(820, 850, lon_min=127.6, lon_span=18.8, lat_max=45.9, lat0=36.0)
    map_pop = C.build_map(v_map, "B", gsi_set="japan", snow_color=C.WHITE, urban_glow=True)

    t_mesh = ch.at(1)
    t_937 = ch.at(2)
    t_74 = ch.at(3)
    t_break = ch.at(4)
    t_scene2 = ch.at(5)
    t_617 = ch.at(6)
    t_60pct = ch.at(7)
    t_defA = ch.at(8)
    t_caveat = ch.at(9)
    t_belt = ch.at(10)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")

        if t < t_scene2:
            # --- Scene 1: 1kmメッシュ地図 ＋ 定義B 50%以上（937万人・7.4%）内訳 ---
            mx, my = 48, 152
            im.paste(map_pop, (mx, my))
            d = ImageDraw.Draw(im, "RGBA")
            d.rectangle((mx, my, mx + v_map.w, my + v_map.h), outline=C.col_a(C.PINK, 0.6), width=2)

            C.header(d, "人口1億2,614万人に重ねたホワイトクリスマス", "令和2年国勢調査 1kmメッシュ × 最寄り気象庁153地点（山頂除く）", accent=C.PINK)
            C.def_badge(d, "定義B × 人口分布", "1991–2020年 積雪確率 × 1kmメッシュ", C.PINK)

            # 地図左上レジェンド（字幕と干渉しない位置）
            C.card(d, (mx + 18, my + 16, mx + 410, my + 100), fill=C.CARD_DARK, outline=C.GRID, radius=10)
            d.ellipse((mx + 34, my + 32, mx + 52, my + 50), fill=C.WHITE)
            C.text(d, (mx + 64, my + 41), "積雪確率が高い地域（白）", 19, fill=C.WHITE, anchor="lm")
            d.ellipse((mx + 34, my + 68, mx + 52, my + 86), fill=C.PINK)
            C.text(d, (mx + 64, my + 77), "積雪ゼロ地帯の大都市人口（赤桃）", 19, fill=C.PINK, anchor="lm")

            # 右パネル: 937万人（7.4%）カード + 都市別内訳バー
            rx0, rx1 = 906, 1864
            u9 = C.ramp(t, t_937, 0.45)
            C.card(d, (rx0, 152, rx1, 356), alpha=max(0.25, u9), fill=C.CARD, outline=C.WHITE, width=3)
            C.text(d, (rx0 + 30, 174), "定義B（地面が白い）確率 50%以上の地域に住む人", 26, fill=C.PALE, alpha=max(0.3, u9))
            C.text(d, (rx0 + 30, 224), "およそ 937万人", 64, fill=C.WHITE, kind="serif_b", alpha=u9)
            u74 = C.ramp(t, t_74, 0.45)
            C.card(d, (rx1 - 280, 218, rx1 - 28, 326), alpha=u74, fill=C.CARD_DARK, outline=C.CYAN, radius=12, width=2)
            C.text(d, (rx1 - 154, 248), "総人口のわずか", 20, fill=C.PALE, anchor="mm", alpha=u74)
            C.text(d, (rx1 - 154, 292), "7.4 %", 46, fill=C.CYAN, anchor="mm", kind="serif_b", alpha=u74)

            u_b = C.ramp(t, t_break, 0.45)
            C.card(d, (rx0, 382, rx1, 902), alpha=u_b, fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 30, 408), "定義B 50%以上エリアの主な人口内訳", 26, fill=C.WHITE, alpha=u_b)
            rows_p = [
                ("札幌周辺", 226, C.CYAN),
                ("青森周辺", 77, C.WHITE),
                ("盛岡周辺", 70, C.WHITE),
                ("秋田周辺", 67, C.WHITE),
                ("山形周辺", 63, C.WHITE),
                ("上越・高田周辺", 56, C.ICE),
                ("旭川周辺", 50, C.ICE),
            ]
            gp = C.ease_out(C.clamp01((t - t_break) / 2.2))
            C.hbars(d, rx0 + 24, 464, rx1 - rx0 - 48, rows_p, 250.0, row_h=60, size=26, fmt="{:.0f}万人", alpha=u_b, grow=gp, label_w=230, val_w=135)
            C.credit_bar(d, C.CREDIT_POP, C.CREDIT_JMA, C.CREDIT_MAP)

        else:
            # --- Scene 2: 61.7%（7,788万人）解禁 + 10×10 100マス人口グリッド + 注記 ---
            C.header(d, "日本人の6割以上は「30年間積雪ゼロ」地帯に暮らす", "100人中62人が、30年に一度も12月25日の積雪を見ない地域に居住", accent=C.RED)

            # 左: 10×10 = 100マス人口グリッド（62=ゼロ回赤桃、7=50%以上白、31=1〜49%灰青）
            C.card(d, (56, 160, 860, 900), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (92, 186), "日本の人口 100マス換算（1マス 約126万人）", 27, fill=C.WHITE)
            u_grid = C.ease_out(C.clamp01((t - t_617) / 1.4))
            gx0, gy0 = 182, 238
            cell, gap = 48, 8
            for idx in range(100):
                row_i, col_i = idx // 10, idx % 10
                cx0 = gx0 + col_i * (cell + gap)
                cy0 = gy0 + row_i * (cell + gap)
                if idx < 7:
                    col = C.WHITE
                elif idx < 38:
                    col = C.GRID
                else:
                    # 残り62マスがゼロ回（t_617から赤桃に点灯）
                    col = C.PINK if (idx - 38) < int(62 * u_grid) else C.BAR_BG
                d.rounded_rectangle((cx0, cy0, cx0 + cell, cy0 + cell), radius=7, fill=col)

            # グリッド下凡例
            ly = 832
            d.rounded_rectangle((96, ly, 122, ly + 26), radius=5, fill=C.WHITE)
            C.text(d, (132, ly + 13), "50%以上 7.4%", 20, fill=C.WHITE, anchor="lm")
            d.rounded_rectangle((310, ly, 336, ly + 26), radius=5, fill=C.GRID)
            C.text(d, (346, ly + 13), "1〜49% 30.9%", 20, fill=C.PALE, anchor="lm")
            d.rounded_rectangle((536, ly, 562, ly + 26), radius=5, fill=C.PINK)
            C.text(d, (572, ly + 13), "30年ゼロ回 61.7%", 21, fill=C.PINK, anchor="lm")

            # 右上: 冒頭黒塗りカード解禁 -> 61.7% (約7,788万人)
            rx0, rx1 = 898, 1864
            u_rev = C.ramp(t, t_617, 0.55)
            C.card(d, (rx0, 160, rx1, 412), fill=C.CARD, outline=C.RED, width=3)
            C.text(d, (rx0 + 32, 184), "30年間 12月25日の積雪ゼロ地域に住む日本人", 26, fill=C.PALE)
            C.text(d, (rx0 + 32, 232), "61.7 %", 92, fill=C.PINK, kind="serif_b", alpha=max(0.15, u_rev))
            C.text(d, (rx0 + 440, 266), "およそ 7,788万人", 46, fill=C.WHITE, kind="serif_b", alpha=u_rev)
            if u_rev < 0.98:
                sx = rx0 + 28 + int(840 * u_rev)
                if sx < rx1 - 28:
                    d.rectangle((sx, 226, rx1 - 28, 350), fill=C.col_a(C.BLACK, 1.0 - 0.4 * u_rev))
                    if u_rev < 0.35:
                        C.text(d, (rx0 + 48, 256), "[ 非公開 ] % ？", 58, fill=C.RED, alpha=1.0 - u_rev * 2.5)
            C.text(d, (rx0 + 32, 360), "日本人の6割以上が「30年に1度も積もらない」場所に暮らす", 24, fill=C.CORAL, alpha=C.ramp(t, t_60pct, 0.4))

            # 右中: 定義A 50%以上（1,550万人 / 12.3%）
            u_a = C.ramp(t, t_defA, 0.45)
            C.card(d, (rx0, 438, rx1, 650), alpha=u_a, fill=C.CARD_DARK, outline=C.CYAN, width=2)
            C.text(d, (rx0 + 32, 464), "「雪が降った（定義A）」50%以上の地域で数えても", 25, fill=C.CYAN, alpha=u_a)
            C.text(d, (rx0 + 32, 510), "およそ 1,550万人（総人口の 12.3%）", 38, fill=C.WHITE, kind="serif_b", alpha=u_a)
            C.text(d, (rx0 + 32, 582), "仙台周辺（170万人）・新潟周辺（159万人）が加わる", 24, fill=C.PALE, alpha=u_a)

            # 右下: 誠実なデータ限界注記 ＋ 太平洋ベルト構図
            u_cv = C.ramp(t, t_caveat, 0.45)
            C.card(d, (rx0, 676, rx1, 900), alpha=u_cv, fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (rx0 + 32, 700), "データ上の注意（最寄り153地点の割り当て）", 23, fill=C.MUTED, alpha=u_cv)
            C.text(d, (rx0 + 32, 740), "・山を越えた割り当てや、天気概況なし地点（約1,683万人）による幅あり", 21, fill=C.PALE, alpha=u_cv)
            C.text(d, (rx0 + 32, 782), "・それでも東京・名古屋・大阪・福岡の太平洋ベルトへの人口集中が、", 23, fill=C.WHITE, alpha=C.ramp(t, t_belt, 0.4))
            C.text(d, (rx0 + 32, 820), "　白い聖夜を体感以上に珍しくしている構図は揺るがない。", 23, fill=C.PINK, alpha=C.ramp(t, t_belt, 0.4))

            C.credit_bar(d, C.CREDIT_POP, C.CREDIT_JMA)

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch08.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
