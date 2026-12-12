"""make_fragments.py <script.md> <out_dir> [<fixes.json>]

Reads the narration lines (those starting with "> ") of a co-write script, drops the source tags ([F04], [RH K1]),
and writes one VOICEVOX WAV per line into <out_dir>/frag_NNN.wav, plus fragments.json (id, chapter, text, synth).

`text` is what the script says. `synth` is what VOICEVOX is given: kanji digit runs (一〇二〇) become Arabic digits
so that years and decimals are read as numbers, and <fixes.json> ({"<id>": "<text to synthesise>"} or
{"<id>": [{"from": "...", "to": "..."}, {"accent": {"ニホン": 1}}, {"kana": ["<old>", "<new>"]}]}) rewrites the
fragments that the transcription found misread. The key may be words of the fragment instead of its id (see plan()),
which keeps a fix on its sentence when lines are added. ONLY=001,005 re-synthesises just those fragments.
After synthesis, READING_RULES are checked against VOICEVOX's kana, and the run fails on a misreading.

Voice: 雀松朱司 (VOICEVOX speaker 52), speed 0.95. Engine: $VOICEVOX_URL, default http://127.0.0.1:50021.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request

SPEAKER = 52
SPEED = 0.95
URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
KANJI_DIGIT = dict(zip("〇一二三四五六七八九", "0123456789"))


def fragments(md: str):
    chapter, out = "", []
    for line in md.splitlines():
        if line.startswith("## "):
            chapter = line[3:].strip()
        elif line.startswith("> "):
            text = re.sub(r"\[[^\]]*\]", "", line[2:]).strip()
            if text:
                out.append({"id": f"{len(out) + 1:03d}", "chapter": chapter, "text": text})
    return out


def to_synth(text: str) -> str:
    def digits(m):
        return "".join(KANJI_DIGIT[c] for c in m.group(0))
    s = re.sub(r"[〇一二三四五六七八九]+・[〇一二三四五六七八九]+",
               lambda m: ".".join("".join(KANJI_DIGIT[c] for c in part) for part in m.group(0).split("・")), text)
    s = re.sub(r"[〇一二三四五六七八九]{2,}(?=[年])", digits, s)
    s = re.sub(r"(?<![十百千万〇一二三四五六七八九])[〇一二三四五六七八九]{3,}(?![十百千万])", digits, s)
    return s


def synth(text: str, path: str, accents=None, kana_fixes=None):
    q = urllib.request.urlopen(urllib.request.Request(
        f"{URL}/audio_query?speaker={SPEAKER}&text={urllib.parse.quote(text)}", method="POST"), timeout=60)
    query = json.load(q)
    query["speedScale"] = SPEED
    # kana_fixes: [["ハ'タ/ジュ'クノ", "ハタジュ'クノ"]] edits VOICEVOX's own AquesTalk-style kana (' = accent,
    # / = phrase break) and re-reads it, for words the reader splits or accents wrongly
    if kana_fixes:
        kana = query["kana"]
        for old, new in kana_fixes:
            if old not in kana:
                raise SystemExit(f"kana fix {old!r} not found in {kana!r}")
            kana = kana.replace(old, new)
        a = urllib.request.urlopen(urllib.request.Request(
            f"{URL}/accent_phrases?speaker={SPEAKER}&is_kana=true&text={urllib.parse.quote(kana)}", method="POST"), timeout=60)
        query["accent_phrases"] = json.load(a)
        query["kana"] = kana
    # accents: {"ニホン": 1} sets the accent of every accent phrase that starts with those moras (二本, not 日本)
    for phrase in query["accent_phrases"]:
        moras = "".join(m["text"] for m in phrase["moras"])
        for head, accent in (accents or {}).items():
            if moras.startswith(head):
                phrase["accent"] = accent
    req = urllib.request.Request(f"{URL}/synthesis?speaker={SPEAKER}", data=json.dumps(query).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())
    return query.get("kana", "")


def plan(frags, fixes):
    """Works out what each fragment is synthesised from: {id: {"synth", "accents", "kana_fixes"}}.

    A key of <fixes.json> is either a fragment id ("008", the 4th draft's form, which breaks when lines are added)
    or words of the fragment's text ("新丹那トンネル"), which must occur in exactly one fragment. A key that finds no
    fragment, or a "from" that is not in the fragment, stops the run, so a fix never silently stops applying.
    """
    by_id = {f["id"]: f for f in frags}
    found = {}
    for key, fix in fixes.items():
        if re.fullmatch(r"\d{3}", key):
            hits = [by_id[key]] if key in by_id else []
        else:
            hits = [f for f in frags if key in f["text"]]
        if len(hits) != 1:
            raise SystemExit(f"fix key {key!r} matches {len(hits)} fragments, not 1")
        if isinstance(fix, (str, dict)):
            fix = [fix]
        found.setdefault(hits[0]["id"], []).extend(fix)
    out = {}
    for fr in frags:
        s, accents, kana_fixes = to_synth(fr["text"]), {}, []
        for f in found.get(fr["id"], []):
            if isinstance(f, str):
                s = f
            elif "from" in f:
                if f["from"] not in s:
                    raise SystemExit(f"fix {f['from']!r} not in fragment {fr['id']}: {s!r}")
                s = s.replace(f["from"], f["to"])
            elif "accent" in f:
                accents.update(f["accent"])
            elif "kana" in f:
                kana_fixes.append(f["kana"])
        out[fr["id"]] = {"synth": s, "accents": accents, "kana_fixes": kana_fixes}
    return out


# Readings that the sentence's shape decides but VOICEVOX gets wrong. An ASR round trip cannot catch them, because
# compare_asr.py turns both the script and the transcript into kana with VOICEVOX itself. Each rule: a pattern in the
# text, the wrong reading in VOICEVOX's kana (accent marks and phrase breaks removed), and what it should be.
READING_RULES = [
    # 年に四センチ (a rate per year) is ネンニ; VOICEVOX reads トシニ. その年は (that year) is rightly トシ.
    (r"(?<![その此この])年に[〇一二三四五六七八九十百千0-9約およそ]", "トシニ", "ネンニ (1 年あたり)"),
]


def misreadings(frags):
    """Fragments whose kana break a READING_RULES rule: [{"id", "text", "heard", "want"}]."""
    out = []
    for f in frags:
        plain = re.sub(r"['/_]", "", f.get("kana") or "")
        for text_re, bad, want in READING_RULES:
            if re.search(text_re, f["text"]) and bad in plain:
                out.append({"id": f["id"], "text": f["text"], "heard": bad, "want": want})
    return out


def main(argv):
    if len(argv) not in (2, 3):
        raise SystemExit(__doc__)
    md = open(argv[0], encoding="utf-8").read()
    out_dir = argv[1]
    fixes = json.load(open(argv[2], encoding="utf-8")) if len(argv) == 3 else {}
    os.makedirs(out_dir, exist_ok=True)
    frags = fragments(md)
    plans = plan(frags, fixes)
    only = os.environ.get("ONLY")
    old = {}
    path = os.path.join(out_dir, "fragments.json")
    if only and os.path.exists(path):
        old = {f["id"]: f.get("kana") for f in json.load(open(path, encoding="utf-8"))}
    for fr in frags:
        p = plans[fr["id"]]
        fr["synth"] = p["synth"]
        if only and fr["id"] not in only.split(","):
            if old.get(fr["id"]) is not None:
                fr["kana"] = old[fr["id"]]
            continue
        fr["kana"] = synth(p["synth"], os.path.join(out_dir, f"frag_{fr['id']}.wav"), p["accents"], p["kana_fixes"])
    json.dump(frags, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(frags), "fragments")
    bad = misreadings(frags)
    for b in bad:
        print(f"misreading {b['id']}: read {b['heard']}, want {b['want']}: {b['text']}")
    if bad:
        raise SystemExit(f"{len(bad)} fragments break a reading rule; add a fix to <fixes.json>")


if __name__ == "__main__":
    main(sys.argv[1:])
