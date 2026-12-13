"""Body section: 主要駅を 3D で (渋谷 新橋 東京 新宿 品川 池袋) and 上野 (sec8_ueno).
Per station: video 24 s (shadow 12 s, then sidewalk points 12 s) + narration; if line 1 outruns 12 s, line 2 is
pushed back and the last frame is held until the narration ends + 0.5 s. Captions: Pillow PNG overlaid by ffmpeg.
Usage: python3 body/sec6_major.py [major|ueno|all]"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

P = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P / "opening"))
from render_openings import say  # noqa: E402

OUT = P / "body" / "out"
WORK = OUT / "work"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
GAP = 0.4        # quiet between lines
TAIL = 0.5       # after the last word
SIZE = 47        # 34 pt at 100 dpi, as render_openings caption
BOTTOM = 1030    # caption block ends here; the sun3d credit line starts at about y=1045

# VOICEVOX misreads 口 before the particle as コオ here; spell only the reading, caption keeps the original
READ = {"烏森口": "烏森グチ", "山下口": "山下ぐち"}

STATIONS = {
    "渋谷": ["主要駅を、日の短い順に、立体で見ていきます。まずは渋谷駅。冬至の低い太陽では、高いビルの影が駅前の歩道をほとんど覆います。",
           "黄色い点が、日なたの歩道です。渋谷駅前で一番長く日が当たる場所でも3.8時間。池袋駅前の6.2時間より、2時間以上短くなります。"],
    "新橋": ["新橋駅。", "新橋駅前で一番長く日が当たるのは、烏森口から歩いて202メートルの歩道で、4.8時間です。"],
    "東京": ["東京駅。南の高いビルの影が、丸の内駅前広場に落ちます。",
           "東京駅前で一番長く日が当たるのは、丸の内駅前広場の北の端で、5.2時間。あれだけ広い広場でも、大半は3時間も日が当たりません。"],
    "新宿": ["新宿駅。", "新宿駅前で一番長く日が当たるのは、東改札から歩いて234メートルの歩道で、9時20分から14時40分までの5.3時間です。"],
    "品川": ["品川駅。", "品川駅前で一番長く日が当たる歩道は、朝8時から日が当たりますが、13時20分には隠れます。5.3時間です。"],
    "池袋": ["最後に池袋駅。", "池袋駅前で一番長く日が当たるのは、東口を出て、明治通りに面した歩道で、6.2時間。主要駅でこれより長いのは、上野駅だけです。"],
}
UENO = {"上野": ["3位は上野駅。主要駅でただ一つ、上位に入りました。",
               "上野駅前で一番長く日が当たるのは、山下口から60メートル、上野の森さくらテラスのテラスで、7.7時間です。",
               "ちなみに、地面の歩道ではないので順位には入れていませんが、駅と上野公園をつなぐパンダ橋の上は、8時から16時まで、ずっと日が当たります。"]}


def run(cmd):
    subprocess.run(cmd, check=True)


def chunks(text, width=28):
    """Split at 。 and 、, then merge clauses up to `width` characters: one short line per caption, never cut mid-word."""
    clauses, cur = [], ""
    for ch in text:
        cur += ch
        if ch in "。、":
            clauses.append(cur)
            cur = ""
    if cur:
        clauses.append(cur)
    out = []
    for c in clauses:
        if out and len(out[-1]) + len(c) <= width and not out[-1].endswith("。"):
            out[-1] += c
        else:
            out.append(c)
    return out


def caption_png(text, path):
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, SIZE, index=0)
    d.text((960, BOTTOM), text, font=f, fill="white", anchor="ms", stroke_width=4, stroke_fill="black")
    im.save(path)


def station(name, lines):
    WORK.mkdir(parents=True, exist_ok=True)
    wavs, durs = [], []
    for i, tx in enumerate(lines):
        w = WORK / f"{name}_{i + 1}.wav"
        spoken_text = tx
        for k, v in READ.items():
            spoken_text = spoken_text.replace(k, v)
        wavs.append(w)
        durs.append(say(spoken_text, w))
    starts = [0.0]
    for i in range(1, len(lines)):
        starts.append(max(12.0 if i == 1 else 0.0, starts[i - 1] + durs[i - 1] + GAP))
    total = max(24.0, starts[-1] + durs[-1] + TAIL)
    ins = ["-i", str(P / "scenes" / "sun3d" / f"{name}.mp4")]
    flt, v = [], "[0:v]"
    k = 0
    for i, tx in enumerate(lines):
        cs = chunks(tx)
        total_chars = sum(len(c) for c in cs)
        t0 = starts[i]
        for c in cs:
            png = WORK / f"{name}_c{k}.png"
            caption_png(c, png)
            ins += ["-i", str(png)]
            t1 = t0 + durs[i] * len(c) / total_chars
            end = t1 + (0.2 if c is cs[-1] else 0.0)
            k += 1
            flt.append(f"{v}[{k}:v]overlay=enable='between(t,{t0:.3f},{end:.3f})'[v{k}]")
            v = f"[v{k}]"
            t0 = t1
    n = k
    flt[-1] = flt[-1].replace(f"[v{k}]", "[vo]")
    pad = max(0.0, total - 24.0)
    flt.append(f"[vo]tpad=stop_mode=clone:stop_duration={pad:.3f},trim=duration={total:.3f},setpts=PTS-STARTPTS,format=yuv420p[vf]")
    for i, w in enumerate(wavs):
        ins += ["-i", str(w)]
        flt.append(f"[{n + 1 + i}:a]aresample=44100,adelay={int(starts[i] * 1000)}:all=1[a{i}]")
    flt.append("".join(f"[a{i}]" for i in range(len(wavs))) + f"amix=inputs={len(wavs)}:normalize=0:duration=longest,apad=whole_dur={total:.3f}[af]")
    out = WORK / f"{name}.mp4"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(flt), "-map", "[vf]", "-map", "[af]",
         "-t", f"{total:.3f}", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", "-ac", "2", str(out)])
    print(name, [round(x, 2) for x in durs], [round(x, 2) for x in starts], round(total, 2), flush=True)
    return out


def join(parts, out):
    lst = WORK / (out.stem + ".txt")
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)])


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("major", "all"):
        join([station(n, l) for n, l in STATIONS.items()], OUT / "sec6_major.mp4")
    if which in ("ueno", "all"):
        join([station(n, l) for n, l in UENO.items()], OUT / "sec8_ueno.mp4")
