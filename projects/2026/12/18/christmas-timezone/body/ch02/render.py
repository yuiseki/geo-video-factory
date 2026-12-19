"""第2章: 「24時間たす24時間」を実測すると、何時間になるのか — IANA 418地点ガント帯と49時間/50時間感度確認。"""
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

    ch = C.Chapter(2)
    locs = C.load_zone_locations()
    unique_offs = sorted({loc["off26_h"] for loc in locs}, reverse=True)
    bg = C.dark_bg()

    t_iana = ch.at(2)
    t_gantt = ch.at(7)
    t_49 = ch.at(11)
    t_gap = ch.at(13)
    t_fill = ch.at(14)
    t_50 = ch.at(16)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 2, "「24時間たす24時間」を実測すると、何時間か", "IANA Time Zone Database (2026f / zone.tab 418地点) の実測", accent=C.ANOMALY_RED)

        if t < t_gantt:
            # --- 前半: 計測対象と定義の整理カード ---
            C.card(d, (56, 158, 1864, 344), fill=C.PANEL_DARK, outline=C.ICE_BLUE)
            C.text(d, (92, 180), "素朴な直感：1日（24時間） ＋ 地球一周の時差（24時間） ＝ 48時間？", 32, fill=C.SILVER, kind="serif_b")
            C.text(d, (92, 240), "今回の測り方：少なくとも1地点が「12月25日 00:00〜24:00」にある実時間", 34, fill=C.WHITE, kind="serif_b", alpha=C.ramp(t, ch.at(5) - 0.2))
            C.text(d, (92, 294), "※ 飛行機移動や宗教行事の期間ではなく、人々の暮らしに使う標準時の暦の長さ", 22, fill=C.ICE_BLUE, alpha=C.ramp(t, ch.at(6) - 0.2))

            # 下段3枚のデータカード
            cards = [
                (t_iana, "標準データ", "IANA tzdb 2026f", "世界中のスマホ・PCが時刻計算に使う標準データベース", C.WHITE),
                (ch.at(3), "代表地点表", "zone.tab（418地点）", "暮らしの標準時を代表する418地点をすべて集計", C.ANOMALY_RED),
                (ch.at(4), "別表で検算", "zone1970.tab（312地点）", "地域区分を整理した312地点でも両端の時刻は完全一致", C.MINT_BRIGHT),
            ]
            for i, (ct, tag, big, desc, col) in enumerate(cards):
                a = C.ramp(t, ct - 0.2, 0.4)
                x0 = 56 + i * 612
                C.card(d, (x0, 384, x0 + 584, 868), fill=C.CARD_DARK, outline=col, width=3 if a > 0.5 else 1, alpha=max(0.18, a))
                C.text(d, (x0 + 34, 424), tag, 24, fill=col, alpha=max(0.25, a))
                C.text(d, (x0 + 34, 488), big, 42, fill=C.WHITE, kind="sans_xb", alpha=max(0.25, a))
                d.line([(x0 + 34, 566), (x0 + 550, 566)], fill=C.col_a(C.GRID_COL, 0.45 * max(0.25, a)), width=2)
                # 折り返し説明
                C.text(d, (x0 + 34, 606), desc[:18], 26, fill=C.PAPER_WHITE, alpha=max(0.25, a))
                if len(desc) > 18:
                    C.text(d, (x0 + 34, 650), desc[18:], 26, fill=C.PAPER_WHITE, alpha=max(0.25, a))
        else:
            # --- 後半: 418地点ガント帯 + 49時間解禁 + すき間充填 + 50時間感度確認 ---
            g_top = 152
            g_bot = 682 if t >= t_50 - 0.15 else 892
            C.card(d, (56, g_top, 1864, g_bot), fill=C.PANEL_DARK, outline=C.GRID_COL)

            gx0, gx1 = 374, 1814
            gy0, gy1 = g_top + 76, g_bot - 56

            def tx_of(h: float) -> float:
                return gx0 + (h / 50.0) * (gx1 - gx0)

            # 上部タイトル & 49時間ビッグバッジ
            C.text(d, (88, g_top + 22), "2026年12月25日：418地点の標準時を重ねた実測タイムライン（日本時間）", 25, fill=C.SILVER)
            if t >= t_49 - 0.15:
                a49 = C.ramp(t, t_49 - 0.15, 0.35)
                k = C.pop(t, t_49 - 0.15)
                d.rounded_rectangle((1460, g_top + 12, 1836, g_top + 64), radius=10, fill=C.col_a(C.CRIMSON_DARK, a49), outline=C.col_a(C.RED_BRIGHT, a49), width=2)
                C.text(d, (1648, g_top + 38), "合計 49時間（2日と1時間）", int(26 * k), fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a49)

            # 時間目盛り（重なり防止のため主要目盛りのみ）
            for hv, lbl in [(0, "12/24 19:00"), (5, "12/25 00:00"), (24, "24h (19:00)"), (49, "12/26 20:00 (49h)")]:
                xx = tx_of(hv)
                is_49 = hv == 49
                is_50 = hv == 50 and t >= t_50 - 0.1
                col_l = C.RED_BRIGHT if is_49 else (C.ICE_BLUE if is_50 else C.GRID_COL)
                d.line([(xx, gy0 - 8), (xx, gy1 + 6)], fill=C.col_a(col_l, 0.9 if (is_49 or is_50) else 0.35), width=3 if (is_49 or is_50) else 1)
                C.text(d, (xx, gy1 + 14), lbl, 16, fill=col_l if (is_49 or is_50) else C.SILVER, anchor="ma")

            # すき間デモンストレーション中（t_gap .. t_fill）は中間416地点を薄くして「1時間のすき間」を見せる
            in_gap_demo = t_gap <= t < t_fill
            mid_alpha = 0.12 if in_gap_demo else 0.78

            sweep_u = C.ease_out(C.clamp01((t - t_gantt) / 3.8))
            n_bands = len(unique_offs)
            n_vis = max(1, int(round(n_bands * sweep_u)))
            bh = (gy1 - gy0 - 10) / float(n_bands)

            for idx in range(n_vis):
                off_h = unique_offs[idx]
                s_h = 14.0 - off_h
                e_h = s_h + 24.0
                by0 = gy0 + 4 + idx * bh
                by1 = by0 + max(bh - 2.0, 3.0)
                is_first = idx == 0
                is_last = idx == n_bands - 1
                is_tokyo = abs(off_h - 9.0) < 0.01
                if is_first:
                    c_b, al = C.MINT_BRIGHT, 0.95
                elif is_last:
                    c_b, al = C.ICE_BLUE, 0.95
                elif is_tokyo:
                    c_b, al = C.PAPER_WHITE, 0.95 if not in_gap_demo else 0.20
                else:
                    c_b, al = C.ANOMALY_RED, mid_alpha
                d.rectangle((tx_of(s_h), by0, tx_of(e_h), by1), fill=C.col_a(c_b, al))
                if is_first:
                    C.text(d, (84, (by0 + by1) / 2), "先頭: キリティマティ (UTC+14)", 18, fill=C.MINT_BRIGHT, anchor="lm")
                elif is_tokyo:
                    C.text(d, (84, (by0 + by1) / 2), "東京・日本 (UTC+9)", 18, fill=C.PAPER_WHITE, anchor="lm")
                elif is_last:
                    C.text(d, (84, (by0 + by1) / 2), "最後尾: パゴパゴ等 (UTC-11)", 18, fill=C.ICE_BLUE, anchor="lm")

            if in_gap_demo:
                d.rectangle((tx_of(24), gy0, tx_of(25), gy1), fill=C.col_a(C.ANOMALY_RED, 0.35), outline=C.col_a(C.RED_BRIGHT, 0.95), width=2)
                C.text(d, (tx_of(24.5), (gy0 + gy1) / 2), "端の2地点だけだと\n1時間のすき間", 24, fill=C.WHITE, anchor="mm", stroke=4)

            # 50時間感度確認カード（t_50以降）
            if t >= t_50 - 0.15:
                a50 = C.ramp(t, t_50 - 0.15, 0.45)
                C.card(d, (56, 704, 946, 902), fill=C.CARD_DARK, outline=C.ANOMALY_RED, width=3, alpha=a50)
                C.text(d, (88, 724), "暮らしの標準時（zone.tab 418地点）", 24, fill=C.RED_BRIGHT, alpha=a50)
                C.text(d, (88, 766), "49時間", 62, fill=C.WHITE, kind="sans_xb", alpha=a50)
                C.text(d, (340, 796), "12/24 19:00 〜 12/26 20:00 JST", 24, fill=C.PAPER_WHITE, alpha=a50)
                C.text(d, (88, 848), "人が暮らす代表地点表での実測値（空白なし）", 21, fill=C.SILVER, alpha=a50)

                C.card(d, (974, 704, 1864, 902), fill=C.CARD_DARK, outline=C.ICE_BLUE, width=2, alpha=a50)
                C.text(d, (1006, 724), "感度確認：Etc/GMT+12 を足した場合", 24, fill=C.ICE_BLUE, alpha=a50)
                C.text(d, (1006, 766), "50時間", 62, fill=C.ICE_BLUE, kind="sans_xb", alpha=a50)
                C.text(d, (1258, 796), "12/24 19:00 〜 12/26 21:00 JST", 24, fill=C.PAPER_WHITE, alpha=a50)
                C.text(d, (1006, 848), "符号逆転で UTC-12（主に海上・無人領域向け）", 21, fill=C.SILVER, alpha=a50)

        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_TZ_ONLY)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.18, 0.56, 0.88]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch02.mp4"))


if __name__ == "__main__":
    main()
