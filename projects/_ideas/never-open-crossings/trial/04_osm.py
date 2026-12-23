"""カルテの踏切に位置を付け、駅と側線までの距離を測る (手順は 01_fetch.py の冒頭)。

- OpenStreetMap の日本の抽出 (2026-08-31、ODbL) から、次で抜いた物を読む (tmp/.cache/never-open-crossings/osm)
    osmium tags-filter <抽出> n/railway=level_crossing,crossing,station,halt -R -o pts.osm.pbf
    osmium tags-filter <抽出> n/railway=level_crossing w/railway=rail,light_rail,subway,tram -o rail.osm.pbf
    osmium export で pts.geojsonl と lines.geojsonl にする
- 位置: 所在地の町や丁目の代表点 (アドレス・ベース・レジストリ) を求め、2.5 km 以内で名前が同じ踏切を探す。
  見つかれば how=name。無ければ、同じ路線の、まだ使っていない踏切のうち、いちばん近い物 (how=line、1.5 km 以内)。
  町の代表点から選ぶので、どの踏切かは 1 つか 2 つ隣とずれることがある。地図には使い、駅までの距離の比較には使わない。
出力: tmp/.cache/never-open-crossings/crossings_geo.csv
"""
import csv
import io
import json
import math
import os
import re
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from pyproj import Transformer
from shapely import STRtree
from shapely.geometry import LineString, Point
from shapely.ops import transform

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/never-open-crossings"
# アドレス・ベース・レジストリの置き場 (mt_town_all と mt_town_pos_prefNN の zip)
ABR = Path(os.environ["ABR_CSV_DIR"])
TO = Transformer.from_crs(4326, 3857, always_xy=True)
KAN = str.maketrans("一二三四五六七八九", "123456789")


def km_scale(lat):
    return math.cos(math.radians(lat))


def kan2num(s):
    def f(m):
        x = m.group(1)
        if "十" in x:
            a, b = x.split("十", 1)
            return str((int(a.translate(KAN)) if a else 1) * 10 + (int(b.translate(KAN)) if b else 0)) + "丁目"
        return x.translate(KAN) + "丁目"
    return re.sub(r"([一二三四五六七八九十]+)丁目", f, s)


def naddr(s):
    s = unicodedata.normalize("NFKC", s).replace(" ", "")
    s = kan2num(s).replace("ヶ", "ケ").replace("が丘", "ケ丘").replace("−", "-").replace("―", "-")
    s = re.sub(r"(大字|字)", "", s)
    return s


def nname(s):
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\(.*?\)|踏切道?|第|号|[ 　・ノのヶケが]", "", s)
    s = s.translate(KAN)
    return s


def lkey(line, op=""):
    """路線の名前を、OSM の線路の名前に含まれる形へ直す。1 つの踏切に複数の路線があれば全部返す。"""
    fix = {"東海道線": ["東海道"], "山陽線": ["山陽本線"], "東北線": ["東北本線"], "函館線": ["函館本線"], "鹿児島線": ["鹿児島本線"],
           "常磐線": ["常磐線"], "総武線": ["総武"], "山陰線": ["山陰本線"], "中央線": ["中央本線", "中央線"], "片町線": ["片町線", "学研都市線"],
           "東上本線": ["東上"], "伊勢崎線": ["伊勢崎線", "スカイツリーライン"],
           "赤羽線": ["赤羽線", "埼京線"], "京成松戸線": ["京成松戸線", "新京成"]}
    out = []
    for x in re.split(r"[、,]", line):
        if x == "本線":
            # 事業者の本線 (京急、京成、相鉄、阪神、神戸電鉄)
            out += {"京浜急行電鉄": ["京急本線", "京浜急行"], "京成電鉄": ["京成本線"], "相模鉄道": ["相鉄本線", "相模鉄道本線"]}.get(op, ["本線"])
        else:
            out += fix.get(x, [x])
    return out


def towns():
    pos = {}
    for f in ABR.glob("mt_town_pos_pref*.csv.zip"):
        z = zipfile.ZipFile(f)
        for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8-sig")):
            if r["rep_lon"]:
                pos.setdefault((r["lg_code"], r["machiaza_id"]), (float(r["rep_lon"]), float(r["rep_lat"])))
    out = {}
    z = zipfile.ZipFile(ABR / "mt_town_all.csv.zip")
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8-sig")):
        p = pos.get((r["lg_code"], r["machiaza_id"]))
        if not p:
            continue
        # 郡の名前は、カルテに書かれないことが多いので、有る形と無い形の両方で引く
        for county in {r["county"], ""}:
            base = naddr(r["pref"] + county + r["city"] + r["ward"] + r["oaza_cho"])
            if r["chome_number"]:
                out.setdefault(base + r["chome_number"] + "丁目", p)
                out.setdefault(base + r["chome_number"] + "-", p)
            out.setdefault(base, p)
    return out


