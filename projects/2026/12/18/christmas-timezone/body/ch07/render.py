"""第7章: 世界のクリスマスを15分延ばした島 — 右に太平洋の地図 (東京・キリティマティ島・チャタム諸島・パゴパゴ)、左は語りに合わせて入れ替わる札。

左の札: 49時間 → 2つの島と15分 → 12月25日 夜7時の3つの日付 → さらに20時間 → 地理異変探索室の結び。
画面の字は 28px 以上。色は 青 = 12月24日、赤 = 12月25日、緑 = 12月26日 (日本時間 12月25日 夜7時の各地の日付)。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

# 日付変更線 (模式)。南側は第5章の地図と同じく、チャタム諸島の東 (西経172.5度) を通してから180度へ戻す。
IDL_PTS = [
    (66.0, 191.0), (52.0, 180.0), (20.0, 180.0),
    (6.0, 180.0), (5.0, 209.5), (-11.5, 209.5),
    (-11.5, 187.5), (-45.0, 187.5), (-51.5, 180.0), (-60.0, 180.0),
]


def win(t: float, t_in: float, t_out: float | None = None) -> float:
    """t_in で現れ、t_out の手前で引っ込む札の濃さ (入れ替えで重ならない)。"""
    a = C.ramp(t, t_in - 0.2, 0.4)
    if t_out is not None:
        a *= 1.0 - C.ramp(t, t_out - 0.55, 0.3)
    return a


def rich(d: ImageDraw.ImageDraw, x: float, y: float, parts: list[tuple[str, int, tuple[int, int, int], str]], alpha: float = 1.0, center: bool = False) -> None:
    """色や大きさの違う字を 1 行に並べる (下端そろえ)。parts は (文字, 大きさ, 色, 字体)。"""
    widths = [C.get_font(k, sz).getlength(s) for s, sz, _, k in parts]
    cx = x - sum(widths) / 2 if center else x
    for (s, sz, col, k), w in zip(parts, widths):
        C.text(d, (cx, y), s, sz, fill=col, kind=k, anchor="ls", alpha=alpha)
        cx += w


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    ap.add_argument("--keyframes", action="store_true")
    args = ap.parse_args()

    ch = C.Chapter(7)
    earth = C.load_pacific_earth_dark()
    bg = C.dark_bg()

    # 右側: 太平洋の地図 (日本〜ニュージーランド〜キリティマティ島)
    map_x, map_y, map_w, map_h = 900, 150, 966, 755
    vw = C.WorldView(earth, lon0=120.0, lon1=240.0, lat_max=48.0, lat_min=-54.0, out_w=map_w, out_h=map_h)
    map_base = vw.draw_grid(vw.base, step_lon=15.0, step_lat=15.0).convert("RGBA")
    md = ImageDraw.Draw(map_base, "RGBA")
    C.draw_dashed_polyline(md, [vw.xy(lat, l360) for lat, l360 in IDL_PTS], C.col_a(C.PAPER_WHITE, 0.72), width=3, dash=12.0, gap=8.0)
    lx, ly = vw.xy(30.0, 180.0)
    C.text(md, (lx + 16, ly), "日付変更線", 28, fill=C.PAPER_WHITE, anchor="lm", stroke=3)
    md.rectangle((0, 0, map_w - 1, map_h - 1), outline=C.col_a(C.GRID_COL, 0.75), width=2)
    map_base = map_base.convert("RGB")

    t_48 = ch.at(1)
    t_49 = ch.at(2)
    t_ki = ch.at(4)
    t_ch = ch.at(5)
    t_15 = ch.at(6)
    t_7pm = ch.at(7)
    t_east = ch.at(8)
    t_west = ch.at(8, "ニシノ")
    t_20h = ch.at(9)
    t_outro = ch.at(10)
    t_comment = ch.at(11)

    LX0, LX1 = 54, 870
    LCX = (LX0 + LX1) / 2

    def frame(t: float) -> Image.Image:
        im = bg.copy()
        im.paste(map_base, (map_x, map_y))
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 7, "世界のクリスマスを15分延ばした島", "まとめ：暦を丸一日進めた島と、45分ずれの旧首位", accent=C.ANOMALY_RED)

        # ---- 右: 地図の4地点。色は日本時間 12月25日 夜7時の各地の日付 ----
        # (名前, 緯度, 経度, 色, 出す時刻, 名前の置き方 dx, dy, anchor)
        pins = [
            ("東京", 35.68, 139.77, C.RED_BRIGHT if t >= t_7pm - 0.2 else C.PAPER_WHITE, 0.0, 30, 0, "lm"),
            ("キリティマティ島", 1.87, -157.33, C.MINT_BRIGHT, t_ki - 0.3, -30, 0, "rm"),
            ("チャタム諸島", -43.95, -176.55, C.RED_BRIGHT, t_ch - 0.3, -30, 0, "rm"),
            ("パゴパゴ", -14.27, -170.70, C.ICE_BLUE, 0.5, 30, 0, "lm"),
        ]
        for lbl, lat, lon, col, tp, dx, dy, anc in pins:
            pa = C.ramp(t, tp, 0.4)
            if pa <= 0.01:
                continue
            px, py = vw.xy(lat, lon, map_x, map_y)
            # 輪の脈動は、その場所が現れた直後だけ
            pulse = (t - tp) * 0.7 if tp + 0.4 <= t < tp + 4.5 else 0.0
            C.draw_target_ring(d, px, py, 14, col, alpha=pa, pulse_phase=pulse)
            C.text(d, (px + dx, py + dy), lbl, 36, fill=col, kind="sans_xb", anchor=anc, stroke=5, alpha=pa)

        # ---- 左 1: 48時間ではなく 49時間 ----
        a_p1 = win(t, t_48, t_ki)
        if a_p1 > 0.01:
            a49 = a_p1 * C.ramp(t, t_49 - 0.2, 0.4)
            C.card(d, (LX0, 150, LX1, 905), fill=C.PANEL_DARK, outline=C.RED_BRIGHT if a49 > 0.3 else C.GRID_COL, width=3, alpha=a_p1)
            C.text(d, (LCX, 250), "24時間 ＋ 24時間", 60, fill=C.SILVER, kind="sans_xb", anchor="mm", alpha=a_p1)
            C.text(d, (LCX, 390), "48時間", 110, fill=C.MUTED, kind="sans_xb", anchor="mm", alpha=a_p1)
            w48 = C.get_font("sans_xb", 110).getlength("48時間")
            d.line([(LCX - w48 / 2 - 20, 396), (LCX + w48 / 2 + 20, 396)], fill=C.col_a(C.WHITE, a_p1), width=8)
            C.text(d, (LCX, 570), "2026年の12月25日", 46, fill=C.PAPER_WHITE, anchor="mm", alpha=a49)
            C.text(d, (LCX, 740), "49時間", 190, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a49)

        # ---- 左 2: 2つの島と、延びた15分 ----
        a_p2 = win(t, t_ki, t_7pm)
        if a_p2 > 0.01:
            C.card(d, (LX0, 150, LX1, 360), fill=C.CARD_DARK, outline=C.GRID_COL, alpha=a_p2)
            C.text(d, (90, 212), "キリティマティ島", 52, fill=C.WHITE, kind="serif_b", anchor="lm", alpha=a_p2)
            rich(d, 90, 322, [("暦を ", 44, C.SILVER, "sans_b"), ("＋24時間", 72, C.WHITE, "sans_xb")], alpha=a_p2)

            a_c = a_p2 * C.ramp(t, t_ch - 0.2, 0.4)
            if a_c > 0.01:
                C.card(d, (LX0, 380, LX1, 590), fill=C.CARD_DARK, outline=C.GRID_COL, alpha=a_c)
                C.text(d, (90, 442), "チャタム諸島", 52, fill=C.WHITE, kind="serif_b", anchor="lm", alpha=a_c)
                rich(d, 90, 552, [("すでに ", 44, C.SILVER, "sans_b"), ("UTC+13:45", 72, C.WHITE, "sans_xb")], alpha=a_c)

            a_15 = a_p2 * C.ramp(t, t_15 - 0.2, 0.4)
            if a_15 > 0.01:
                C.card(d, (LX0, 610, LX1, 905), fill=C.CRIMSON_DARK, outline=C.RED_BRIGHT, width=3, alpha=a_15)
                C.text(d, (LCX, 668), "クリスマスが延びたのは", 44, fill=C.PAPER_WHITE, anchor="mm", alpha=a_15)
                C.text(d, (LCX, 800), "たった 15分", 136, fill=C.WHITE, kind="serif_b", anchor="mm", alpha=a_15)

        # ---- 左 3: 日本時間 12月25日 夜7時の3つの日付 ----
        a_p3 = win(t, t_7pm, t_20h)
        if a_p3 > 0.01:
            rows = [
                (150, "日本", [("12月25日", 76, C.RED_BRIGHT, "sans_xb"), (" 夜7時", 76, C.WHITE, "sans_xb")], C.RED_BRIGHT, a_p3),
                (408, "東の島", [("もう ", 48, C.SILVER, "sans_b"), ("12月26日", 76, C.MINT_BRIGHT, "sans_xb")], C.MINT_BRIGHT, a_p3 * C.ramp(t, t_east - 0.2, 0.4)),
                (666, "西の島", [("まだ ", 48, C.SILVER, "sans_b"), ("12月24日", 76, C.ICE_BLUE, "sans_xb"), (" 夜11時", 60, C.WHITE, "sans_xb")], C.ICE_BLUE, a_p3 * C.ramp(t, t_west - 0.2, 0.4)),
            ]
            for y0, nm, parts, col, a in rows:
                if a <= 0.01:
                    continue
                C.card(d, (LX0, y0, LX1, y0 + 239), fill=C.PANEL_DARK, outline=col, width=3, alpha=a)
                C.text(d, (90, y0 + 62), nm, 48, fill=C.WHITE, kind="serif_b", anchor="lm", alpha=a)
                rich(d, 90, y0 + 190, parts, alpha=a)

        # ---- 左 4: 日本の26日 夜8時まで、さらに20時間 ----
        a_p4 = win(t, t_20h, t_outro - 0.3)
        if a_p4 > 0.01:
            C.card(d, (LX0, 150, LX1, 905), fill=C.PANEL_DARK, outline=C.RED_BRIGHT, width=3, alpha=a_p4)
            C.text(d, (LCX, 270), "海のかなたのクリスマス", 52, fill=C.PAPER_WHITE, kind="serif_b", anchor="mm", alpha=a_p4)
            rich(d, LCX, 450, [("12月26日", 84, C.MINT_BRIGHT, "sans_xb"), (" 夜8時", 84, C.WHITE, "sans_xb"), ("まで", 52, C.SILVER, "sans_b")], alpha=a_p4, center=True)
            C.text(d, (LCX, 690), "さらに 20時間", 112, fill=C.WHITE, kind="serif_b", anchor="mm", alpha=a_p4)

        # ---- 左 5: 地理異変探索室の結び ----
        a_out = C.ramp(t, t_outro - 0.3, 0.45)
        if a_out > 0.01:
            k = C.pop(t, t_outro - 0.3)
            C.card(d, (LX0, 150, LX1, 905), fill=C.CRIMSON_DARK, outline=C.RED_BRIGHT, width=3, alpha=a_out)
            C.text(d, (LCX, 330), "地理異変探索室", int(100 * k), fill=C.WHITE, kind="serif_b", anchor="mm", alpha=a_out)
            C.text(d, (LCX, 470), "地図とデータに潜む異変を探しています", 40, fill=C.PAPER_WHITE, anchor="mm", alpha=a_out)
            d.line([(110, 560), (814, 560)], fill=C.col_a(C.PAPER_WHITE, 0.5 * a_out), width=2)
            C.text(d, (LCX, 660), "チャンネル登録・高評価", 56, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a_out)
            C.text(d, (LCX, 780), "コメントもお待ちしています", 48, fill=C.WHITE, kind="sans_xb", anchor="mm", alpha=a_out * C.ramp(t, t_comment - 0.2, 0.4))

        C.subtitles(d, t, ch)
        C.credit_bar(d, C.CREDIT_DEFAULT)
        return im

    if args.keyframes:
        for p in C.save_keyframes(frame, ch, HERE / "out" / "keyframes", [0.20, 0.60, 0.88]):
            print("KF:", p)
    elif args.stills > 0:
        print("STILLS:", C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print("DONE:", C.render_chapter(frame, ch, HERE / "candidates" / "ch07.mp4"))


if __name__ == "__main__":
    main()
