"""第1章: 115年で1回と、136年間毎年 — 1918年解禁タイムライン & 1941年ラジオ初演アーカイブ（聖夜エディション・CC0写真統合）。"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402


def _make_record_card_bg(w: int, h: int) -> Image.Image | None:
    """左の WHITE CHRISTMAS カード内へ溶け込む雪ツリーのフロスト背景画像を事前生成する。"""
    photo = C.load_cc0_photo(
        "cc0_snow_tree_breslauer.jpg",
        (w, h),
        zoom=1.08,
        cx=0.50,
        cy=0.40,
        blur=1.2,
        brightness=1.06,
        contrast=1.10,
    )
    if photo is None:
        return None
    base = Image.new("RGB", (w, h), C.CARD_DARK)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = xx / float(w), yy / float(h)
    # 上部と四辺で雪ツリーが柔らかく浮かび、中央（レコード盤＆下部テキスト）は落ち着かせる
    top_glow = np.exp(-(((ny - 0.16) / 0.38) ** 2))
    rim_glow = np.clip(np.hypot((nx - 0.5) * 1.4, (ny - 0.52) * 1.2) - 0.28, 0.0, 1.0)
    a = np.clip(0.14 + 0.24 * top_glow + 0.16 * rim_glow, 0.0, 0.40).astype(np.float32)
    blended = C.blend_photo_layer(base, photo, a).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=16, fill=255)
    blended.putalpha(mask)
    return blended


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0.0)
    args = ap.parse_args()

    ch = C.Chapter(1)
    bg = C.dark_bg()
    # 後半（line 10）で右側に滑入する列島シルエット（定義B）
    v_mini = C.MapView(620, 740, lon_min=128.0, lon_span=18.2, lat_max=45.7, lat0=36.0)
    mini_map = C.build_map(v_mini, "B", gsi_set="japan", snow_color=C.WHITE)

    # Scene 2 用の雪ツリーCC0写真アセット（事前整色・キャッシュ）
    rec_card_bg = _make_record_card_bg(608, 720)
    yy_f, xx_f = np.mgrid[0:C.H, 0:C.W].astype(np.float32)
    nx_f, ny_f = xx_f / float(C.W), yy_f / float(C.H)
    # 画面周辺〜上部・左寄りに雪のクリスマスツリーが美しく浮かび、可読域は控えめに保つ空間マスク
    s2_spatial = np.clip(
        0.22 + 0.16 * np.exp(-(((ny_f - 0.22) / 0.42) ** 2)) + 0.10 * np.exp(-(((nx_f - 0.22) / 0.36) ** 2)),
        0.16,
        0.40,
    ).astype(np.float32)
    right_dim_mask = np.clip((nx_f - 0.56) / 0.16, 0.0, 1.0).astype(np.float32)

    t_reveal = ch.at(1)
    t_tokyo = ch.at(2)
    t_osaka = ch.at(3)
    t_sapporo = ch.at(4)
    # 歌「ホワイト・クリスマス」の場面は 2026-12-22 に語りごと外した (1〜2 分の所で地図とデータから離れないため)。
    # 場面 2 の描画は残してあるが、始まりの時刻を章の終わりより後ろに置いて出さない。
    t_scene2 = t_song = t_film = t_radio = t_bridge = ch.total + 60.0

    def frame(t: float) -> Image.Image:
        im = bg.copy()

        if t >= t_scene2:
            # --- Scene 2 背景: 12月23日撮影・雪降る夜のクリスマスツリー（CC0）を緩やかなズームで溶け込ませる ---
            u_bg = C.ramp(t, t_scene2, 0.85)
            u_br_bg = C.ramp(t, t_bridge, 0.70)
            z_tree = 1.0 + 0.07 * C.clamp01((t - t_scene2) / max(1.0, ch.total - t_scene2))
            tree_bg = C.load_cc0_photo(
                "cc0_snow_tree_pariser.jpg",
                (C.W, C.H),
                zoom=z_tree,
                cx=0.46,
                cy=0.46,
                blur=1.0,
                brightness=0.88,
                contrast=1.08,
            )
            if tree_bg is not None and u_bg > 0.01:
                # 右から実測日本地図が滑入する際は右半分の写真強度を落とし、幻想(左)と実測(右)を対比
                alpha_map = s2_spatial * u_bg * (1.0 - 0.65 * u_br_bg * right_dim_mask)
                im = C.blend_photo_layer(im, tree_bg, alpha_map)

        d = ImageDraw.Draw(im, "RGBA")

        if t < t_scene2:
            # --- Scene 1: 1918年解禁 & 136年タイムライン帯 ---
            C.header(d, "東京「115年で1回」と 札幌「136年間毎年」", "気象庁日別値 12月25日の最深積雪 1cm以上（定義B）", accent=C.RED)
            C.def_badge(d, "定義B：地面が白い", "12月25日の最深積雪 1cm以上", C.WHITE)

            # 上部: 黒塗り解除カード
            C.card(d, (56, 152, 1864, 342), fill=C.CARD, outline=C.RED)
            C.text(d, (96, 174), "東京で12月25日に最後に雪が積もった年（1900–2025年）", 26, fill=C.PALE)
            u_rev = C.ramp(t, t_reveal, 0.55)
            # 黒塗りバーが右へスライドして解除
            C.text(d, (96, 224), "1918年", 84, fill=C.WHITE, kind="serif_b", alpha=max(0.15, u_rev), stroke=3)
            C.text(d, (410, 250), "（大正7年）", 44, fill=C.CORAL, kind="serif_b", alpha=u_rev)
            if u_rev < 0.99:
                slide_x = 92 + int(560 * u_rev)
                if slide_x < 650:
                    d.rectangle((slide_x, 218, 652, 320), fill=C.col_a(C.BLACK, 1.0 - 0.5 * u_rev))
                    if u_rev < 0.3:
                        C.text(d, (112, 240), "████ 年", 62, fill=C.RED, kind="sans_b", alpha=1.0 - u_rev * 3.0)
            # 右側サマリー
            C.text(d, (920, 188), "115年間の記録で", 26, fill=C.PALE, alpha=C.ramp(t, t_tokyo, 0.4))
            C.text(d, (920, 228), "たった 1 回", 68, fill=C.RED, kind="serif_b", alpha=C.ramp(t, t_tokyo, 0.4))
            C.text(d, (1320, 188), "大阪も1901年以降", 26, fill=C.PALE, alpha=C.ramp(t, t_osaka, 0.4))
            C.text(d, (1320, 228), "1917年の 1 回だけ", 48, fill=C.CORAL, kind="serif_b", alpha=C.ramp(t, t_osaka, 0.4))

            # 下部: 1890-2025 136年間タイムライン比較（3都市）
            C.card(d, (56, 372, 1864, 908), fill=C.CARD_DARK, outline=C.GRID)
            tx0, tx1 = 290, 1790
            span = 2025 - 1890

            def year_x(yr: int) -> float:
                return tx0 + (tx1 - tx0) * ((yr - 1890) / span)

            # 年目盛り
            for yr in (1890, 1900, 1920, 1940, 1960, 1980, 2000, 2025):
                xx = year_x(yr)
                d.line([(xx, 412), (xx, 868)], fill=C.col_a(C.GRID, 0.7), width=1)
                C.text(d, (xx, 392), f"{yr}", 21, fill=C.MUTED, anchor="mm")

            rows_tl = [
                ("東京", "1900–2025 (115年)", 1900, [1918], C.RED, "1918年のみ (1回)", C.ramp(t, t_tokyo, 0.5)),
                ("大阪", "1901–2025", 1901, [1917], C.CORAL, "1917年のみ (1回)", C.ramp(t, t_osaka, 0.5)),
                ("札幌", "1890–2025 (136年)", 1890, list(range(1890, 2026)), C.CYAN, "136年間 毎年 (100%)", C.ramp(t, t_sapporo, 0.6)),
            ]
            for idx, (city, sub, start_y, hits, col, badge_s, a) in enumerate(rows_tl):
                if a <= 0.01:
                    continue
                ry = 456 + idx * 144
                C.text(d, (92, ry + 12), city, 40, fill=C.WHITE, alpha=a)
                C.text(d, (92, ry + 58), sub, 20, fill=C.MUTED, alpha=a)
                bx0 = year_x(start_y)
                d.rounded_rectangle((bx0, ry + 14, tx1, ry + 68), radius=6, fill=C.col_a(C.BAR_BG, 0.9 * a))
                if len(hits) > 50:
                    u_fill = C.ease_out(C.clamp01((t - t_sapporo) / 2.2))
                    fx1 = bx0 + (tx1 - bx0) * u_fill
                    d.rounded_rectangle((bx0, ry + 14, fx1, ry + 68), radius=6, fill=C.col_a(C.WHITE, 0.95 * a))
                    for yr in range(1890, 2026, 2):
                        xx = year_x(yr)
                        if xx <= fx1:
                            d.line([(xx, ry + 14), (xx, ry + 68)], fill=C.col_a(C.CYAN, 0.45 * a), width=2)
                else:
                    for hy in hits:
                        xx = year_x(hy)
                        d.rectangle((xx - 5, ry + 6, xx + 5, ry + 76), fill=C.col_a(col, a))
                        C.text(d, (xx + 14, ry + 26), f"{hy}年", 26, fill=col, alpha=a)
                C.text(d, (tx1, ry + 94), badge_s, 26, fill=col if len(hits) < 50 else C.CYAN, anchor="ra", alpha=a)

            C.credit_bar(d, C.CREDIT_JMA)
        else:
            # --- Scene 2: 歌「ホワイト・クリスマス」1941年ラジオ初演と実測データへの橋渡し ---
            C.header(d, "「白いクリスマス」のイメージはどこから来たのか", "歌と映画が広げた聖夜像 vs 日本列島の気象データ", accent=C.GREEN)

            # 左: 雪ツリー写真フロストカード＆クリスマス仕様アナログレコード
            u_s2 = C.ramp(t, t_scene2, 0.5)
            cx, cy = 360, 520
            if rec_card_bg is not None and u_s2 > 0.01:
                if u_s2 >= 0.99:
                    im.paste(rec_card_bg, (56, 168), rec_card_bg)
                else:
                    tmp_bg = rec_card_bg.copy()
                    a_ch = tmp_bg.split()[-1].point(lambda v: int(v * u_s2))
                    tmp_bg.putalpha(a_ch)
                    im.paste(tmp_bg, (56, 168), tmp_bg)
                d = ImageDraw.Draw(im, "RGBA")
                d.rounded_rectangle((56, 168, 664, 888), radius=16, outline=C.col_a(C.HOLLY, u_s2), width=2)
                d.line([(72, 170), (648, 170)], fill=C.col_a(C.SILVER, 0.25 * u_s2), width=1)
            else:
                C.card(d, (56, 168, 664, 888), alpha=u_s2, fill=C.CARD_DARK, outline=C.HOLLY, width=2)

            # レコード盤（ゆっくり回転）
            r_outer = 205
            d.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), fill=C.col_a(C.CARD, 0.96 * u_s2), outline=C.col_a(C.SILVER, 0.65 * u_s2), width=3)
            for rr in (180, 152, 124, 96):
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=C.col_a(C.GRID, 0.92 * u_s2), width=2)
            ang = (t - t_scene2) * 0.85
            for off in (0.0, math.pi):
                a1 = ang + off
                x_a = cx + math.cos(a1) * 184
                y_a = cy + math.sin(a1) * 184
                d.line([(cx, cy), (x_a, y_a)], fill=C.col_a(C.WHITE, 0.22 * u_s2), width=16)
            # クリスマス紅×柊緑の特別レーベル
            d.ellipse((cx - 72, cy - 72, cx + 72, cy + 72), fill=C.col_a(C.PINE, u_s2), outline=C.col_a(C.SILVER, 0.85 * u_s2), width=2)
            d.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=C.col_a(C.RED, u_s2))
            C.draw_snowflake(d, cx, cy, 42, color=C.WHITE, alpha=0.28 * u_s2, angle=ang, width=2)
            d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=C.col_a(C.DARK, u_s2))
            C.draw_holly(d, cx, 198, scale=1.08, alpha=u_s2)
            C.text(d, (cx, 246), "WHITE CHRISTMAS", 34, fill=C.WHITE, anchor="mm", kind="serif_b", alpha=u_s2, stroke=3)
            C.text(d, (cx, 780), "作曲: アーヴィング・バーリン", 24, fill=C.WHITE, anchor="mm", alpha=C.ramp(t, t_song, 0.4), stroke=2)
            C.text(d, (cx, 818), "歌唱: ビング・クロスビー", 24, fill=C.PALE, anchor="mm", alpha=C.ramp(t, t_song, 0.4), stroke=2)

            # 中央〜右: 3つの年表カード（line 10で左寄せし右に日本地図）
            u_br = C.ramp(t, t_bridge, 0.7)
            panel_x1 = int(C.lerp(1864, 1236, u_br))
            cards = [
                (t_radio, "1941年12月25日", "NBCラジオ「クラフト・ミュージック・ホール」", "映画より先に、クリスマスのラジオ番組で人前に初披露", C.GREEN),
                (t_film, "1942年", "映画『ホリデイ・イン』公開・アカデミー歌曲賞", "ビング・クロスビーの歌声が世界へ広まる", C.CYAN),
                (t_film + 4.2, "2002年", "米国議会図書館 全米録音資料登録簿（最初期選出）", "文化的遺産として1942年録音が登録される", C.WHITE),
            ]
            card_times = [t_radio, t_film, t_film + 4.2]
            for idx, (ct, yr_s, head_s, body_s, col) in enumerate(cards):
                a_box = C.ramp(t, t_song + idx * 0.25, 0.45)
                a_hi = C.ramp(t, card_times[idx], 0.45)
                y0 = 186 + idx * 234
                C.card(
                    d,
                    (708, y0, panel_x1, y0 + 206),
                    alpha=a_box,
                    fill=C.CARD if a_hi > 0.3 else C.CARD_DARK,
                    outline=col if a_hi > 0.3 else C.GRID,
                    width=3 if a_hi > 0.3 else 2,
                )
                C.text(d, (740, y0 + 22), yr_s, 36, fill=col if a_hi > 0.2 else C.MUTED, kind="serif_b", alpha=max(0.35, a_hi) * a_box)
                C.text(d, (740, y0 + 78), head_s, 27 if u_br < 0.3 else 20, fill=C.WHITE, alpha=max(0.35, a_hi) * a_box)
                C.text(d, (740, y0 + 130), body_s, 21 if u_br < 0.3 else 17, fill=C.PALE, kind="sans_r", alpha=max(0.25, a_hi) * a_box)

            if u_br > 0.02:
                mx = int(C.lerp(1940, 1256, u_br))
                im.paste(mini_map, (mx, 152))
                d = ImageDraw.Draw(im, "RGBA")
                d.rectangle((mx, 152, mx + 620, 892), outline=C.col_a(C.RED, u_br), width=2)
                C.text(d, (mx + 22, 174), "実際の日本列島（定義B）", 26, fill=C.WHITE, alpha=u_br, stroke=3)

            C.credit_bar(d, C.CREDIT_LOC, C.CREDIT_JMA, C.CREDIT_MAP if u_br > 0.02 else "")

        C.subtitles(d, t, ch)
        return im

    if args.stills > 0:
        out = C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=args.stills)
        print("STILLS:", out)
    else:
        out = C.render_chapter(frame, ch, HERE / "candidates" / "ch01.mp4")
        print("DONE:", out)


if __name__ == "__main__":
    main()
