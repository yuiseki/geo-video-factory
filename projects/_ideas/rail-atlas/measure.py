"""Run from repository root with N02-25. Distances in km, azimuth clockwise from north."""

import json
import runpy

p = runpy.run_path("projects/_ideas/line-shapes/trial/01_paths.py")
rails, stations = [
    json.loads((p["N02"] / f"N02-25_{kind}.geojson").read_text())["features"]
    for kind in ("RailroadSection", "Station")
]
routes = {
    "joetsu": ("上越新幹線", "高崎 越後湯沢 長岡 新潟"),
    "nagano": ("北陸新幹線", "軽井沢 長野 富山 金沢"),
    "sanyo": ("山陽新幹線", "新大阪 岡山 広島 博多"),
    "kyushu": ("九州新幹線", "博多 熊本 鹿児島中央"),
    "hokkaido": ("北海道新幹線", "新青森 奥津軽いまべつ 木古内 新函館北斗"),
    "enoden": ("江ノ島電鉄線", "藤沢 江ノ島 鎌倉"),
    "metro": ("3号線銀座線", "渋谷 新橋 上野 浅草"),
    "nambu": ("南武線", "川崎 武蔵小杉 登戸 立川"),
    "yokohama": ("横浜線", "東神奈川 新横浜 町田 八王子"),
    "chuo": ("中央線", "新宿 立川 八王子 甲府"),
    "boso": ("外房線", "千葉 大網 勝浦 安房鴨川"),
    "hakodate": ("函館線", "函館 長万部 倶知安 小樽 札幌"),
    "nikko": ("日光線", "宇都宮 鹿沼 今市 日光"),
    "senzan": ("仙山線", "仙台 作並 山寺 羽前千歳"),
    "shikoku": ("土讃線", "多度津 阿波池田 大歩危 高知"),
    "tokaido": ("東海道新幹線", "東京 品川 新横浜 小田原 熱海 三島 静岡 浜松 名古屋 京都 新大阪"),
}
points = {}


def at(name, line):
    coords = [
        pt
        for f in stations
        if (q := f["properties"])["N02_003"] == line and q["N02_005"] == name
        for pt in f["geometry"]["coordinates"]
    ]
    assert coords, (name, line)
    v = [sum(col) / len(col) for col in zip(*coords)]
    assert max(p["km"](x, v) for x in coords) < 1
    points.setdefault(name, v)
    return v


paths = {}
for key, (line, places) in routes.items():
    names = places.split()
    pts = [at(s, line) for s in names]
    graph = p["graph"](rails, [line])
    path = p["route"](graph, pts)
    assert all(min(p["km"](s, x) for x in path) < 0.3 for s in pts)
    paths[key] = [names, path]
    length = sum(p["km"](a, b) for a, b in zip(path, path[1:]))
    direct = p["km"](path[0], path[-1])
    print(key, round(length, 2), round(direct, 2), round(length / direct, 3))
for line, names in [
    ("東北新幹線", "盛岡 福島 大宮"),
    ("東海道線", "横浜 神戸"),
    ("根岸線", "桜木町"),
    ("函館線", "旭川"),
    ("奥羽線", "秋田 山形 青森"),
    ("予讃線", "松山 高松"),
    ("山陰線", "鳥取 松江"),
    ("日豊線", "大分 宮崎"),
    ("長崎線", "長崎 佐賀"),
    ("北陸新幹線", "福井 敦賀"),
    ("紀勢線", "和歌山 津"),
    ("沖縄都市モノレール線", "那覇空港"),
]:
    for name in names.split():
        at(name, line)
(p["OUT"] / "rail-atlas.json").write_text(json.dumps([points, paths], ensure_ascii=False))
