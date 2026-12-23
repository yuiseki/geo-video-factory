"""東京と大阪から 46 の県庁所在地までの時間を、いま、整備計画まで、全部の 3 段階で計算する。

01_now_times.py と 02_lines.py の後に動かす。決まりは research/findings.md の「計算の決まり」。
節点は (駅、系統)。系統を替えるたびに乗り換えの分を足す。答えは travel_times.csv、pairs.csv、summary.txt。
"""
import heapq, itertools
from collections import defaultdict
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
NOW = pd.concat([pd.read_csv(HERE / f) for f in ("out/now_times.csv", "manual_times.csv")])
SEC = pd.read_csv(HERE / "sections.csv")
# 県庁のある市の中の駅。新幹線の駅が市の中にあればそれを使う
CAP = {"札幌": "札幌", "青森": "新青森", "盛岡": "盛岡", "仙台": "仙台", "秋田": "秋田", "山形": "山形", "福島": "福島", "水戸": "水戸",
       "宇都宮": "宇都宮", "前橋": "前橋", "さいたま": "大宮", "千葉": "千葉", "東京": "東京", "横浜": "新横浜", "新潟": "新潟", "富山": "富山",
       "金沢": "金沢", "福井": "福井", "甲府": "甲府", "長野": "長野", "岐阜": "岐阜", "静岡": "静岡", "名古屋": "名古屋", "津": "津", "大津": "大津",
       "京都": "京都", "大阪": "新大阪", "神戸": "新神戸", "奈良": "奈良", "和歌山": "和歌山", "鳥取": "鳥取", "松江": "松江", "岡山": "岡山",
       "広島": "広島", "山口": "新山口", "徳島": "徳島", "高松": "高松", "松山": "松山", "高知": "高知", "福岡": "博多", "佐賀": "佐賀",
       "長崎": "長崎", "熊本": "熊本", "大分": "大分", "宮崎": "宮崎", "鹿児島": "鹿児島中央"}
now = {(r.system, *sorted((r.a, r.b))): r.minutes for r in NOW.itertuples()}
fast = lambda a, b, *sy: min(v for (s, x, y), v in now.items() if {x, y} == {a, b} and (not sy or s in sy))


def chain(line):
    q = SEC[SEC.line == line]
    return [(r.a, r.b, r.km) for r in q.itertuples()]


def extra(stage, v):
    """足す系統: 名前 -> [(駅、駅、分)]"""
    t = lambda line: [(a, b, k / v * 60) for a, b, k in chain(line)]
    ex = {}
    if stage >= 2:
        ex["hayabusa"] = t("北海道 (札幌まで)")
        h = chain("北陸 (新大阪まで)")
        tot = sum(k for *_, k in h)
        ex["kagayaki"] = ex["hakutaka"] = [(a, b, 44 * k / tot) for a, b, k in h]  # 敦賀と新大阪の間 約 44 分 (公表の試算)
        ex["長崎ルート"] = [("博多", "新鳥栖", fast("博多", "新鳥栖")), *t("九州 長崎ルート"), ("武雄温泉", "長崎", fast("武雄温泉", "長崎"))]
        c = chain("中央 (新大阪まで)")
        tot = sum(k for *_, k in c)
        # リニア: 品川と名古屋 40 分、品川と新大阪 67 分、品川と山梨県駅 25 分。奈良は名古屋から先の 27 分を長さで分ける
        ex["リニア"] = [("品川", "名古屋", 40), ("品川", "甲府", 25), ("甲府", "名古屋", 40), *[(a, b, 27 * k / tot) for a, b, k in c]]
    if stage >= 3:
        ex["hayabusa"] = ex["hayabusa"] + t("北海道 (旭川まで)")
        ex["南回り"] = t("北海道南回り")
        ex["羽越"] = [("富山", "上越妙高", fast("富山", "上越妙高")), *t("羽越"), ("長岡", "新潟", fast("長岡", "新潟"))]
        ex["奥羽"] = t("奥羽")
        ex["北陸・中京"] = [*t("北陸・中京"), ("米原", "名古屋", fast("米原", "名古屋"))]
        ex["山陰"] = t("山陰")
        yonago = [(a, b, k / v * 60) for a, b, k in chain("山陰")]
        i = next(i for i, s in enumerate(yonago) if s[1] == "松江")
        # 米子の近くの駅 (東山公園) と松江の間は山陰新幹線の線路を使う
        assert yonago[i][0] == "東山公園", yonago[i]
        ex["中国横断"] = [*t("中国横断"), ("米子", "松江", yonago[i][2])]
        ex["四国"], ex["四国横断"], ex["九州横断"] = t("四国"), t("四国横断"), t("九州横断")
        ex["東九州"] = [("博多", "小倉", fast("博多", "小倉", "nozomi")), *t("東九州")]
    return ex


