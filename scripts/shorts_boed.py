"""ショートの公開日程を、トンプソン法で組む (2026-12-31 から。それまでは、制約付きのベイズ最適実験計画)。

決めるのは次の 1 日だけ。その先は下書きで、毎晩、新しい結果を足して計算し直す (projects/_release/_shorts/boed.md)。

使い方: python3 scripts/shorts_boed.py [fit|plan]
要素は projects/_release/_shorts/features.tsv、決まり (日ごとの本数、順番) は boed-rules.json。

モデル: log10(48時間の再生回数) = 全体の平均 + 要素の力の和 + 回ごとのばらつき。
再生回数は 1,000 回台で止まる回と、大きく伸びる回に割れる。2,000 回未満の回は「2,000 回未満だった」ことだけを使う。
並べ方: 1 本ごとに、信念から力の標本を 1 つ引き、その標本でいちばん再生が伸びる回を選ぶ。選んだ理由は boed-sim.md。
古い結果は、boed-rules.json の forget_days 日で重みを半分にする。
学べる量 (参考に出す) = 結果のランク (N、HN、R、SR) と要素の力の相互情報量。続きを作れない題材に固有の力は、ばらつきに入れる。
"""
import csv
import glob
import json
import math
import sys
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import numpy as np
import shorts_rank as r

sys.path.insert(0, str(r.ROOT / "packages/pipeline"))
from audience import next_step as core  # noqa: E402
from audience.next_step import EDGES, Design, at_least_one  # noqa: E402, F401

HERE = r.THEMES.parent
WEIGHTS = (0, 0.05, 0.1, 0.2, 0.4, 1, 3)  # SR の確率 1.0 を、何ビットの学びと同じに数えるか
EARLY = 20  # 48 時間の値がまだ無い回は、公開から 20 時間以上の最後の値に、ふつう後から伸びる分を足して使う
CAP = 50_000  # 1 本の見込みは、ここで頭打ちにする
# 2026-12-31 に公開ページの 83 本で測った、48 時間の値までの足りない分 (log10、中央値)。強い回ほど後から伸びる。
AGES = [20, 24, 28, 32, 37, 48]
SHORT_OF = {"SR": [0.24, 0.18, 0.16, 0.08, 0.04, 0], "中": [0.09, 0.04, 0.03, 0.02, 0.01, 0], "N": [0.04, 0.04, 0.02, 0.01, 0.0, 0]}


def deficit(age, z):
    return float(np.interp(age, AGES, SHORT_OF["SR" if z >= EDGES[2] else "中" if z >= EDGES[0] else "N"]))


def patch(value, age):
    """途中の値に、同じ強さの回がふつう後から伸びる分を足す。強さは、足した後の値で決める。"""
    return max(value + deficit(age, z) for z in (value, value + deficit(age, EDGES[2])))


def tags():
    with (HERE / "features.tsv").open() as f:
        return {row["回"]: row["要素"].split(",") for row in csv.DictReader(f, delimiter="\t")}


def observed():
    """動画の id -> (公開した日, log10 の再生回数)。配信が止まった回は入れない。"""
    videos = {v["id"]: v for v in json.loads((r.CACHE / "videos.json").read_text()) if v["format"] == "short"}
    got = {i: [] for i in videos}
    for path in sorted(glob.glob(str(r.CACHE / "public/*.json"))):
        with open(path) as f:
            shot = json.load(f)
        now = datetime.fromisoformat(shot["taken_at"])
        for i, x in shot["videos"].items():
            if i in videos and x.get("views") is not None:
                got[i].append(((now - datetime.fromisoformat(videos[i]["published_at"])).total_seconds() / 3600, x["views"]))
    out = {}
    for i, g in got.items():
        n, age = r.settled(g), 48
        if n is None and g and g[-1][0] >= EARLY:
            age, n = g[-1]
        if n and r.delivered(n):
            out[i] = (videos[i]["published_at"][:10], patch(math.log10(n), age))
    return out


def matrix(rows, names):
    return np.array([[1.0, *(n in t for n in names)] for t in rows], float)


def fit(x, y, draws=6000, burn=1000, seed=1, trust=None):
    """返り値は、要素の力 (draws, k) と、ばらつき (draws,)。計算は packages/pipeline/audience/next_step.py。"""
    f = core.fit_groups(x, y, core.one_format_prior(x.shape[1] - 1), np.zeros(len(y), int), EDGES[0], draws, burn, seed, trust)
    return f.beta, f.sigma[:, 0]


