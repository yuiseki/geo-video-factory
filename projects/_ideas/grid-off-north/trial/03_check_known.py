"""傾きの知られた街の中心で、1 km 四方の向きと、その四方が属する碁盤の目の街を引く (物差しの確かめ)。

入力: REPO/tmp/.cache/grid-off-north/cells_S1000.parquet、segments.parquet
方法: 指定の点を中心に一辺 1 km と 2 km の正方形を切り、02 と同じ方法で頂の向き、そろい率、直交の釣り合いを出す。
     点の位置は Wikipedia や地図で知られた中心 (駅、大通、交差点) を手で入れた。
使い方 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I projects/_ideas/grid-off-north/trial/03_check_known.py
出力: 標準出力 (trial/out/03_check_known.txt に写す)
"""
import pathlib
import duckdb
import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/grid-off-north"
PLACES = {
    "札幌 大通公園 (西4丁目)": (43.0605, 141.3505),
    "札幌 北海道庁の東": (43.0640, 141.3600),
    "京都 四条烏丸": (35.0037, 135.7595),
    "京都 二条城の東 (平安京の中心近く)": (35.0140, 135.7520),
    "奈良 平城京の跡 (朱雀大路の南)": (34.6830, 135.7950),
    "名古屋 碁盤割 (栄の西)": (35.1700, 136.9000),
    "大阪 船場 (本町)": (34.6830, 135.5030),
    "旭川 駅の北 (平和通)": (43.7680, 142.3580),
    "旭川 末広 (石狩川の北)": (43.8040, 142.3870),
    "旭川 永山": (43.8100, 142.4400),
    "旭川 神楽 (忠別川の南)": (43.7420, 142.3640),
    "帯広 駅の北": (42.9210, 143.2000),
    "北見 駅の南": (43.8030, 143.8950),
    "岩見沢 駅の北": (43.2040, 141.7600),
    "滝川 駅の東": (43.5560, 141.9100),
    "苫小牧 駅の北": (42.6400, 141.5980),
    "釧路 駅の南": (42.9850, 144.3830),
    "函館 本町": (41.7870, 140.7520),
    "富良野 駅の西": (43.3420, 142.3830),
    "名寄 駅の南": (44.3540, 142.4620),
    "千歳 駅の西": (42.8270, 141.6480),
    "江別 大麻": (43.0870, 141.5080),
    "近江八幡 (条里)": (35.1260, 136.1060),
    "守山 (条里)": (35.0473, 135.9734),
    "浦安 今川 (埋立地)": (35.6434, 139.9064),
    "千葉 幕張 (埋立地)": (35.6500, 140.0450),
}


def measure(df, lat, lon, half):
    k = np.cos(np.radians(lat))
    m = (np.abs(df.lat - lat) * 111320 <= half) & (np.abs(df.lon - lon) * 111320 * k <= half)
    s = df[m]
    if s.len_m.sum() < 1000:
        return None
    L = s.len_m.to_numpy()
    h90 = np.bincount(np.floor(s.ang).astype(int) % 90, weights=L, minlength=90)
    h180 = np.bincount(np.floor(s.a180).astype(int) % 180, weights=L, minlength=180)
    w90 = sum(np.roll(h90, -d) for d in range(-3, 4))
    w180 = sum(np.roll(h180, -d) for d in range(-3, 4))
    p = int(w90.argmax())
    d = (s.ang.to_numpy() - (p + 0.5) + 45) % 90 - 45
    sel = np.abs(d) <= 3.5
    dom = (p + 0.5 + (d[sel] * L[sel]).sum() / L[sel].sum()) % 90
    a, b = w180[p], w180[(p + 90) % 180]
    return dict(km=L.sum() / 1000, dom=dom, tilt=min(dom, 90 - dom), frac=w90.max() / h90.sum(),
                bal=min(a, b) / max(a, b))


con = duckdb.connect()
df = con.execute(f"select lon, lat, a180, ang, len_m from '{C}/segments.parquet' "
                 "where lat between 26 and 45").df()
for name, (lat, lon) in PLACES.items():
    out = [name]
    for half in (500, 1000):
        r = measure(df, lat, lon, half)
        if r is None:
            out.append(f"{2*half/1000:.0f} km 四方: 道が少ない")
            continue
        sense = "北東へ" if r["dom"] < 45 else "北西へ"
        out.append(f"{2*half/1000:.0f} km 四方: 頂 {r['dom']:.1f} 度 (南北の道が{sense} {r['tilt']:.1f} 度)、"
                   f"そろい率 {r['frac']:.2f}、釣り合い {r['bal']:.2f}、道 {r['km']:.0f} km")
    print(" / ".join(out))