def graph(stage, v, only=None):
    adj, at = defaultdict(list), defaultdict(set)

    # 時刻表から拾った組は、別々の列車の時間なので、降りずに 2 つつなげない (1 が付く)。足した線は続けて乗れる
    def add(s, a, b, m, one):
        adj[(a, s)].append(((b, s), m, one))
        adj[(b, s)].append(((a, s), m, one))
        at[a].add(s)
        at[b].add(s)
    for (s, a, b), m in now.items():
        add(s, a, b, m, 1)
    for s, legs in extra(stage, v).items():
        if only and stage == 3 and s not in only and s not in extra(2, v):
            continue
        for a, b, m in legs:
            add(s, a, b, m, 0)
    return adj, at


def run(g, src, change=15):
    adj, at = g
    dist = {(src, s, 0): 0.0 for s in at[src]}
    prev = {}
    heap = [(0.0, *k) for k in dist]
    while heap:
        d, n, s, used = heapq.heappop(heap)
        if d > dist[(n, s, used)]:
            continue
        step = [((b, s, used or one), m) for (b, _), m, one in adj[(n, s)] if not (one and used)]
        # 途中の駅で降りずに同じ列車の名の別の列車へ移るのも、乗り換えに数える
        step += [((n, o, 0), change) for o in at[n] if o != s or used]
        for k, m in step:
            if d + m < dist.get(k, 1e9) - 1e-9:
                dist[k] = d + m
                prev[k] = (n, s, used)
                heapq.heappush(heap, (d + m, *k))
    out = {}
    for (n, s, u), d in dist.items():
        if d < out.get(n, (1e9,))[0]:
            path, k = [], (n, s, u)
            while k in prev:
                path.append(k)
                k = prev[k]
            path.append(k)
            legs = [(sy, list(g)) for sy, g in itertools.groupby(path[::-1], key=lambda x: x[1])]
            out[n] = (d, " / ".join(f"{sy}:{q[0][0]}→{q[-1][0]}" for sy, q in legs if len(q) > 1))
    return out