def trust(published, today, half):
    """古い結果の重み。half 日で半分になる。"""
    return np.array([0.5 ** ((today - date.fromisoformat(d)).days / half) for d in published])


def views(x, beta, sigma):
    """(標本, 回) の、再生回数の見込み。"""
    return core.expected_views(beta @ x.T, sigma[:, None], CAP)


def ranks(x, beta, sigma):
    """(標本, 回, 4 つのランク) の確率。"""
    return core.rank_probability(beta @ x.T, sigma[:, None])


MIXED = {"line-shapes", "why-shapes", "why-routes", "trivia-january"}  # 題材がちがう回を集めた企画。1 日に何本でもよい。rail-atlas は作りが似ているので入れない


def valid(days, rules):
    """順番の決まり (前の回は、後の回と同じ日かそれより前)、日付の決まり、同じ企画は 1 日 1 本 (MIXED は除く)。"""
    day = {s: d for d, items in days.items() for s in items}
    if any(a in day and b in day and day[a] > day[b] for a, b in rules["before"]):
        return False
    if any(b in day and a not in day for a, b in rules["needs"]):
        return False
    if any(s in day and not lo <= day[s] <= hi for s, (lo, hi) in rules["window"].items()):
        return False
    single = [[i for s in items if (i := s.split("/")[0]) not in MIXED] for items in days.values()]
    return all(len(set(x)) == len(x) for x in single)


@dataclass
class Rolled:
    days: dict  # 日 -> 回
    sr: dict  # 日 -> SR が 1 本以上出る確率
    bits: dict  # 日 -> その日までの結果を知った上で、さらに学べる量
    gain: dict  # 回 -> 選んだ時に学べる量


def early(bits):
    """早さを加点した学べる量。その日までに学べた量を、毎日足し合わせる。早く学ぶほど、残りの日数ぶん多く数える。"""
    return float(np.cumsum(bits).sum())


def allowed(s, d, days, left, tags, rules):
    """回 s を日 d に足してよいか。答えの回は、問いの回がまだ在庫に残っている間は出さない。"""
    if any(b == s and a in left for a, b in rules["before"]) or any(b == s and all(a not in v for v in days.values()) for a, b in rules["needs"]):
        return False
    for cap in (rules["rare"], *rules.get("caps", ())):
        kind = set(cap["tags"])
        if kind <= set(tags[s]) and sum(kind <= set(tags[x]) for x in days[d]) >= cap["per_day"]:
            return False
    return valid(days | {d: days[d] + [s]}, rules)


def roll(p, names, tags, rules, days, fixed, waiting=(), seed=2, worlds=200, views=None):
    """早い日から順に、その日の 10 本を選ぶ。fixed は決まった日の並び、waiting は公開済みで結果を待っている回。

    1 本ずつ、学べる量 + weight × SR が出る確率の増え方、がいちばん大きい回を足す。weight は、sr_floor に届く最小の値を使う。
    早い日ほど選べる回が多いので、よく学べる回が先に来る。

    views (標本, 回) を渡すと、トンプソン法で選ぶ。1 本ごとに標本を 1 つ引き、その標本で見込みがいちばん大きい回を足す。
    いまの本番はこちら。渡さない時の選び方は、前の方法で、試験台 (boed_sim.py) の比べる相手に使う。
    """
    luck = np.random.default_rng([seed, 17])
    at, design = {s: i for i, s in enumerate(names)}, Design(p, worlds=worlds, seed=seed)
    for s in waiting:
        design.add(at[s], 0)
    out = Rolled({}, {}, {}, {})
    left = {s for s in names if "/" in s and s not in rules.get("skip", ()) and all(s not in v for v in fixed.values())}
    for d, items in fixed.items():
        if not valid({d: items}, rules | {"needs": []}):
            raise ValueError(f"{d} の決まった並びが、順番、日付、同じ企画は 1 日 1 本、のどれかに反しています: {items}")
    for d in days:
        start = design.logw.copy(), design.rng.bit_generator.state
        for weight in [0] if d in fixed or views is not None else WEIGHTS:
            design.logw, design.rng.bit_generator.state = start[0].copy(), start[1]
            items, gain, rest, none = [], {}, set(left), np.ones(len(p))
            due = [s for s in left if rules["window"].get(s, ["", ""])[1] == d]  # 締め切りの日の回
            todo = list(fixed.get(d, due))
            while todo or (d not in fixed and len(items) < rules["per_day"]):
                g = design.gains()
                if todo:
                    s = todo.pop(0)
                else:
                    more = none.mean() - (none[:, None] * (1 - p[:, :, 3])).mean(0)
                    trial = out.days | {d: items}
                    score = g + weight * more if views is None else views[luck.integers(len(views))]
                    ok = (s for s in sorted(rest, key=lambda s: -score[at[s]]) if allowed(s, d, trial, rest, tags, rules))
                    s = next(ok)
                items.append(s)
                rest.discard(s)
                gain[s] = float(g[at[s]])
                none = none * (1 - p[:, at[s], 3])
                design.add(at[s], 0)
            if d in fixed or views is not None or 1 - none.mean() >= rules["sr_floor"]:
                break
        out.days[d], out.sr[d], out.bits[d] = items, float(1 - none.mean()), sum(gain.values())
        out.gain |= gain
        left = rest
    return out


