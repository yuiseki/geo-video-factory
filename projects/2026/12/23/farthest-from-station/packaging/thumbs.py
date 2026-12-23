"""Generate 6 Packaging thumbnail candidates (1280x720) + _small.png contact sheet
for farthest-from-station from real census mesh + ekidata station data.

Usage:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pandas \
    --with matplotlib --with shapely --with pyarrow --with pillow \
    python projects/2026/12/23/farthest-from-station/packaging/thumbs.py
"""
from io import BytesIO
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
import shapely
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MplPolygon
from PIL import Image, ImageDraw, ImageFont

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
MESH_CACHE = ROOT / "tmp/.cache/farthest-from-station/mesh_station_dist.parquet"
STATIONS = Path("/sata_hdd_24tb/hf_data/__published/ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet")
PREFS = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet")
MUNIS = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet")
OUT_DIR = ROOT / "projects/2026/12/23/farthest-from-station/thumbnails/candidates"

FONT_SANS_BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_SANS_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_SERIF_BLACK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
FONT_SERIF_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

W, H = 1280, 720


def font(path, size):
    return ImageFont.truetype(path, size, index=0)


def draw_text_shadow(draw, xy, text, font, fill, shadow_color=(0, 0, 0, 215), offset=(4, 5)):
    x, y = xy
    if shadow_color:
        draw.text((x + offset[0], y + offset[1]), text, font=font, fill=shadow_color)
    draw.text((x, y), text, font=font, fill=fill)


def add_vignette(img, strength=0.45):
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W * 0.5) / (W * 0.55)
    ny = (yy - H * 0.5) / (H * 0.55)
    r = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.4)
    alpha = np.clip((r - 0.55) / 0.85, 0.0, 1.0) ** 1.8 * strength
    overlay = np.zeros((H, W, 4), dtype=np.uint8)
    overlay[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(overlay))


def add_scanlines(img, alpha=16, step=4):
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[::step, :, 3] = alpha
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(arr))


def add_paper_grain(img, intensity=8):
    rng = np.random.default_rng(42)
    noise = rng.integers(-intensity, intensity + 1, size=(H, W, 1), dtype=np.int16)
    arr = np.array(img.convert("RGB"), dtype=np.int16)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr).convert("RGBA")


def geom_to_patches(geom):
    patches = []
    if geom is None or geom.is_empty:
        return patches
    if geom.geom_type == "Polygon":
        patches.append(MplPolygon(np.asarray(geom.exterior.coords), closed=True))
    elif geom.geom_type == "MultiPolygon":
        for p in geom.geoms:
            patches.append(MplPolygon(np.asarray(p.exterior.coords), closed=True))
    return patches


def draw_geoms(ax, geoms, facecolor, edgecolor, lw=0.65, alpha=1.0, zorder=1):
    patches = []
    for g in geoms:
        patches.extend(geom_to_patches(g))
    if not patches:
        return
    pc = PatchCollection(patches, facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, alpha=alpha, zorder=zorder)
    ax.add_collection(pc)


def fig_to_pil(fig):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


def left_gradient(img, width=620, color=(7, 11, 18), max_alpha=225):
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(0, width):
        a = int(max_alpha * (1.0 - x / float(width)) ** 1.3)
        gd.line([(x, 0), (x, H)], fill=(color[0], color[1], color[2], a))
    return Image.alpha_composite(img, grad)


