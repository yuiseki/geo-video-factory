"""Every narration line of the video as VOICEVOX will read it: the text actually sent (after each section's reading
fixes), the kana audio_query returns, and the rules below. A rule (written form, expected kana) fails when the written
form is in the line's subtitle text but the kana do not contain the expected reading the same number of times.
VOICEVOX misreads 日 by context (何時間日が -> ナンジカンビガ), so every 日 word the video uses has a rule.

usage: kana_check.py [--all]   (--all prints every line's kana, not only the failing ones); exit 1 on a failure.
Reads ../opening/out/opening4-5/lines.json, out/*/lines.json and sec6_major.py's lines.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
VOICEVOX = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")

# (written, expected kana). Kana are VOICEVOX's: long vowels as オ/ウ etc., ' marks the accent, _ unvoiced, / and 、 cut.
RULES = [
    ("日が当た", "ヒガ"), ("日の当た", "ヒノ"), ("日に当た", "ヒニ"), ("日の短い", "ヒノ"), ("日が差", "ヒガ"),
    ("日なた", "ヒナタ"), ("日陰", "ヒカゲ"), ("日だまり", "ヒダマリ"), ("日照", "ニッショ"), ("日影", "ニチエイ"),
    ("日暮里", "ニッポリ"), ("冬至の日", "トージノヒ"), ("晴れた冬至の日", "ヒ"), ("日の出", "ヒノデ"), ("日の入り", "ヒノイリ"),
    ("真太陽時", "シンタイヨ"), ("駒込", "コマゴメ"), ("目白", "メジロ"), ("神田", "カンダ"), ("有楽町", "ユウラクチョ"),
    ("烏森", "カラスモリ"), ("山下口", "ヤマシタグチ"), ("南改札口", "ミナミカイサツグチ"), ("新南改札", "シンミナミカイサツ"),
    ("東改札", "ヒガシカイサツ"), ("北口", "キタグチ"), ("西口", "ニシグチ"), ("東口", "ヒガシグチ"), ("明治通り", "メ"),
    ("原宿", "ハラジュク"), ("高架", "コオカ"), ("山手線", "ヤマノテセン"), ("一番", "イチバン"), ("南中", "ナンチュ"),
    ("開け", "ヒラケ"), ("駅ずつ", "ヒトエキ"), ("パンダ橋", "パンダバシ"),
]
# kana that are wrong wherever they appear
WRONG = ["ナンジカンビ", "シンナン", "コマゴミ", "シチジカン", "パンダキョ", "イチエキズ", "ホオリツノヒカゲ", "マタイヨ"]


def plain(kana):
    """audio_query's kana without accent marks, long vowels spelled as VOICEVOX does (ー as is)."""
    return re.sub(r"[ '_/、]", "", kana)


def lines():
    import render_openings as ro
    out = []
    for f in [HERE.parent / "opening" / "out" / "opening4-5" / "lines.json", *sorted((HERE / "out").glob("*/lines.json"))]:
        for i, s in enumerate(json.loads(f.read_text())):
            out.append((f.parent.name, i, s))
    import sec6_major as s6
    for name, ls in [*s6.STATIONS.items(), *s6.UENO.items()]:
        for i, s in enumerate(ls):
            for k, v in s6.READ.items():
                s = s.replace(k, v)
            out.append((f"sec6 {name}", i, ro.spoken(s)))
    return out


def kana(text):
    q = urllib.parse.urlencode({"text": text, "speaker": 52})
    return json.loads(urllib.request.urlopen(urllib.request.Request(f"{VOICEVOX}/audio_query?{q}", method="POST"))
                      .read())["kana"]


def check(written_line, k):
    """Failures for one line: written is what the viewer reads (the spoken text with the reading fixes undone is not
    kept, so the rule looks at the spoken text, where the fixes are katakana and still match their kana)."""
    bad = []
    p = plain(k).replace("ー", "オ")
    for w, want in RULES:
        n = written_line.count(w)
        if n and p.count(want.replace("ー", "オ")) < n:
            bad.append(f"{w} -> {want}")
    bad += [f"wrong {w}" for w in WRONG if w in p]
    return bad


def main(argv):
    fails = 0
    for sec, i, s in lines():
        k = kana(s)
        bad = check(s, k)
        if bad or "--all" in argv:
            print(f"{'NG' if bad else 'ok'} {sec} {i}: {s}\n   {k}" + (f"\n   {bad}" if bad else ""))
        fails += bool(bad)
    print(f"{fails} lines fail")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
