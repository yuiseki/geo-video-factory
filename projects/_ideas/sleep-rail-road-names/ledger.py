#!/usr/bin/env python3
"""雑学の台帳。複数のエージェントが同時に使う。

テーマの錠  locks/topic-<テーマ>.lock    そのテーマの台帳ファイルへ書けるのは、錠の持ち主だけ
題材の錠    locks/subject-<題材>.lock    調べる前に取る。同じ題材を 2 人が調べない
登録の錠    locks/.add                   重なりの検査と追記を、1 人ずつ行う (flock)
"""
import argparse, datetime as dt, fcntl, json, os, re, sys, unicodedata
from pathlib import Path

ROOT = Path(os.environ.get('LEDGER_ROOT', Path(__file__).resolve().parent))
REPO = Path(__file__).resolve().parents[3]
RAW = Path(os.environ.get('LEDGER_RAW', REPO / 'tmp/_research/imozuru/sleep-rail-road-names'))
LOCKS, BOOK = ROOT / 'locks', ROOT / 'ledger'
SIMILAR = 0.55
ORDERED = ('伊能忠敬', '新幹線の広がり', '旅する人', '広がったモノ', 'ラジオの広がり', 'サブカルの広がり', '通信の広がり')


def norm(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s))


def digits(s):
    return set(re.findall(r'\d+(?:\.\d+)?', re.sub(r'(?<=\d),(?=\d{3})', '', norm(s))))


def now():
    return dt.datetime.now().strftime('%Y-%m-%dT%H:%M:%S')


def take(path, agent, note=''):
    """O_EXCL で錠を作る。作れた 1 人だけが True。"""
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        return False
    with os.fdopen(fd, 'w') as f:
        json.dump({'agent': agent, 'at': now(), 'note': note}, f, ensure_ascii=False)
    return True


def owner(path):
    try:
        return json.loads(path.read_text() or '{}').get('agent', '?')
    except FileNotFoundError:
        return None


def topics():
    return [l.split('\t') for l in (ROOT / 'topics.tsv').read_text().splitlines()[1:] if l.strip()]


def closed():
    p = ROOT / 'locks/deadline'
    return p.exists() and now()[:16] >= p.read_text().strip()


def entries():
    es = [json.loads(l) for p in sorted(BOOK.glob('*.jsonl')) for l in p.read_text().splitlines()]
    return [e for e in es if not e.get('dropped')]


def grams(s):
    s = re.sub(r'[、。?!「」・]|でしょうか|のですか|ますか|なぜ|日本', '', norm(s))
    return {s[i:i + 2] for i in range(len(s) - 1)}


def like(q):
    """似た問いを、台帳と、日本編の 100 個から探す。"""
    old = [('日本編', m) for m in re.findall(r'^### \d+\. (.+)$', (REPO / 'projects/_ideas/sleep-geo-trivia-100/research/selected.md').read_text(), re.M)]
    g = grams(q)
    best = [(len(g & h) / max(1, len(g | h)), i, o) for i, o in old + [(e['id'], e['q']) for e in entries()] for h in [grams(o)]]
    return max(best, default=(0, '', ''))


def cmd_next(a):
    if closed():
        print('CLOSED 期限です。新しいテーマは取らず、報告して終わってください'); return 0
    for slug, group, title, hint in topics():
        if (LOCKS / f'done-{slug}').exists():
            continue
        if take(LOCKS / f'topic-{slug}.lock', a.agent):
            print(f'TOPIC {slug}\n分野: {group}\nテーマ: {title}\n手がかり: {hint}\n原文の置き場: {os.path.relpath(RAW / slug, REPO)}/sources')
            (RAW / slug / 'sources').mkdir(parents=True, exist_ok=True)
            return 0
    print('EMPTY 残りのテーマはありません'); return 0


def cmd_subject(a):
    p = LOCKS / ('subject-' + re.sub(r'[/\\]', '_', norm(a.name)) + '.lock')
    if take(p, a.agent, a.name) or owner(p) == a.agent:
        print('OK', a.name); return 0
    print(f'TAKEN {a.name} は {owner(p)} が調べています。別の題材へ移ってください'); return 3


def cmd_search(a):
    w = norm(a.word)
    for e in entries():
        if w in norm(e['q'] + e['text']):
            print(e['id'], e['q'])
    for p in sorted((REPO / 'projects').glob('**/research/*.md')):
        for i, l in enumerate(p.read_text(errors='replace').splitlines(), 1):
            if w in norm(l) and p.name in ('trivia.md', 'selected.md'):
                print(f'{p.relative_to(REPO)}:{i}: {l[:220]}')
    return 0


