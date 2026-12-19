"""第3章: 同じ国なのに、月曜日の電話がつながらない — キリバス1994→1995日付変更線移動と平日重複4日図。"""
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
    ap.add_argument("--keyframes", action="store_true")
    args = ap.parse_args()

    ch = C.Chapter(3)
    earth = C.load_pacific_earth_dark()
    bg = C.dark_bg()

    map_x, map_y, map_w, map_h = 840, 152, 1026, 754
    vw = C.WorldView(earth, lon0=152.0, lon1=228.0, lat_max=18.0, lat_min=-22.0, out_w=map_w, out_h=map_h)
    map_base = vw.draw_grid(vw.base, step_lon=10.0, step_lat=10.0)

    t_map = ch.at(3)
    t_work = ch.at(8)
    t_shift = ch.at(12)
    t_jump = ch.at(14)
    t_tarawa = ch.at(16)
    t_align = ch.at(19)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        im.paste(map_base, (map_x, map_y))
        d = ImageDraw.Draw(im, "RGBA")

        C.header(d, 3, "同じ国なのに、月曜日の電話がつながらない", "キリバス共和国 1994→1995 日付変更線の移動と大みそかスキップ", accent=C.ANOMALY_RED)

        # 右側マップ描画
        d.rectangle((map_x, map_y, map_x + map_w, map_y + map_h), outline=C.col_a(C.GRID_COL, 0.75), width=2)
        # 1994年旧線（180度）
        old_idl = [vw.xy(lat, 180.0, map_x, map_y) for lat in (18.0, -22.0)]
        C.draw_dashed_polyline(d, old_idl, C.col_a(C.SILVER, 0.7), width=3, dash=12.0, gap=8.0)
        ox, oy = vw.xy(14.0, 180.0, map_x, map_y)
        C.text(d, (ox - 12, oy), "1994年までの日付変更線 (180°)", 18, fill=C.SILVER, anchor="rm", stroke=3)

        # 張り出しアニメーション
        mu = C.ease((t - t_shift) / 1.8) if t >= t_shift else 0.0
        bulge_lon = 180.0 + (209.5 - 180.0) * mu
        if mu > 0.01:
            poly = [
                vw.xy(6.0, 180.0, map_x, map_y),
                vw.xy(5.0, bulge_lon, map_x, map_y),
                vw.xy(-11.5, bulge_lon, map_x, map_y),
                vw.xy(-11.5, 180.0, map_x, map_y),
            ]
            d.polygon(poly, fill=C.col_a(C.ANOMALY_RED, 0.24 * mu))
            new_idl = [
                vw.xy(18.0, 180.0, map_x, map_y),
                vw.xy(6.0, 180.0, map_x, map_y),
                vw.xy(5.0, bulge_lon, map_x, map_y),
                vw.xy(-11.5, bulge_lon, map_x, map_y),
                vw.xy(-11.5, 187.5, map_x, map_y),
                vw.xy(-22.0, 187.5, map_x, map_y),
            ]
            d.line(new_idl, fill=C.col_a(C.RED_BRIGHT, 0.96), width=4)

        # 3島マーカー（タラワ・カントン・キリティマティ）
        tx, ty = vw.xy(1.42, 173.0, map_x, map_y)
        cx, cy = vw.xy(-2.78, -171.72, map_x, map_y)
        kx, ky = vw.xy(1.87, -157.33, map_x, map_y)

        C.draw_target_ring(d, tx, ty, 14, C.PAPER_WHITE, alpha=0.95, pulse_phase=t * 0.6)
        C.text(d, (tx, ty - 34), "首都タラワ (UTC+12)", 20, fill=C.PAPER_WHITE, anchor="mm", stroke=3)

        C.draw_target_ring(d, cx, cy, 12, C.SILVER, alpha=C.ramp(t, t_tarawa - 0.3, 0.4), pulse_phase=t * 0.5)
        C.text(d, (cx, cy + 32), "カントン島 (旧UTC-11)", 18, fill=C.SILVER, anchor="mm", stroke=3, alpha=C.ramp(t, t_tarawa - 0.3, 0.4))

        k_shifted = mu > 0.75
        C.draw_target_ring(d, kx, ky, 16, C.MINT_BRIGHT if k_shifted else C.ICE_BLUE, alpha=0.96, pulse_phase=t * 0.8, crosshair=k_shifted)
        C.text(d, (kx, ky - 38), "キリティマティ島\n" + ("UTC+14 (変更後)" if k_shifted else "UTC-10 (1994年)"), 20,
               fill=C.MINT_BRIGHT if k_shifted else C.ICE_BLUE, anchor="mm", stroke=3)

        # 左側カラム（フェーズ別切替）
        if t < t_work:
            # フェーズ1: 25時間差の仕組み
            C.card(d, (54, 152, 808, 434), fill=C.PANEL_DARK, outline=C.ANOMALY_RED, width=2)
            C.text(d, (86, 178), "なぜ「49時間」になるのか？", 28, fill=C.WHITE, kind="serif_b")
            C.text(d, (86, 234), "先頭：キリティマティ島   UTC ＋14時間", 26, fill=C.MINT_BRIGHT)
            C.text(d, (86, 280), "最後尾：パゴパゴ等       UTC −11時間", 26, fill=C.ICE_BLUE)
            d.line([(86, 332), (776, 332)], fill=C.col_a(C.GRID_COL, 0.55), width=2)
            C.text(d, (86, 354), "時差の幅 25時間 ＋ 1日 24時間 ＝ 49時間", 28, fill=C.RED_BRIGHT, kind="sans_xb")

            C.card(d, (54, 464, 808, 906), fill=C.CARD_DARK, outline=C.ICE_BLUE, alpha=C.ramp(t, t_map - 0.2))
            C.text(d, (86, 494), "1994年までのキリバス共和国", 28, fill=C.WHITE, kind="serif_b", alpha=C.ramp(t, t_map - 0.2))
            C.text(d, (86, 554), "・西の首都タラワ：UTC +12（日付変更線の西）", 23, fill=C.PAPER_WHITE, alpha=C.ramp(t, ch.at(6) - 0.2))
            C.text(d, (86, 602), "・東のキリティマティ島：UTC -10（線の東）", 23, fill=C.ICE_BLUE, alpha=C.ramp(t, ch.at(6) - 0.2))
            C.text(d, (86, 676), "同じ国内なのに、", 32, fill=C.SILVER, kind="serif_b", alpha=C.ramp(t, ch.at(7) - 0.2))
            C.text(d, (86, 728), "島によって日付が丸一日違う", 34, fill=C.RED_BRIGHT, kind="serif_b", alpha=C.ramp(t, ch.at(7) - 0.2))

        elif t < t_shift:
            # フェーズ2: 週4日しか平日が重ならないカレンダー図
            C.card(d, (54, 152, 808, 906), fill=C.PANEL_DARK, outline=C.ICE_BLUE, width=2)
            C.text(d, (86, 180), "1994年：国内で重なる平日は週4日だけ", 28, fill=C.WHITE, kind="serif_b")
            C.text(d, (86, 224), "※ 役所の開庁時間を例にした曜日比較（UTC+12 vs UTC-10）", 19, fill=C.SILVER)

            days = ["日", "月", "火", "水", "木", "金", "土"]
            # タラワ月〜金（index 1..5）とキリティマティ（22時間遅れ→タラワ月朝9時は日午前11時）
            C.text(d, (86, 286), "首都タラワ (UTC+12) の平日", 22, fill=C.PAPER_WHITE)
            C.text(d, (86, 412), "同じ瞬間のキリティマティ島 (UTC-10)", 22, fill=C.ICE_BLUE)

            for i in range(5):
                x0 = 86 + i * 136
                # タラワ: 月..金
                t_day = days[i + 1]
                k_day = days[i]  # 日..木
                both = (i + 1 in (1, 2, 3, 4, 5)) and (i in (1, 2, 3, 4, 5))
                d.rounded_rectangle((x0, 326, x0 + 122, 392), radius=8, fill=C.col_a(C.ANOMALY_RED if both else C.CARD_DARK, 0.9), outline=C.col_a(C.WHITE, 0.5), width=2)
                C.text(d, (x0 + 61, 359), f"{t_day} 9:00", 22, fill=C.WHITE, anchor="mm")

                d.rounded_rectangle((x0, 452, x0 + 122, 518), radius=8, fill=C.col_a(C.PINE_GREEN if both else C.DATA_BLUE, 0.9), outline=C.col_a(C.WHITE, 0.5), width=2)
                C.text(d, (x0 + 61, 485), f"{k_day} 11:00", 21, fill=C.WHITE, anchor="mm")

                lbl_s = "両方開庁" if both else "東は日曜"
                C.text(d, (x0 + 61, 542), lbl_s, 18, fill=C.MINT_BRIGHT if both else C.RED_BRIGHT, anchor="mm")

            # 具体例ボックス
            C.card(d, (86, 594, 776, 868), fill=C.CARD_DARK, outline=C.ANOMALY_RED, width=2)
            C.text(d, (114, 622), "・タラワ 月曜 朝9時  →  キリティマティ 日曜 午前11時（休み）", 21, fill=C.WHITE)
            C.text(d, (114, 668), "・キリティマティ 金曜 午前11時  →  タラワ 土曜（休み）", 21, fill=C.WHITE)
            d.line([(114, 720), (748, 720)], fill=C.col_a(C.GRID_COL, 0.5), width=1)
            C.text(d, (114, 744), "同時に開く平日 ＝ 1週間に4日だけ", 32, fill=C.RED_BRIGHT, kind="serif_b")
            C.text(d, (114, 804), "→ 時計の針は変えず、日付だけを丸一日進める決断へ", 21, fill=C.SILVER)
        else:
            # フェーズ3: 1994-12-31 10:00:00 UTC の切り替え実証カード
            C.card(d, (54, 152, 808, 492), fill=C.PANEL_DARK, outline=C.ANOMALY_RED, width=2)
            C.text(d, (86, 176), "1994-12-31 10:00:00 UTC の切り替え", 24, fill=C.ICE_BLUE)
            C.text(d, (86, 214), "キリティマティ島：大みそかが消えた1秒", 28, fill=C.WHITE, kind="serif_b")

            # 12/30 -> 1/1
            d.rounded_rectangle((86, 272, 376, 404), radius=10, fill=C.CARD_DARK + (255,), outline=C.col_a(C.ICE_BLUE, 0.9), width=2)
            C.text(d, (231, 304), "1994年 12月30日", 22, fill=C.ICE_BLUE, anchor="mm")
            C.text(d, (231, 348), "23:59:59", 36, fill=C.WHITE, kind="sans_xb", anchor="mm")
            C.text(d, (231, 384), "UTC -10:00", 18, fill=C.SILVER, anchor="mm")

            C.text(d, (432, 338), "→", 48, fill=C.RED_BRIGHT, kind="sans_xb", anchor="mm")

            k_j = C.pop(t, t_jump) if t >= t_jump else 1.0
            d.rounded_rectangle((488, 272, 778, 404), radius=10, fill=C.CRIMSON_DARK + (245,), outline=C.col_a(C.RED_BRIGHT, 0.95), width=3)
            C.text(d, (633, 304), "1995年 1月1日", 22, fill=C.PAPER_WHITE, anchor="mm")
            C.text(d, (633, 348), "00:00:00", int(36 * k_j), fill=C.WHITE, kind="sans_xb", anchor="mm")
            C.text(d, (633, 384), "UTC +14:00", 18, fill=C.MINT_BRIGHT, anchor="mm")

            C.text(d, (86, 434), "1994年12月31日（大みそか）を丸ごとスキップ", 23, fill=C.RED_BRIGHT)

            # 下段: タラワとカントンとの違い（正確性の担保）
            a_t = C.ramp(t, t_tarawa - 0.2, 0.4)
            C.card(d, (54, 520, 808, 906), fill=C.CARD_DARK, outline=C.MINT_BRIGHT if t >= t_align - 0.2 else C.GRID_COL, width=2, alpha=max(0.2, a_t))
            C.text(d, (86, 548), "同じ瞬間、国内のほかの島は？", 26, fill=C.WHITE, kind="serif_b", alpha=max(0.25, a_t))
            C.text(d, (86, 602), "・首都タラワ (UTC+12)：12/31 21:59:59 → 22:00:00", 21, fill=C.PAPER_WHITE, alpha=max(0.25, a_t))
            C.text(d, (110, 636), "→ 日付は飛ばさず、通常どおり大みそかを過ごす", 19, fill=C.SILVER, alpha=max(0.25, a_t))
            C.text(d, (86, 684), "・カントン島 (旧UTC-11)：12/30 22:59:59 → 23:00:00", 21, fill=C.PAPER_WHITE, alpha=max(0.25, a_t))
            C.text(d, (110, 718), "→ 切り替え時刻が別（国全体が一斉に飛ばしたわけではない）", 19, fill=C.SILVER, alpha=max(0.25, a_t))

            if t >= t_align - 0.2:
                aa = C.ramp(t, t_align - 0.2, 0.35)
                d.rounded_rectangle((86, 774, 776, 874), radius=10, fill=C.col_a(C.PINE_GREEN, 0.28 * aa), outline=C.col_a(C.MINT_BRIGHT, aa), width=2)
                C.text(d, (431, 806), "変更後：タラワ 月曜 朝9時 ＝ キリティマティ 月曜 午前11時", 22, fill=C.WHITE, anchor="mm", alpha=aa)
                C.text(d, (431, 844), "国内の平日が月〜金で完全にそろった", 22, fill=C.MINT_BRIGHT, anchor="mm", alpha=aa)

        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_KIRIBATI)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.15, 0.50, 0.86]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch03.mp4"))


if __name__ == "__main__":
    main()
