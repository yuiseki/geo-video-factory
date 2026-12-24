#!/usr/bin/env python3
"""台帳を機械で点検し、選ぶ前に人が見る物を audit.tsv に出す。台帳は書き換えない。"""
import collections, itertools, re
from pathlib import Path
from ledger import ORDERED, RAW, ROOT, digits, entries, grams, norm, topics

DARK = re.compile(r'死|飢|餓|殺|処刑|遺体|墓|震災|地震|津波|噴火|空襲|戦争|爆撃|事故|火災|焼失|大火|水害|洪水|遭難|溺|自殺|心霊|遊郭|遊女')
KANJI = re.compile(r'[〇一二三四五六七八九十百千]{2,}(?=年|月|日|時|分|人|歳|メートル|キロ|個|両|里|駅|軒)|[〇一二三四五六七八九]{3,}')
STRONG = re.compile(r'日本一|世界一|日本初|世界初|唯一|最古|最初|初めて|いちばん')


def main():
    es, group = entries(), {s: g for s, g, *_ in topics()}
    flags = collections.defaultdict(list)
    for e in es:
        t, q = e['q'] + e['text'], norm(' '.join(e['quotes']))
        if e['numbers_not_in_quotes'] and not e.get('number_note'):
            flags[e['id']].append('数字の根拠なし ' + ','.join(e['numbers_not_in_quotes']))
        if m := DARK.search(t):
            flags[e['id']].append('暗い言葉 ' + m[0])
        if bad := [k for k in KANJI.findall(t) if k not in q]:
            flags[e['id']].append('漢数字が引用に無い ' + ','.join(bad))
        if (m := STRONG.search(t)) and not STRONG.search(q) and not re.search(r'最も|一番|初の|初め|元祖|発祥|最[高低大小長短深]|トップ|1位', q):
            flags[e['id']].append('強い言葉が引用に無い ' + m[0])
        if group[e['id'].rsplit('-', 1)[0]] in ORDERED and (y := digits(e.get('when', '')[:4])) and not y <= digits(q + e['text']):
            src = RAW / e['id'].rsplit('-', 1)[0] / 'sources' / e['source']
            seen = y <= digits(src.read_text(errors='replace')) if src.is_file() else False
            flags[e['id']].append(('when の年は原文だけにある ' if seen else 'when の年が原文に無い ') + e['when'])
        if not re.search(r'でしょうか。$', e['q']):
            flags[e['id']].append('問いの終わり')
    gs = [(e['id'], grams(e['q'] + e['text'])) for e in es]
    for (a, x), (b, y) in itertools.combinations(gs, 2):
        if len(x & y) * 1.0 / min(len(x), len(y)) >= 0.42:
            flags[b].append('重なり ' + a)
    by = {e['id']: e for e in es}
    (ROOT / 'audit.tsv').write_text('id\t組\t注意\t問い\n' + ''.join(f"{i}\t{group[i.rsplit('-', 1)[0]]}\t{' / '.join(f)}\t{by[i]['q']}\n" for i, f in sorted(flags.items())))
    c = collections.Counter(re.split(r' (?=\S*$)|,', x)[0].split(' ')[0] + (x.split()[1] if x.startswith('when') else '') for f in flags.values() for x in f)
    tot, ok = collections.Counter(group[e['id'].rsplit('-', 1)[0]] for e in es), collections.Counter(group[e['id'].rsplit('-', 1)[0]] for e in es if not [f for f in flags.get(e['id'], []) if not f.startswith('when の年は原文だけ')])
    print(f'全 {len(es)}、注意なし {len(es) - len(flags)}', dict(c))
    for g in tot:
        print(f'  {g}: 全 {tot[g]}、注意なし {ok[g]}')


if __name__ == '__main__':
    main()
