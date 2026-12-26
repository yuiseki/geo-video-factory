"""語りの合成。仕組みは loop-railways の body/narration.py をそのまま使い、読みの直しだけをここに置く。

  python3 body/narration.py kana    声を作らず、全部の行の読みを出す
  python3 body/narration.py [章の番号 | opening ...]    何も並べなければ全部
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / 'loop-railways/body/narration.py'
s = importlib.util.spec_from_file_location('narration_base', BASE)
N = importlib.util.module_from_spec(s)
s.loader.exec_module(N)
N.HERE, N.PROJ, N.VOICE = HERE, HERE.parent, HERE / 'out/voice'

# 字幕の表記 → 読ませる表記。上から順に置き換える
N.RESPELL = [('日本', 'にほん'), ('西郷村', 'ニシゴウムラ'), ('新白河', 'シンシラカワ'), ('三河安城', 'ミカワアンジョウ'), ('安城', 'アンジョウ'),
             ('できた後だけ', 'できたあとだけ'), ('できる前と後で', 'できるまえとあとで')]
# エンジンが途中で切る所の、切れ目だけを直す
N.KANA = [("ミ'カワ/ア'ンジョウ", "ミカワア'ンジョオ"), ("ア'ンジョウ/シ'ワ", "アンジョ'オシワ")]
N.WRONG = ['ニッポ', 'サイゴオ', 'ジョウ', 'ノチダケ', 'ゼント']


def readings():
    """声を作る前に、読みだけを全部の行について出す。"""
    from concurrent.futures import ThreadPoolExecutor
    rows = [(n, l) for n, ls in {**N.chapters(HERE.parent / 'opening/script.md'), **N.chapters(HERE.parent / 'script.md')}.items() for l in ls]
    with ThreadPoolExecutor(6) as ex:
        for (n, l), q in zip(rows, ex.map(lambda r: N.query(r[1]), rows)):
            print(n, l, '\n   ', q['kana'])


def main(want):
    N.VOICE.mkdir(parents=True, exist_ok=True)
    total = 0
    if not want or 'opening' in want:
        d = N.build(N.chapters(HERE.parent / 'opening/script.md')[0], HERE.parent / 'opening/out', 0.2, 0.3, 0.45)
        total += d
        print(f'opening {d:6.1f} s')
    for n, ls in N.chapters(HERE.parent / 'script.md').items():
        if not want or str(n) in want:
            d = N.build(ls, HERE / f'out/ch{n:02d}')
            total += d
            print(f'ch{n:02d}    {d:6.1f} s  {len(ls)} lines')
    print(f'total   {total:6.1f} s ({total / 60:.2f} min)')


if __name__ == '__main__':
    readings() if sys.argv[1:] == ['kana'] else main(sys.argv[1:])
