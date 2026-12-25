"""独立した雑学を、連想ゲームのように並べる。となり合う 2 話のキーワードが 2 つ以上重なるように、話を選んで並べる。

使い方: python3 order.py [話の数]。数を書かなければ、全部の話を並べる。
"""

import math
import random
import sys
from pathlib import Path

WORTH = {0: -12.0, 1: -4.0, 2: 2.0}  # 重なりの数ごとの点。3 つ以上は 2.4 で頭打ち (似た話を固めすぎない)


def load(text):
    stories, first = {}, []
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, words = line.split(": ")
        if name.startswith("*"):
            first.append(name := name[1:])
        assert name not in stories, name
        stories[name] = frozenset(words.split())
    return stories, first


def worth(a, b):
    return WORTH.get(len(a & b), 2.4)


def score(order, s):
    return sum(worth(s[a], s[b]) for a, b in zip(order, order[1:]))


def arrange(s, first, n=None, tries=4, steps=250_000, seed=1):
    """n 話を選んで並べる (焼きなまし)。いちばん初めの話は動かさず、冒頭の話は必ず先頭に集める。

    全部の話の並びを持ち、先頭の n 話の中のつながりだけを数える。n 話より後ろは、使わない話。
    """
    names = first + [x for x in s if x not in first]
    n, k, total = n or len(names), len(first), len(names)
    w = [[worth(s[a], s[b]) for b in names] for a in names]
    rng, best = random.Random(seed), (-math.inf, None)

    def link(p, i):
        return w[p[i]][p[i + 1]] if 0 <= i and i + 1 < n else 0.0

    for _ in range(tries):
        rest = list(range(k, total))
        rng.shuffle(rest)
        p = list(range(k)) + rest
        val = sum(link(p, i) for i in range(n - 1))
        if val > best[0]:
            best = val, p[:n]
        for step in range(steps):
            t = 4.0 * (0.01 ** (step / steps))
            lo, hi = (1, k) if k > 2 and rng.random() < 0.05 else (k, total)
            i, j = sorted((rng.randrange(lo, hi), rng.randrange(lo, hi)))
            if i == j:
                continue
            swap = j >= n or rng.random() < 0.4  # 使わない話とは、1 話ずつ入れ替える
            at = {i - 1, i, j - 1, j} if swap else {i - 1, j}
            old = sum(link(p, x) for x in at)
            if swap:
                p[i], p[j] = p[j], p[i]
            else:
                p[i:j + 1] = p[i:j + 1][::-1]
            gain = sum(link(p, x) for x in at) - old
            if gain >= 0 or rng.random() < math.exp(gain / t):
                val += gain
                if val > best[0] + 1e-9:
                    best = val, p[:n]
            elif swap:
                p[i], p[j] = p[j], p[i]
            else:
                p[i:j + 1] = p[i:j + 1][::-1]
    return [names[x] for x in best[1]]


if __name__ == "__main__":
    s, first = load((Path(__file__).parent / "keywords.txt").read_text())
    order = arrange(s, first, int(sys.argv[1]) if sys.argv[1:] else None)
    weak = 0
    for i, x in enumerate(order):
        link = sorted(s[x] & s[order[i - 1]]) if i else []
        weak += bool(i) and len(link) < 2
        print(f"{i + 1:2d} {'  ' if not i else '× ' if len(link) < 2 else '○ '}{x}  [{'、'.join(link)}]")
    print(f"つながりが 1 つ以下: {weak} か所 / {len(order) - 1}")
    print("使わない話:", "、".join(x for x in s if x not in order) or "無し")