# ---------------------------------------------------------------------------
# Candidate A: 全国1kmメッシュ駅距離 × 夜間観測
# ---------------------------------------------------------------------------
def make_A(df, pref_geoms):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#080D16")
    ax = fig.add_axes([0.30, -0.02, 0.72, 1.04], facecolor="#080D16")
    draw_geoms(ax, pref_geoms, facecolor="#121B28", edgecolor="#28384F", lw=0.65, zorder=1)

    d = df["dist_km"].values
    lon, lat = df["lon"].values, df["lat"].values
    for mask, c, s, a in [
        (d < 1.0, "#67E8F9", 1.8, 0.85),
        ((d >= 1.0) & (d < 5.0), "#2563EB", 1.2, 0.55),
        ((d >= 5.0) & (d < 10.0), "#F59E0B", 2.0, 0.85),
        (d >= 10.0, "#EF4444", 3.2, 0.95),
    ]:
        ax.scatter(lon[mask], lat[mask], s=s, c=c, alpha=a, linewidths=0, zorder=3)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_scanlines(img, alpha=15, step=4)
    img = add_vignette(img, strength=0.45)
    img = left_gradient(img, width=640, color=(6, 10, 18), max_alpha=225)
    draw = ImageDraw.Draw(img)

    draw.rectangle([54, 60, 498, 110], fill=(185, 28, 28, 235))
    draw.text((74, 67), "全国1万駅×17万メッシュ実測", font=font(FONT_SANS_BOLD, 25), fill="#FFF5F5")

    draw_text_shadow(draw, (50, 142), "駅から", font=font(FONT_SANS_BLACK, 126), fill="#FFFFFF")
    draw_text_shadow(draw, (50, 282), "一番遠い町", font=font(FONT_SANS_BLACK, 114), fill="#FACC15")

    draw.line([(56, 434), (560, 434)], fill="#EF4444", width=4)
    draw_text_shadow(draw, (56, 462), "日本地図に真っ赤に浮かぶ", font=font(FONT_SANS_BOLD, 38), fill="#E2E8F0")
    draw_text_shadow(draw, (56, 518), "「鉄道空白地帯」の正体", font=font(FONT_SANS_BLACK, 44), fill="#FCA5A5")

    out = OUT_DIR / "A-japan-void-dark.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate B: 首都圏の駅密集網にぽっかり空く「駅ゼロ市」
# ---------------------------------------------------------------------------
def make_B(df, st_df, kanto_prefs, kanto_targets):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#080D16")
    ax = fig.add_axes([0.36, -0.02, 0.66, 1.04], facecolor="#080D16")
    draw_geoms(ax, kanto_prefs, facecolor="#121B28", edgecolor="#334155", lw=0.9, zorder=1)

    in_k = (df.lon >= 139.0) & (df.lon <= 140.95) & (df.lat >= 35.15) & (df.lat <= 36.28)
    for mask, c, s, a in [
        (in_k & (df.dist_km >= 3.0) & (df.dist_km < 5.0), "#F59E0B", 9.0, 0.70),
        (in_k & (df.dist_km >= 5.0), "#EF4444", 13.0, 0.88),
    ]:
        ax.scatter(df.lon[mask], df.lat[mask], s=s, c=c, alpha=a, linewidths=0, zorder=2)

    st_in = (st_df.lon >= 139.0) & (st_df.lon <= 140.95) & (st_df.lat >= 35.15) & (st_df.lat <= 36.28)
    ax.scatter(st_df.lon[st_in], st_df.lat[st_in], s=6.5, c="#E0F2FE", alpha=0.90, linewidths=0, zorder=3)

    # Highlight the 4 no-station Kanto cities (NO names revealed)
    draw_geoms(ax, kanto_targets, facecolor="#EF4444", edgecolor="#FECACA", lw=2.2, alpha=0.65, zorder=4)

    ax.set_xlim(139.18, 140.88)
    ax.set_ylim(35.18, 36.26)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.42)
    img = left_gradient(img, width=590, color=(7, 11, 19), max_alpha=235)
    draw = ImageDraw.Draw(img)

    # Mystery "?" circles over the highlighted Kanto voids (Musashimurayama, Ayase, Bando, Kamisu)
    def lonlat_to_px(lo, la):
        x0, x1 = 139.18, 140.88
        y0, y1 = 35.18, 36.26
        ax_w = 0.66 * W
        ax_h = 1.04 * H
        data_w = (x1 - x0)
        data_h = (y1 - y0) * 1.22
        scale = min(ax_w / data_w, ax_h / data_h)
        cx = 0.36 * W + ax_w / 2.0
        cy = (1.0 - (-0.02 + 1.04 / 2.0)) * H
        px = cx + (lo - (x0 + x1) / 2.0) * scale
        py = cy - (la - (y0 + y1) / 2.0) * 1.22 * scale
        return int(px), int(py)

    for lo, la in [(139.387, 35.755), (139.426, 35.437), (139.889, 36.048), (140.665, 35.890)]:
        px, py = lonlat_to_px(lo, la)
        r = 26
        draw.ellipse([px - r, py - r, px + r, py + r], fill=(185, 28, 28, 240), outline="#FEF08A", width=3)
        draw.text((px - 14, py - 24), "？", font=font(FONT_SANS_BLACK, 34), fill="#FFFFFF")

    draw.rectangle([50, 56, 370, 108], fill=(250, 204, 21, 240))
    draw.text((70, 62), "東京のすぐ隣に…", font=font(FONT_SANS_BLACK, 28), fill="#0B0F17")

    draw_text_shadow(draw, (46, 136), "首都圏なのに", font=font(FONT_SANS_BLACK, 92), fill="#FFFFFF")
    draw_text_shadow(draw, (46, 250), "駅がゼロ!?", font=font(FONT_SANS_BLACK, 104), fill="#EF4444")

    draw.rounded_rectangle([52, 405, 535, 512], radius=10, fill=(24, 14, 18, 230), outline="#EF4444", width=4)
    draw.text((74, 424), "駅の密集網に空く謎の穴", font=font(FONT_SANS_BOLD, 38), fill="#FECACA")

    draw_text_shadow(draw, (54, 558), "全国1万駅の全データで可視化", font=font(FONT_SANS_BOLD, 31), fill="#CBD5E1")

    out = OUT_DIR / "B-kanto-hole.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate C: 全国494市町村「駅なし」赤強調マップ
