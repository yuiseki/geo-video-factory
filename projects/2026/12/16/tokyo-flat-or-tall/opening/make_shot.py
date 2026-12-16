"""冒頭の 3D の区切り (西新宿の超高層ビル街が 1 階ずつ地面へ沈む) の撮影の指定を書く。

    python3 make_shot.py        # shots/sink.json を書く (out/voice/timing.json が先に要る)
    node packages/renderer/dist/src/render.js projects/2026/12/16/tokyo-flat-or-tall/opening/shots/<sink|kanto>.json \
         --project projects/2026/12/16/tokyo-flat-or-tall/opening --out projects/2026/12/16/tokyo-flat-or-tall/opening/out/<sink|kanto> \
         --no-voice                 (kanto は --stills 1 でよい)

建物: PLATEAU++ v0.3.0 の共有キャッシュの 2 範囲 (out/plateau-w、out/plateau-e は相対リンク)。高さは Exploration で
取った PLATEAU の属性 (REPO/tmp/.cache/tokyo-flat-or-tall/floor/<区>.csv の height_m、gml_id で 3D の建物と結ぶ)。
階数 (storeys_above) を使わない理由: PLATEAU は 1 棟の記録を複数の部分に分け、どの部分にも記録全体の階数を付ける
(都庁の低い部分も 48 階)。部分ごとの高さで沈めれば、どの部分も見た目どおりに下がる。高さが無い部分だけ階数 x 3.5 m。
沈め方: どの部分も同じ速さ (m/秒) で下がり、1 階分 (FLOOR_M) を残して止まる。2 階分より高い部分だけを動かす。
20 m 以上は 1 つずつ、それより低い部分は高さの帯 (3 m) と 200 m 四方の升ごとにまとめる (まとめの高さに地面の起伏が
入りすぎないように)。PLATEAU の無い所を補った建物 (city-proxy、id は gsi/...) も、manifest の buildings.json の
高さで同じように沈める (201 m の塔もある。沈めないと、PLATEAU の街が沈んだあとに塔だけが残る)。補った建物には位置が
無いので、範囲の全部を動かし、低いものはタイルと高さの帯ごとにまとめる。
レンダラーの rise は「まとめの高さ x (1 - 3 次の易し)」だけ沈めるので、望む高さの割合から逆算して鍵を打つ。
"""
from __future__ import annotations

import csv
import glob
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
FLOOR = REPO / "tmp/.cache/tokyo-flat-or-tall/floor"
BOXES = {"w": "44e60508b6e29861", "e": "200b3f76fbcc4a5a"}
CAM_FROM = {"center": [139.6955, 35.6905], "zoom": 15.45, "pitch": 62, "bearing": 48}
CAM_TO = {"center": [139.6948, 35.6902], "zoom": 15.75, "pitch": 63, "bearing": 60}
NEAR_M = 2600          # カメラの見る点からこの距離の内側の建物だけ沈める (外は遠くて見えにくい、群を減らす)
CELL = 0.002           # 20 m より低い部分をまとめる升 (度、約 200 m)
FLOOR_M = 3.5          # 残す 1 階分の高さ
SOLO_M = 20.0          # これ以上の部分は 1 つずつ沈める
END_PAD = 1.0          # 最も高いビルが 1 階になるのは、floor の行の終わりのこの秒数前


def links() -> None:
    for k, box in BOXES.items():
        p = HERE / "out" / f"plateau-{k}"
        if not p.exists():
            p.symlink_to(Path("../../../../../../../tmp/.cache/plateau-pp/v0.3.0/boxes") / box)


def at(tl, key, kana=None) -> float:
    l = next(x for x in tl["lines"] if x["key"] == key)
    if kana is None:
        return l["start"]
    return l["start"] + next(t for k, t in l["phrases"] if k.startswith(kana))


def end(tl, key) -> float:
    l = next(x for x in tl["lines"] if x["key"] == key)
    return l["start"] + l["dur"]


def rise_keys(h: float, t0: float, v: float, steps: int = 8) -> list[list[float]]:
    """高さ h m の部分 (またはまとめ) を t0 から v m/秒で 1 階分まで下ろす rise の鍵。"""
    t1 = t0 + (h - FLOOR_M) / v
    keys = [[round(t0, 3), 1.0]]
    for i in range(1, steps + 1):
        t = t0 + (t1 - t0) * i / steps
        up = max(FLOOR_M / h, (h - v * (t - t0)) / h)       # 立っている高さの割合
        g = 1 - (1 - up) ** (1 / 3)                        # レンダラーの易し (up = 1 - (1 - g)^3) を戻す
        keys.append([round(t, 3), round(g, 4)])
    return keys