def cmd_add(a):
    e = json.loads(sys.stdin.read())
    bad = [k for k in ('subject', 'q', 'text', 'url', 'source', 'quotes', 'kind') if not e.get(k)]
    if bad:
        print('REJECT 足りない項目:', bad); return 2
    err = []
    if owner(LOCKS / f'topic-{a.topic}.lock') != a.agent:
        err.append('このテーマの錠を持っていません')
    subj = LOCKS / ('subject-' + re.sub(r'[/\\]', '_', norm(e['subject'])) + '.lock')
    if owner(subj) != a.agent:
        err.append('題材の錠を持っていません。先に subject で取ってください')
    if not isinstance(e['quotes'], list) or any(len(q) > 160 or len(norm(q)) < 8 for q in e['quotes']):
        err.append('quotes は 8 文字以上 160 文字以下の引用の並びにしてください')
    grp = {s: g for s, g, *_ in topics()}.get(a.topic)
    if grp in ORDERED and not (e.get('when') and e.get('place')):
        err.append('この組は続き物です。when (例 1800-06 か 1964) と place (県と町) を書いてください')
    if e['kind'] not in ('一次', '二次'):
        err.append('kind は 一次 か 二次')
    if not 90 <= len(e['text']) <= 260:
        err.append(f"text は 90〜260 文字 (今は {len(e['text'])})")
    if re.search(r'—|\*\*', e['q'] + e['text']):
        err.append('長い横線と太字は使えません')
    base = (RAW / a.topic / 'sources').resolve()
    src = (base / Path(e['source']).name)
    if not src.is_file():
        err.append(f'原文が見つかりません: {src.name}')
    else:
        body = norm(src.read_text(errors='replace'))
        err += [f'引用が原文にありません: {q}' for q in e['quotes'] if isinstance(q, str) and norm(q) not in body]
        logs = ''.join(p.read_text() for p in (base / 'fetch-log.jsonl', base.parent / 'fetch-log.jsonl') if p.exists())
        if e['url'] not in logs:
            err.append('url が fetch-log.jsonl にありません')
    miss = sorted(digits(e['q'] + e['text']) - digits(' '.join(map(str, e['quotes']))))
    if miss and not e.get('number_note'):
        err.append(f'引用に無い数字 {miss}: その数字を含む引用を quotes に足す。漢数字や引き算で出した数なら、number_note に出し方を書く')
    if err:
        print('REJECT', *err, sep='\n- '); return 2
    with open(LOCKS / '.add', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        s, i, o = like(e['q'])
        if s >= SIMILAR:
            print(f'DUPLICATE {i} と似ています ({s:.2f}): {o}'); return 4
        f = BOOK / f'{a.topic}.jsonl'
        n = len(f.read_text().splitlines()) + 1 if f.exists() else 1
        row = {'id': f'{a.topic}-{n:02d}', **{k: e[k] for k in ('subject', 'q', 'text', 'url')}, 'source': src.name,
               'quotes': e['quotes'], 'kind': e['kind'], 'when': e.get('when', ''), 'place': e.get('place', ''), 'numbers_not_in_quotes': miss, 'number_note': e.get('number_note', ''), 'by': a.agent, 'at': now()}
        with f.open('a') as w:
            w.write(json.dumps(row, ensure_ascii=False) + '\n')
    print('ADDED', row['id'], f'引用に無い数字: {miss}' if miss else ''); return 0


def cmd_done(a):
    p = LOCKS / f'topic-{a.topic}.lock'
    if owner(p) != a.agent:
        print('REJECT このテーマの錠を持っていません'); return 2
    (LOCKS / f'done-{a.topic}').write_text(json.dumps({'agent': a.agent, 'at': now(), 'note': a.note}, ensure_ascii=False))
    p.unlink(); print('DONE', a.topic); return 0


def cmd_reopen(a):
    """閉じたテーマを開き直す。"""
    d = LOCKS / f'done-{a.topic}'
    if not d.exists() or not take(LOCKS / f'topic-{a.topic}.lock', a.agent):
        print('REJECT 閉じていないか、ほかの人が作業中です'); return 2
    d.unlink(missing_ok=True); print('OK', a.topic); return 0


def cmd_drop(a):
    """登録した雑学を取り下げる。行は残して dropped に理由を書く (番号がずれない)。"""
    topic = a.id.rsplit('-', 1)[0]
    if owner(LOCKS / f'topic-{topic}.lock') != a.agent:
        print('REJECT このテーマの錠を持っていません。reopen で取ってください'); return 2
    with open(LOCKS / '.add', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        f = BOOK / f'{topic}.jsonl'
        rows = [json.loads(l) for l in f.read_text().splitlines()]
        hit = [e for e in rows if e['id'] == a.id]
        for e in hit:
            e['dropped'] = a.reason
        new = f.with_suffix('.new')
        new.write_text(''.join(json.dumps(e, ensure_ascii=False) + '\n' for e in rows)); os.replace(new, f)
    print('DROPPED' if hit else 'REJECT その id はありません', a.id); return 0 if hit else 2


def cmd_status(a):
    es = entries(); held = sorted(LOCKS.glob('topic-*.lock'))
    print(f"雑学 {len(es)} 個、うち数字が引用にそろう物 {sum(not e['numbers_not_in_quotes'] for e in es)} 個。一次 {sum(e['kind'] == '一次' for e in es)} 個")
    g = {s: grp for s, grp, *_ in topics()}
    n = {}
    for e in es:
        k = g.get(e['id'].rsplit('-', 1)[0], '?'); n[k] = n.get(k, 0) + 1
    print('分野ごと', n)
    print(f"テーマ {len(topics())}、済み {len(list(LOCKS.glob('done-*')))}、作業中 {len(held)}")
    for p in held:
        print(' ', p.stem[6:], owner(p))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(); s = ap.add_subparsers(dest='c', required=True)
    for c, args in {'next': ['agent'], 'subject': ['agent', 'name'], 'search': ['word'], 'add': ['agent', 'topic'], 'done': ['agent', 'topic', 'note'], 'reopen': ['agent', 'topic'], 'drop': ['agent', 'id', 'reason'], 'status': []}.items():
        q = s.add_parser(c)
        for x in args:
            q.add_argument(x)
    a = ap.parse_args(argv)
    return globals()['cmd_' + a.c](a)


if __name__ == '__main__':
    sys.exit(main())
