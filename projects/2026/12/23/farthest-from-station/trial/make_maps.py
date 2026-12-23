"""Generate reusable mesh-distance cache and exploratory maps for farthest-from-station.

Reads:
  - tmp/.cache/estat-census-mesh-2020/T001100.parquet
  - /sata_hdd_24tb/hf_data/__published/ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet
  - /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet
  - /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet

Writes:
  - tmp/.cache/farthest-from-station/mesh_station_dist.parquet
  - projects/2026/12/23/farthest-from-station/trial/out/map_japan_station_dist.png
  - projects/2026/12/23/farthest-from-station/trial/out/map_kanto_station_voids.png
  - projects/2026/12/23/farthest-from-station/trial/out/map_no_station_cities.png

Usage:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with scipy \
    --with matplotlib --with shapely --with pyarrow \
    python projects/2026/12/23/farthest-from-station/trial/make_maps.py
"""
from pathlib import Path
import csv
import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
import shapely
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.lines import Line2D

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
CENSUS = ROOT / "tmp/.cache/estat-census-mesh-2020/T001100.parquet"
STATIONS = Path("/sata_hdd_24tb/hf_data/__published/ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet")
PREFS = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet")
MUNIS = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet")

CACHE_DIR = ROOT / "tmp/.cache/farthest-from-station"
OUT_DIR = ROOT / "projects/2026/12/23/farthest-from-station/trial/out"

R_EARTH_KM = 6371.0

plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False


def xyz(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], axis=1)


def geom_to_patches(geom):
    patches = []
    if geom is None or geom.is_empty:
        return patches
    gtype = geom.geom_type
    if gtype == "Polygon":
        patches.append(MplPolygon(np.asarray(geom.exterior.coords), closed=True))
    elif gtype == "MultiPolygon":
        for poly in geom.geoms:
            patches.append(MplPolygon(np.asarray(poly.exterior.coords), closed=True))
    return patches


def draw_geoms(ax, wkb_list, facecolor, edgecolor, linewidth=0.5, alpha=1.0, zorder=1):
    patches = []
    for wkb in wkb_list:
        if wkb is None:
            continue
        geom = shapely.from_wkb(bytes(wkb))
        patches.extend(geom_to_patches(geom))
    if not patches:
        return
    pc = PatchCollection(
        patches,
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=linewidth,
        alpha=alpha,
        zorder=zorder,
    )
    ax.add_collection(pc)


def compute_and_cache(con):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / "mesh_station_dist.parquet"

    rows = con.execute(
        f"SELECT CAST(prefecture AS INT), CAST(KEY_CODE AS BIGINT), CAST(T001100001 AS BIGINT) "
        f"FROM read_parquet('{CENSUS}') WHERE CAST(T001100001 AS BIGINT) > 0"
    ).fetchall()
    pref = np.array([r[0] for r in rows], dtype=np.int32)
    code = np.array([r[1] for r in rows], dtype=np.int64)
    pop = np.array([r[2] for r in rows], dtype=np.int64)
    lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160

    st = con.execute(
        f"SELECT station_name, lat, lon, line_cd FROM read_parquet('{STATIONS}') WHERE e_status = 0"
    ).fetchall()
    sname = [s[0] for s in st]
    slat = np.array([s[1] for s in st], dtype=np.float64)
    slon = np.array([s[2] for s in st], dtype=np.float64)
    # 駅データ.jp の無料版に入っていない駅 (trial/missing_stations.py が国土数値情報 N02 から拾った物)
    with open(Path(__file__).with_name('missing_stations.csv'), encoding='utf-8') as f:
        extra = list(csv.DictReader(f))
    sname += [r['name'] for r in extra]
    slat = np.append(slat, [float(r['lat']) for r in extra])
    slon = np.append(slon, [float(r['lon']) for r in extra])

    tree = cKDTree(xyz(slat, slon))
    chord, idx = tree.query(xyz(lat, lon))
    dist_km = 2.0 * R_EARTH_KM * np.arcsin(np.clip(chord / 2.0, 0.0, 1.0))
    nearest = [sname[i] for i in idx]

    table = pa.table({
        "pref": pref,
        "key_code": code,
        "lat": lat,
        "lon": lon,
        "pop": pop,
        "dist_km": dist_km,
        "nearest_station": nearest,
    })
    pq.write_table(table, cache_path)
    print(f"Saved cache: {cache_path} ({len(code):,} populated 1km meshes, {len(sname):,} stations)")
    return {
        "pref": pref, "code": code, "lat": lat, "lon": lon,
        "pop": pop, "dist_km": dist_km, "slat": slat, "slon": slon,
    }