def main() -> None:
    links()
    tl = json.loads((HERE / "out/voice/timing.json").read_text())
    ids = set()
    for k in BOXES:
        for t in json.loads((HERE / "out" / f"plateau-{k}" / "manifest.json").read_text())["tiles"]:
            ids.update(t["ids"])
    lon0, lat0 = CAM_FROM["center"]
    rows = []
    for f in sorted(glob.glob(str(FLOOR / "131*.csv"))):
        with open(f) as fh:
            for r in csv.DictReader(fh):
                if r["gml_id"] not in ids:
                    continue
                if r["height_m"]:
                    k = float(r["height_m"])
                elif r["storeys_above"]:
                    k = float(r["storeys_above"]) * FLOOR_M
                else:
                    continue
                lon, lat = float(r["lon"]), float(r["lat"])
                dx = (lon - lon0) * 111320 * math.cos(math.radians(lat0))
                dy = (lat - lat0) * 110950
                if k > 2 * FLOOR_M and math.hypot(dx, dy) <= NEAR_M:
                    rows.append((r["gml_id"], k, lon, lat))
    kmax = max(k for _, k, _, _ in rows)
    t0 = at(tl, "flat", "ゼ")                               # 「全部平屋にします」の「全部」で沈み始める
    t_end = end(tl, "floor") - END_PAD
    rate = (kmax - FLOOR_M) / (t_end - t0)
    groups = []
    cells: dict[tuple, list[str]] = defaultdict(list)
    for gid, k, lon, lat in rows:
        if k >= SOLO_M:
            groups.append({"ids": [gid], "rise": rise_keys(k, t0, rate)})
        else:
            cells[(int(k // 3), int(lon / CELL), int(lat / CELL))].append((gid, k))
    for b in BOXES:
        root = HERE / "out" / f"plateau-{b}"
        for t in json.loads((root / "manifest.json").read_text())["tiles"]:
            if t.get("kind") != "city-proxy":
                continue
            for x in json.loads((root / t["buildings"]).read_text())["buildings"]:
                h = float(x["height"])
                if h <= 2 * FLOOR_M:
                    continue
                if h >= SOLO_M:
                    groups.append({"ids": [x["id"]], "rise": rise_keys(h, t0, rate)})
                else:
                    cells[(int(h // 3), t["glb"])].append((x["id"], h))
    for g in cells.values():
        hk = max(k for _, k in g)
        groups.append({"ids": [x for x, _ in g], "rise": rise_keys(hk, t0, rate)})
    dur = round(at(tl, "spill") + 0.6, 2)                  # 地図へ切り替わる少し後まで
    pb = [{"manifest": f"out/plateau-{k}/manifest.json", "heightOffset": -39} for k in BOXES]
    for c in pb:
        c["focus"] = groups                                # focus は範囲ごと、タイルごとに効く。両方の範囲に渡す
    spec = {"width": 1920, "height": 1080, "fps": 30, "base": "seamlessphoto", "dem": "gsi5a", "hillshade": 0.3,
            "creditBar": True, "credits": [], "drawDistanceM": 6000, "plateauBuildings": pb,
            "shots": [{"duration": dur, "from": CAM_FROM, "to": CAM_TO, "overlays": []}]}
    (HERE / "shots").mkdir(exist_ok=True)
    (HERE / "shots" / "sink.json").write_text(json.dumps(spec, ensure_ascii=False))
    # 関東平野を真上から (compose.py の地図の区切りの下地。packaging の kanto と同じ画、出典はレンダラーの細い帯 1 本にし、compose.py の帯で覆う)
    cam = {"center": [139.74, 35.70], "zoom": 9.45, "pitch": 0, "bearing": 0}
    kanto = {"width": 1920, "height": 1080, "fps": 30, "base": "seamlessphoto", "dem": "gsi", "hillshade": 0.3,
             "creditBar": True, "credits": [], "shots": [{"duration": 1, "from": cam, "to": cam, "overlays": []}]}
    (HERE / "shots" / "kanto.json").write_text(json.dumps(kanto))
    n = sum(1 for _, k, _, _ in rows if k >= SOLO_M)
    print(f"parts {len(rows)} (>= {SOLO_M} m: {n}), groups {len(groups)}, tallest {kmax:.0f} m, "
          f"t0 {t0:.2f} s, done {t_end:.2f} s, {rate:.1f} m/s ({rate / FLOOR_M:.1f} floors/s), shot {dur} s")


if __name__ == "__main__":
    main()
