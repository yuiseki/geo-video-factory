"""ショートの公開日程を、ベイズ最適実験計画で組む。

使い方: python3 scripts/shorts_boed.py [fit|plan]
要素は projects/_release/_shorts/features.tsv、決まり (日ごとの本数、順番) は boed-rules.json。

モデル: log10(48時間の再生回数) = 全体の平均 + 要素の力の和 + 回ごとのばらつき。
再生回数は 1,000 回台で止まる回と、大きく伸びる回に割れる。2,000 回未満の回は「2,000 回未満だった」ことだけを使う。
学べる量 = 結果のランク (N、HN、R、SR) と要素の力の相互情報量。続きを作れない題材に固有の力は、ばらつきに入れる。
"""
import csv
import glob
import json
import math
import sys
from datetime import datetime

import numpy as np
import shorts_rank as r
from scipy.special import ndtr, ndtri

HERE = r.THEMES.parent
EDGES = np.log10([2000, 5000, 10000])
EARLY = 20  # 48 時間の値がまだ無い回は、公開から 20 時間以上の最後の値で代える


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
        n = r.settled(g)
        if n is None and g and g[-1][0] >= EARLY:
            n = g[-1][1]
        if n and r.delivered(n):
            out[i] = (videos[i]["published_at"][:10], math.log10(n))
    return out


def matrix(rows, names):
    return np.array([[1.0, *(n in t for n in names)] for t in rows], float)


def fit(x, y, draws=6000, burn=1000, seed=1):
    """ギブスサンプリング。返り値は、要素の力 (draws, k) と、ばらつき (draws,)。"""
    rng = np.random.default_rng(seed)
    n, k = x.shape
    low = y < EDGES[0]
    z, sigma, tau = y.copy(), 0.4, 0.35
    center = np.r_[3.0, np.zeros(k - 1)]
    betas, sigmas = [], []
    for step in range(draws + burn):
        prior = np.r_[1 / 0.5**2, np.full(k - 1, 1 / tau**2)]
        cov = np.linalg.inv(np.diag(prior) + x.T @ x / sigma**2)
        beta = rng.multivariate_normal(cov @ (prior * center + x.T @ z / sigma**2), cov)
        mean = x @ beta
        z[low] = mean[low] + sigma * ndtri(np.clip(rng.random(low.sum()) * ndtr((EDGES[0] - mean[low]) / sigma), 1e-12, 1))
        sigma = math.sqrt((3 * 0.4**2 + ((z - mean) ** 2).sum()) / rng.chisquare(3 + n))
        tau = math.sqrt((4 * 0.35**2 + (beta[1:] ** 2).sum()) / rng.chisquare(4 + k - 1))
        if step >= burn:
            betas.append(beta)
            sigmas.append(sigma)
    return np.array(betas), np.array(sigmas)


def ranks(x, beta, sigma):
    """(標本, 回, 4 つのランク) の確率。"""
    c = ndtr((EDGES[None, None] - (beta @ x.T)[..., None]) / sigma[:, None, None])
    c = np.concatenate([np.zeros((*c.shape[:2], 1)), c, np.ones((*c.shape[:2], 1))], 2)
    return np.clip(np.diff(c, axis=2), 1e-12, 1)


def entropy(p):
    return -(p * np.log2(p)).sum(-1)


