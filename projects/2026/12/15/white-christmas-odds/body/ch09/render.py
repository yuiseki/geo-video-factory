"""第9章: 温暖化でホワイトクリスマスは減ったのか？ — 65年推移Y軸解禁、冬全体vs2日間ノイズ、目視自動化の罠、1752年暦変更。"""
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

    ch = C.Chapter(9)
    bg = C.dark_bg()

    decades = ["1961–70", "1971–80", "1981–90", "1991–00", "2001–10", "2011–20", "2021–25"]
    vals_b = [15.7, 12.8, 13.4, 15.5, 13.2, 13.6, 15.7]
    vals_fall = [14.8, 14.9, 12.8, 12.8, 9.8, 14.0, 16.2]

    t_unlock = ch.at(3)
    t_60_90 = ch.at(4)
    t_00_25 = ch.at(5)
    t_fall = ch.at(6)
    t_scene2 = ch.at(7)
    t_2days = ch.at(9)
    t_470 = ch.at(10)
    t_scene3 = ch.at(11)
    t_446 = ch.at(12)
    t_auto = ch.at(14)
    t_ratio = ch.at(15)
    t_scene4 = ch.at(17)
    t_1752 = ch.at(18)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")

        if t < t_scene2:
            # --- Scene 1: 65年推移グラフ（Y軸解禁＋定義B & 降雪1cm以上） ---
            C.header(d, "温暖化が進んだ65年間で、聖夜の積雪は減ったのか", "47県庁所在地 10年ごとの観測率推移（1961–2025年）", accent=C.RED)

            C.card(d, (56, 156, 1864, 896), fill=C.CARD_DARK, outline=C.GRID)
            gx0, gy0, gx1, gy1 = 210, 260, 1780, 790
            ymax = 25.0

            def pt(idx: int, v: float) -> tuple[float, float]:
                x = gx0 + (gx1 - gx0) * (idx / (len(decades) - 1))
                y = gy1 - (gy1 - gy0) * (v / ymax)
                return x, y

            # グリッド & Y軸（t_unlock で鮮明に点灯）
            u_y = C.ramp(t, t_unlock, 0.5)
            for tick in (0, 5, 10, 15, 20, 25):
                yy = gy1 - (gy1 - gy0) * (tick / ymax)
                d.line([(gx0, yy), (gx1, yy)], fill=C.col_a(C.GRID, 0.7), width=1)
                C.text(d, (gx0 - 20, yy), f"{tick}%" if u_y > 0.2 else "??%", 24, fill=C.PALE if u_y > 0.2 else C.MUTED, anchor="rm")

            for idx, lab in enumerate(decades):
                xx = pt(idx, 0)[0]
                C.text(d, (xx, gy1 + 26), lab, 24, fill=C.PALE, anchor="mm")

            # 予想：右肩下がり破線
            p_exp0, p_exp1 = pt(0, 20.5), pt(6, 7.5)
            for k in range(36):
                if k % 2 == 0:
                    x_a = C.lerp(p_exp0[0], p_exp1[0], k / 36.0)
                    y_a = C.lerp(p_exp0[1], p_exp1[1], k / 36.0)
                    x_b = C.lerp(p_exp0[0], p_exp1[0], (k + 1) / 36.0)
                    y_b = C.lerp(p_exp0[1], p_exp1[1], (k + 1) / 36.0)
                    d.line([(x_a, y_a), (x_b, y_b)], fill=C.col_a(C.MUTED, 0.7), width=3)
            C.text(d, (p_exp1[0] - 12, p_exp1[1] - 24), "素朴な予想：温暖化で減少 ↘", 23, fill=C.MUTED, anchor="rb")

            # 実測：定義B（赤線）
            if t < t_60_90:
                prog_b = 0.25
            elif t < t_00_25:
                prog_b = 0.25 + 0.35 * C.clamp01((t - t_60_90) / 8.0)
            else:
                prog_b = 0.60 + 0.40 * C.clamp01((t - t_00_25) / 5.5)

            pts_b = [pt(i, v) for i, v in enumerate(vals_b)]
            max_seg = prog_b * (len(pts_b) - 1)
            for i in range(len(pts_b) - 1):
                if max_seg <= i:
                    break
                frac = min(1.0, max_seg - i)
                x1 = C.lerp(pts_b[i][0], pts_b[i + 1][0], frac)
                y1 = C.lerp(pts_b[i][1], pts_b[i + 1][1], frac)
                d.line([pts_b[i], (x1, y1)], fill=C.RED, width=6)

            for i, (px, py) in enumerate(pts_b):
                if i <= max_seg + 0.05:
                    d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=C.RED, outline=C.WHITE, width=2)
                    if u_y > 0.2:
                        dy_lbl = -26 if i % 2 == 0 else 28
                        C.text(d, (px, py + dy_lbl), f"{vals_b[i]:.1f}%", 26, fill=C.WHITE, anchor="mm", stroke=3)

            # 降雪1cm以上（水色線：t_fall で登場）
            u_f = C.ramp(t, t_fall, 0.6)
            if u_f > 0.02:
                pts_f = [pt(i, v) for i, v in enumerate(vals_fall)]
                d.line(pts_f, fill=C.col_a(C.CYAN, 0.85 * u_f), width=4)
                for i, (px, py) in enumerate(pts_f):
                    d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=C.col_a(C.CYAN, u_f))
                C.text(d, (pts_f[-1][0] - 10, pts_f[-1][1] - 32), "降雪1cm以上: 16.2%", 23, fill=C.CYAN, anchor="rb", alpha=u_f)

            # 上部凡例（結論解禁までは数値を伏せる）
            d.line([(210, 212), (266, 212)], fill=C.RED, width=6)
            leg_b = "定義B（25日に積雪1cm以上）：15.7% → 15.7%（横ばい）" if t >= t_00_25 + 3.0 else "定義B（25日に積雪1cm以上）"
            C.text(d, (280, 212), leg_b, 25, fill=C.WHITE, anchor="lm")
            if u_f > 0.05:
                d.line([(1060, 212), (1116, 212)], fill=C.CYAN, width=4)
                C.text(d, (1130, 212), "降雪1cm以上：14.8% → 16.2%", 24, fill=C.CYAN, anchor="lm", alpha=u_f)

            C.credit_bar(d, C.CREDIT_JMA)

        elif t < t_scene3:
            # --- Scene 2: 冬全体の積雪減少（気象庁2023）vs クリスマス2日間のノイズ ---
            C.header(d, "「冬全体の雪」と「クリスマスの2日間」は別の話", "長期トレンドが年ごとの寒波の揺れに埋もれる構造", accent=C.CYAN)

            # 左カード: 気象庁 気候変動監視レポート2023
            C.card(d, (56, 174, 920, 882), fill=C.CARD_DARK, outline=C.CYAN, width=3)
            C.text(d, (96, 212), "冬全体（12月〜3月）の長期傾向", 28, fill=C.CYAN)
            C.text(d, (96, 268), "日本海側の年最深積雪は", 36, fill=C.WHITE, kind="serif_b")
            C.text(d, (96, 326), "1962年以降、減少傾向", 46, fill=C.CYAN, kind="serif_b")
            d.line([(96, 408), (880, 408)], fill=C.col_a(C.GRID, 0.9), width=2)
            C.text(d, (96, 444), "出典：気象庁「気候変動監視レポート 2023」", 24, fill=C.PALE)
            C.card(d, (96, 512, 880, 646), fill=C.CARD, outline=C.GRID)
            C.text(d, (128, 540), "・北日本日本海側：統計的に減少（信頼水準 90%）", 24, fill=C.WHITE)
            C.text(d, (128, 592), "・東日本・西日本日本海側：減少（信頼水準 95%）", 24, fill=C.WHITE)
            C.text(d, (96, 706), "1冬まるごと積算すれば、温暖化による", 25, fill=C.PALE)
            C.text(d, (96, 748), "積雪の減少傾向ははっきり確認されている。", 25, fill=C.PALE)

            # 右カード: クリスマス2日間の統計ノイズ
            u2 = C.ramp(t, t_2days, 0.45)
            C.card(d, (960, 174, 1864, 882), alpha=max(0.25, u2), fill=C.CARD, outline=C.CORAL, width=3)
            C.text(d, (1000, 212), "クリスマス（12月24・25日の2日間だけ）", 28, fill=C.CORAL, alpha=max(0.3, u2))
            C.text(d, (1000, 268), "寒波のタイミングという", 36, fill=C.WHITE, kind="serif_b", alpha=u2)
            C.text(d, (1000, 326), "偶然の揺れに埋もれる", 46, fill=C.CORAL, kind="serif_b", alpha=u2)
            d.line([(1000, 408), (1824, 408)], fill=C.col_a(C.GRID, 0.9), width=2)

            u47 = C.ramp(t, t_470, 0.45)
            C.card(d, (1000, 456, 1824, 712), alpha=u47, fill=C.CARD_DARK, outline=C.RED, width=2)
            C.text(d, (1036, 488), "サンプル規模の計算", 24, fill=C.MUTED, alpha=u47)
            C.text(d, (1036, 536), "47 都市 × 10 年 ＝ 約 470 件", 42, fill=C.WHITE, kind="serif_b", alpha=u47)
            C.text(d, (1036, 614), "たった 1 件の違いで  0.2 ポイント動く", 30, fill=C.CORAL, alpha=u47)
            C.text(d, (1036, 662), "→ 数ポイントの上下は年ごとの揺れの範囲内", 24, fill=C.PALE, alpha=u47)

            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_JMA_DOC)

        elif t < t_scene4:
            # --- Scene 3: データを読む落とし穴「目視観測の自動化」 ---
            C.header(d, "データを読む落とし穴：天気の「目視観測自動化」", "なぜ定義A（天気概況）だけ 2021–25年に 44.6% へ跳ね上がったのか", accent=C.CORAL)

            # 左: 定義A（44.6% 跳ね上がり）vs 定義B（15.7% 横ばい）＋ 比率 2.1倍→2.7倍
            C.card(d, (56, 166, 980, 888), fill=C.CARD_DARK, outline=C.CORAL, width=2)
            C.text(d, (92, 198), "2021–2025年：定義Aの異常な跳ね上がり", 28, fill=C.WHITE)

            u44 = C.ramp(t, t_446, 0.5)
            rows_trap = [
                ("定義B（25日積雪 1cm以上）", 15.7, C.WHITE),
                ("降雪量 1cm以上（機械計測）", 16.2, C.CYAN),
                ("定義A（天気概況を含む）", 44.6, C.CORAL),
            ]
            C.hbars(d, 86, 268, 860, rows_trap, 50.0, row_h=92, size=25, fmt="{:.1f}%", alpha=max(0.25, u44), grow=C.ease_out(C.clamp01((t - t_446) / 1.1)), label_w=340, val_w=110)

            # 比率変化カード（2.1倍 → 2.7倍）
            u_rat = C.ramp(t, t_ratio, 0.5)
            C.card(d, (92, 578, 944, 846), alpha=u_rat, fill=C.CARD, outline=C.RED, width=3)
            C.text(d, (128, 608), "積雪(B)に対する 天気概況の雪(A_wx) の比率", 25, fill=C.PALE, alpha=u_rat)
            C.text(d, (128, 668), "2010–18年：2.1倍", 42, fill=C.CYAN, kind="serif_b", alpha=u_rat)
            C.text(d, (514, 672), "→", 40, fill=C.CORAL, alpha=u_rat)
            C.text(d, (574, 668), "2019–25年：2.7倍", 42, fill=C.CORAL, kind="serif_b", alpha=u_rat)
            C.text(d, (128, 762), "測り方が変わったデータをそのまま比べると、雪が増えたと錯覚する！", 24, fill=C.WHITE, alpha=u_rat)

            # 右: 気象庁 目視観測自動化のタイムライン（2019 / 2020 / 2024）
            u_au = C.ramp(t, t_auto, 0.45)
            C.card(d, (1016, 166, 1864, 888), alpha=max(0.25, u_au), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (1054, 198), "気象庁 目視観測の段階的自動化", 29, fill=C.WHITE, alpha=max(0.3, u_au))
            steps = [
                ("2019年2月1日", "関東甲信の地方気象台で自動化", C.CYAN),
                ("2020年2月3日", "全国の大半の地方気象台・測候所で自動化", C.ICE),
                ("2024年3月26日", "札幌・仙台・名古屋・新潟・広島・高松・福岡・鹿児島・沖縄も自動化", C.CORAL),
                ("現在も継続", "東京と大阪の2地点のみ目視観測を継続", C.WHITE),
            ]
            for idx, (dt_s, desc_s, col) in enumerate(steps):
                yy = 278 + idx * 144
                sa = C.ramp(t, t_auto + idx * 1.1, 0.4)
                C.card(d, (1054, yy, 1826, yy + 118), alpha=max(0.2, sa), fill=C.CARD, outline=col, radius=12, width=2)
                C.text(d, (1084, yy + 18), dt_s, 28, fill=col, alpha=max(0.3, sa))
                C.text(d, (1084, yy + 64), desc_s, 22, fill=C.PALE, alpha=max(0.3, sa))

            C.credit_bar(d, C.CREDIT_JMA, C.CREDIT_JMA_DOC)

        else:
            # --- Scene 4: 1752年 イギリス暦の切り替え（12日早まった） ---
            C.header(d, "「昔は白かった」もう一つの理由：1752年の暦変更", "イギリス気象庁が説明するカレンダーのずれと真冬の時期", accent=C.GREEN)

            u17 = C.ramp(t, t_1752, 0.5)
            C.card(d, (56, 174, 980, 876), fill=C.CARD_DARK, outline=C.GREEN, width=3)
            C.text(d, (96, 212), "1752年 イギリスの暦の切り替え", 32, fill=C.GREEN)
            C.text(d, (96, 278), "ユリウス暦 → グレゴリオ暦", 44, fill=C.WHITE, kind="serif_b")
            C.card(d, (96, 372, 940, 560), alpha=max(0.3, u17), fill=C.CARD, outline=C.CORAL, width=2)
            C.text(d, (518, 422), "クリスマスが実質", 28, fill=C.PALE, anchor="mm", alpha=max(0.3, u17))
            C.text(d, (518, 492), "12 日も早まった", 66, fill=C.CORAL, anchor="mm", kind="serif_b", alpha=max(0.3, u17))
            C.text(d, (96, 616), "・暦が切り替わる前の12月25日は、今の暦で年明けに近い時期", 24, fill=C.PALE, alpha=max(0.3, u17))
            C.text(d, (96, 666), "・真冬から12日遠ざかったことで、白い聖夜は減りやすくなった", 24, fill=C.WHITE, alpha=max(0.3, u17))
            C.text(d, (96, 738), "「昔はもっと雪が降っていた」という記憶の背景にある歴史的事実", 23, fill=C.GREEN, alpha=max(0.3, u17))

            # 右: イギリスの月別積雪日数平年値（12月3.0日・1月3.3日・2月3.4日）
            C.card(d, (1016, 174, 1864, 876), fill=C.CARD_DARK, outline=C.GRID)
            C.text(d, (1054, 212), "イギリス全国 積雪日数の平年値（1991–2020年）", 27, fill=C.WHITE)
            rows_ukm = [
                ("12月", 3.0, C.CORAL),
                ("1月", 3.3, C.ICE),
                ("2月", 3.4, C.CYAN),
            ]
            C.hbars(d, 1054, 330, 770, rows_ukm, 4.0, row_h=124, size=32, fmt="{:.1f} 日", grow=C.ease_out(C.clamp01((t - t_scene4) / 1.4)), label_w=140, val_w=140)
            C.text(d, (1440, 770), "イギリスでも雪のピークは 1月・2月（クリスマスの後）", 24, fill=C.PALE, anchor="mm")
            C.credit_bar(d, C.CREDIT_UK)

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch09.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
