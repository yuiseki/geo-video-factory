"""第7章: 世界のクリスマスを15分延ばした島 — 太平洋3主役まとめマップと地理異変探索室の結び。"""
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

    ch = C.Chapter(7)
    earth = C.load_pacific_earth_dark()
    vw = C.WorldView(earth, lon0=95.0, lon1=275.0, lat_max=58.0, lat_min=-68.0, out_w=C.W, out_h=C.H)
    base_map = C.add_left_scrim(vw.draw_grid(vw.base, step_lon=15.0, step_lat=15.0), width=920, max_alpha=0.92, solid_width=580)

    t_ki = ch.at(4)
    t_ch = ch.at(5)
    t_15 = ch.at(6)
    t_outro = ch.at(10)

    def frame(t: float) -> Image.Image:
        im = base_map.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.header(d, 7, "世界のクリスマスを15分延ばした島", "まとめ：暦を丸一日進めた島と、45分ずれの旧首位", accent=C.ANOMALY_RED)

        # 右側太平洋マップに3主役（キリティマティ・チャタム・パゴパゴ）＋東京を点灯
        idl = [vw.xy(lat, l360) for lat, l360 in C.IDL_1995_PTS if -56.0 <= lat <= 58.0]
        C.draw_dashed_polyline(d, idl, C.col_a(C.PAPER_WHITE, 0.72), width=3, dash=12.0, gap=8.0)

        pins = [
            ("東京 (UTC+9)", 35.68, 139.77, C.PAPER_WHITE, 0.0, 22, -6),
            ("キリティマティ島 (UTC+14:00)", 1.87, -157.33, C.MINT_BRIGHT, t_ki - 0.3, 24, -10),
            ("チャタム諸島 (12月 UTC+13:45)", -43.95, -176.55, C.RED_BRIGHT, t_ch - 0.3, 24, 0),
            ("パゴパゴ等 (UTC-11:00)", -14.27, -170.70, C.ICE_BLUE, 0.5, 24, 10),
        ]
        for lbl, lat, lon, col, tp, dx, dy in pins:
            pa = C.ramp(t, tp, 0.4)
            if pa <= 0.01:
                continue
            px, py = vw.xy(lat, lon)
            C.draw_target_ring(d, px, py, 15, col, alpha=pa, pulse_phase=t * 0.7, crosshair=(col in (C.MINT_BRIGHT, C.RED_BRIGHT)))
            C.text(d, (px + dx, py + dy), lbl, 21, fill=col, stroke=4, alpha=pa)

        # 左側: 結論カード
        C.card(d, (54, 158, 868, 560), fill=C.PANEL_DARK, outline=C.ANOMALY_RED, width=3)
        C.text(d, (88, 186), "今回の異変の正体", 24, fill=C.RED_BRIGHT)
        C.text(d, (88, 224), "世界のクリスマスを15分延ばしたのは、", 36, fill=C.WHITE, kind="serif_b")
        C.text(d, (88, 274), "暦を丸一日進めた島だった。", 40, fill=C.RED_BRIGHT, kind="serif_b")
        d.line([(88, 336), (832, 336)], fill=C.col_a(C.GRID_COL, 0.55), width=2)

        rows = [
            ("2026年の実測（418地点）", "49時間（12/24 19:00 〜 12/26 20:00）", C.WHITE, 0.5),
            ("1994年（変更前・旧首位チャタム）", "48時間45分（UTC+13:45 で先行）", C.ICE_BLUE, t_ch - 0.2),
            ("丸一日進めた変更の上乗せ", "＋15分（48時間45分 → 49時間）", C.MINT_BRIGHT, t_15 - 0.2),
        ]
        for i, (k_s, v_s, col_r, tr) in enumerate(rows):
            ra = C.ramp(t, tr, 0.4)
            yy = 360 + i * 62
            C.text(d, (88, yy), k_s, 20, fill=C.SILVER, alpha=max(0.25, ra))
            C.text(d, (88, yy + 26), v_s, 24, fill=col_r, kind="sans_xb", alpha=max(0.25, ra))

        # 左下: 地理異変探索室クロージングプレート
        a_out = C.ramp(t, t_outro - 0.3, 0.45)
        if a_out > 0.01:
            k = C.pop(t, t_outro - 0.3)
            C.card(d, (54, 594, 868, 888), fill=C.CRIMSON_DARK, outline=C.RED_BRIGHT, width=3, alpha=a_out)
            C.text(d, (461, 672), "地理異変探索室", int(64 * k), fill=C.WHITE, kind="serif_b", anchor="mm", alpha=a_out)
            C.text(d, (461, 742), "地図とデータに潜む異変を探しています", 25, fill=C.PAPER_WHITE, anchor="mm", alpha=a_out)
            C.text(d, (461, 796), "チャンネル登録・高評価・コメントお待ちしています", 24, fill=C.MINT_BRIGHT, kind="sans_xb", anchor="mm", alpha=a_out)
            C.text(d, (461, 844), "DEC 25 TIMEZONE ANOMALY  //  418 LOCATIONS", 18, fill=C.SILVER, anchor="mm", alpha=a_out)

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