class Design:
    """結果をまだ見ていない回を足していくとき、次の 1 本で学べる量を出す。

    足した回の結果を worlds 通り作り、それぞれの事後 (標本の重み) で相互情報量を計算して平均する。
    """

    def __init__(self, p, worlds=300, seed=2):
        self.p, self.h = p, entropy(p)
        rng = np.random.default_rng(seed)
        self.rng, self.truth = rng, rng.integers(len(p), size=worlds)
        self.logw = np.zeros((worlds, len(p)))
        self.bits = 0.0

    def gains(self):
        w = np.exp(self.logw - self.logw.max(1, keepdims=True))
        w /= w.sum(1, keepdims=True)
        mix = np.einsum("wm,mir->wir", w, self.p, optimize=True)
        return (entropy(np.clip(mix, 1e-12, 1)) - w @ self.h).mean(0)

    def add(self, i, gain=None):
        self.bits += self.gains()[i] if gain is None else gain
        u = self.rng.random(len(self.truth))
        y = (np.cumsum(self.p[self.truth, i], 1) < u[:, None]).sum(1).clip(0, 3)
        self.logw += np.log(self.p[:, i, :][:, y]).T


def at_least_one(p, items):
    """その日の回のうち、1 本以上が SR になる確率。回どうしの相関も入る。"""
    return float(1 - np.prod(1 - p[:, items, 3], axis=1).mean())


def valid(days, rules):
    """順番の決まり (前の回は、後の回と同じ日かそれより前)、日付の決まり、同じ企画は 1 日 1 本。"""
    day = {s: d for d, items in days.items() for s in items}
    if any(a in day and b in day and day[a] > day[b] for a, b in rules["before"]):
        return False
    if any(b in day and a not in day for a, b in rules["needs"]):
        return False
    if any(s in day and not lo <= day[s] <= hi for s, (lo, hi) in rules["window"].items()):
        return False
    return all(len({s.split("/")[0] for s in items}) + (sum(s.startswith("line-shapes/") for s in items) or 1) - 1 == len(items)
               for items in days.values())


