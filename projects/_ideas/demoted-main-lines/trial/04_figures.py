"""確認用の図を 2 枚かく (12 の区間の地図、前と後の断面図)。

再現の手順 (リポジトリの根で): 01_routes.py のあとに
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
出力: trial/out/map_12_sections.png、trial/out/profiles_before_after.png
データ: 国土数値情報 鉄道 N02-25 (灰色の線)、OpenStreetMap (色の線)、地理院タイル dem_png (断面)
注意: 上山田線は手元の OSM の線が一部だけなので、飯塚と上山田の近くを直線で結んだ仮の線である。
"""
import json
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Noto Sans CJK JP"
C = Path("tmp/.cache/demoted-main-lines"); O = Path(__file__).parent / "out"; O.mkdir(exist_ok=True)
P = json.load(open(C / "profiles.json")); N = "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/"
st = {}
for f in json.load(open(N + "N02-25_Station.geojson"))["features"]:
    c = f["geometry"]["coordinates"]; st.setdefault(f["properties"]["N02_005"], []).append(c[len(c) // 2])
def cut(key, a=None, b=None):
    xy = np.array(P[key]["xy"]); i = lambda s: min(int(np.argmin(np.hypot(*(xy - np.array(q)).T))) for q in [min(st[s], key=lambda q: np.min(np.hypot(*(xy - np.array(q)).T)))])
    return [xy[(i(a) if a else 0):(i(b) + 1 if b else None)]]
chi = []
for l in open(C / "rail.geojsonl"):
    f = json.loads(l.lstrip("\x1e")); p = f["properties"]
    if "銀河線" in p.get("name", ""): chi.append(np.array(f["geometry"]["coordinates"]))
kyo = np.array([min(st["京都"], key=lambda q: abs(q[0] - 135.758) + abs(q[1] - 34.985)), [135.77091, 34.96621]])
L, D, R = "#1769aa", "#c0392b", "#e08e00"
S = [("京都から稲荷", 1921, L, [kyo]), ("八代から吉松、鹿児島", 1927, L, cut("八代-鹿児島|前")), ("飯塚から上山田", 1929, D, [np.array([st["飯塚"][0], [130.769, 33.552]])]),
     ("音威子府から浜頓別、稚内", 1930, D, cut("音威子府-南稚内|前")), ("都城から吉松", 1932, L, cut("都城-隼人|前", b="吉松")), ("国府津から御殿場、沼津", 1934, L, cut("国府津-沼津|前")),
     ("岩国から柳井、櫛ケ浜", 1934, R, cut("岩国-櫛ケ浜|前")), ("江北から早岐", 1934, L, cut("江北-諫早|前", b="早岐")), ("早岐から諫早", 1934, L, cut("江北-諫早|前", a="早岐")),
     ("岩国から玖珂、櫛ケ浜", 1944, L, cut("岩国-櫛ケ浜|後")), ("木ノ本から柳ヶ瀬、敦賀", 1957, D, cut("木ノ本-敦賀|前")), ("池田から北見", 1961, D, chi)]
fig = plt.figure(figsize=(16, 9), dpi=120); ax = fig.add_axes([0, 0, .7, .93]); a2 = fig.add_axes([.0, .52, .33, .4]); 
for f in json.load(open(N + "N02-25_RailroadSection.geojson"))["features"]:
    c = np.array(f["geometry"]["coordinates"])
    for a in (ax, a2): a.plot(*c[:, :2].T, color="#c4c4c4", lw=.5, zorder=1)
for i, (n, y, col, ls) in enumerate(S, 1):
    for a in (ax, a2):
        for c in ls: a.plot(*np.array(c)[:, :2].T, color=col, lw=3.2, zorder=3)
    m = max(ls, key=len); m = np.array(m)[len(m) // 2][:2]
    for a, ok in ((a2, m[0] < 132.4), (ax, m[0] >= 132.4)):
        if ok:
            dx, dy = {7: (.05, -.22), 10: (.05, .2), 8: (-.25, .1), 9: (-.28, 0), 1: (-.5, -.55), 6: (.5, -.5), 11: (-.5, .5)}.get(i, (.3, .1))
            a.annotate(str(i), m, m + np.array([dx, dy]), fontsize=15, color="white", ha="center", va="center", zorder=5, bbox=dict(boxstyle="circle,pad=.25", fc=col, ec="white"), arrowprops=dict(arrowstyle="-", color=col))
ax.set_xlim(129.2, 146); ax.set_ylim(31, 45.7); ax.set_aspect(1.24, adjustable="datalim"); ax.axis("off")
a2.set_xlim(129.4, 132.45); a2.set_ylim(31.4, 34.4); a2.set_aspect(1.19, adjustable="box"); a2.set_xticks([]); a2.set_yticks([]); a2.set_title("九州と山口", fontsize=12)
fig.text(.02, .955, "本線の通り道が移って、「本線」の名前を失った 12 の区間", fontsize=21)
for i, (n, y, col, _) in enumerate(S, 1): fig.text(.69, .9 - i * .055, f"{i}  {y} 年  {n}", fontsize=14, color=col)
for j, (t, col) in enumerate((("青 = 別の名前で、線路が残る 7", L), ("赤 = 鉄道としては廃止 4", D), ("橙 = 本線に戻った 1", R))): fig.text(.69, .17 - j * .04, t, fontsize=13, color=col)
fig.text(.69, .03, "線: 国土数値情報 鉄道 N02-25、© OpenStreetMap contributors\n3 番は仮の直線", fontsize=8)
fig.savefig(O / "map_12_sections.png"); plt.close()

T = [("国府津-沼津", "御殿場まわり", "熱海まわり", "短くて低い方へ"), ("岩国-櫛ケ浜", "柳井まわり", "玖珂まわり", "1934 年は短い方へ、1944 年は長い方へ戻る"), ("八代-鹿児島", "人吉まわり", "川内まわり", "長くて低い方へ"), ("長万部-札幌", "小樽まわり", "苫小牧まわり", "長くて低い方へ"), ("都城-隼人", "吉松まわり", "霧島神宮まわり", "短くて高い方へ"), ("江北-諫早", "早岐まわり", "肥前鹿島まわり", "短くて低い方へ")]
fig, A = plt.subplots(2, 3, figsize=(16, 9), dpi=120)
for a, (k, o, n, t) in zip(A.flat, T):
    for s, c, lab in (("前", "#777777", o), ("後", "#1769aa", n)):
        q = P[f"{k}|{s}"]; a.plot(q["s"], q["h"], color=c, lw=1.8, label=f"{lab} {q['s'][-1]:.0f} km、最高 {max(q['h']):.0f} m")
    a.set_title(f"{k}: {t}", fontsize=13); a.legend(fontsize=9.5, loc="upper right"); a.set_ylim(0, max(max(P[f'{k}|{s}']['h']) for s in "前後") * 1.4); a.set_xlabel("距離 km"); a.set_ylabel("標高 m")
fig.suptitle("主役が入れ替わる前と後の断面 (灰 = もとの道、青 = 新しい道)", fontsize=17); fig.text(.5, .005, "線 © OpenStreetMap contributors、標高 地理院タイル", ha="center", fontsize=9)
fig.tight_layout(); fig.savefig(O / "profiles_before_after.png")
