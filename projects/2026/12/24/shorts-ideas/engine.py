"""works/ の企画ごとのファイルから、音声、動画、題、概要欄を作る。

  (企画の代わりに 企画/作品 と書くと、その 1 本だけ)
  python3 engine.py kana  企画...   全行の読みと、長すぎる行
  python3 engine.py check 企画...   形、字の大きさと重なり、止まっている画
  python3 engine.py look  企画...   場面の一覧を out/look-<企画>.jpg に作る
  python3 engine.py voice 企画...   音声
  python3 engine.py render 企画...  書き出しと、書き出した動画の検査
"""

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache
import importlib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw
import kit
import narrator
from design import BG, ICE, MINT, WHITE, label

os.chdir(Path(__file__).parent)
BASE = kit.REPO / "projects/_release/_shorts"
OUT = Path("out").resolve()
FPS = narrator.FPS
LONGEST = 30  # 1 本の長さの上限 (秒)。2026-12-31 から


def module(idea):
    sys.path.insert(0, "works")
    return importlib.import_module(idea.replace("-", "_"))


def load(ideas):
    """企画の名前なら全作品、「企画/作品」ならその作品だけ。"""
    split = [(i.partition("/")[0], i.partition("/")[2]) for i in ideas]
    return {f"{i}/{n}": (module(i), w) for i, one in split for n, w in module(i).WORKS.items() if one in ("", n)}


def frames(slug):
    """場面ごとのコマ数。音声を作る前と、2026-12-26 より前の回は 5 秒ずつ。"""
    idea, name = slug.split("/")
    return narrator.frames(OUT / slug, len(module(idea).WORKS[name]["lines"]))


# ---- 枠
@lru_cache(12)
def card(slug, j):
    idea, name = slug.split("/")
    w = module(idea).WORKS[name]
    im = Image.new("RGB", (1080, 1920), BG)
    d = ImageDraw.Draw(im)
    label(d, 505, 106, w["sub"], 45, MINT, 880)
    label(d, 510, 216, w["head"], 81, WHITE, 930)
    for i, text in enumerate(w["lines"][j][1].split("|")):
        label(d, 500, 1465 + 109 * i, text, 80, WHITE if i == 0 else MINT, 900)
    label(d, 503, 1692, w["lines"][j][2], 32, "#ceced5", 930)
    label(d, 504, 1767, "地 理 動 画 工 場", 28, ICE)
    return im


def picture(slug, j, u):
    idea, name = slug.split("/")
    scenes = module(idea).WORKS[name].get("scenes")  # 台詞を減らした回は、使う場面の番号
    a = getattr(module(idea), name.replace("-", "_"))(scenes[j] if scenes else j, u)
    assert a.shape == (1080, 1080, 3) and a.dtype == np.uint8, slug
    return a


def frame(slug, n):
    long, j, f = frames(slug), 0, n
    while f >= long[j]:
        f -= long[j]
        j += 1
    im = card(slug, j).copy()
    im.paste(Image.fromarray(picture(slug, j, f / (long[j] - 1))), (0, 296))
    ImageDraw.Draw(im).rectangle((0, 1376, 1080 * (n + 1) / sum(long), 1383), MINT)
    return im


# ---- 検査
def width(s):
    return sum(0.55 if ord(c) < 128 else 1 for c in s)


def form(slug, w):
    """台本の形。止めずに、直す所を全部返す。"""
    bad, t = [], w["title"]
    if not (t.endswith("？") and len(t) <= 40):
        bad.append(f"題は「？」で終わる 40 字まで: {t} ({len(t)})")
    if not re.search("なぜ|もしも|何|いくつ|いくら|新幹線", t):
        bad.append(f"題が「なぜ」「もしも」「数量の問い」「新幹線」のどれでもない: {t}")
    if len(w.get("scenes", w["lines"])) != len(w["lines"]):
        bad.append("scenes は lines と同じ数")
    if not 4 <= len(w["lines"]) <= 9 or len(w["basis"]) != len(w["lines"]):
        bad.append("lines は 4〜9 行、basis は lines と同じ行数")
    for i, (say, cap, credit) in enumerate(w["lines"]):
        if cap.count("|") != 1 or max(map(width, cap.split("|"))) > 11.3:
            bad.append(f"{i} 字幕は 2 行、1 行 11 字まで: {cap}")
        if not credit:
            bad.append(f"{i} 出典の帯が空")
        if re.search(r"今年|去年|来年|昨年|先月|来月|現在|いまも|今も", say + cap):
            bad.append(f"{i} 公開日が未定なので、日付に左右される言い方を避ける: {say}")
    if width(w["head"]) > 11.5:
        bad.append(f"head は 11 字まで: {w['head']}")
    text = " ".join([t, w["sub"], w["head"], w["description"], *(x for q in w["lines"] for x in q)])
    if re.search(r"[<>*—]|ウィキペディア|Wikipedia|/home|/sata", text):
        bad.append("使えない字か、出典にしない物がある (< > * — ウィキペディア、機械のパス)")
    if "出典" not in w["description"] or not 120 <= len(w["description"]) <= 1500:
        bad.append(f"概要欄は 120〜1500 字で「出典・素材」を入れる ({len(w['description'])})")
    return bad


