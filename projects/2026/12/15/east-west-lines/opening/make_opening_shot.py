"""冒頭のショット JSON (opening/shots/opening.json) を作る。語りの実尺を VOICEVOX で測ってショットの長さを決める。

    python3 make_opening_shot.py          # 語りを合成して長さを測り、全行のカナを表示し、shots/opening.json を書く
    node packages/renderer/dist/src/render.js <slug>/opening/shots/opening.json --project <slug>/opening \
         --out <slug>/opening/out/opening        # 書き出し (ホストの資源制限の規則に従って流す)

データ: REPO/tmp/.cache/east-west-lines/line_geoms.geojson (trial/05_line_geoms.py)、opening/assets/ (make_assets.py と写真)
声: 四国めたん ノーマル (VOICEVOX speaker 2、持ち主の指定、2026-12-15)、speed 0.95 (roads-to-the-moon と同じ)。
色は 1 色 1 本で、サムネイル (packaging/thumbs.py) と本編で同じ。
"""
from __future__ import annotations

import io
import json
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

from shapely.geometry import LineString, MultiLineString, shape
from shapely.ops import linemerge

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
ENGINE = "http://127.0.0.1:50021"
SPEAKER, SPEED = 2, 0.95
TTS = {"url": ENGINE, "padStart": 0.3, "pause": 0.25, "padEnd": 0.45, "wrap": 26}

COLOURS = {
    "freq": "#ffd60a", "istl": "#ff453a", "dialect": "#32d74b", "ntt": "#0a84ff", "meti": "#64d2ff",
    "jma": "#ff9f0a", "donbei": "#ff375f", "zoni": "#ffffff", "sangen": "#bf5af2", "escalator": "#d4f75c",
    "beef": "#ffb0c8",
}
ORDER = list(COLOURS)
SPREAD = 0.03        # 同じ県境に重なる線を見分けるため、線ごとに東西へずらす量 (度)。模式図
NAGOYA = [136.906, 35.181]
PHOTO_CREDIT = "写真：Umako / Wikimedia Commons (CC0)"
POP_CREDIT = "人口：2020年国勢調査 1km四方の人口 (総務省統計局)"

# (語りの字幕, 読み) 読みは VOICEVOX に渡す文。字幕はそのまま
LINES = [
    ("名古屋は、東日本でしょうか。それとも、西日本でしょうか。", None),
    ("気象庁の天気予報では、名古屋は、東日本です。", None),
    ("ところが、NTTの電話の区域では、名古屋は、西日本です。", "ところが、エヌティーティーの電話の区域では、名古屋は、西日本です。"),
    ("同じ名古屋が、線によって、東日本にも、西日本にもなるのです。", None),
    ("日本地図に、異変があります。東日本と西日本の境目が、11本もあるのです。",
     "にほんちずに、異変があります。東日本と西日本の境目が、ジュウイッポンもあるのです。"),
    ("境目の線は、電気、ことば、地面、どん兵衛、お雑煮にまで、引かれています。",
     "境目の線は、電気、ことば、地面、ドンベー、お雑煮にまで、引かれています。"),
    ("11本の線は、どこに集まって、どこでずれるのでしょうか。", "ジュウイッポンの線は、どこに集まって、どこでずれるのでしょうか。"),
    ("国勢調査の人口で、線ごとに、東と西に何人が住んでいるかも、数えました。", None),
]
# 読みの直しは LINES の 2 つめに書く。東日本はエンジンのユーザー辞書でヒガシニホン (opening.md)。5 行目はシリーズ「地理異変探索室」の冒頭のせりふ。
# かなで書くと「ヒガシニ/ホン」「ニ/シ/ニホン」と句が切れた (2026-12-15 に試した)。どちらも辞書にある読み。
# 「全部で11本」は「ジュウ/イッポン」と切れるのでカタカナ、「どん兵衛」は単独だと「ドンヒョオエ」になるので「ドンベー」。
READING: list[tuple[str, str]] = []


def reading(text: str) -> str:
    for a, b in READING:
        text = text.replace(a, b)
    return text


def post(path: str, params: dict, body: bytes | None = None) -> bytes:
    url = f"{ENGINE}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, data=body or b"", method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def measure(text: str) -> tuple[float, str]:
    q = json.loads(post("/audio_query", {"text": text, "speaker": SPEAKER}))
    q["speedScale"] = SPEED
    kana = q.get("kana", "")
    wav = post("/synthesis", {"speaker": SPEAKER}, json.dumps(q).encode())
    with wave.open(io.BytesIO(wav)) as w:
        return w.getnframes() / w.getframerate(), kana