def safe_days(p, names, rules, was, tries=40000, seed=3):
    """登録者を増やす枠。いちばん弱い日の「SR が 1 本以上」の確率を高くする。いまの予定から動かす回は少なくする。"""
    rng = np.random.default_rng(seed)
    days, pool = list(rules["days"]), [s for s in names if s in rules["safe"]]
    n = rules["safe_per_day"]
    at = {s: names.index(s) for s in pool}

    def score(plan):
        if not valid({d: plan[k * n : k * n + n] for k, d in enumerate(days)}, rules):
            return -9.0
        each = [at_least_one(sub, [at[s] for s in plan[k * n : k * n + n]]) for k in range(len(days))]
        stay = sum(was.get(s) == d for k, d in enumerate(days) for s in plan[k * n : k * n + n])
        return min(each) + 0.3 * float(np.mean(each)) + rules["stay"] * stay

    sub = p[:: max(1, len(p) // 400)]
    plan = [s for d in days for s in rules["safe_start"][d]] + [s for s in pool if not any(s in v for v in rules["safe_start"].values())]
    best = now = score(plan)
    assert now > -9, "最初の並びが決まりに合わない"
    keep = list(plan)
    for step in range(tries):
        i, j = rng.integers(len(plan), size=2)
        if i // n == j // n and max(i, j) < n * len(days):
            continue
        plan[i], plan[j] = plan[j], plan[i]
        new = score(plan)
        if new >= now or rng.random() < math.exp((new - now) / (0.02 * (1 - step / tries) + 1e-4)):
            now = new
            if now > best:
                best, keep = now, list(plan)
        else:
            plan[i], plan[j] = plan[j], plan[i]
    return {d: keep[k * n : k * n + n] for k, d in enumerate(days)}


def start(p, names, rules, was):
    """枠を埋める前の並び。fixed_until までの日は、予定の表のまま動かさない。"""
    fixed = {d: [s for s in names if was.get(s) == d] for d in rules["days"] if d <= rules.get("fixed_until", "")}
    done = {s for v in fixed.values() for s in v}
    later = rules | {"days": [d for d in rules["days"] if d not in fixed], "safe": [s for s in rules["safe"] if s not in done]}
    return fixed | safe_days(p, names, later, was)


def learn_days(p, names, rules, was, days):
    """学ぶ枠。その日までに学べる量がいちばん増える回を 1 本ずつ足す。いまの予定の日に置く回には、作り直しの手間の分を足す。"""
    design, log = Design(p), {}
    for d in rules["days"]:
        for s in days[d]:
            g = design.gains()[names.index(s)]
            design.add(names.index(s), g)
            log[s] = g
        while len(days[d]) < rules["per_day"]:
            gain = design.gains()
            used = {s for v in days.values() for s in v}
            order = sorted((s for s in names if s not in used and s not in rules["safe"] and s not in rules.get("skip", ())),
                           key=lambda s: -(gain[names.index(s)] + rules["keep_bits"] * (was.get(s) == d)))
            pick = next(s for s in order if valid(days | {d: days[d] + [s]}, rules))
            design.add(names.index(pick), gain[names.index(pick)])
            log[pick] = gain[names.index(pick)]
            days[d].append(pick)
    return days, log, design.bits


def data():
    t, seen = tags(), observed()
    names = sorted({x for v in t.values() for x in v})
    ids = [i for i in t if i in seen]
    return t, names, ids, seen


def check(t, names, ids, seen):
    """1 日ぶんずつ隠して当てる。要素を使わない予想 (全体の割合) と、当たり方 (対数の点) を比べる。"""
    y = np.array([seen[i][1] for i in ids])
    k = np.searchsorted(EDGES, y, side="right")
    day = np.array([seen[i][0] for i in ids])
    x = matrix([t[i] for i in ids], names)
    ours, base = [], []
    for d in sorted(set(day)):
        out = day == d
        b, s = fit(x[~out], y[~out], 1500, 500)
        ours += list(np.log2(ranks(x[out], b, s).mean(0)[np.arange(out.sum()), k[out]]))
        rate = (np.bincount(k[~out], minlength=4) + 0.5) / ((~out).sum() + 2)
        base += list(np.log2(rate[k[out]]))
    return float(np.mean(ours)), float(np.mean(base))


def main(what):
    t, names, ids, seen = data()
    beta, sigma = fit(matrix([t[i] for i in ids], names), np.array([seen[i][1] for i in ids]))
    if what == "fit":
        ours, base = check(t, names, ids, seen)
        print(f"{len(ids)} 本。隠した日の当たり方 (0 に近いほど良い): 要素あり {ours:.2f}、要素なし {base:.2f} ビット")
        for k in np.argsort(-beta[:, 1:].mean(0)):
            b = beta[:, k + 1]
            n = sum(names[k] in t[i] for i in ids)
            print(f"{names[k]} ({n} 本): {10 ** b.mean():.1f} 倍、幅 {10 ** np.quantile(b, 0.1):.1f}〜{10 ** np.quantile(b, 0.9):.1f}")
        return
    rules = json.loads((HERE / "boed-rules.json").read_text())
    with (HERE / "schedule.tsv").open() as f:
        was = {row["動画"]: row["予定"][:10] for row in csv.DictReader(f, delimiter="\t")}
    stock = [s for s in t if "/" in s]
    p = ranks(matrix([t[s] for s in stock], names), beta, sigma)
    days, log, bits = learn_days(p, stock, rules, was, start(p, stock, rules, was))
    alone = Design(p).gains()
    print(f"{sum(map(len, days.values()))} 本で学べる量の合計 {bits:.2f} ビット")
    for d, items in days.items():
        at = [stock.index(s) for s in items]
        print(f"\n{d} SR が 1 本以上 {at_least_one(p, at):.0%}、SR の見込み {p[:, at, 3].mean(0).sum():.1f} 本、学べる量 {sum(log[s] for s in items):.2f}")
        for s, i in zip(items, at):
            print(f"  {'増やす' if s in rules['safe'] else '学ぶ  '} SR {p[:, i, 3].mean():.0%} 学べる量 {log[s]:.3f} (単独 {alone[i]:.3f}) {'' if was.get(s) == d else '← ' + was.get(s, '新')} {s}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "plan")