def scan(job):
    """1 つの場面を細かく見る。字の重なり、小さい字、止まった画、問いの場面で真っ暗など。"""
    import cv2

    slug, j = job
    bad, seen, prev, still = [], set(), None, 0
    big = 0
    steps = max(9, round(frames(slug)[j] / FPS * 4) + 1)  # 0.25 秒ごと
    for k, u in enumerate(np.linspace(0, 1, steps)):
        kit.LOG.clear()
        a = picture(slug, j, float(u))
        for i, p in enumerate(kit.LOG):
            big = max(big, p[1])
            if p[1] < 56 and not (p[1] == 46):
                seen.add(f"{j} 字が小さい ({p[1]}px): {p[0]}")
            for q in kit.LOG[:i]:
                w, h = min(p[4], q[4]) - max(p[2], q[2]), min(p[5], q[5]) - max(p[3], q[3])
                if w > 6 and h > 6 and p[0] != q[0]:
                    seen.add(f"{j} 字の重なり: 「{p[0]}」と「{q[0]}」")
        g = cv2.resize(a, (135, 135), interpolation=cv2.INTER_AREA).astype(int)
        if g.std() < 4:
            seen.add(f"{j} u={u:.2f} 画がほぼ真っ暗か単色")
        if prev is not None:
            still = still + 1 if np.abs(g - prev).mean() < 0.02 else 0
            if still >= 5:
                seen.add(f"{j} u={u:.2f} まで 1.2 秒以上止まっている")
        prev = g
    if big < 84:
        bad.append(f"{j} いちばん大きい字が {big}px。主役の字か数字を大きく")
    return bad + sorted(seen)


def check(works, ex):
    jobs = [(s, j) for s, (_, w) in works.items() for j in range(len(w["lines"]))]
    got = {s: form(s, w) for s, (_, w) in works.items()}
    for (s, _), b in zip(jobs, ex.map(scan, jobs)):
        got[s] += b
    for s, b in got.items():
        print(s, "OK" if not b else "\n  " + "\n  ".join(b), flush=True)
    return got


def thumbs(slug):
    long = frames(slug)
    row = Image.new("RGB", (2 * len(long) * 210, 373))
    for j, m in enumerate(long):
        for k, f in enumerate((30, m - 5)):
            row.paste(frame(slug, sum(long[:j]) + f).resize((210, 373), Image.Resampling.LANCZOS), (210 * (2 * j + k), 0))
    return row


def look(works, ex):
    for idea in dict.fromkeys(s.split("/")[0] for s in works):
        rows = list(ex.map(thumbs, [s for s in works if s.startswith(idea + "/")]))
        sheet = Image.new("RGB", (max(r.width for r in rows), 373 * len(rows)))
        for i, im in enumerate(rows):
            sheet.paste(im, (0, 373 * i))
        sheet.save(OUT / f"look-{idea}.jpg", quality=90)
        print(OUT / f"look-{idea}.jpg")


# ---- 音声 (声と速さは ../shorts/narrator.py)
def kana(works):
    narrator.readings([(s.split("/")[1], i, x[0]) for s, (_, w) in works.items() for i, x in enumerate(w["lines"])], narrator.LONGEST)