def make_japan_dist_map(con, data):
    pref_wkbs = [
        r[0] for r in con.execute(
            f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.015)) FROM read_parquet('{PREFS}')"
        ).fetchall()
    ]

    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor="#0B0F17")
    ax = fig.add_axes([0.02, 0.04, 0.96, 0.88], facecolor="#0B0F17")

    draw_geoms(ax, pref_wkbs, facecolor="#141B26", edgecolor="#283548", linewidth=0.6, zorder=1)

    lat, lon, d = data["lat"], data["lon"], data["dist_km"]
    # Plot in order from closest to farthest so crimson far meshes pop on top
    bands = [
        ((d < 1.0), "#7CE8FF", 1.8, 0.85, "1 km 未満 (人口の 49.7%)"),
        ((d >= 1.0) & (d < 5.0), "#2E6DA4", 1.4, 0.65, "1〜5 km (43.6%)"),
        ((d >= 5.0) & (d < 10.0), "#F59E0B", 2.0, 0.85, "5〜10 km (3.9%)"),
        ((d >= 10.0), "#EF4444", 3.2, 0.95, "10 km 以上 (2.8% / 353万人)"),
    ]
    for mask, color, size, alpha, _ in bands:
        ax.scatter(lon[mask], lat[mask], s=size, c=color, alpha=alpha, linewidths=0, zorder=3)

    ax.set_xlim(128.0, 146.5)
    ax.set_ylim(30.0, 45.8)
    ax.set_aspect(1.0 / np.cos(np.radians(37.5)))
    ax.axis("off")

    # Okinawa inset
    ax_ok = fig.add_axes([0.05, 0.50, 0.22, 0.34], facecolor="#0E1420")
    draw_geoms(ax_ok, pref_wkbs, facecolor="#141B26", edgecolor="#334155", linewidth=0.7, zorder=1)
    for mask, color, size, alpha, _ in bands:
        ok = mask & (lon >= 123.5) & (lon <= 128.6) & (lat >= 24.0) & (lat <= 27.2)
        ax_ok.scatter(lon[ok], lat[ok], s=size * 2.5, c=color, alpha=alpha, linewidths=0, zorder=3)
    ax_ok.set_xlim(126.8, 128.5)
    ax_ok.set_ylim(26.0, 27.05)
    ax_ok.set_aspect(1.0 / np.cos(np.radians(26.5)))
    ax_ok.set_xticks([])
    ax_ok.set_yticks([])
    for sp in ax_ok.spines.values():
        sp.set_edgecolor("#475569")
        sp.set_linewidth(1.0)
    ax_ok.set_title("沖縄本島 (5 km 以上が 53%)", color="#E2E8F0", fontsize=11, pad=6)

    legend_handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=c, markersize=8, label=lbl)
        for _, c, _, _, lbl in bands
    ]
    leg = ax.legend(
        handles=legend_handles,
        loc="lower right",
        frameon=True,
        facecolor="#111827",
        edgecolor="#334155",
        labelcolor="#F1F5F9",
        fontsize=11,
        title="最寄り駅までの直線距離 (1 km 人口メッシュ)",
        title_fontsize=11,
    )
    leg.get_title().set_color("#CBD5E1")

    fig.suptitle(
        "日本の人口メッシュ × 最寄り駅までの直線距離 (2020 国勢調査 / 駅データ.jp 現役 10,465 駅)",
        color="#F8FAFC", fontsize=16, fontweight="bold", y=0.96,
    )
    out_path = OUT_DIR / "map_japan_station_dist.png"
    fig.savefig(out_path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved map: {out_path}")


def make_kanto_voids_map(con, data):
    # Fetch Kanto prefectures + highlight the 4 famous no-station cities
    kanto_prefs = con.execute(
        f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.002)) "
        f"FROM read_parquet('{PREFS}') WHERE pref_code IN ('08','09','10','11','12','13','14')"
    ).fetchall()
    kanto_munis = con.execute(
        f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.002)) "
        f"FROM read_parquet('{MUNIS}') WHERE pref_code IN ('08','09','10','11','12','13','14')"
    ).fetchall()

    targets = [
        ("武蔵村山市", "13", (139.387, 35.755), (139.12, 35.86), "武蔵村山市\n(7.1万人 / 駅0)"),
        ("綾瀬市", "14", (139.426, 35.437), (139.14, 35.33), "綾瀬市\n(8.4万人 / 駅0)"),
        ("神栖市", "08", (140.665, 35.890), (140.48, 35.56), "神栖市\n(9.5万人 / 駅0)"),
        ("坂東市", "08", (139.889, 36.048), (139.55, 36.17), "坂東市\n(5.4万人 / 駅0)"),
    ]
    target_wkbs = []
    for city_name, pcode, _, _, _ in targets:
        r = con.execute(
            f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.001)) "
            f"FROM read_parquet('{MUNIS}') WHERE pref_code = ? AND city = ?",
            [pcode, city_name],
        ).fetchall()
        target_wkbs.extend(x[0] for x in r)

    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor="#0B0F17")
    ax = fig.add_axes([0.03, 0.05, 0.94, 0.86], facecolor="#0B0F17")

    draw_geoms(ax, [r[0] for r in kanto_prefs], facecolor="#131B26", edgecolor="#334155", linewidth=0.9, zorder=1)
    draw_geoms(ax, [r[0] for r in kanto_munis], facecolor="none", edgecolor="#1E293B", linewidth=0.4, zorder=2)

    # Distance meshes in Kanto
    lat, lon, d = data["lat"], data["lon"], data["dist_km"]
    in_kanto = (lon >= 139.0) & (lon <= 140.95) & (lat >= 35.15) & (lat <= 36.28)
    for mask, color, size, alpha in [
        (in_kanto & (d < 1.0), "#38BDF8", 3.5, 0.35),
        (in_kanto & (d >= 3.0) & (d < 5.0), "#F59E0B", 8.0, 0.70),
        (in_kanto & (d >= 5.0), "#EF4444", 12.0, 0.90),
    ]:
        ax.scatter(lon[mask], lat[mask], s=size, c=color, alpha=alpha, linewidths=0, zorder=3)

    # Active stations as crisp dots
    slat, slon = data["slat"], data["slon"]
    st_in = (slon >= 139.0) & (slon <= 140.95) & (slat >= 35.15) & (slat <= 36.28)
    ax.scatter(slon[st_in], slat[st_in], s=5.0, c="#E0F2FE", alpha=0.85, linewidths=0, zorder=4)

    # Highlight the 4 no-station cities
    draw_geoms(ax, target_wkbs, facecolor="#EF4444", edgecolor="#FCA5A5", linewidth=1.8, alpha=0.45, zorder=5)

    for _, _, xy, xytext, label in targets:
        ax.annotate(
            label,
            xy=xy,
            xytext=xytext,
            color="#FEE2E2",
            fontsize=11,
            fontweight="bold",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#1F1215", edgecolor="#EF4444", linewidth=1.3),
            arrowprops=dict(arrowstyle="->", color="#FCA5A5", lw=1.4, connectionstyle="arc3,rad=0.12"),
            zorder=6,
        )

    ax.set_xlim(139.02, 140.92)
    ax.set_ylim(35.18, 36.26)
    ax.set_aspect(1.0 / np.cos(np.radians(35.7)))
    ax.axis("off")

    legend_handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#E0F2FE", markersize=6, label="現役駅 (ekidata.jp)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#F59E0B", markersize=8, label="駅から 3〜5 km の人口メッシュ"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#EF4444", markersize=8, label="駅から 5 km 以上の人口メッシュ / 駅なし主要市"),
    ]
    ax.legend(
        handles=legend_handles, loc="lower right", frameon=True,
        facecolor="#111827", edgecolor="#334155", labelcolor="#F1F5F9", fontsize=10.5,
    )

    fig.suptitle(
        "首都圏の「鉄道空白地帯」— 駅の密集網の中にぽっかり空く駅なし市",
        color="#F8FAFC", fontsize=16, fontweight="bold", y=0.96,
    )
    out_path = OUT_DIR / "map_kanto_station_voids.png"
    fig.savefig(out_path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved map: {out_path}")


def make_no_station_cities_map(con):
    # Identify municipalities with zero active stations
    con.execute(
        f"CREATE OR REPLACE TEMP TABLE active_st AS "
        f"SELECT ST_Point(lon, lat) AS geom FROM read_parquet('{STATIONS}') WHERE e_status = 0"
    )
    con.execute(
        f"CREATE OR REPLACE TEMP TABLE muni_has_st AS "
        f"SELECT DISTINCT m.lg_code "
        f"FROM read_parquet('{MUNIS}') m, active_st s "
        f"WHERE ST_Contains(m.geometry, s.geom)"
    )
    rows = con.execute(
        f"SELECT m.lg_code, m.pref, m.city, m.population, "
        f"(h.lg_code IS NOT NULL) AS has_station, "
        f"ST_AsWKB(ST_SimplifyPreserveTopology(m.geometry, 0.012)) AS wkb "
        f"FROM read_parquet('{MUNIS}') m "
        f"LEFT JOIN muni_has_st h ON m.lg_code = h.lg_code"
    ).fetchall()

    with_st = [r[5] for r in rows if r[4]]
    no_st_small = [r[5] for r in rows if (not r[4]) and (r[3] or 0) < 50_000]
    no_st_large = [r[5] for r in rows if (not r[4]) and (r[3] or 0) >= 50_000]

    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor="#0B0F17")
    ax = fig.add_axes([0.02, 0.04, 0.96, 0.88], facecolor="#0B0F17")

    draw_geoms(ax, with_st, facecolor="#182232", edgecolor="#243247", linewidth=0.25, zorder=1)
    draw_geoms(ax, no_st_small, facecolor="#D97706", edgecolor="#92400E", linewidth=0.35, alpha=0.85, zorder=2)
    draw_geoms(ax, no_st_large, facecolor="#EF4444", edgecolor="#FCA5A5", linewidth=0.8, alpha=0.95, zorder=3)

    ax.set_xlim(128.0, 146.5)
    ax.set_ylim(30.0, 45.8)
    ax.set_aspect(1.0 / np.cos(np.radians(37.5)))
    ax.axis("off")

    # Okinawa inset
    ax_ok = fig.add_axes([0.05, 0.50, 0.22, 0.34], facecolor="#0E1420")
    draw_geoms(ax_ok, with_st, facecolor="#182232", edgecolor="#334155", linewidth=0.4, zorder=1)
    draw_geoms(ax_ok, no_st_small, facecolor="#D97706", edgecolor="#92400E", linewidth=0.5, alpha=0.85, zorder=2)
    draw_geoms(ax_ok, no_st_large, facecolor="#EF4444", edgecolor="#FCA5A5", linewidth=0.9, alpha=0.95, zorder=3)
    ax_ok.set_xlim(126.8, 128.5)
    ax_ok.set_ylim(26.0, 27.05)
    ax_ok.set_aspect(1.0 / np.cos(np.radians(26.5)))
    ax_ok.set_xticks([])
    ax_ok.set_yticks([])
    for sp in ax_ok.spines.values():
        sp.set_edgecolor("#475569")
        sp.set_linewidth(1.0)
    ax_ok.set_title("沖縄本島 (那覇・浦添以外は駅0)", color="#E2E8F0", fontsize=11, pad=6)

    legend_handles = [
        Line2D([0], [0], marker="s", color="none", markerfacecolor="#182232", markeredgecolor="#475569", markersize=10, label="駅がある市区町村"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor="#D97706", markersize=10, label="駅が無い市町村 (人口 5 万人未満)"),
        Line2D([0], [0], marker="s", color="none", markerfacecolor="#EF4444", markersize=10, label="駅が無い市町村 (人口 5 万人以上: 沖縄・うるま・鹿屋・神栖・綾瀬・武蔵村山 など)"),
    ]
    ax.legend(
        handles=legend_handles, loc="lower right", frameon=True,
        facecolor="#111827", edgecolor="#334155", labelcolor="#F1F5F9", fontsize=10.5,
    )

    no_st_cnt = len(no_st_small) + len(no_st_large)
    fig.suptitle(
        f"全国「駅の無い市町村」マップ ({no_st_cnt} / {len(rows)} 市区町村・人口 5 万人以上を赤強調)",
        color="#F8FAFC", fontsize=16, fontweight="bold", y=0.96,
    )
    out_path = OUT_DIR / "map_no_station_cities.png"
    fig.savefig(out_path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved map: {out_path} (no-station={no_st_cnt}, >=50k={len(no_st_large)})")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    data = compute_and_cache(con)
    make_japan_dist_map(con, data)
    make_kanto_voids_map(con, data)
    make_no_station_cities_map(con)


if __name__ == "__main__":
    main()
