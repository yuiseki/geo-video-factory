"""第2章: 「24時間たす24時間」を実測すると、何時間になるのか — IANA 418地点の帯と 49時間 / 50時間。

画面の字は 28px 以上、主役の数字は 56px 以上。答え (49時間) の前は 2 つの場面 (48時間？の式 → 418地点を数える)
だけで、すぐ 418 地点の帯を大きく出す。数えた物の決め方、zone.tab と zone1970.tab の検算、50時間の話は
答えのあとに帯の下の札で見せ、最後に「日本の25日が終わったあとの20時間」を帯の上で先に見せる。
帯はどれも「その地点の 12月25日」なので赤 (1 色 1 意味)。先頭、東京、最後尾は明るい赤で示す。
"""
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

    t_data = ch.at(2)
    t_gantt = ch.at(3)
    t_49 = ch.at(7, "ゴオケエ")
    t_gap = ch.at(9)
    t_fill = ch.at(10)
    t_all = ch.at(11)
    t_def = ch.at(12)
    t_src = ch.at(13)
    t_50 = ch.at(15)
    t_etc = ch.at(16)
    t_ext = ch.at(17, "コレオ")
    t_sea = ch.at(18)
    t_end = ch.at(19)
    t_teaser = ch.at(20)

    def win(t: float, t_in: float, t_out: float) -> float:
        """t_in で現れ、t_out の手前で引っ込む札の濃さ。"""
        return C.ramp(t, t_in - 0.2, 0.4) * (1.0 - C.ramp(t, t_out - 0.45, 0.3))

    def scene_guess(im: Image.Image, t: float) -> None:
        """素朴な見積もり: 24時間 + 24時間 = 48時間？"""
        d = ImageDraw.Draw(im, "RGBA")
        C.text(d, (W2, 250), "12月25日は 全部で何時間？", 84, fill=C.WHITE, kind="serif_b", anchor="mm",
               alpha=C.ramp(t, ch.at(0, "ジュウニガツ") - 0.2))
        a1 = C.ramp(t, ch.at(1) - 0.2)
        a2 = C.ramp(t, ch.at(1, "チキュウオ") - 0.2)
        a3 = C.ramp(t, ch.at(1, "タシテ") - 0.2)
        C.text(d, (360, 540), "24時間", 124, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a1)
        C.text(d, (360, 664), "1日", 44, fill=C.SILVER, anchor="mm", alpha=a1)
        C.text(d, (630, 536), "＋", 96, fill=C.SILVER, kind="sans_xb", anchor="mm", alpha=a2)
        C.text(d, (900, 540), "24時間", 124, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a2)
        C.text(d, (900, 664), "地球一周の時差", 44, fill=C.SILVER, anchor="mm", alpha=a2)
        C.text(d, (1170, 536), "＝", 96, fill=C.SILVER, kind="sans_xb", anchor="mm", alpha=a3)
        C.text(d, (1520, 540), "48時間？", 124, fill=C.RED_BRIGHT, kind="sans_xb", anchor="mm", alpha=a3)

    def scene_data(im: Image.Image, t: float) -> None:
        """数えた物: 世界中のスマートフォンやパソコンが使う時刻のデータの 418 地点。"""
        d = ImageDraw.Draw(im, "RGBA")
        C.card(d, (240, 200, 1680, 880), fill=C.PANEL_DARK, outline=C.WHITE, width=3)
        C.text(d, (W2, 290), "スマートフォンやパソコンが使う 時刻のデータ", 52, fill=C.SILVER, anchor="mm")
        C.text(d, (W2, 520), "418地点", 230, fill=C.WHITE, kind="sans_xb", anchor="mm")
        a2 = C.ramp(t, ch.at(2, "ジュウニガツ") - 0.2, 0.4)
        C.text(d, (W2 - 20, 770), "12月25日", 84, fill=C.RED_BRIGHT, kind="sans_xb", anchor="rm", alpha=a2)
        C.text(d, (W2 + 10, 774), "を数える", 68, fill=C.WHITE, anchor="lm", alpha=a2)

    def scene_gantt(im: Image.Image, t: float) -> None:
        """418 地点の 12月25日 を日本時間で重ねた帯。49時間、すき間、50時間の順に見せる。"""
        d = ImageDraw.Draw(im, "RGBA")
        shrink = C.ramp(t, t_def - 0.3, 0.6) * (1.0 - C.ramp(t, t_teaser - 0.3, 0.6))
        g_top = 140
        g_bot = C.lerp(905.0, 560.0, shrink)
        C.card(d, (54, g_top, 1866, g_bot), fill=C.PANEL_DARK, outline=C.GRID_COL)

        gx0, gx1 = 400, 1826
        gy0, gy1 = g_top + 136, g_bot - 62

        def tx_of(h: float) -> float:  # h = 12/24 19:00 JST からの時間
            return gx0 + (h / 50.0) * (gx1 - gx0)

        # 上の帯: いま見ているものの名前 (時間で入れ替え) と合計
        in_gap_demo = t_gap <= t < t_fill
        if in_gap_demo:
            title = "先頭と最後尾の2地点だけ"
        elif t_fill <= t < t_all:
            title = "途中の416地点も12月25日"
        else:
            title = "418地点の12月25日（日本時間）"
        C.text(d, (84, g_top + 68), title, 40, fill=C.SILVER, anchor="lm")
        a49 = C.ramp(t, t_49 - 0.15, 0.35) * (1.0 - shrink)
        if a49 > 0.01:
            C.text(d, (1836, g_top + 112), "49時間", 100, fill=C.WHITE, kind="sans_xb", anchor="rs", alpha=a49)
            C.text(d, (1500, g_top + 72), "2日と1時間", 44, fill=C.SILVER, anchor="rm",
                   alpha=a49 * C.ramp(t, ch.at(8, "フツカト") - 0.2))

        # 端の時刻 (語りが言う順に出す)
        a_s = C.ramp(t, ch.at(4) - 0.2)
        a_e = C.ramp(t, ch.at(6) - 0.2)
        d.line([(tx_of(0), gy0 - 6), (tx_of(0), gy1 + 8)], fill=C.col_a(C.WHITE, 0.7 * a_s), width=2)
        C.text(d, (tx_of(0), gy1 + 34), "24日 夜7時", 30, fill=C.WHITE, anchor="lm", alpha=a_s)
        d.line([(tx_of(49), gy0 - 6), (tx_of(49), gy1 + 8)], fill=C.col_a(C.WHITE, 0.7 * a_e), width=2)
        C.text(d, (tx_of(49) + 26, gy1 + 34), "26日 夜8時", 30, fill=C.WHITE, anchor="rm", alpha=a_e)

        # 帯 (時差の種類ごとに 1 本)。すき間を見せる間は途中の地点を薄くする
        mid_alpha = 0.10 if in_gap_demo else 0.8
        sweep_u = C.ease_out(C.clamp01((t - t_gantt) / 3.8))
        n_bands = len(unique_offs)
        n_vis = max(1, int(round(n_bands * sweep_u)))
        bh = (gy1 - gy0) / float(n_bands + 3)
        a_last = C.ramp(t, ch.at(5, "サイコオビワ") - 0.2)
        a_tokyo = C.ramp(t, t_fill - 0.2)

        for idx in range(n_vis):
            off_h = unique_offs[idx]
            s_h = 14.0 - off_h
            by0 = gy0 + idx * bh
            by1 = by0 + max(bh - 2.0, 3.0)
            cy = (by0 + by1) / 2
            is_first = idx == 0
            is_last = idx == n_bands - 1
            is_tokyo = abs(off_h - 9.0) < 0.01
            if is_first or (is_last and a_last > 0.5) or (is_tokyo and a_tokyo > 0.5):
                c_b, al = C.RED_BRIGHT, 1.0
            else:
                c_b, al = C.ANOMALY_RED, mid_alpha
            d.rectangle((tx_of(s_h), by0, tx_of(s_h + 24.0), by1), fill=C.col_a(c_b, al))
            if is_first:
                C.text(d, (84, cy), "キリティマティ島", 30, fill=C.WHITE, anchor="lm")
            elif is_tokyo:
                C.text(d, (84, cy), "東京", 30, fill=C.WHITE, anchor="lm", alpha=a_tokyo)
            elif is_last:
                if shrink < 0.5:
                    for k, nm in enumerate(("パゴパゴ", "ニウエ", "ミッドウェー")):
                        C.text(d, (84, cy - 72 + 36 * k), nm, 30, fill=C.WHITE, anchor="lm", alpha=a_last)
                else:
                    C.text(d, (84, cy), "パゴパゴなど3地点", 30, fill=C.WHITE, anchor="lm")

        if in_gap_demo:
            ga = C.ramp(t, t_gap + 5.2, 0.4)  # 語りが「夜7時から8時のあいだに」と言うあたり
            d.rectangle((tx_of(24), gy0 - 4, tx_of(25), gy1 - 2 * bh), fill=C.col_a(C.WHITE, 0.18 * ga),
                        outline=C.col_a(C.WHITE, ga), width=3)
            C.text(d, (tx_of(25) + 24, (gy0 + gy1) / 2 - 90), "1時間のすき間", 56, fill=C.WHITE, kind="sans_xb",
                   anchor="lm", stroke=5, alpha=ga)
            C.text(d, (tx_of(24.5), gy1 + 34), "25日 夜7時〜8時", 30, fill=C.WHITE, anchor="mm", alpha=ga)

        # Etc/GMT+12 (UTC-12) を足したときの 1 本: 12/25 21:00 〜 12/26 21:00 JST
        a_x = C.ramp(t, t_ext - 0.2, 0.5) * (1.0 - C.ramp(t, t_teaser - 0.4, 0.3))
        if a_x > 0.01:
            ey0 = gy0 + (n_bands + 0.6) * bh
            d.rectangle((tx_of(26), ey0, tx_of(50), ey0 + 2 * bh), fill=C.col_a(C.ANOMALY_RED, 0.35 * a_x),
                        outline=C.col_a(C.WHITE, a_x), width=2)

        # 下段: 49時間 と 50時間 の比べ (50時間の話のあいだだけ)
        a_d = win(t, t_def, t_src)
        if a_d > 0.01:
            C.card(d, (54, 580, 1866, 905), fill=C.CARD_DARK, outline=C.WHITE, width=3, alpha=a_d)
            C.text(d, (96, 640), "数えたもの", 40, fill=C.SILVER, anchor="lm", alpha=a_d)
            C.text(d, (96, 742), "418地点のどこか1か所でも", 72, fill=C.WHITE, kind="serif_b", anchor="lm", alpha=a_d)
            C.text(d, (96, 842), "12月25日", 72, fill=C.RED_BRIGHT, kind="serif_b", anchor="lm", alpha=a_d)
            C.text(d, (96 + C.get_font("serif_b", 72).getlength("12月25日"), 842), "である時間", 72, fill=C.WHITE, kind="serif_b", anchor="lm", alpha=a_d)

        # 下段: 使ったデータと検算 (IANA の zone.tab 418地点、zone1970.tab 312地点)
        a_z = win(t, t_src, t_50)
        if a_z > 0.01:
            C.card(d, (54, 580, 940, 905), fill=C.CARD_DARK, outline=C.WHITE, width=3, alpha=a_z)
            C.text(d, (88, 602), "IANA の一覧 zone.tab", 38, fill=C.SILVER, alpha=a_z)
            C.text(d, (88, 800), "418地点", 124, fill=C.WHITE, kind="sans_xb", anchor="ls", alpha=a_z)
            C.text(d, (88, 884), "24日 夜7時 〜 26日 夜8時", 34, fill=C.SILVER, anchor="ls", alpha=a_z)
            ar = a_z * C.ramp(t, ch.at(14) - 0.2, 0.4)
            C.card(d, (980, 580, 1866, 905), fill=C.CARD_DARK, outline=C.GRID_COL, width=2, alpha=ar)
            C.text(d, (1014, 602), "別の一覧 zone1970.tab で検算", 38, fill=C.SILVER, alpha=ar)
            C.text(d, (1014, 800), "312地点", 124, fill=C.SILVER, kind="sans_xb", anchor="ls", alpha=ar)
            C.text(d, (1014, 884), "最初と最後の時刻が一致", 34, fill=C.WHITE, anchor="ls",
                   alpha=ar * C.ramp(t, ch.at(14, "サイショト") - 0.2, 0.4))

        # 先出し: 東京の 12月25日 が終わってから (26日 午前0時)、最後尾が終わるまで (26日 夜8時) の 20時間
        a_t = C.ramp(t, ch.at(20, "チキュウノ") - 0.3, 0.5)
        if a_t > 0.01:
            x29, x49 = tx_of(29), tx_of(49)
            d.rectangle((x29, gy0 - 6, x49, gy1 + 4), fill=C.col_a(C.PANEL_DARK, 0.45 * a_t), outline=C.col_a(C.WHITE, a_t), width=4)
            C.text(d, ((x29 + x49) / 2, (gy0 + gy1) / 2 - 70), "日本の25日が終わったあと", 44, fill=C.WHITE, anchor="mm", stroke=5, alpha=a_t)
            C.text(d, ((x29 + x49) / 2, (gy0 + gy1) / 2 + 50), "20時間", 150, fill=C.WHITE, kind="sans_xb", anchor="mm", stroke=6, alpha=a_t)
            C.text(d, (x29, gy1 + 34), "26日 午前0時", 30, fill=C.WHITE, anchor="mm", alpha=a_t)

        a50 = win(t, t_50, t_teaser)
        if a50 > 0.01:
            final = C.ramp(t, t_end - 0.2, 0.5)
            C.card(d, (54, 580, 940, 905), fill=C.CARD_DARK, outline=C.RED_BRIGHT, width=2 + int(round(2 * final)), alpha=a50)
            C.text(d, (88, 602), "人が暮らす418地点", 38, fill=C.SILVER, alpha=a50)
            C.text(d, (88, 800), "49時間", 124, fill=C.WHITE, kind="sans_xb", anchor="ls", alpha=a50)
            C.text(d, (88, 884), "24日 夜7時 〜 26日 夜8時", 34, fill=C.SILVER, anchor="ls", alpha=a50)

            ar = a50 * C.lerp(1.0, 0.45, final)
            C.card(d, (980, 580, 1866, 905), fill=C.CARD_DARK, outline=C.GRID_COL, width=2, alpha=ar)
            top = "Etc/GMT+12 を含めると" if t >= t_etc + 2.0 else "紹介されることもある数字"
            C.text(d, (1014, 602), top, 38, fill=C.SILVER, alpha=ar)
            C.text(d, (1014, 800), "50時間", 124, fill=C.SILVER, kind="sans_xb", anchor="ls", alpha=ar)
            if t >= t_sea:
                C.text(d, (1014, 884), "海の上や無人の領域向けの時間帯", 34, fill=C.WHITE, anchor="ls", alpha=ar * C.ramp(t, t_sea + 1.8))
            else:
                C.text(d, (1014, 884), "終わりが 26日 夜9時に延びる", 34, fill=C.WHITE, anchor="ls", alpha=ar * a_x)

    W2 = C.W / 2
    scenes = [(0.0, scene_guess), (t_data, scene_data), (t_gantt, scene_gantt)]

    def frame(t: float) -> Image.Image:
        k = max(i for i, (t0, _) in enumerate(scenes) if t >= t0 - 0.25 or i == 0)
        im = bg.copy()
        scenes[k][1](im, t)
        u = C.ramp(t, scenes[k][0] - 0.25, 0.5)
        if k > 0 and u < 1.0:  # 場面の入れ替え
            prev = bg.copy()
            scenes[k - 1][1](prev, t)
            im = Image.blend(prev, im, u)
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 2, "「24時間たす24時間」を実測すると、何時間か", "IANA Time Zone Database (2026f / zone.tab 418地点) の実測", accent=C.ANOMALY_RED)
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
