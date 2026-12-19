"""第4章: 丸一日進めたのに、クリスマスが延びたのは何分か — 冒頭伏せ字「＋15分」解禁と2026年1行除外検算。"""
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

    ch = C.Chapter(4)
    bg = C.dark_bg()

    t_1995 = ch.at(3)
    t_1994 = ch.at(6)
    t_15m = ch.at(8)
    t_dinner = ch.at(11)
    t_drop = ch.at(12)

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 4, "丸一日進めたのに、クリスマスが延びたのは何分か", "1994年（変更前） vs 1995年（変更後） 418地点実測比較", accent=C.ANOMALY_RED)

        # 上段: 1994年 vs 1995年 タイムラインバー比較（左端 19:00 vs 19:15 拡大表示）
        C.card(d, (56, 152, 1864, 520), fill=C.PANEL_DARK, outline=C.GRID_COL)
        C.text(d, (92, 174), "変更前（1994年）と変更後（1995年）の「12月25日の長さ」", 26, fill=C.SILVER)

        bar_r = 1810
        bar_l_95 = 460
        # 視覚的に左端15分を分かりやすく示すため左端を拡大（実際比率＋強調表示）
        bar_l_94 = 556

        # 1995年バー
        a95 = C.ramp(t, t_1995 - 0.2, 0.4)
        C.text(d, (92, 260), "1995年（変更後）", 28, fill=C.WHITE, anchor="lm", alpha=max(0.25, a95))
        C.text(d, (92, 294), "先頭：キリティマティ島", 19, fill=C.MINT_BRIGHT, anchor="lm", alpha=max(0.25, a95))
        d.rounded_rectangle((bar_l_95, 238, bar_r, 314), radius=8, fill=C.col_a(C.CARD_DARK, max(0.25, a95)), outline=C.col_a(C.WHITE, 0.85 * max(0.25, a95)), width=2)
        d.rectangle((bar_l_95, 238, bar_l_94, 314), fill=C.col_a(C.ANOMALY_RED, 0.95 * C.ramp(t, t_15m - 0.1)))
        C.text(d, ((bar_l_94 + bar_r) / 2, 276), "12/24 19:00 〜 12/26 20:00 JST  ＝  49時間", 30, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=max(0.25, a95))

        # 1994年バー
        a94 = C.ramp(t, t_1994 - 0.2, 0.4)
        C.text(d, (92, 396), "1994年（変更前）", 28, fill=C.SILVER, anchor="lm", alpha=max(0.2, a94))
        C.text(d, (92, 430), "先頭：旧首位（次章で公開）", 19, fill=C.ICE_BLUE, anchor="lm", alpha=max(0.2, a94))
        d.rounded_rectangle((bar_l_94, 374, bar_r, 450), radius=8, fill=C.col_a(C.CARD_DARK, max(0.2, a94)), outline=C.col_a(C.ICE_BLUE, 0.85 * max(0.2, a94)), width=2)
        C.text(d, ((bar_l_94 + bar_r) / 2, 412), "12/24 19:15 〜 12/26 20:00 JST  ＝  48時間45分", 30, fill=C.ICE_BLUE, kind="sans_xb", anchor="mm", alpha=max(0.2, a94))

        # 左端の差 15分 ブラケット
        if t >= t_15m - 0.15:
            a15 = C.ramp(t, t_15m - 0.15, 0.35)
            d.line([(bar_l_95, 326), (bar_l_95, 466)], fill=C.col_a(C.RED_BRIGHT, a15), width=3)
            d.line([(bar_l_94, 326), (bar_l_94, 466)], fill=C.col_a(C.RED_BRIGHT, a15), width=3)
            d.line([(bar_l_95, 480), (bar_l_94, 480)], fill=C.col_a(C.RED_BRIGHT, a15), width=4)
            C.text(d, ((bar_l_95 + bar_l_94) / 2, 496), "差 15分", 22, fill=C.RED_BRIGHT, kind="sans_xb", anchor="mm", alpha=a15)

        # 下段左: 冒頭の黒塗り「＋非公開」めくれ → 「たった 15分」
        u_rev = C.ramp(t, t_15m - 0.1, 0.55)
        C.card(d, (56, 548, 1084, 904), fill=C.CRIMSON_DARK if u_rev > 0.3 else C.CARD_DARK, outline=C.RED_BRIGHT, width=3)
        C.text(d, (96, 580), "島で進めた暦：＋24時間（丸一日）  →  世界のクリスマスが延びた長さ：", 24, fill=C.PAPER_WHITE)
        C.text(d, (96, 634), "たった 15 分", 98, fill=C.WHITE, kind="serif_b", stroke=4, alpha=max(0.15, u_rev))
        # 黒塗りスライド解除
        if u_rev < 0.99:
            sx = 92 + int(680 * u_rev)
            if sx < 770:
                d.rectangle((sx, 630, 774, 754), fill=C.col_a(C.PANEL_DARK, 1.0 - 0.4 * u_rev), outline=C.col_a(C.PAPER_WHITE, 0.7), width=2)
                if u_rev < 0.3:
                    C.text(d, (430, 692), "＋ 非 公 開", 54, fill=C.RED_BRIGHT, kind="serif_b", anchor="mm", alpha=1.0 - u_rev * 3.0)
        C.text(d, (96, 782), "49時間 − 48時間45分 ＝ わずか 15分間", 28, fill=C.PAPER_WHITE, alpha=u_rev)
        if t >= t_dinner - 0.15:
            ad = C.ramp(t, t_dinner - 0.15, 0.35)
            C.text(d, (96, 834), "夕食の支度でもう1品作れるくらいの長さしか増えていない", 25, fill=C.MINT_BRIGHT, alpha=ad)

        # 下段右: 2026年 1行除外の感度検算カード
        a_dr = C.ramp(t, t_drop - 0.2, 0.4)
        C.card(d, (1116, 548, 1864, 904), fill=C.PANEL_DARK, outline=C.ICE_BLUE, width=2, alpha=max(0.18, a_dr))
        C.text(d, (1152, 580), "2026年データで検算", 26, fill=C.ICE_BLUE, alpha=max(0.25, a_dr))
        C.text(d, (1152, 622), "キリティマティ島を1行だけ外すと…", 26, fill=C.WHITE, kind="serif_b", alpha=max(0.25, a_dr))
        d.line([(1152, 672), (1828, 672)], fill=C.col_a(C.GRID_COL, 0.5 * max(0.25, a_dr)), width=1)
        C.text(d, (1152, 698), "418地点 すべて ：  49時間00分", 28, fill=C.SILVER, alpha=max(0.25, a_dr))
        C.text(d, (1152, 750), "1行だけ除外   ：  48時間45分", 30, fill=C.RED_BRIGHT, kind="sans_xb", alpha=max(0.25, a_dr))
        C.text(d, (1152, 818), "今も昔も、世界への上乗せはぴったり 15分だけ", 23, fill=C.PAPER_WHITE, alpha=max(0.25, a_dr))

        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_TZ_ONLY)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.22, 0.60, 0.88]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch04.mp4"))


if __name__ == "__main__":
    main()
