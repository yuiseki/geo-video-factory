"""build_mp3.py <out_dir> <name.mp3>: concat frag_*.wav per fragments.json, 0.5 s between fragments, 1.5 s between chapters."""
import json, os, subprocess, sys

d, name = sys.argv[1], sys.argv[2]
frags = json.load(open(os.path.join(d, "fragments.json"), encoding="utf-8"))
for gap, sec in (("gap_short.wav", 0.5), ("gap_long.wav", 1.5)):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(sec),
                    "-c:a", "pcm_s16le", os.path.join(d, gap)], check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True, check=True).stdout)


lines, chapters, t, prev = [], [], 0.0, None
for i, f in enumerate(frags):
    if f["chapter"] != prev:
        if prev is not None:
            lines.append("file 'gap_long.wav'"); t += 1.5
        chapters.append((t, f["chapter"]))
        prev = f["chapter"]
    elif i:
        lines.append("file 'gap_short.wav'"); t += 0.5
    w = f"frag_{f['id']}.wav"
    lines.append(f"file '{w}'"); t += dur(os.path.join(d, w))
open(os.path.join(d, "concat.txt"), "w").write("\n".join(lines) + "\n")
with open(os.path.join(d, "chapters.txt"), "w", encoding="utf-8") as fo:
    for s, c in chapters:
        fo.write(f"{int(s // 60):02d}:{int(s % 60):02d}  {c.split(' (')[0]}\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(d, "concat.txt"),
                "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", os.path.join(d, name)], check=True)
print(f"{t:.2f} s planned")
