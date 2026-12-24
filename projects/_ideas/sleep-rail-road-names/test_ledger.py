import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pytest
TOOL = Path(__file__).with_name('ledger.py')

@pytest.fixture
def run(tmp_path):
    for d in ('locks', 'ledger'): (tmp_path / d).mkdir()
    (tmp_path / 'topics.tsv').write_text('slug\tgroup\ttitle\thint\n' + ''.join(f't{i}\tg\tT{i}\th\n' for i in range(5)))
    env = {**os.environ, 'LEDGER_ROOT': str(tmp_path), 'LEDGER_RAW': str(tmp_path / 'raw')}
    def f(*a, **e):
        r = subprocess.run([sys.executable, TOOL, *a], env=env, text=True, capture_output=True, input=json.dumps(e) if e else '')
        assert 'Traceback' not in r.stderr, r.stderr
        return r.stdout
    f.root = tmp_path
    return f

def fact(run, topic, i=0, **kw):
    s = run.root / 'raw' / topic / 'sources'; s.mkdir(parents=True, exist_ok=True)
    (s / 'a.txt').write_text('この駅は 1,234 年に開業した古い駅です。')
    (s.parent / 'fetch-log.jsonl').write_text('{"url": "https://e.jp/a"}\n')
    return {'subject': f'題{i}', 'q': '古い駅はいつ開業したか', 'text': 'この駅は1234年に開業しました。' + 'あ' * 90, 'url': 'https://e.jp/a',
            'source': 'a.txt', 'quotes': ['この駅は1,234年に開業した'], 'kind': '一次', **kw}

def test_one_topic_goes_to_one_agent(run):
    with ThreadPoolExecutor(12) as p: out = list(p.map(lambda i: run('next', f'a{i}'), range(12)))
    got = [o.split()[1] for o in out if o.startswith('TOPIC')]
    assert sorted(got) == [f't{i}' for i in range(5)] and sum('EMPTY' in o for o in out) == 7

def test_one_subject_goes_to_one_agent(run):
    with ThreadPoolExecutor(12) as p: out = list(p.map(lambda i: run('subject', f'a{i}', '青函 トンネル'), range(12)))
    assert sum(o.startswith('OK') for o in out) == 1

def test_add_checks_quote_lock_and_duplicates(run):
    run('next', 'a'); run('subject', 'a', '題0')
    e = fact(run, 't0')
    assert 'ADDED t0-01' in run('add', 'a', 't0', **e)
    assert 'DUPLICATE' in run('add', 'a', 't0', **e)
    assert 'REJECT' in run('add', 'b', 't0', **e)
    assert '引用が原文にありません' in run('add', 'a', 't0', **{**e, 'quotes': ['この駅は9999年に開業した']})
    assert 'fetch-log' in run('add', 'a', 't0', **{**e, 'url': 'https://e.jp/zzz'})
    odd = {**e, 'q': '海辺の橋は長いか', 'text': e['text'] + '99年'}
    assert '引用に無い数字' in run('add', 'a', 't0', **odd)
    row = json.loads((run.root / 'ledger/t0.jsonl').read_text())
    assert row['numbers_not_in_quotes'] == []

def test_reopen_and_drop(run):
    run('next', 'a'); run('subject', 'a', '題0'); e = fact(run, 't0'); run('add', 'a', 't0', **e)
    run('done', 'a', 't0', 'x'); assert 'REJECT' in run('drop', 'a', 't0-01', '誤り')
    assert 'OK' in run('reopen', 'a', 't0') and 'REJECT' in run('reopen', 'b', 't0')
    assert 'DROPPED' in run('drop', 'a', 't0-01', '誤り') and '雑学 0 個' in run('status')
    assert 'ADDED t0-02' in run('add', 'a', 't0', **e)

def test_journeys_need_when_and_place(run):
    (run.root / 'topics.tsv').write_text('h\nt0\t伊能忠敬\tT\th\n')
    run('next', 'a'); run('subject', 'a', '題0'); e = fact(run, 't0')
    assert 'when' in run('add', 'a', 't0', **e)
    assert 'ADDED' in run('add', 'a', 't0', **{**e, 'when': '1800', 'place': '北海道函館市'})

def test_parallel_adds_lose_nothing(run):
    ts = [f't{i}' for i in range(5)]
    for t in ts: run('next', 'a' + t)
    words = ['青森の海', '線路と山', '橋の名前', '古い峠道', '長い廊下']
    def one(i):
        run('subject', 'a' + ts[i], f'題{i}')
        return run('add', 'a' + ts[i], ts[i], **fact(run, ts[i], i, q=words[i]))
    with ThreadPoolExecutor(5) as p: out = list(p.map(one, range(5)))
    assert all('ADDED' in o for o in out), out
    assert '雑学 5 個' in run('status')

def test_deadline_and_done(run):
    run('next', 'a'); assert 'REJECT' in run('done', 'b', 't0', 'x'); assert 'DONE' in run('done', 'a', 't0', 'x')
    assert 'TOPIC t1' in run('next', 'a')
    (run.root / 'locks/deadline').write_text('2000-01-01T00:00')
    assert 'CLOSED' in run('next', 'b')