# ---------------------------------------------------------------------------
def make_C(with_st, no_st_small, no_st_large):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#0B101A")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#0B101A")
    draw_geoms(ax, with_st, facecolor="#1A2436", edgecolor="#28374F", lw=0.25, zorder=1)
    draw_geoms(ax, no_st_small, facecolor="#D97706", edgecolor="#92400E", lw=0.35, alpha=0.88, zorder=2)
    draw_geoms(ax, no_st_large, facecolor="#EF4444", edgecolor="#FECACA", lw=0.9, alpha=0.98, zorder=3)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.42)
    img = left_gradient(img, width=620, color=(8, 12, 20), max_alpha=225)
    draw = ImageDraw.Draw(img)

    draw.text((54, 62), "全国1,746市町村を全調査", font=font(FONT_SANS_BOLD, 30), fill="#94A3B8")
    draw_text_shadow(draw, (46, 112), "494", font=font(FONT_SANS_BLACK, 162), fill="#FACC15")
    draw_text_shadow(draw, (376, 198), "市町村", font=font(FONT_SANS_BLACK, 66), fill="#FFFFFF")

    draw.rectangle([52, 314, 558, 434], fill=(220, 38, 38, 240))
    draw.text((74, 326), "駅が1つも無い", font=font(FONT_SANS_BLACK, 70), fill="#FFFFFF")

    draw_text_shadow(draw, (54, 476), "日本列島を覆う", font=font(FONT_SANS_BOLD, 42), fill="#E2E8F0")
    draw_text_shadow(draw, (54, 534), "「駅なし自治体」の現実", font=font(FONT_SANS_BLACK, 44), fill="#FDE047")

    out = OUT_DIR / "C-494-red-map.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate D: 公的調査ファイル型 — 人口10万人超なのに駅ゼロ
# ---------------------------------------------------------------------------
def make_D(df, pref_geoms):
    bg_hex = "#EDE6D6"
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=bg_hex)
    ax = fig.add_axes([0.42, -0.02, 0.58, 1.04], facecolor=bg_hex)
    draw_geoms(ax, pref_geoms, facecolor="#DFD5C0", edgecolor="#8C806A", lw=0.75, zorder=1)

    far = df[df["dist_km"] >= 10.0]
    ax.scatter(far["lon"], far["lat"], s=3.5, c="#B91C1C", alpha=0.80, linewidths=0, zorder=3)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_paper_grain(img, intensity=8)
    draw = ImageDraw.Draw(img)

    draw.rectangle([22, 22, W - 22, H - 22], outline="#6B5E4A", width=2)
    draw.text((54, 46), "全国 駅空白自治体 調査票  [現役 10,465駅]", font=font(FONT_SERIF_BOLD, 24), fill="#574C3A")
    draw.line([(54, 86), (620, 86)], fill="#574C3A", width=2)

    draw.text((52, 108), "人口10万人超", font=font(FONT_SERIF_BLACK, 76), fill="#1C1917")
    draw.text((56, 206), "なのに", font=font(FONT_SERIF_BOLD, 48), fill="#57534E")
    draw.text((222, 186), "駅ゼロ", font=font(FONT_SERIF_BLACK, 92), fill="#B91C1C")

    # Redacted #1 bar
    draw.rectangle([54, 336, 608, 466], fill="#F7F3E9", outline="#1C1917", width=4)
    draw.text((78, 362), "1位", font=font(FONT_SERIF_BLACK, 64), fill="#B91C1C")
    draw.rectangle([206, 354, 578, 448], fill="#141414")
    draw.text((295, 366), "非 公 開", font=font(FONT_SANS_BLACK, 52), fill="#F5F5F4")

    draw.text((56, 500), "本土にも存在する巨大な鉄道空白", font=font(FONT_SERIF_BOLD, 34), fill="#292524")

    draw.rectangle([54, 582, 608, 650], fill="#1C1917")
    draw.text((76, 594), "消えた路線と来なかった鉄道の歴史", font=font(FONT_SANS_BOLD, 31), fill="#FACC15")

    out = OUT_DIR / "D-archive-100k.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate E: 「半分は1km以内」vs「一番遠い町は？」対比