def main():
    rows = []
    for v, change in ((210, 15), (170, 15), (260, 15), (210, 5)):
        for stage in (1, 2, 3):
            g = graph(stage, v)
            for origin, st in (("東京", "東京"), ("大阪", "新大阪")):
                r = run(g, st, change)
                rows += [(v, change, stage, origin, c, round(r[s][0]), r[s][1]) for c, s in CAP.items() if c != origin]
    T = pd.DataFrame(rows, columns="speed change stage origin capital minutes path".split())
    T.to_csv(HERE / "travel_times.csv", index=False)
    txt = []
    say = lambda *a: (print(*a), txt.append(" ".join(map(str, a))))
    for v, change in ((210, 15), (170, 15), (260, 15), (210, 5)):
        for origin in ("東京", "大阪"):
            q = T[(T.speed == v) & (T.change == change) & (T.origin == origin)].pivot(index="capital", columns="stage", values="minutes")
            q["cut"], q["plan"] = q[1] - q[3], q[2] - q[3]
            say(f"\n== {origin}から 速さ {v} km/h 乗り換え {change} 分")
            for h in (120, 180, 240, 300):
                say(f"{h // 60} 時間を超える県庁所在地 いま {(q[1] > h).sum()} 整備計画まで {(q[2] > h).sum()} 全部 {(q[3] > h).sum()} : {' '.join(f'{c}{m}' for c, m in q[q[3] > h][3].sort_values(ascending=False).items())}")
            say("縮む量 (いま→全部)", " ".join(f"{c} {a}→{m}→{b}(-{k})" for c, a, m, b, k in q.sort_values("cut", ascending=False).head(14)[[1, 2, 3, "cut"]].itertuples()))
            say("基本計画の線だけで縮む量", " ".join(f"{c} -{k}" for c, k in q.plan.sort_values(ascending=False).head(12).items()))
            say("全部のあとの順位", " ".join(f"{c}{m}" for c, m in q[3].sort_values(ascending=False).head(12).items()))
            say("いまの順位", " ".join(f"{c}{m}" for c, m in q[1].sort_values(ascending=False).head(14).items()))
    q = T[(T.speed == 210) & (T.change == 15) & (T.capital.isin("札幌 秋田 山形 鳥取 松江 徳島 高松 松山 高知 大分 宮崎 鹿児島 熊本 長崎 新潟 青森 福井".split()))]
    for r in q[q.stage.isin([1, 3])].itertuples():
        print(r.origin, r.stage, r.capital, r.minutes, r.path)
    # 県庁所在地どうし
    res = []
    for v in (170, 210, 260):
        for stage in (1, 2, 3):
            if stage == 1 and v != 210:
                continue
            g = graph(stage, v)
            D = {c: run(g, s) for c, s in CAP.items()}
            for a, b in itertools.combinations(CAP, 2):
                res.append((v, stage, a, b, round(D[a][CAP[b]][0])))
    P = pd.DataFrame(res, columns="speed stage a b minutes".split())
    P.to_csv(HERE / "pairs.csv", index=False)
    say("\n== 県庁所在地どうし 1,035 組")
    for (v, s), q in P.groupby(["speed", "stage"]):
        say(f"速さ {v} 段階 {s}: 2時間以内 {(q.minutes <= 120).sum()} 3時間以内 {(q.minutes <= 180).sum()} 4時間以内 {(q.minutes <= 240).sum()} 平均 {q.minutes.mean():.0f} 分 最大 {q.minutes.max()}")
    q = P[P.speed == 210].pivot(index=["a", "b"], columns="stage", values="minutes")
    q["cut"], q["plan"] = q[1] - q[3], q[2] - q[3]
    q["ratio"] = q[1] / q[3]
    say("縮む量の上位", " ".join(f"{a}-{b} {int(x)}→{int(y)}" for (a, b), x, y in q.sort_values("cut", ascending=False).head(12)[[1, 3]].itertuples()))
    say("倍率の上位", " ".join(f"{a}-{b} {int(x)}→{int(y)}" for (a, b), x, y in q.sort_values("ratio", ascending=False).head(15)[[1, 3]].itertuples()))
    say("基本計画の線でまったく変わらない組", int((q.plan <= 0.5).sum()), "いまから変わらない組", int((q.cut <= 0.5).sum()))
    m = pd.concat([P, P.rename(columns={"a": "b", "b": "a"})])
    m = m[m.speed == 210].groupby(["a", "stage"]).minutes.mean().unstack()
    m["cut"] = m[1] - m[3]
    say("ほかの 45 市までの平均 (いま、整備、全部)", " ".join(f"{c} {a:.0f}→{b:.0f}→{d:.0f}" for c, a, b, d in m.sort_values("cut", ascending=False)[[1, 2, 3]].itertuples()))
    say("\n== 1 つの線だけを整備計画までに足した時 (210 km/h)")
    base = P[(P.speed == 210) & (P.stage == 2)].set_index(["a", "b"]).minutes
    for only in (["南回り"], ["羽越"], ["奥羽"], ["北陸・中京"], ["山陰"], ["中国横断", "山陰"], ["四国"], ["四国横断"], ["東九州"], ["九州横断"]):
        g = graph(3, 210, only)
        D = {c: run(g, x) for c, x in CAP.items()}
        w = pd.Series({(a, b): D[a][CAP[b]][0] for a, b in itertools.combinations(CAP, 2)})
        cut = base - w
        say("+".join(only), "短くなる組", int((cut > 1).sum()), "短くなる分の合計", int(cut.clip(lower=0).sum()), "東京から宮崎", round(D["東京"]["宮崎"][0]))
    for v in (170, 210, 260):
        g = graph(3, v, ["東九州", "山陰", "四国横断", "九州横断"])
        say("四国新幹線が無い時の東京から宮崎", v, round(run(g, "東京")["宮崎"][0]), "ある時", *[f"{round(a)} {b}" for a, b in [run(graph(3, v), "東京")["宮崎"]]])
    (HERE / "out/summary.txt").write_text("\n".join(txt), encoding="utf-8")


if __name__ == "__main__":
    main()