def line_parts(min_len=0.04) -> dict[str, list[list[list[float]]]]:
    gj = json.loads((REPO / "tmp/.cache/east-west-lines/line_geoms.geojson").read_text())
    out = {}
    for f in gj["features"]:
        lid = f["properties"]["id"]
        g = shape(f["geometry"])
        if g.geom_type == "GeometryCollection":
            g = MultiLineString([p for p in g.geoms if p.geom_type == "LineString"])
        m = linemerge(g) if g.geom_type == "MultiLineString" else g
        parts = [m] if isinstance(m, LineString) else list(m.geoms)
        dx = (ORDER.index(lid) - (len(ORDER) - 1) / 2) * SPREAD
        keep = []
        for p in parts:
            if p.length < min_len:
                continue
            p = p.simplify(0.005)
            keep.append([[round(x + dx, 4), round(y, 4)] for x, y in p.coords])
        out[lid] = sorted(keep, key=lambda c: -LineString(c).length)
    return out


def mid(coords):
    ls = LineString(coords)
    p = ls.interpolate(0.5, normalized=True)
    return [round(p.x, 4), round(p.y, 4)]


def lines_ov(parts, lid, width, draw=None, fade=None):
    ov = []
    for c in parts[lid]:
        o = {"type": "line", "coords": c, "color": COLOURS[lid], "width": width}
        if draw:
            o["draw"] = draw
        if fade is not None:
            o["fade"] = fade
        ov.append(o)
    return ov