# ---------------------------------------------------------------------------
def make_E(df, pref_geoms):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#080D16")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#080D16")
    draw_geoms(ax, pref_geoms, facecolor="#131C2B", edgecolor="#28384F", lw=0.65, zorder=1)

    d = df["dist_km"].values
    lon, lat = df["lon"].values, df["lat"].values
    ax.scatter(lon[d < 1.0], lat[d < 1.0], s=2.2, c="#38BDF8", alpha=0.90, linewidths=0, zorder=2)
    ax.scatter(lon[d >= 10.0], lat[d >= 10.0], s=3.4, c="#EF4444", alpha=0.95, linewidths=0, zorder=3)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.42)
    img = left_gradient(img, width=620, color=(7, 11, 19), max_alpha=225)
    draw = ImageDraw.Draw(img)

    draw_text_shadow(draw, (52, 66), "日本人の半分は", font=font(FONT_SANS_BOLD, 50), fill="#E0F2FE")
    draw_text_shadow(draw, (48, 128), "駅1km以内", font=font(FONT_SANS_BLACK, 98), fill="#38BDF8")

    draw.line([(54, 274), (540, 274)], fill="#475569", width=3)

    draw_text_shadow(draw, (52, 304), "では…", font=font(FONT_SANS_BOLD, 46), fill="#CBD5E1")
    draw_text_shadow(draw, (48, 368), "一番遠い", font=font(FONT_SANS_BLACK, 112), fill="#EF4444")
    draw_text_shadow(draw, (48, 492), "町はどこ？", font=font(FONT_SANS_BLACK, 102), fill="#FACC15")

    out = OUT_DIR / "E-split-half-1km.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


# ---------------------------------------------------------------------------
# Candidate F: 静かな違和感型 — あなたの家から最寄り駅まで何km？
# ---------------------------------------------------------------------------
def make_F(df, st_df, pref_geoms):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="#121821")
    ax = fig.add_axes([0.28, -0.02, 0.74, 1.04], facecolor="#121821")
    draw_geoms(ax, pref_geoms, facecolor="#1B2431", edgecolor="#36465C", lw=0.65, zorder=1)

    far = df[df["dist_km"] >= 10.0]
    ax.scatter(far["lon"], far["lat"], s=3.0, c="#EF4444", alpha=0.75, linewidths=0, zorder=2)
    ax.scatter(st_df["lon"], st_df["lat"], s=1.6, c="#BAE6FD", alpha=0.85, linewidths=0, zorder=3)

    ax.set_xlim(128.3, 146.5)
    ax.set_ylim(30.3, 45.9)
    ax.set_aspect(1.22)
    ax.axis("off")

    img = fig_to_pil(fig)
    img = add_vignette(img, strength=0.40)
    img = left_gradient(img, width=630, color=(16, 22, 30), max_alpha=225)
    draw = ImageDraw.Draw(img)

    draw_text_shadow(draw, (56, 94), "あなたの家から", font=font(FONT_SERIF_BOLD, 56), fill="#CBD5E1")
    draw_text_shadow(draw, (54, 184), "最寄り駅まで", font=font(FONT_SERIF_BLACK, 84), fill="#F8FAFC")
    draw_text_shadow(draw, (54, 304), "何km？", font=font(FONT_SERIF_BLACK, 146), fill="#F87171")

    draw.line([(58, 502), (520, 502)], fill="#475569", width=2)
    draw.text((58, 528), "全国1億2600万人の駅距離マップ", font=font(FONT_SANS_BOLD, 30), fill="#E2E8F0")

    out = OUT_DIR / "F-your-home-km.jpg"
    img.convert("RGB").save(out, quality=93)
    print("Saved", out)


