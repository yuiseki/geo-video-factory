"""第6章: 45分間だった三日付と、日本の26日に続く20時間 — 三日付ウィンドウ比較・最後尾6→3地点変化・残り20時間時計。"""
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

    ch = C.Chapter(6)
    bg = C.dark_bg()

    t_94w = ch.at(1)
    t_95w = ch.at(2)
    t_tail = ch.at(3)
    t_2026 = ch.at(6)
    t_20h = ch.at(9)
    t_close = ch.at(11)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 6, "45分間だった三日付と、日本の26日に続く20時間", "三日付ウィンドウの変化と、最後尾 6地点→3地点の変遷", accent=C.ANOMALY_RED)

        # 上段: 三日付ウィンドウ（1994年 45分間 → 1995年以降 60分間）
        C.card(d, (56, 152, 1864, 424), fill=C.PANEL_DARK, outline=C.ANOMALY_RED, width=2)
        C.text(d, (92, 174), "地球上に「24日・25日・26日」の3つが同時に並ぶ時間（日本時間）", 26, fill=C.WHITE, kind="serif_b")

        tx0, tx1 = 440, 1780
        # 横軸: 18:45 .. 20:15 (90分幅)
        def x_min(m_from_1845: float) -> float:
            return tx0 + (m_from_1845 / 90.0) * (tx1 - tx0)

        for mv, lbl in [(0, "18:45"), (15, "19:00"), (30, "19:15"), (75, "20:00"), (90, "20:15")]:
            xx = x_min(mv)
            d.line([(xx, 224), (xx, 386)], fill=C.col_a(C.GRID_COL, 0.45), width=1)
            C.text(d, (xx, 394), lbl, 18, fill=C.SILVER, anchor="ma")

        # 1994年バー: 19:15 (30) .. 20:00 (75)
        a94 = C.ramp(t, t_94w - 0.2, 0.4)
        C.text(d, (92, 260), "1994年（変更前）", 26, fill=C.ICE_BLUE, anchor="lm", alpha=max(0.25, a94))
        d.rounded_rectangle((x_min(30), 236, x_min(75), 288), radius=8, fill=C.col_a(C.DATA_BLUE, 0.88 * max(0.25, a94)), outline=C.col_a(C.ICE_BLUE, max(0.25, a94)), width=2)
        C.text(d, ((x_min(30) + x_min(75)) / 2, 262), "19:15 〜 20:00（45分間）", 24, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=max(0.25, a94))

        # 1995年以降バー: 19:00 (15) .. 20:00 (75)
        a95 = C.ramp(t, t_95w - 0.2, 0.4)
        C.text(d, (92, 344), "1995年〜2026年", 26, fill=C.WHITE, anchor="lm", alpha=max(0.2, a95))
        d.rounded_rectangle((x_min(15), 320, x_min(75), 372), radius=8, fill=C.col_a(C.CRIMSON_DARK, 0.92 * max(0.2, a95)), outline=C.col_a(C.RED_BRIGHT, max(0.2, a95)), width=2)
        d.rectangle((x_min(15), 320, x_min(30), 372), fill=C.col_a(C.ANOMALY_RED, 0.96 * max(0.2, a95)))
        C.text(d, ((x_min(15) + x_min(75)) / 2, 346), "19:00 〜 20:00（ちょうど1時間 ＝ ＋15分拡大）", 24, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=max(0.2, a95))

        # 下段左: 最後尾の顔ぶれ 6地点 → 3地点
        at = C.ramp(t, t_tail - 0.2, 0.4)
        C.card(d, (56, 452, 956, 904), fill=C.CARD_DARK, outline=C.ICE_BLUE, width=2, alpha=max(0.18, at))
        C.text(d, (90, 480), "最後尾（UTC-11）の顔ぶれは半分に減った", 27, fill=C.WHITE, kind="serif_b", alpha=max(0.25, at))

        places = [
            ("アピア（サモア）", False),
            ("ファカオフォ（トケラウ）", False),
            ("カントン（キリバス）", False),
            ("パゴパゴ（米領サモア）", True),
            ("ニウエ", True),
            ("ミッドウェー", True),
        ]
        a26 = C.ramp(t, t_2026 - 0.2, 0.4)
        for idx, (nm, keep) in enumerate(places):
            yy = 542 + idx * 50
            faded = (not keep) and (a26 > 0.3)
            col_t = C.MUTED if faded else (C.ICE_BLUE if keep and a26 > 0.3 else C.PAPER_WHITE)
            C.text(d, (108, yy), f"・{nm}", 24, fill=col_t, alpha=max(0.25, at))
            if faded:
                d.line([(106, yy + 14), (420, yy + 14)], fill=C.col_a(C.ANOMALY_RED, 0.85 * a26), width=3)
                C.text(d, (440, yy + 2), "日付変更線の西へ移動", 19, fill=C.RED_BRIGHT, alpha=a26)
            elif keep and a26 > 0.3:
                C.text(d, (440, yy + 2), "2026年も最後尾（UTC-11）", 19, fill=C.MINT_BRIGHT, alpha=a26)

        C.text(d, (90, 852), "終了時刻は変わらず：日本時間 12月26日 夜8時00分", 24, fill=C.WHITE, alpha=max(0.25, at))

        # 下段右: 日本の26日に続く「残り20時間」ライブ時計
        a20 = C.ramp(t, t_20h - 0.2, 0.4)
        C.card(d, (986, 452, 1864, 904), fill=C.PANEL_DARK, outline=C.ANOMALY_RED if t >= t_20h - 0.2 else C.GRID_COL, width=3 if t >= t_20h - 0.2 else 1, alpha=max(0.18, a20))
        C.text(d, (1022, 480), "日本で25日が終わってから、さらに20時間", 27, fill=C.WHITE, kind="serif_b", alpha=max(0.25, a20))

        # 00:00 JST -> 20:00 JST の進捗バー
        u_prog = C.ease((t - t_20h) / max(t_close - t_20h + 2.0, 1.0)) if t >= t_20h else 0.0
        cur_h = int(round(20 * u_prog))
        C.text(d, (1022, 548), f"東京（日本）：12月26日  {cur_h:02d}:00", 36, fill=C.PAPER_WHITE, kind="sans_xb", alpha=max(0.25, a20))
        pp_h = (cur_h + 4) % 24
        pp_day = 25 if cur_h < 20 else 26
        C.text(d, (1022, 608), f"パゴパゴ等  ：12月{pp_day}日  {pp_h:02d}:00", 36, fill=C.RED_BRIGHT if pp_day == 25 else C.MINT_BRIGHT, kind="sans_xb", alpha=max(0.25, a20))

        # 20時間プログレスバー
        bx0, bx1, by0, by1 = 1022, 1824, 686, 744
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=10, fill=C.col_a(C.BAR_BG, max(0.25, a20)), outline=C.col_a(C.GRID_COL, 0.6 * max(0.25, a20)), width=2)
        if u_prog > 0.01:
            d.rounded_rectangle((bx0, by0, bx0 + (bx1 - bx0) * u_prog, by1), radius=10, fill=C.col_a(C.ANOMALY_RED, 0.92 * a20))
        C.text(d, (bx0, 760), "12/26 00:00 (日本終了)", 19, fill=C.SILVER, alpha=max(0.25, a20))
        C.text(d, (bx1, 760), "12/26 20:00 (地球の25日終了)", 19, fill=C.RED_BRIGHT, anchor="ra", alpha=max(0.25, a20))

        C.text(d, (1022, 822), "日本の26日夜8時、パゴパゴ等3地点が午前0時を越えて", 23, fill=C.PAPER_WHITE, alpha=max(0.25, a20))
        C.text(d, (1022, 856), "地球上の12月25日はようやく幕を閉じる。", 23, fill=C.MINT_BRIGHT, alpha=max(0.25, a20))

        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_TZ_ONLY)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.18, 0.54, 0.88]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch06.mp4"))


if __name__ == "__main__":
    main()
