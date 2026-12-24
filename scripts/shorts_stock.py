"""ショート動画のストックの台帳 (projects/_release/_shorts/STOCK.md) を作り直す。

完成した動画は _shorts/<本編>/<作品>/title.md から、公開の予定は design-*.json (schedule.tsv から projects/2026/12/24/shorts/plan.py が作る) から、公開済みかどうかは
公開の記録 (tmp/.cache/badm/videos.json) の題から読む。手で書くのは次の 2 つだけ。
  stock-seeds.tsv  まだ動画にしていない問い (番号、題材、状態、問い、答え、動画、根拠)
  stock-notes.tsv  完成した動画の扱い (「出さない」など) と覚え
使い方: python3 scripts/shorts_stock.py
"""

import csv
from datetime import datetime
import json
from pathlib import Path
import re

REPO = Path(__file__).resolve().parents[1]
SHORTS = REPO / "projects/_release/_shorts"
VIDEOS = REPO / "tmp/.cache/badm/videos.json"
LATER, READY, DATED, LATE, DROP, OUT = "比較用", "日付なし", "日付あり", "予定を過ぎた", "出さない", "公開済み"


def key(title):
    return re.sub(r"\s", "", title)


def principles(title):
    """題の 4 つの型。1 つの題に 2 つ以上付くことがある。"""
    got = [("なぜ", "なぜ" in title), ("もしも", title.startswith("もしも")),
           ("数量", "なぜ" not in title and bool(re.search("何|いくつ|いくら", title))), ("新幹線", "新幹線" in title)]
    return "、".join(n for n, hit in got if hit) or "—"


def state(slug, title, published, plans, notes, now):
    """完成した動画 1 本の状態と、予定の日時。plans は 作品 -> 予定 (日を決めていない比較は None)。"""
    if key(title) in published:
        return OUT, None
    if notes.get(slug, {}).get("扱い") == DROP:
        return DROP, None
    if slug not in plans:
        return READY, None
    at = plans[slug]
    if at is None:
        return LATER, None
    return (LATE if at < now else DATED), at


