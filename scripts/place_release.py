"""通しの動画と概要欄を公開枠へ写し、章の時刻、音量、復号、長さを確かめる。

使い方: python3 scripts/place_release.py <制作のフォルダ> <公開枠のフォルダ>
章の時刻は body/join.sh の PARTS の実際の長さを足して作り、制作側の description.txt のチャプターの行を書き直してから写す。
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path


def stamps(durs):
    """部分の長さから、始まりの時刻 (分:秒、切り捨て) を作る。"""
    at, out = 0.0, []
    for d in durs:
        s = int(at + 1e-6)
        out.append(f'{s // 60}:{s % 60:02d}')
        at += d
    return out


def rechapter(text, times):
    """チャプターの行の時刻だけを書き直す。行の数が違えば止める。"""
    pat = re.compile(r'^\d{1,2}:\d\d (?=\S)', re.M)
    n = len(pat.findall(text))
    if n != len(times):
        raise ValueError(f'チャプター {n} 行と、部分 {len(times)} 個が合わない')
    it = iter(times)
    return pat.sub(lambda m: next(it) + ' ', text)


def problems(text):
    """概要欄の決まりに反する所。"""
    bad = []
    if len(text) > 5000:
        bad.append(f'{len(text)} 文字')
    bad += [c for c in ('<', '>', '—', '**') if c in text]
    if not text.rstrip().splitlines()[-1].startswith('声：VOICEVOX:'):
        bad.append('最後の行が声でない')
    bad += [h for h in ('の結果\n', '■ 計算について\n', '■ 出典\n') if h not in text]
    return bad


def dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip().rstrip(','))


def main(src, dst):
    src, dst = Path(src), Path(dst)
    parts = re.search(r'PARTS=\(\n(.*?)\n\)', (src / 'body/join.sh').read_text(), re.S)[1].split()
    ds = [dur(src / p) for p in parts]
    full = src / 'body/candidates/full.mp4'
    assert min(ds) >= 10 and abs(sum(ds) - dur(full)) < 0.5, (sum(ds), dur(full))
    d = src / 'description.txt'
    text = rechapter(d.read_text(), stamps(ds))
    assert not problems(text), problems(text)
    d.write_text(text)
    shutil.copy2(d, dst / 'description.txt')
    shutil.copy2(full, dst / 'video.mp4')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(dst / 'video.mp4'), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-500:]
    tail = r.stderr[r.stderr.rindex('Summary:'):]
    lufs, peak = float(re.search(r'I:\s+(-?[\d.]+) LUFS', tail)[1]), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail)[1])
    assert -16 <= lufs <= -14 and peak <= -1, (lufs, peak)
    print(f'{dst.name}: {sum(ds):.1f} 秒、{lufs} LUFS、ピーク {peak} dBTP、概要欄 {len(text)} 文字、時刻 {" ".join(stamps(ds))}')


if __name__ == '__main__':
    main(*sys.argv[1:])
