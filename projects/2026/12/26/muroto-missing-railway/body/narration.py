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
N.RESPELL = [
    ('日本', 'にほん'), ('甲浦', 'カンノウラ'), ('奈半利', 'ナハリ'), ('後免', 'ゴメン'), ('海部', 'カイフ'), ('宍喰', 'シシクイ'),
    ('野根山', 'ノネヤマ'), ('野根', 'ノネ'), ('魚梁瀬', 'ヤナセ'), ('左沢', 'アテラザワ'), ('荒砥', 'アラト'), ('烏山', 'カラスヤマ'), ('茂木', 'モテギ'),
    ('木原線', 'キハラ線'), ('阿佐海岸鉄道', 'アサ海岸鉄道'), ('宿毛', 'スクモ'), ('久留里', 'クルリ'),
    ('東洋町', 'トウヨウチョウ'), ('古い山道', '古いやまみち'), ('2組', 'ふたくみ'),
]
# エンジンは知らない地名を途中で切る。切れ目だけを直す
N.KANA = [("カンノ'/ウラ'", "カンノウラ'"), ("トナ/ハ'リノ", "ト/ナ'ハリノ"), ("ナ'/ハリ'エ", "ナハリ'エ"), ("ナ'/ハ'リ", "ナ'ハリ"), ("ナ'/ハリセン", "ナハリセン"),
          ("ノ'/ネ'/ヤマカ'イドオ", "ノネヤマカ'イドオ"), ("ノ'/ネカラ'", "ノ'ネカラ"), ("モテ'/ギ'ノ", "モテギ'ノ"), ("ハックミ", "ハチクミ")]
N.WRONG = ['ニッポ', 'コオウラ', 'アゲ', 'ヤシュク', "カンノ'/", "ナ'/ハ", "ノ'/ネ", 'オマチ', 'オ\'マチガ', 'サンドオ']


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