def make_contact_sheet(paths):
    tw, th = 420, 236
    pad = 16
    sheet = Image.new("RGB", (tw * 3 + pad * 4, th * 2 + pad * 3 + 36), (15, 18, 24))
    draw = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        r, c = divmod(i, 3)
        im = Image.open(p).resize((tw, th), Image.Resampling.LANCZOS)
        x = pad + c * (tw + pad)
        y = pad + r * (th + pad + 18)
        sheet.paste(im, (x, y))
        draw.text((x + 4, y + th + 2), p.name, font=font(FONT_SANS_BOLD, 14), fill="#CBD5E1")
    out = OUT_DIR / "_small.png"
    sheet.save(out)
    print("Saved", out)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(MESH_CACHE)
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")

    st_rows = con.execute(
        f"SELECT lat, lon FROM read_parquet('{STATIONS}') WHERE e_status = 0"
    ).fetchall()
    st_df = pd.DataFrame(st_rows, columns=["lat", "lon"])

    pref_geoms = [
        shapely.from_wkb(bytes(r[0]))
        for r in con.execute(
            f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.015)) FROM read_parquet('{PREFS}')"
        ).fetchall()
        if r[0] is not None
    ]
    kanto_prefs = [
        shapely.from_wkb(bytes(r[0]))
        for r in con.execute(
            f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.002)) "
            f"FROM read_parquet('{PREFS}') WHERE pref_code IN ('08','09','10','11','12','13','14')"
        ).fetchall()
        if r[0] is not None
    ]
    kanto_targets = [
        shapely.from_wkb(bytes(r[0]))
        for r in con.execute(
            f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.001)) "
            f"FROM read_parquet('{MUNIS}') "
            f"WHERE (pref_code='13' AND city='武蔵村山市') "
            f"   OR (pref_code='14' AND city='綾瀬市') "
            f"   OR (pref_code='08' AND city IN ('神栖市','坂東市'))"
        ).fetchall()
        if r[0] is not None
    ]

    # Municipalities with/without station for C
    con.execute(
        f"CREATE OR REPLACE TEMP TABLE active_st AS "
        f"SELECT ST_Point(lon, lat) AS geom FROM read_parquet('{STATIONS}') WHERE e_status = 0"
    )
    con.execute(
        f"CREATE OR REPLACE TEMP TABLE muni_has_st AS "
        f"SELECT DISTINCT m.lg_code FROM read_parquet('{MUNIS}') m, active_st s "
        f"WHERE ST_Contains(m.geometry, s.geom)"
    )
    m_rows = con.execute(
        f"SELECT m.population, (h.lg_code IS NOT NULL) AS has_st, "
        f"ST_AsWKB(ST_SimplifyPreserveTopology(m.geometry, 0.012)) "
        f"FROM read_parquet('{MUNIS}') m LEFT JOIN muni_has_st h ON m.lg_code = h.lg_code"
    ).fetchall()
    with_st = [shapely.from_wkb(bytes(r[2])) for r in m_rows if r[1] and r[2] is not None]
    no_st_small = [shapely.from_wkb(bytes(r[2])) for r in m_rows if (not r[1]) and (r[0] or 0) < 50_000 and r[2] is not None]
    no_st_large = [shapely.from_wkb(bytes(r[2])) for r in m_rows if (not r[1]) and (r[0] or 0) >= 50_000 and r[2] is not None]

    make_A(df, pref_geoms)
    make_B(df, st_df, kanto_prefs, kanto_targets)
    make_C(with_st, no_st_small, no_st_large)
    make_D(df, pref_geoms)
    make_E(df, pref_geoms)
    make_F(df, st_df, pref_geoms)

    paths = sorted(p for p in OUT_DIR.glob("*.jpg"))
    make_contact_sheet(paths)


if __name__ == "__main__":
    main()
