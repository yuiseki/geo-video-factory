"""Join the chapters (ch00 is the opening), each made and re-made on its own, into one video.

    python cowrite/join_chapters.py ch00 ch01 ch02 ... [--out out/full/mt-fuji-disappear.mp4]

Each chapter is out/<name>/<name>.mp4 (the picture, from shots/<name>.json) and out/<name>/<name>_voice.wav (its
voice, from cowrite/section_<name>.py). The voice already starts with the 1.5 s pause between chapters (the same gaps
as the radio mp3), so the join only puts each chapter's picture with its voice end to end. Always 1920x1080, 30 fps
(AGENTS.md). One loudness normalisation over the whole, H.264 + MP3 (the VS Code preview cannot play AAC). A chapter whose picture and voice differ in length by more than 0.2 s stops the join.
"""
import json
import subprocess
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
LOUD = 'I=-14:TP=-1.5:LRA=11'


def seconds(path: Path) -> float:
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def main(argv):
    out = P / 'out/full/mt-fuji-disappear.mp4'
    if '--out' in argv:
        i = argv.index('--out')
        out = P / argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    inputs, chains, pairs = [], [], []
    for k, name in enumerate(argv):
        mp4, wav = P / f'out/{name}/{name}.mp4', P / f'out/{name}/{name}_voice.wav'
        dv, da = seconds(mp4), seconds(wav)
        if abs(dv - da) > 0.2:
            sys.exit(f'{name}: picture {dv:.2f} s and voice {da:.2f} s differ')
        print(f'{name}: {dv:.2f} s')
        inputs += ['-i', str(mp4), '-i', str(wav)]
        v, a = 2 * k, 2 * k + 1
        chains += [f'[{v}:v]fps=30,scale=1920:1080,format=yuv420p[v{k}]',
                   f'[{a}:a]aresample=48000,aformat=channel_layouts=mono,apad,atrim=0:{dv:.3f}[a{k}]']
        pairs.append(f'[v{k}][a{k}]')
    n = len(pairs)
    graph = ';'.join(chains) + ';' + ''.join(pairs) + f'concat=n={n}:v=1:a=1[v][an]'
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', graph, '-map', '[v]', '-map', '[an]',
                    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                    '-c:a', 'libmp3lame', '-b:a', '192k', '-ar', '48000', '-ac', '2', str(out)], check=True)
    # two-pass loudness: measure the joined audio, then apply the measured values linearly (one pass lands short)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(out), '-af', f'loudnorm={LOUD}:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, check=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    tmp = out.with_suffix('.norm.mp4')
    af = (f"loudnorm={LOUD}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out), '-af', af, '-c:v', 'copy',
                    '-c:a', 'libmp3lame', '-b:a', '192k', '-ar', '48000', '-ac', '2', str(tmp)], check=True)
    tmp.replace(out)
    print(out, f'{seconds(out):.2f} s')


if __name__ == '__main__':
    main(sys.argv[1:])
