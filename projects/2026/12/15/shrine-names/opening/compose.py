"""冒頭 (約 29 秒) を描いて opening/candidates/opening.mp4 を書く。

最初のコマから、47 都道府県を「名前の付いた神社のうち、いちばん多い系統」で塗り分けた地図を明るく出す。
地図、色、文字の部品は本編と同じ body/common.py を使う。時刻は voice/timing.json (narration.py が書く) から引く。

場面:
    ask      あなたの県でいちばん多い神社は？ (塗り分けと、系統ごとの 1 位の都道府県の数。続けて九州の北、西日本、関東を順に光らせる)
    count    1 位の数は、八幡が 17 県、稲荷が 15 都道府県
    clash    日本でいちばん多い神社は、稲荷か八幡か。文化庁と神社本庁の資料で答えが食い違う
    promise  およそ 3 万社の名前を地図で数える (本編の 10 章が答え合わせをする 8 都市に「？」を立てる)

使い方:
    python3 opening/narration.py                 先に音声と timing.json を作る
    python3 opening/compose.py                   opening/candidates/opening.mp4
    python3 opening/compose.py --stills 0,2,4    その秒の静止画を opening/candidates/stills/ に書く
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "body"))
import common as C  # noqa: E402
from common import FPS, H, W, Image, ImageDraw  # noqa: E402

TIMING = json.loads((HERE / "voice" / "timing.json").read_text(encoding="utf-8"))
LINES = {ln["key"]: ln for ln in TIMING["lines"]}
TOTAL = TIMING["total"]
HEAD_TRIM = 0.08    # narration.py が行の頭の無音を削るぶん、アクセント句の時刻を前へ寄せる


def at(key: str, kana: str | None = None) -> float:
    """行が始まる秒。kana を渡すと、そのカナで始まるアクセント句を言い始める秒。無ければ落とす。"""
    ln = LINES[key]
    if kana is None:
        return ln["start"]
    for k, s in ln["phrases"]:
        if k.startswith(kana):
            return ln["start"] + max(0.0, s - HEAD_TRIM)
    raise KeyError(f"{key} に「{kana}」で始まる句がありません: {ln['kana']}")


# --- データ: 都道府県の 1 位 (research/data/pref_top_lineage.csv。名前の付いた社の全部で数えたもの) ---------------
TOP = {code: r["top1"] for code, r in C.table("pref_top_lineage.csv").items()}
N_TOP = collections.Counter(TOP.values())
assert (N_TOP["八幡"], N_TOP["稲荷"], sum(N_TOP.values())) == (17, 15, 47), N_TOP      # 語りの数と合わなくなったら止める
HACHIMAN = [c for c, k in TOP.items() if k == "八幡"]
INARI = [c for c, k in TOP.items() if k == "稲荷"]
assert all(c not in (1, 13, 26, 27) for c in HACHIMAN), HACHIMAN                           # 「17 県」と言えるのは、道、都、府が無いから
KYUSHU_N, KANTO = [40, 41, 42, 43, 44], [8, 9, 10, 11, 12, 13, 14]
WEST = list(range(24, 47))                                                                # 近畿、中国、四国、九州
TENJIN_KYUSHU = [c for c in KYUSHU_N if TOP[c] == "天神 (天満)"]
HACHIMAN_WEST = [c for c in WEST if TOP[c] == "八幡"]
INARI_KANTO = [c for c in KANTO if TOP[c] == "稲荷"]
assert len(TENJIN_KYUSHU) == 5 and len(HACHIMAN_WEST) >= 12 and len(INARI_KANTO) == 6, (TENJIN_KYUSHU, HACHIMAN_WEST, INARI_KANTO)
KEYS = [k for k, _ in N_TOP.most_common()]
NAMED = 29277       # OSM で名前の付いた神社 (research/findings.md、本編 1 章)

jp = C.japan()
colors = C.top_colors()
m_all = jp.paint(colors)
m_tenjin, m_west, m_kanto = jp.paint(colors, TENJIN_KYUSHU), jp.paint(colors, HACHIMAN_WEST), jp.paint(colors, INARI_KANTO)
m_hachiman, m_both = jp.paint(colors, HACHIMAN), jp.paint(colors, HACHIMAN + INARI)

CITIES = [("札幌", 43.06, 141.35, -230, -20), ("仙台", 38.27, 140.87, 230, 0), ("新潟", 37.90, 139.02, -220, -130), ("東京", 35.68, 139.77, 130, 190),
          ("名古屋", 35.18, 136.91, 80, 210), ("京都", 35.01, 135.77, -90, 210), ("広島", 34.39, 132.46, -110, -170), ("福岡", 33.59, 130.40, -180, 80)]


def plate(d: ImageDraw.ImageDraw, p: tuple, cx: float, cy: float, region: str, kei: str, ink: tuple, a: float) -> None:
    """地図の 1 点から線を引いて、地域の名前と系統の大きな札を置く。"""
    if a <= 0.01:
        return
    w, h = max(C.length(region, 60), C.length(kei, 100, "serif")) + 56, 216
    d.line((p, (cx, cy)), fill=C.rgba(C.WHITE, a), width=4)
    d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=C.rgba(C.WHITE, a))
    if C.LOG is not None and a > 0.5:
        C.LOG.append(((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), f"[{region}]"))
    C.panel(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), ink, a, opacity=0.96)
    C.text(d, (cx, cy - 60), region, 60, C.WHITE, "sans", "mm", a, log=False)
    C.text(d, (cx, cy + 38), kei, 100, ink, "serif", "mm", a, log=False)


def counts(d: ImageDraw.ImageDraw) -> None:
    """系統ごとの、1 位になった都道府県の数。色の凡例を兼ねる。"""
    C.text(d, (72, 272), "1 位になった都道府県の数", 56, C.SOFT, stroke=4)
    for k, key in enumerate(KEYS):
        y = 352 + k * 70
        d.rounded_rectangle((72, y, 124, y + 52), 8, fill=C.FILL[key])
        C.text(d, (144, y + 26), C.SHORT.get(key, key), 56, C.WHITE, "sans", "lm", stroke=5)
        C.text(d, (600, y + 26), str(N_TOP[key]), 72, C.TEXT[key], "black", "rm", stroke=5)


def ask(t: float) -> Image.Image:
    t1, t2, t3 = at("regions"), at("regions", "ニシニホン"), at("regions", "カントオ")
    im = C.steps(t, [(0, m_all), (t1, m_tenjin), (t2, m_west), (t3, m_kanto)], 0.4)
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 44), "あなたの県で", 84, kind="serif", stroke=7)
    C.text(d, (72, 152), "いちばん多い神社は？", 84, kind="serif", stroke=7)
    counts(d)
    plate(d, jp.center(43), 820, 500, "九州の北", "天神", C.TENJIN, C.ramp(t, t1) * (1 - C.ramp(t, t2)))
    plate(d, jp.center(39), 1230, 806, "西日本", "八幡", C.HACHIMAN_T, C.ramp(t, t2) * (1 - C.ramp(t, t3)))
    plate(d, jp.center(11), 1660, 440, "関東", "稲荷", C.INARI_T, C.ramp(t, t3))
    return im


def count(t: float) -> Image.Image:
    t1, t2 = at("count", "ハチマン"), at("count", "イナリ")
    im = C.steps(t, [(0, m_all), (t1, m_hachiman), (t2, m_both)], 0.4)
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 44), "1 位になった都道府県の数", 72, kind="serif", stroke=7)
    for y, key, unit, ink, t0 in ((440, "八幡", "県", C.HACHIMAN_T, t1), (720, "稲荷", "都道府県", C.INARI_T, t2)):
        a = C.ramp(t, t0, 0.3)
        C.text(d, (72, y), key, 100, ink, "serif", "ls", a, 7)
        wn = C.length(str(N_TOP[key]), 200, "black")
        C.text(d, (300, y), str(N_TOP[key]), 200, ink, "black", "ls", a, 8)
        C.text(d, (300 + wn + 16, y), unit, 72, ink, "sans", "ls", a, 7)
    return im


def clash(t: float) -> Image.Image:
    im = C.steps(t, [(0, m_all), (at("contradiction", "イナリカ") - 0.3, m_both)], 0.5)
    C.shade(im, "l", 0.45)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 44), "日本でいちばん多い神社は", 68, kind="serif", stroke=7)
    C.text(d, (72, 136), "稲荷？", 100, C.INARI_T, "serif", a=C.ramp(t, at("contradiction", "イナリカ")), stroke=8)
    C.text(d, (420, 136), "八幡？", 100, C.HACHIMAN_T, "serif", a=C.ramp(t, at("contradiction", "ハチマンカ")), stroke=8)
    for y, who, kei, ink, t0 in ((310, "文化庁『宗教年鑑』", "稲荷が最も多い", C.INARI_T, at("contradiction", "ブンカ")),
                                 (560, "神社本庁の社名の集計", "八幡が 1 位", C.HACHIMAN_T, at("contradiction", "ジンジャホンチョオ"))):
        a = C.ramp(t, t0)
        C.panel(d, (72, y, 830, y + 230), ink, a, opacity=0.96)
        C.text(d, (104, y + 24), who, 60, C.WHITE, a=a)
        C.text(d, (104, y + 100), kei, 96, ink, "serif", a=a)
    C.text(d, (72, 812), "答えが食い違う", 84, kind="serif", a=C.ramp(t, at("contradiction", "コタエ")), stroke=7)
    return im


def promise(t: float) -> Image.Image:
    t0 = at("promise")
    im = m_all.copy()
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 44), "神社の名前を地図で数える", 72, kind="serif", stroke=7)
    C.number(d, (72, 350), f"{NAMED:,}", "社", 180, stroke=8)
    C.text(d, (72, 390), "OpenStreetMap で", 60, C.SOFT, stroke=4)
    C.text(d, (72, 470), "名前の付いた神社", 60, C.SOFT, stroke=4)
    for k, (name, lat, lon, dx, dy) in enumerate(CITIES):
        C.tag(d, jp.xy(lat, lon), dx, dy, name, "？", C.WHITE, C.ramp(t, t0 + 0.5 + 0.22 * k, 0.3))
    return im


SRC_MAP = f"{C.OSM}  |  {C.GSI}"
SCENES = [
    (0.0, ask, SRC_MAP),
    (at("count") - 0.2, count, SRC_MAP),
    (at("contradiction") - 0.2, clash, f"{C.NENKAN}  |  {C.YATA}  |  {SRC_MAP}"),
    (at("promise") - 0.2, promise, SRC_MAP),
]
STARTS = [s[0] for s in SCENES]


# 字幕の切れ目。(行, 1 行の字幕, その字幕を言い始めるアクセント句のカナ)。1 行目は行の頭から出す。
CUTS = {
    "your_pref": [("あなたの県でいちばん多い神社は、", None), ("何の神様でしょうか。", "ナンノ")],
    "regions": [("九州の北は天神、", None), ("西日本は八幡が多く、", "ニシニホン"), ("関東はほとんど稲荷です。", "カントオ")],
    "count": [("1位の数は、八幡が17県、", None), ("稲荷が15都道府県。", "イナリ")],
    "contradiction": [("では、日本でいちばん多い神社は、", None), ("稲荷か、八幡か。", "イナリカ"), ("文化庁と神社本庁の資料で、", "ブンカ"), ("答えが食い違っています。", "コタエ")],
    "promise": [("およそ3万社の名前を地図で数えて、", None), ("確かめます。", "タシカメ")],
}


def captions() -> list[tuple[float, float, str]]:
    """字幕。読点と句点で 1 行ずつに分け、その語を言い始める秒に出す。"""
    out = []
    for key, ln in LINES.items():
        assert "".join(s for s, _ in CUTS[key]) == ln["text"], key
        ts = [ln["start"] - 0.05, *[at(key, k) for _, k in CUTS[key][1:]], ln["start"] + ln["dur"] + 0.25]
        out += [(ts[i], ts[i + 1], s) for i, (s, _) in enumerate(CUTS[key])]
    return out


CAPS = captions()


def frame(t: float) -> Image.Image:
    k = max(i for i, s in enumerate(STARTS) if t >= s)
    im = SCENES[k][1](t).convert("RGB")
    if k and t < STARTS[k] + 0.3:
        n = len(C.LOG or [])
        im = Image.blend(SCENES[k - 1][1](STARTS[k]).convert("RGB"), im, C.ramp(t, STARTS[k], 0.3))
        del (C.LOG or [])[n:]
    d = ImageDraw.Draw(im, "RGBA")
    C._credit(d, SCENES[k][2])
    C._subtitle(d, CAPS, t)
    return im


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", help="秒,秒,... の静止画だけを candidates/stills/ に書く")
    ap.add_argument("--sheet", action="store_true", help="2 秒おきの静止画を幅 390 px に縮めて並べる")
    ap.add_argument("--check", action="store_true", help="文字のはみ出しと重なりを調べる")
    args = ap.parse_args()
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    if args.stills:
        (out / "stills").mkdir(exist_ok=True)
        for s in args.stills.split(","):
            frame(float(s)).save(out / "stills" / f"{float(s):05.1f}.jpg", quality=90)
        return
    if args.sheet:
        C.sheet(frame, TOTAL, out / "sheet.jpg", 2.0)
        return
    if args.check:
        print("opening:", C.check(frame, TOTAL), "件")
        return
    exe = shutil.which("ffmpeg")
    if not exe:
        raise FileNotFoundError("ffmpeg not found in PATH")
    n, tmp = round(TOTAL * FPS), HERE / "voice" / "part.mp4"
    p = subprocess.Popen([exe, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(HERE / "audio_master.wav"), "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "medium"),
                          "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                          "-t", f"{n / FPS:.4f}", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed")
    tmp.replace(out / "opening.mp4")
    print(f"opening.mp4 {n / FPS:.2f} s", flush=True)


if __name__ == "__main__":
    main()
