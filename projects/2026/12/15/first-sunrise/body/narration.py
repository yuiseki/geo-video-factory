"""語りの合成。章を単位に、台本から声と時刻を作る (VOICEVOX 四国めたん ノーマル、速度 1.0)。

  python3 body/narration.py            全部の章と冒頭
  python3 body/narration.py 3          3 章だけ
  python3 body/narration.py opening    冒頭だけ (opening/script.md)

出力 (章ごとに独立): body/out/chNN/voice.wav、lines.json、kana.txt。冒頭は opening/out/ に同じ 3 つ。
同じ文の声は body/out/voice/ に取り置き、直した行だけを合成し直す。
環境変数 VOICEVOX_URL (既定 http://127.0.0.1:50021)。母艦のエンジンにだけユーザー辞書が入っている。
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
VOICE = HERE / 'out/voice'
URL = os.environ.get('VOICEVOX_URL', 'http://127.0.0.1:50021')
SPEAKER, SPEED, RATE = 2, 1.0, 48000
LEAD, GAP, TAIL = 0.5, 0.42, 1.0

# 字幕の表記 → 読ませる表記。上から順に置き換える
RESPELL = [
    ('山や建物', 'ヤマや、建物'),
    ('そのため日の出', 'そのため、日の出'),
    ('いつ初日の出', 'いつ、初日の出'),
    ('日本時間', 'ニホン時間'),
    ('「深川洲崎にて日の出を拝する人、明七ツ時頃より群集す。」', '深川スサキにて、日の出をハイする人、アケナナツドキごろより、クンジュす。'),
    ('深川洲崎は', '深川スサキは'),
]
# エンジンが返したカナ (AquesTalk 形式) の直し。漢字のまま読ませて句の切れ目を保ち、誤った読みだけを替える
KANA = [
    ("イヌボ'オザキ", "イヌボ'オサキ"),
    ("イヌボ'ウサキ", "イヌボ'オサキ"),
    ("イヌボエハ_ツヒノデイチ'ゴオ", "イヌボオ'/ハ_ツヒ'ノデ/イチ'ゴオ"),
    ("イヌボエハ_ツヒ'ノデ", "イヌボオ'/ハ_ツヒ'ノデ"),
    ('ヒラチ', 'ヘエチ'),
    ('ヨナクニトオ', 'ヨナグニジマ'),
    ("ハ'イ/スル'/", "ハイスル'/"),
    ("アケ'/ナ'ナ/ツ'/ドキ'ゴロヨリ", "アケナナツドキ'/ゴ'ロヨリ"),
    ("クン'/ジュ'/ス'", "クンジュス'"),
    ("ゴドア'マリ", "ゴ'ド/ア'マリ"),
    ("ミコトノリ'レエデ", "チョ_クレエデ'"),
]
# どの読みにも出てはいけないもの (見つけたら止める)
WRONG = ['ザキデワ、ハ_ツ', 'イヌボエ', 'ヒラチ', 'ヨナクニトオ', 'ミコトノリ', 'サンヤタテ']


def respell(s):
    for a, b in RESPELL:
        s = s.replace(a, b)
    return s


def query(text):
    """audio_query。読みを直した所があれば、カナから句を作り直す。"""
    q = json.loads(post('audio_query', text=respell(text), speaker=SPEAKER))
    k = q['kana']
    for a, b in KANA:
        k = k.replace(a, b)
    if k != q['kana']:
        q['accent_phrases'] = json.loads(post('accent_phrases', text=k, speaker=SPEAKER, is_kana='true'))
        q['kana'] = k
    bad = [w for w in WRONG if w in k]
    assert not bad, (text, k, bad)
    return q


def chapters(path):
    out, chap, on = {}, None, False
    for raw in path.read_text(encoding='utf-8').splitlines():
        if raw.startswith('## '):
            m = re.match(r'## (\d+)\. ', raw)
            chap, on = (int(m.group(1)) if m else None), False
        elif raw.strip() == '語り:':
            on = chap is not None
        elif raw.strip().endswith(':') and not raw.startswith('- '):
            on = False
        elif on and (m := re.match(r'- 「(.+)」\s*$', raw)):
            out.setdefault(chap, []).append(m.group(1))
    return out


def post(path, data=None, **q):
    r = urllib.request.Request(f'{URL}/{path}?' + urllib.parse.urlencode(q), method='POST', data=data, headers={'Content-Type': 'application/json'})
    return urllib.request.urlopen(r, timeout=120).read()


def synth(text):
    fix = [k for k in KANA if any(c in text for c in ('犬吠', '平地', '与那国', '勅令', '深川', '5度あまり'))]
    key = hashlib.sha1(f'{SPEAKER}:{SPEED}:{RATE}:{respell(text)}{fix or ""}'.encode()).hexdigest()[:16]
    wav, meta = VOICE / f'{key}.wav', VOICE / f'{key}.json'
    if not (wav.exists() and meta.exists()):
        q = query(text)
        q.update(speedScale=SPEED, outputSamplingRate=RATE, outputStereo=False)
        wav.write_bytes(post('synthesis', json.dumps(q).encode(), speaker=SPEAKER))
        t, ph = q['prePhonemeLength'], []
        for a in q['accent_phrases']:
            ph.append([''.join(m['text'] for m in a['moras']), round(t, 3)])
            for m in a['moras'] + ([a['pause_mora']] if a.get('pause_mora') else []):
                t += (m.get('consonant_length') or 0) + m['vowel_length']
        meta.write_text(json.dumps({'kana': q['kana'], 'phrases': ph}, ensure_ascii=False), encoding='utf-8')
    return wav, json.loads(meta.read_text(encoding='utf-8'))


def build(lines, out):
    out.mkdir(parents=True, exist_ok=True)
    pcm, meta, t, kana = [b'\0' * int(LEAD * RATE) * 2], [], LEAD, []
    for s in lines:
        wav, m = synth(s)
        with wave.open(str(wav)) as w:
            assert (w.getframerate(), w.getsampwidth(), w.getnchannels()) == (RATE, 2, 1)
            data = w.readframes(w.getnframes())
        d = len(data) / 2 / RATE
        meta.append({'text': s, 'start': round(t, 3), 'dur': round(d, 3), 'phrases': m['phrases']})
        kana.append(f'{s}\n    {m["kana"]}')
        pcm += [data, b'\0' * int(GAP * RATE) * 2]
        t += d + GAP
    pcm[-1] = b'\0' * int(TAIL * RATE) * 2
    dry = out / 'dry.wav'
    with wave.open(str(dry), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(b''.join(pcm))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(dry), '-af',
                    'pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', str(RATE), '-ac', '2', str(out / 'voice.wav')], check=True)
    dry.unlink()
    with wave.open(str(out / 'voice.wav')) as w:
        total = w.getnframes() / w.getframerate()
    (out / 'lines.json').write_text(json.dumps({'total': round(total, 3), 'lines': meta}, ensure_ascii=False, indent=1), encoding='utf-8')
    (out / 'kana.txt').write_text('\n'.join(kana) + '\n', encoding='utf-8')
    return total


if __name__ == '__main__':
    VOICE.mkdir(parents=True, exist_ok=True)
    want, total = sys.argv[1:], 0
    if not want or 'opening' in want:
        d = build(chapters(PROJ / 'opening/script.md')[0], PROJ / 'opening/out'); total += d
        print(f'opening {d:6.1f} s')
    for n, ls in chapters(PROJ / 'script.md').items():
        if not want or str(n) in want or f'{n:02d}' in want:
            d = build(ls, HERE / f'out/ch{n:02d}'); total += d
            print(f'ch{n:02d}    {d:6.1f} s  {len(ls)} lines')
    print(f'total   {total:6.1f} s ({total / 60:.2f} min)')