def cities():
    """町が引けないときのための、市区町村の代表点。"""
    def rd(name):
        z = zipfile.ZipFile(ABR / name)
        return csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8-sig"))
    pos = {r["lg_code"]: (float(r["rep_lon"]), float(r["rep_lat"])) for r in rd("mt_city_pos_all.csv.zip") if r["rep_lon"]}
    return {naddr(r["pref"] + r["city"] + r["ward"]): pos[r["lg_code"]] for r in rd("mt_city_all.csv.zip") if r["lg_code"] in pos}


def main():
    tw, ct_pos = towns(), cities()
    cx, st = [], []
    for ln in open(CACHE / "osm/pts.geojsonl"):
        o = json.loads(ln)
        p = o["properties"]
        q = Point(TO.transform(*o["geometry"]["coordinates"]))
        lonlat = o["geometry"]["coordinates"]
        if p["railway"] in ("level_crossing", "crossing"):
            cx.append((q, lonlat, nname(p.get("name", "")), p["railway"]))
        elif p.get("station") not in ("monorail", "funicular") and p.get("name"):
            st.append((q, p["name"]))
    yard, onway = [], defaultdict(set)
    for ln in open(CACHE / "osm/lines.geojsonl"):
        o = json.loads(ln)
        p = o["properties"]
        if p.get("railway") in ("rail", "light_rail", "narrow_gauge", "tram", "abandoned", "disused", "razed"):
            for c in o["geometry"]["coordinates"]:
                onway[tuple(c)].add(p.get("name", "") + "|" + p.get("operator", ""))
        if p.get("railway") in ("rail", "narrow_gauge", "subway") and p.get("service") == "yard":
            yard.append(transform(TO.transform, LineString(o["geometry"]["coordinates"])))
    ct, stt, yt = STRtree([c[0] for c in cx]), STRtree([s[0] for s in st]), STRtree(yard)
    rows = list(csv.DictReader(open(CACHE / "crossings.csv")))
    how, used = Counter(), set()
    jr = re.compile("旅客鉄道")
    for r in rows:
        a = naddr(r["addr"])
        if not a.startswith(r["pref"] or "x"):
            a = "北海道" + a
        p = None
        for n in range(len(a), 5, -1):
            if a[:n] in tw:
                p = tw[a[:n]]
                break
        r.update(lon="", lat="", how="none", station="", station_m="", yard_m="")
        if p:
            k = km_scale(p[1])
            q = Point(TO.transform(*p))
            cand = [(q.distance(cx[i][0]) * k, i) for i in ct.query(q.buffer(2500 / k), predicate="intersects")]
            # 連名の踏切 (乗馬、野田線第4号) は、どちらかの名前で探す
            names = {nname(x) for x in re.split(r"[、,]", r["name"])}
            hit = sorted(c for c in cand if cx[c[1]][2] and cx[c[1]][2] in names)
            if hit:
                best, r["how"] = hit[0], "name"
            else:
                keys = lkey(r["line"], r["operator"])
                ok = sorted((d, i) for d, i in cand if d < 1500 and i not in used
                            and any(k2 in nm for k2 in keys for nm in onway[tuple(cx[i][1])])
                            and (not jr.search(r["operator"]) or any(re.search("JR|旅客鉄道", nm) for nm in onway[tuple(cx[i][1])])))
                best = ok[0] if ok else None
                r["how"] = "line" if ok else "none"
            if best:
                g = cx[best[1]]
                # 複線の 2 つ目の点も、使った物として外す
                used.update(i for i in ct.query(g[0].buffer(25 / k)))
                r["lon"], r["lat"] = (round(v, 6) for v in g[1])
                i = stt.nearest(g[0])
                r["station"], r["station_m"] = st[i][1], round(g[0].distance(st[i][0]) * k)
                r["yard_m"] = round(g[0].distance(yard[yt.nearest(g[0])]) * k)
            else:
                # 地図に点を打つためだけに、町の代表点を入れる (除却された踏切もここに入る)
                r["lon"], r["lat"], r["how"] = round(p[0], 6), round(p[1], 6), "town"
        else:
            # 全国の地図だけに使う粗い位置
            hit = max((c for c in ct_pos if a.startswith(c)), key=len, default=None)
            if hit:
                r["lon"], r["lat"], r["how"] = *ct_pos[hit], "city"
        how[r["how"], float(r["peak_min"] or 0) >= 40] += 1
    print(how)
    with open(CACHE / "crossings_geo.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)
    # 全国の踏切 (自動車も通る踏切の点) から駅までの距離。複線の 2 つの点は 40 m の格子で 1 つにまとめる
    seen, d = set(), []
    for g, ll, _, kind in cx:
        key = (round(g.x / 48), round(g.y / 48))
        if key in seen:
            continue
        seen.add(key)
        d.append(g.distance(st[stt.nearest(g)][0]) * km_scale(ll[1]))
    json.dump([round(x) for x in d], open(CACHE / "all_station_m.json", "w"))
    print("全国の踏切の点", len(cx), "まとめた数", len(d))


if __name__ == "__main__":
    main()