def data():
    t, seen = tags(), observed()
    names = sorted({x for v in t.values() for x in v})
    ids = [i for i in t if i in seen]
    return t, names, ids, seen


def check(t, names, ids, seen, w):
    """1 日ぶんずつ隠して当てる。要素を使わない予想 (全体の割合) と、当たり方 (対数の点) を比べる。"""
    y = np.array([seen[i][1] for i in ids])
    k = np.searchsorted(EDGES, y, side="right")
    day = np.array([seen[i][0] for i in ids])
    x = matrix([t[i] for i in ids], names)
    ours, base = [], []
    for d in sorted(set(day)):
        out = day == d
        b, s = fit(x[~out], y[~out], 1500, 500, trust=w[~out])
        ours += list(np.log2(ranks(x[out], b, s).mean(0)[np.arange(out.sum()), k[out]]))
        rate = (np.bincount(k[~out], minlength=4) + 0.5) / ((~out).sum() + 2)
        base += list(np.log2(rate[k[out]]))
    return float(np.mean(ours)), float(np.mean(base))


def main(what):
    t, names, ids, seen = data()
    rules, today = json.loads((HERE / "boed-rules.json").read_text()), datetime.now().date()
    w = trust([seen[i][0] for i in ids], today, rules["forget_days"])
    beta, sigma = fit(matrix([t[i] for i in ids], names), np.array([seen[i][1] for i in ids]), trust=w)
    if what == "fit":
        ours, base = check(t, names, ids, seen, w)
        print(f"{len(ids)} 本。隠した日の当たり方 (0 に近いほど良い): 要素あり {ours:.2f}、要素なし {base:.2f} ビット")
        for k in np.argsort(-beta[:, 1:].mean(0)):
            b = beta[:, k + 1]
            n = sum(names[k] in t[i] for i in ids)
            print(f"{names[k]} ({n} 本): {10 ** b.mean():.1f} 倍、幅 {10 ** np.quantile(b, 0.1):.1f}〜{10 ** np.quantile(b, 0.9):.1f}")
        return
    with (HERE / "schedule.tsv").open() as f:
        plan = list(csv.DictReader(f, delimiter="\t"))
    fixed = {}
    for row in plan:
        if row["予定"][:10] >= today.isoformat() and row["動画"] in t:  # 公開が済んだ回は、動画の id に替わっている
            fixed.setdefault(row["予定"][:10], []).append(row["動画"])
    gone = {row["動画"] for row in plan} - {s for v in fixed.values() for s in v}
    items = [s for s in t if s not in ids and s not in gone]  # id だけの回は、公開済みで結果待ち
    last = max(fixed, default=today.isoformat())
    days = sorted(fixed) + [(date.fromisoformat(last) + timedelta(days=k + 1)).isoformat() for k in range(rules["draft_days"])]
    x = matrix([t[s] for s in items], names)
    p = ranks(x, beta, sigma)
    got = roll(p, items, t, rules, days, fixed, [s for s in items if "/" not in s], seed=today.toordinal(), views=views(x, beta, sigma))
    at = {s: i for i, s in enumerate(items)}
    print(f"{len(ids)} 本の結果から。早さを加点した学べる量 {early(list(got.bits.values())):.2f}")
    for d, day in got.days.items():
        print(f"\n{d} {'決定' if d in fixed else '下書き'} SR が 1 本以上 {got.sr[d]:.0%}、学べる量 {got.bits[d]:.2f}")
        for s in day:
            print(f"  SR {p[:, at[s], 3].mean():.0%} 学べる量 {got.gain[s]:.3f} {s} ({'、'.join(t[s])})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "plan")
