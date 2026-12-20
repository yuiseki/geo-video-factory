"""第3章: 同じ国なのに、月曜日の電話がつながらない — キリバス 1994→1995 の日付変更線の移動。

画面の字は 28px 以上、主役の数字は 56px 以上。左の列は語りに合わせて 6 つの場面を入れ替え、
1 つの場面に札は 2〜3 個まで。右の地図は日付変更線の張り出しだけを動かす。
この章には 12月24日 / 25日 / 26日 の区別が出てこないので、赤・青・緑は使わず白と銀で組む。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

LX0, LX1 = 58, 868  # 左の列の左右


def fit_size(s: str, size: int, max_w: float, kind: str = "sans_b", floor: int = 28) -> int:
    """幅に収まるまで字を縮める (28px より小さくはしない)。"""
    while size > floor and C.get_font(kind, size).getlength(s) > max_w:
        size -= 2
    return size


def offset_card(d: ImageDraw.ImageDraw, y0: float, y1: float, name: str, value: str, a_card: float, a_value: float) -> None:
    """地点と時差の札 (1 枚に 1 地点)。地名 40px、時差 96px。"""
    if a_card <= 0.01:
        return
    C.card(d, (LX0, y0, LX1, y1), fill=C.PANEL_DARK, outline=C.GRID_COL, width=2, alpha=a_card)
    C.text(d, (LX0 + 32, y0 + 22), name, 40, fill=C.SILVER, alpha=a_card)
    C.text(d, (LX1 - 28, y1 - 22), value, 96, fill=C.WHITE, kind="sans_xb", anchor="rs", alpha=a_card * a_value)


def week_rows(d: ImageDraw.ImageDraw, y0: float, top: tuple, bottom: tuple, focus: set | None, a_bottom: float = 1.0) -> None:
    """2 地点の同じ瞬間の曜日を上下に並べる。top / bottom = (見出し, [(曜日, 開いているか), ...])。

    開いている日は白い札、休みは暗い札。focus に入っていない列は薄くする。
    """
    cw, gap, chh = 124, 12, 110
    for r, (label, cells) in enumerate((top, bottom)):
        ar = 1.0 if r == 0 else a_bottom
        ly = y0 + r * 180
        C.text(d, (LX0, ly + 20), label, 36, fill=C.SILVER, anchor="lm", alpha=ar)
        for i, (day, is_open) in enumerate(cells):
            a = ar * (1.0 if (focus is None or i in focus) else 0.32)
            x0 = LX0 + i * (cw + gap)
            box = (x0, ly + 50, x0 + cw, ly + 50 + chh)
            if is_open:
                d.rounded_rectangle(box, radius=10, fill=C.col_a(C.PAPER_WHITE, 0.96 * a))
                C.text(d, (x0 + cw / 2, ly + 50 + chh / 2), day, 60, fill=C.PANEL_DARK, kind="sans_xb", anchor="mm", alpha=a)
            else:
                d.rounded_rectangle(box, radius=10, fill=C.col_a(C.CARD_DARK, a), outline=C.col_a(C.GRID_COL, 0.8 * a), width=2)
                C.text(d, (x0 + cw / 2, ly + 50 + 38), day, 44, fill=C.SILVER, kind="sans_xb", anchor="mm", alpha=a)
                C.text(d, (x0 + cw / 2, ly + 50 + 84), "休み", 28, fill=C.SILVER, anchor="mm", alpha=a)
    if focus is not None and focus:
        i0, i1 = min(focus), max(focus)
        for r in range(2):
            d.rounded_rectangle((LX0 + i0 * (cw + gap) - 7, y0 + r * 180 + 43, LX0 + i1 * (cw + gap) + cw + 7, y0 + r * 180 + 50 + chh + 7),
                                radius=14, outline=C.col_a(C.WHITE, 0.95 * (1.0 if r == 0 else a_bottom)), width=4)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    ap.add_argument("--keyframes", action="store_true")
    args = ap.parse_args()

    ch = C.Chapter(3)
    earth = C.load_pacific_earth_dark()
    bg = C.dark_bg()

    # 右の地図 (経度と緯度の縮尺をそろえる)
    map_x, map_y, map_w, map_h = 900, 140, 966, 765
    lon0, lon1, lat_max = 150.0, 230.0, 30.0
    lat_min = lat_max - map_h * (lon1 - lon0) / map_w
    vw = C.WorldView(earth, lon0=lon0, lon1=lon1, lat_max=lat_max, lat_min=lat_min, out_w=map_w, out_h=map_h)
    map_base = vw.draw_grid(vw.base, step_lon=10.0, step_lat=10.0)

    t_rewind = ch.at(3, "トケエオ")   # 時計を 1994 年まで巻き戻す
    t_work = ch.at(8)
    t_shift = ch.at(12)
    t_bulge = ch.at(12, "ヒズケダケオ")
    t_clock = ch.at(13, "キリティマティトオノ")
    t_jump = ch.at(14, "ヒズケワ")
    t_tarawa = ch.at(16)
    t_align = ch.at(19)

    def P(lat: float, lon: float) -> tuple[float, float]:
        return vw.xy(lat, lon, map_x, map_y)

    def draw_map(d: ImageDraw.ImageDraw, t: float) -> None:
        d.rectangle((map_x, map_y, map_x + map_w, map_y + map_h), outline=C.col_a(C.GRID_COL, 0.75), width=2)

        # 日付変更線の張り出し: いま (1995年から) = 1、1994年まで = 0
        if t < t_bulge:
            mu = 1.0 - C.ease((t - t_rewind) / 1.8)
        else:
            mu = C.ease((t - t_bulge) / 1.8)
        after = t >= t_bulge
        b = 180.0 + (209.5 - 180.0) * mu
        p3 = (C.lerp(-5.0, -11.5, mu), b)
        p4 = (C.lerp(-15.0, -11.5, mu), 187.5)
        line = [(lat_max, 180.0), (6.0, 180.0), (5.0, b), p3, p4, (-25.0, 187.5), (lat_min, 184.4)]
        if mu > 0.01:
            poly = [P(6.0, 180.0), P(5.0, b), P(*p3), P(*p4), P(-15.0, 187.5), P(-5.0, 180.0)]
            d.polygon(poly, fill=C.col_a(C.WHITE, 0.09 * mu))
            if after:  # 1994年までの線を薄く残す
                C.draw_dashed_polyline(d, [P(6.0, 180.0), P(-5.0, 180.0), P(-15.0, 187.5)], C.col_a(C.SILVER, 0.55), width=2, dash=10.0, gap=8.0)
        d.line([P(la, lo) for la, lo in line], fill=C.col_a(C.WHITE, 0.95), width=4, joint="curve")

        bx, by = P(5.0, 194.75)
        if t < t_rewind:
            C.text(d, (bx, by - 30), "日付変更線", 30, fill=C.WHITE, anchor="mm", stroke=4)
        elif after:
            C.text(d, (bx, by - 30), "1995年からの日付変更線", 30, fill=C.WHITE, anchor="mm", stroke=4, alpha=C.ramp(t, t_bulge + 1.4))
        else:
            lx, _ = P(0.0, 180.0)
            C.text(d, (lx - 14, map_y + 50), "1994年までの日付変更線", 30, fill=C.WHITE, anchor="rm", stroke=4,
                   alpha=C.ramp(t, ch.at(5, "ヒズケヘンコオセンガ") - 0.2))

        # キリバス共和国の東西の広がり (1994 年の話のあいだ)
        a_k = C.ramp(t, ch.at(4, "キリバスキョオワコクワ") - 0.2) * (1.0 - C.ramp(t, t_shift - 0.3))
        if a_k > 0.01:
            (x0, yb), (x1, _) = P(9.0, 169.0), P(9.0, 210.0)
            wc = C.col_a(C.SILVER, a_k)
            d.line([(x0, yb), (x1, yb)], fill=wc, width=3)
            d.line([(x0, yb - 14), (x0, yb + 14)], fill=wc, width=3)
            d.line([(x1, yb - 14), (x1, yb + 14)], fill=wc, width=3)
            C.text(d, (x1 - 150, yb - 36), "キリバス共和国", 34, fill=C.WHITE, anchor="mm", stroke=4, alpha=a_k)

        # 地点
        tx, ty = P(1.42, 173.0)
        cx, cy = P(-2.78, -171.72)
        kx, ky = P(1.87, -157.33)
        px, py = P(-14.27, -170.70)

        a_pp = C.ramp(t, ch.at(2, "パゴパゴワ") - 0.2) * (1.0 - C.ramp(t, t_rewind - 0.25, 0.5))
        C.draw_target_ring(d, px, py, 14, C.SILVER, alpha=a_pp, pulse_phase=t * 0.6)
        C.text(d, (px + 28, py - 2), "パゴパゴ", 30, fill=C.WHITE, anchor="lm", stroke=4, alpha=a_pp)
        C.text(d, (px + 28, py + 36), "−11時間", 30, fill=C.SILVER, anchor="lm", stroke=4, alpha=a_pp)

        a_tw = C.ramp(t, ch.at(4, "キリバスキョオワコクワ") - 0.2)
        C.draw_target_ring(d, tx, ty, 14, C.PAPER_WHITE, alpha=0.95 * a_tw, pulse_phase=t * 0.6)
        C.text(d, (tx + 66, ty + 40), "首都タラワ", 30, fill=C.WHITE, anchor="rm", stroke=4, alpha=a_tw)
        C.text(d, (tx + 66, ty + 78), "＋12時間", 30, fill=C.SILVER, anchor="rm", stroke=4,
               alpha=C.ramp(t, ch.at(6, "シュトタラワノ") - 0.2))

        a_cn = C.ramp(t, t_tarawa - 0.3, 0.4)
        C.draw_target_ring(d, cx, cy, 12, C.SILVER, alpha=a_cn, pulse_phase=t * 0.5)
        C.text(d, (cx, cy + 38), "カントン島", 30, fill=C.WHITE, anchor="mm", stroke=4, alpha=a_cn)

        plus14 = t < t_rewind or (after and mu > 0.75)
        C.draw_target_ring(d, kx, ky, 16, C.WHITE, alpha=0.96, pulse_phase=t * 0.8, crosshair=plus14)
        C.text(d, (kx + 70, ky + 40), "キリティマティ島", 28, fill=C.WHITE, anchor="rm", stroke=4)  # カントン島の印を避けて 28px
        if plus14:
            C.text(d, (kx + 70, ky + 78), "＋14時間", 30, fill=C.WHITE, anchor="rm", stroke=4)
        elif t >= ch.at(6, "ヒガシガワノ") - 0.2:
            C.text(d, (kx + 70, ky + 78), "−10時間", 30, fill=C.SILVER, anchor="rm", stroke=4,
                   alpha=C.ramp(t, ch.at(6, "ヒガシガワノ") - 0.2))

    # ---- 左の列の場面 ----
    def left_why49(d: ImageDraw.ImageDraw, t: float) -> None:
        """25時間の幅: 先頭 +14、最後尾 -11。24 + 25 = 49。"""
        offset_card(d, 150, 340, "先頭 キリティマティ島", "＋14時間",
                    C.ramp(t, ch.at(1, "キリティマティトオノ") - 0.2), C.ramp(t, ch.at(1, "プラスジュウ") - 0.2))
        offset_card(d, 356, 546, "最後尾 パゴパゴ", "−11時間",
                    C.ramp(t, ch.at(2, "パゴパゴワ") - 0.2), C.ramp(t, ch.at(2, "マイナスジュウ") - 0.2))
        a_d = C.ramp(t, ch.at(2, "サガ") - 0.2)
        C.text(d, (LX0, 640), "時差の幅", 44, fill=C.SILVER, anchor="lm", alpha=a_d)
        C.text(d, (LX1, 636), "25時間", 100, fill=C.WHITE, kind="sans_xb", anchor="rm", alpha=a_d)
        a_e = C.ramp(t, ch.at(2, "アルカラ") - 0.2)
        d.line([(LX0, 716), (LX1, 716)], fill=C.col_a(C.GRID_COL, 0.6 * a_e), width=2)
        C.text(d, ((LX0 + LX1) / 2, 812), "24 ＋ 25 ＝ 49時間", 88, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a_e)

    def left_1994(d: ImageDraw.ImageDraw, t: float) -> None:
        """1994 年: 同じ国で +12 と -10、日付が丸 1 日ちがう。"""
        C.text(d, (LX0, 216), "1994年", 120, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=C.ramp(t, ch.at(3, "セン") - 0.2))
        a_w = C.ramp(t, ch.at(6, "シュトタラワノ") - 0.2)
        offset_card(d, 300, 474, "西 首都タラワ", "＋12時間", a_w, C.ramp(t, ch.at(6, "プラスジュウ") - 0.2))
        a_e = C.ramp(t, ch.at(6, "ヒガシガワノ") - 0.2)
        offset_card(d, 490, 664, "東 キリティマティ島", "−10時間", a_e, C.ramp(t, ch.at(6, "マイナス") - 0.2))
        a_c = C.ramp(t, ch.at(7, "ヒズケガ") - 0.2)
        C.text(d, (LX0, 738), "同じ国なのに日付が", 44, fill=C.SILVER, anchor="lm", alpha=a_c)
        C.text(d, (LX0, 834), "丸1日ちがう", 96, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a_c)

    def left_week(d: ImageDraw.ImageDraw, t: float) -> None:
        """平日の曜日くらべ: 同時に開くのは週 4 日。"""
        tarawa = [("月", True), ("火", True), ("水", True), ("木", True), ("金", True), ("土", False)]
        kiri = [("日", False), ("月", True), ("火", True), ("水", True), ("木", True), ("金", True)]
        if t >= ch.at(11) - 0.2:
            focus = {1, 2, 3, 4}
        elif t >= ch.at(10) - 0.2:
            focus = {5}
        elif t >= ch.at(9) - 0.2:
            focus = {0}
        else:
            focus = None
        week_rows(d, 150, ("首都タラワ 朝9時", tarawa), ("同じ瞬間のキリティマティ島 午前11時", kiri), focus)
        a = C.ramp(t, ch.at(11, "イッシュウカンニ") - 0.2)
        C.text(d, (LX0, 610), "役所が同じ平日に開く日", 44, fill=C.SILVER, anchor="lm", alpha=a)
        C.text(d, (LX0, 752), "1週間に4日", 124, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a)

    def left_jump(d: ImageDraw.ImageDraw, t: float) -> None:
        """キリティマティ島の時計: 12月30日 23:59:59 の次が 1995年1月1日 00:00:00。"""
        C.text(d, (LX0, 176), "1994年の年末", 40, fill=C.SILVER, anchor="lm")
        C.text(d, (LX0, 244), "東の島々の日付だけを1日進める", 52, fill=C.WHITE, kind="serif_b", anchor="lm",
               alpha=C.ramp(t, t_bulge - 0.2))
        a_c = C.ramp(t, t_clock - 0.2)
        if a_c > 0.01:
            ju = C.ramp(t, t_jump, 0.25)  # 1 秒で切り替わる
            C.card(d, (LX0, 300, LX1, 640), fill=C.PANEL_DARK, outline=C.WHITE if ju > 0.5 else C.GRID_COL,
                   width=4 if ju > 0.5 else 2, alpha=a_c)
            C.text(d, (LX0 + 32, 322), "キリティマティ島の時計", 36, fill=C.SILVER, alpha=a_c)
            for date_s, time_s, a in (("1994年12月30日", "23:59:59", 1.0 - ju), ("1995年1月1日", "00:00:00", ju)):
                C.text(d, (LX0 + 32, 386), date_s, 60, fill=C.WHITE, kind="sans_xb", alpha=a_c * a)
                C.text(d, (LX0 + 32, 616), time_s, 136, fill=C.WHITE, kind="sans_xb", anchor="ls", alpha=a_c * a)
            # 日付の並び: 12月31日 が抜ける
            a_s = C.ramp(t, t_jump + 0.3, 0.4)
            if a_s > 0.01:
                for i, (lbl, skipped) in enumerate((("12月30日", False), ("12月31日", True), ("1月1日", False))):
                    x0 = LX0 + i * 276
                    box = (x0, 670, x0 + 258, 776)
                    if skipped:
                        d.rounded_rectangle(box, radius=10, fill=C.col_a(C.CARD_DARK, a_s), outline=C.col_a(C.GRID_COL, 0.8 * a_s), width=2)
                        C.text(d, (x0 + 129, 723), lbl, 44, fill=C.MUTED, kind="sans_xb", anchor="mm", alpha=a_s)
                        d.line([(x0 + 18, 723), (x0 + 240, 723)], fill=C.col_a(C.WHITE, a_s), width=6)
                    else:
                        d.rounded_rectangle(box, radius=10, fill=C.col_a(C.PAPER_WHITE, 0.96 * a_s))
                        C.text(d, (x0 + 129, 723), lbl, 44, fill=C.PANEL_DARK, kind="sans_xb", anchor="mm", alpha=a_s)
            C.text(d, (LX0, 846), "大みそかが1日まるごと無い", 56, fill=C.WHITE, kind="serif_b", anchor="lm",
                   alpha=C.ramp(t, ch.at(15, "オオミソカガ") - 0.2))

    def island_clock(d: ImageDraw.ImageDraw, y0: float, name: str, verdict: str, date_s: str, times: str, a: float) -> None:
        if a <= 0.01:
            return
        C.card(d, (LX0, y0, LX1, y0 + 310), fill=C.PANEL_DARK, outline=C.GRID_COL, width=2, alpha=a)
        C.text(d, (LX0 + 32, y0 + 22), name, 44, fill=C.WHITE, alpha=a)
        C.text(d, (LX1 - 28, y0 + 136), verdict, 32, fill=C.SILVER, anchor="rm", alpha=a)
        C.text(d, (LX0 + 32, y0 + 104), date_s, 56, fill=C.WHITE, kind="sans_xb", alpha=a)
        size = fit_size(times, 76, LX1 - LX0 - 64, kind="sans_xb")
        C.text(d, (LX0 + 32, y0 + 284), times, size, fill=C.WHITE, kind="sans_xb", anchor="ls", alpha=a)

    def left_others(d: ImageDraw.ImageDraw, t: float) -> None:
        """同じ瞬間のタラワとカントン島: 日付は飛ばない。"""
        C.text(d, (LX0, 186), "同じ瞬間の ほかの島", 50, fill=C.WHITE, kind="serif_b", anchor="lm")
        island_clock(d, 240, "首都タラワ", "日付は飛ばない", "1994年12月31日", "21:59:59 → 22:00:00", C.ramp(t, ch.at(17) - 0.2))
        island_clock(d, 570, "カントン島（−11時間）", "切り替えは別の時刻", "1994年12月30日", "22:59:59 → 23:00:00", C.ramp(t, ch.at(18) - 0.2))

    def left_aligned(d: ImageDraw.ImageDraw, t: float) -> None:
        """変更後: タラワの月曜朝9時 = キリティマティ島の月曜午前11時。"""
        C.text(d, (LX0, 186), "キリティマティ島は ＋14時間へ", 50, fill=C.WHITE, kind="serif_b", anchor="lm")
        days = [(c, True) for c in "月火水木金"]
        a_b = C.ramp(t, ch.at(19, "キリティマティノ") - 0.2)
        week_rows(d, 250, ("首都タラワ 朝9時", days), ("同じ瞬間のキリティマティ島 午前11時", days), None, a_bottom=a_b)
        a = C.ramp(t, ch.at(19, "ソロウ") - 0.2)
        C.text(d, (LX0, 700), "月曜から金曜まで", 52, fill=C.SILVER, anchor="lm", alpha=a)
        C.text(d, (LX0, 806), "曜日がそろう", 100, fill=C.WHITE, kind="sans_xb", anchor="lm", alpha=a)

    scenes = [(0.0, left_why49), (t_rewind, left_1994), (t_work, left_week), (t_shift, left_jump),
              (t_tarawa, left_others), (t_align, left_aligned)]

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        im.paste(map_base, (map_x, map_y))
        d = ImageDraw.Draw(im, "RGBA")
        draw_map(d, t)

        k = max(i for i, (t0, _) in enumerate(scenes) if t >= t0 - 0.25 or i == 0)
        u = C.ramp(t, scenes[k][0] - 0.25, 0.5)
        if k > 0 and u < 1.0:  # 左の列の場面の入れ替え
            prev = im.copy()
            scenes[k - 1][1](ImageDraw.Draw(prev, "RGBA"), t)
            scenes[k][1](d, t)
            im = Image.blend(prev, im, u)
            d = ImageDraw.Draw(im, "RGBA")
        else:
            scenes[k][1](d, t)

        C.header(d, 3, "同じ国なのに、月曜日の電話がつながらない", "キリバス共和国 1994→1995 日付変更線の移動と大みそかスキップ", accent=C.ANOMALY_RED)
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