def table(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def load():
    data = json.loads(VIDEOS.read_text(encoding="utf-8"))
    videos = data if isinstance(data, list) else data.get("videos", data)
    videos = list(videos.values()) if isinstance(videos, dict) else videos
    seen = datetime.fromtimestamp(VIDEOS.stat().st_mtime)
    plans, tags = {}, {}
    for f in sorted(SHORTS.glob("design-*.json")):
        got = json.loads(f.read_text(encoding="utf-8"))
        for r in got if isinstance(got, list) else got.get("items", []):
            at = r.get("at")
            if r.get("features", {}).get("principles"):
                tags[r["slug"]] = "、".join(r["features"]["principles"]).replace("数量の問い", "数量")
            if at or r.get("time") == "未定":
                plans[r["slug"]] = datetime.fromisoformat(at) if at else None
    works = {}
    for f in sorted(SHORTS.glob("*/*/title.md")):
        if (f.parent / "video.mp4").exists():
            works["/".join(f.parts[-3:-1])] = f.read_text(encoding="utf-8").strip().splitlines()[0].lstrip("# ")
    return {key(v["title"]) for v in videos if v["format"] == "short"}, seen, plans, tags, works


def main():
    published, seen, plans, tags, works = load()
    now = datetime.now()
    notes = {r["動画"]: r for r in table(SHORTS / "stock-notes.tsv")}
    seeds = table(SHORTS / "stock-seeds.tsv")
    missing = [s for s in [*notes, *(r["動画"] for r in seeds if r["動画"])] if s not in works]
    assert not missing, ("動画が無い", missing)
    groups = {}
    for slug, title in works.items():
        s, at = state(slug, title, published, plans, notes, now)
        groups.setdefault(s, []).append((at or datetime.max, slug, title))
    seeds = [r for r in seeds if not r["動画"]]
    checked = [r for r in seeds if r["状態"].startswith("確認済み")]
    rest = [r for r in seeds if not r["状態"].startswith("確認済み")]
    n = {k: len(groups.get(k, [])) for k in (READY, LATER, DATED, LATE, DROP, OUT)}

    lines = [
        "# ショート動画のストックの台帳", "",
        f"{now:%Y-%m-%d %H:%M} に `python3 scripts/shorts_stock.py` で作成。公開済みかどうかは、{seen:%m-%d %H:%M} の記録による。", "",
        "|段階|本数|", "|---|---|",
        f"|完成、公開日なし (いつでも出せる)|{n[READY]}|",
        f"|完成、1 月の建物 3D の比較用|{n[LATER]}|",
        f"|完成、公開日あり|{n[DATED]}|",
        f"|完成、予定の時刻を過ぎて公開の記録が無い|{n[LATE]}|",
        f"|問い、数字は確認済み (次に作れる)|{len(checked)}|",
        f"|問い、計算し直しが要る|{len(rest)}|", "",
        f"ほかに、公開済み {n[OUT]} 本、出さないと決めた {n[DROP]} 本。",
    ]

    def show(head, name, text, dated=False):
        rows = sorted(groups.get(name, []))
        lines.extend(["", f"## {head} ({len(rows)} 本)", "", text, ""])
        if not rows:
            lines.append("ありません。")
            return
        lines.extend([f"|{'予定|' if dated else ''}タイトル|型|テキスト|覚え|", "|---" * (5 if dated else 4) + "|"])
        for at, slug, title in rows:
            lines.append(f"|{f'{at:%m-%d %H:%M}|' if dated else ''}[{title}]({slug}/video.mp4)|{tags.get(slug) or principles(title)}|"
                         f"[題]({slug}/title.md)・[概要]({slug}/description.txt)|{notes.get(slug, {}).get('覚え', '')}|")

    show("完成、公開日なし", READY, "いつでも計画に入れられます。計画書に日時を入れて作り直すと、「公開日あり」へ移ります。")
    show("完成、公開日あり", DATED, "計画書で日時が決まっている動画です。", True)
    show("完成、予定の時刻を過ぎた", LATE, "公開したばかりで記録がまだの物か、出していない物です。次の記録のあとに作り直すと分かります。", True)
    show("完成、1 月の建物 3D の比較用", LATER, "[8 本の比べ](plan-2027-01-building3d.md)に使うので、ばらばらに出しません。")

    for head, rows, text in (("問い、数字は確認済み", checked, "次に作る候補です。題は仮です。"),
                             ("問い、計算し直しが要る", rest, "答えは試しの計算です。使う前に計算し直し、出典を確かめます。")):
        lines.extend(["", f"## {head} ({len(rows)} 件)", "", text, "", "|番号|題材|問い|答え|型|根拠|", "|---|---|---|---|---|---|"])
        lines.extend(f"|{r['番号']}|{r['題材']}|{r['問い']}|{r['答え']}{'' if r['状態'] in ('確認済み', '計算し直しが要る') else '。状態: ' + r['状態']}"
                     f"|{principles(r['問い'])}|{r['根拠']}|" for r in rows)
    show("出さないと決めた", DROP, "動画は消さずに残しています。")
    lines.extend(["", "## 更新のしかた", "",
                  "- 動画を書き出す、公開日を決める、公開の記録を取る。そのたびに `python3 scripts/shorts_stock.py` を実行します。",
                  "- 新しい問いは `stock-seeds.tsv` に 1 行足します。動画にしたら「動画」の欄に置き場を書くと、問いの表から消えます。",
                  "- 出さないと決めた動画や注意は `stock-notes.tsv` に書きます。この台帳 (STOCK.md) は直接書き換えません。",
                  "- 根拠の `stage2/` は `tmp/.cache/seeds-triage/2026-12-23-stage2/`、`prep26.py` は `projects/2026/12/24/shorts/` にあります。", ""])
    (SHORTS / "STOCK.md").write_text("\n".join(lines), encoding="utf-8")
    print(n, "問い", len(checked), len(rest))


if __name__ == "__main__":
    main()