def main() -> None:
    durs = []
    print("語りのカナ (送った文のまま):")
    for i, (text, speech) in enumerate(LINES, 1):
        d, kana = measure(reading(speech or text))
        durs.append(d)
        print(f"  {i}. {d:5.2f}s  {kana}")
    shot_len = [TTS["padStart"] + d + TTS["padEnd"] + 0.35 for d in durs]
    print("ショットの長さ:", [round(x, 2) for x in shot_len], "合計", round(sum(shot_len), 1), "秒")

    P = line_parts()
    voice = lambda i: [{"voice": "m", "text": LINES[i][0], "speech": reading(LINES[i][1] or LINES[i][0])}]
    chubu0 = {"center": [136.95, 35.45], "zoom": 7.55, "pitch": 0, "bearing": 0}
    chubu1 = {"center": [136.95, 35.45], "zoom": 7.35, "pitch": 0, "bearing": 0}
    chubu2 = {"center": [136.93, 35.33], "zoom": 7.95, "pitch": 0, "bearing": 0}
    japan = {"center": [136.8, 36.7], "zoom": 5.35, "pitch": 0, "bearing": 0}
    japan2 = {"center": [136.8, 36.6], "zoom": 5.5, "pitch": 0, "bearing": 0}
    band = {"center": [137.3, 36.0], "zoom": 6.55, "pitch": 0, "bearing": 0}
    band2 = {"center": [137.3, 36.0], "zoom": 6.35, "pitch": 0, "bearing": 0}

    nagoya_dot = {"type": "label", "at": NAGOYA, "text": "名古屋", "dot": True}
    jma_tag = {"type": "label", "at": [136.05, 35.05], "text": "気象庁の天気予報", "style": "tag",
               "color": COLOURS["jma"], "offset": [-40, -40]}
    ntt_tag = {"type": "label", "at": [137.75, 36.05], "text": "NTTの電話の区域", "style": "tag",
               "color": COLOURS["ntt"], "offset": [60, -30]}
    east_tag = {"type": "label", "at": NAGOYA, "text": "東日本", "style": "tag", "color": COLOURS["jma"],
                "offset": [0, -80]}
    west_tag = {"type": "label", "at": NAGOYA, "text": "西日本", "style": "tag", "color": COLOURS["ntt"],
                "offset": [0, 80]}

    def carry(o):
        o = dict(o)
        o.pop("show", None)
        if o["type"] == "label":
            o["enter"] = "none"
        return o

    shots = []
    # 1 名古屋の写真
    shots.append({"duration": shot_len[0], "from": chubu0, "to": chubu0, "lines": voice(0), "overlays": [
        {"type": "panel", "src": "assets/nagoya_meieki_16x9.jpg", "caption": "名古屋駅の前 (名古屋市中村区)",
         "credit": PHOTO_CREDIT, "fullscreen": True}]})
    # 2 気象庁の線、名古屋は東日本
    s2 = lines_ov(P, "jma", 7, draw=[0.12, 0.55]) + [
        nagoya_dot, dict(jma_tag, show=[0.15, 1]), dict(east_tag, show=[0.62, 1])]
    shots.append({"duration": shot_len[1], "from": chubu0, "to": chubu1, "lines": voice(1), "overlays": s2})
    # 3 NTT の線、名古屋は西日本
    s3 = (lines_ov(P, "jma", 7, fade=0) + [carry(nagoya_dot), carry(jma_tag), carry(east_tag)]
          + lines_ov(P, "ntt", 7, draw=[0.2, 0.6]) + [dict(ntt_tag, show=[0.22, 1]), dict(west_tag, show=[0.72, 1])])
    shots.append({"duration": shot_len[2], "from": chubu1, "to": chubu1, "lines": voice(2), "overlays": s3})
    # 4 同じ名古屋が、東にも西にも。名古屋へ寄る
    s4 = (lines_ov(P, "jma", 7, fade=0) + lines_ov(P, "ntt", 7, fade=0)
          + [carry(nagoya_dot), carry(jma_tag), carry(ntt_tag), carry(east_tag), carry(west_tag)])
    shots.append({"duration": shot_len[3], "from": chubu1, "to": chubu2, "lines": voice(3), "overlays": s4})
    # 5 列島へ引き、残り 9 本を次々に引く。数え上げは 2 本から 11 本
    rest = [l for l in ORDER if l not in ("jma", "ntt")]
    s5 = lines_ov(P, "jma", 5, fade=0) + lines_ov(P, "ntt", 5, fade=0)
    for k, lid in enumerate(rest):
        a = 0.28 + k * 0.065
        s5 += lines_ov(P, lid, 5, draw=[a, a + 0.12])
    s5.append({"type": "counter", "screen": [1490, 120], "caption": "境目と言われる線", "value": 11, "from": 2,
               "unit": "本", "countUp": [0.28, 0.95], "countEase": "linear"})
    shots.append({"duration": shot_len[4], "path": "fly", "from": chubu2, "to": japan, "lines": voice(4),
                  "overlays": s5})
    all_lines = lambda w: sum((lines_ov(P, l, w, fade=0) for l in ORDER), [])
    eleven = {"type": "label", "screen": [1560, 90], "text": "境目の線 11本", "style": "tag", "enter": "none"}
    # 6 電気、ことば、地面、どん兵衛、お雑煮。語に合わせて、その線に札
    named = [("freq", "電気", [138.95, 35.25], [60, 40]), ("dialect", "ことば", [137.95, 37.25], [70, -30]),
             ("istl", "地面", [138.25, 35.95], [80, 0]), ("donbei", "どん兵衛", [136.0, 36.1], [-110, -20]),
             ("zoni", "お雑煮", [139.95, 38.75], [90, -20])]
    s6 = all_lines(5) + [eleven]
    t0, step = 0.22, 0.12
    for k, (lid, name, at, off) in enumerate(named):
        s6.append({"type": "label", "at": at, "text": name, "style": "tag", "color": COLOURS[lid], "offset": off,
                   "show": [t0 + k * step, 1]})
    shots.append({"duration": shot_len[5], "from": japan, "to": japan2, "lines": voice(5), "overlays": s6})
    # 7 線はどこに集まり、どこでずれるか。中部の束へ寄る
    shots.append({"duration": shot_len[6], "from": japan2, "to": band, "lines": voice(6),
                  "overlays": all_lines(6) + [eleven]})
    # 8 国勢調査の人口で、線ごとに東と西の人を数えた。人口の夜景が灯り、列島まで引く
    glow = {"type": "image", "src": "assets/pop_glow.png", "bbox": [127.5, 30.0, 146.5, 46.0], "credit": POP_CREDIT}
    src_tag = {"type": "label", "screen": [330, 90], "text": "2020年 国勢調査  1km四方の人口", "style": "tag",
               "show": [0.2, 1]}
    # 昼の地図の上では夜景が薄いので、黒い半透明の画像を夜景と線の下に敷く (tint は線まで暗くする)
    dark = {"type": "image", "src": "assets/dark.png", "bbox": [-180, -85, 180, 85], "show": [0.05, 1], "fade": 0.25}
    shots.append({"duration": shot_len[7] + 0.8, "from": band, "to": japan, "lines": voice(7),
                  "overlays": [dark, dict(glow, show=[0.12, 1], fade=0.3)] + all_lines(6) + [eleven, src_tag]})

    spec = {"width": 1920, "height": 1080, "fps": 30, "base": "seamlessphoto", "dem": "gsi", "hillshade": 0.3,
            "creditBar": True, "world": "bluemarble", "worldFade": [8.6, 9.6], "background": "#040812", "voices": {"m": {"speaker": SPEAKER, "name": "四国めたん", "speed": SPEED}},
            "tts": TTS, "credits": ["線の位置は、重なりを避けて少しずつずらした模式図"], "shots": shots}
    (HERE / "shots").mkdir(exist_ok=True)
    (HERE / "shots" / "opening.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    print("wrote", HERE / "shots" / "opening.json")


if __name__ == "__main__":
    main()