def voice(slug):
    p = OUT / slug
    p.mkdir(parents=True, exist_ok=True)
    says = [x[0] for x in module(slug.split("/")[0]).WORKS[slug.split("/")[1]]["lines"]]
    if (p / "mix.mp3").exists() and narrator.used(p)[1] == says:
        return f"{slug} 音声はそのまま ({narrator.used(p)[0]})"
    clips = [narrator.speak(s) for s in says]
    long = narrator.timeline(clips)
    if sum(long) > LONGEST * FPS:
        raise ValueError(f"{slug} 声が {sum(long) / FPS:.1f} 秒。{LONGEST} 秒以内に台詞を減らす (早口にはしない)")
    raw = narrator.mix(clips, long).astype("<i2").tobytes()
    cmd = f"ffmpeg -y -v error -f s16le -ar {narrator.RATE} -ac 1 -i pipe:0 -af loudnorm=I=-16:TP=-1.5:LRA=7 -ar 48000 -c:a libmp3lame -b:a 192k"
    subprocess.run([*cmd.split(), str(p / "mix.mp3")], input=raw, check=True)
    narrator.record(p, says, long)
    return f"{slug} 音声 ({narrator.NAME}、{sum(long) / FPS:.1f} 秒)"


# ---- 書き出し
def made_from(slug):
    """動画の元になる物の指紋。台本か部品が変わると変わる。"""
    files = [f"works/{slug.split('/')[0].replace('-', '_')}.py", "kit.py", "engine.py"]
    return hashlib.sha256(b"".join(Path(f).read_bytes() for f in files)).hexdigest()


def render(slug):
    p = OUT / slug
    stamp = made_from(slug)
    if (BASE / slug / "video.mp4").exists() and (p / "made.txt").exists() and (p / "made.txt").read_text() == stamp:
        return f"{slug} 書き出し済み"
    w = module(slug.split("/")[0]).WORKS[slug.split("/")[1]]
    assert narrator.used(p)[1] == [x[0] for x in w["lines"]], (slug, "台詞を変えたので、先に voice")
    cmd = (f"ffmpeg -loglevel error -y -f rawvideo -s 1080x1920 -pix_fmt rgb24 -r {FPS} -i - -i {p}/mix.mp3 -vf format=yuv420p"
           f" -c:v h264_nvenc -gpu 1 -preset p4 -cq 18 -b:v 0 -c:a copy -movflags +faststart {p}/video.mp4")
    with subprocess.Popen(cmd.split(), stdin=subprocess.PIPE) as proc:
        total = sum(frames(slug))
        for n in range(total):
            proc.stdin.write(frame(slug, n).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    probe = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-of", "json", "-show_streams", p / "video.mp4"]))["streams"]
    v, a = probe
    assert (v["codec_name"], v["width"], v["height"], v["nb_frames"], v["r_frame_rate"]) == ("h264", 1080, 1920, str(total), "30/1")
    assert (a["codec_name"], a["sample_rate"]) == ("mp3", "48000") and all(abs(float(s["duration"]) - total / FPS) < 0.03 for s in probe)
    target = BASE / slug
    target.mkdir(parents=True, exist_ok=True)
    tmp = target / ".video.tmp"
    tmp.write_bytes((p / "video.mp4").read_bytes())
    tmp.replace(target / "video.mp4")
    (target / "title.md").write_text(w["title"] + "\n")
    (target / "description.txt").write_text(w["description"].strip() + f"\n{narrator.credit(p)}\n#地理 #Shorts\n")
    (p / "made.txt").write_text(stamp)
    return f"{slug} 書き出しと検査 OK"


if __name__ == "__main__":
    what, *ideas = sys.argv[1:]
    OUT.mkdir(exist_ok=True)
    works = load(ideas or [f.stem.replace("_", "-") for f in sorted(Path("works").glob("*.py"))])
    n = int(os.getenv("JOBS", "4"))
    if what == "kana":
        kana(works)
    elif what == "voice":
        with ThreadPoolExecutor(3) as pool:
            for got in pool.map(voice, works):
                print(got, flush=True)
    else:
        with ProcessPoolExecutor(n) as pool:
            if what == "check":
                sys.exit(any(check(works, pool).values()))
            elif what == "look":
                look(works, pool)
            elif what == "render":
                assert not any(b for s, (_, w) in works.items() if (b := form(s, w))), "先に check を通す"
                for got in pool.map(render, works):
                    print(got, flush=True)
