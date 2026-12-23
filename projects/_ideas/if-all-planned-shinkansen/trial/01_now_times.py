"""いまの線の、駅の間のいちばん短い時間 (分) を、時刻表の頁から拾う。

再現の手順 (この企画のスクリプトは番号の順に、リポジトリの根で動かす)
1. 時刻表の頁を tmp/.cache/if-all-planned-shinkansen/tt/ に置く。新幹線は jr-shinkansen.net の
   articles/<列車名>-timetable を s_<列車名>.html、特急は jr-group.jp の <列車名>-timetable を g_<列車名>.html。
   どちらも 2026 年 3 月 14 日の改正の定期列車。時刻表の表そのものは再配布しない。
2. python -I projects/_ideas/if-all-planned-shinkansen/trial/01_now_times.py
3. manual_times.csv は、上の頁に無い列車を手で足した物 (出典の列を見る)。
答えは out/now_times.csv (時刻表の頁から拾った表なので、公開しない。系統、駅、駅、分)。系統が同じなら乗り換えなしで行ける。
"""
import csv, html, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TT = HERE.parents[3] / "tmp/.cache/if-all-planned-shinkansen/tt"
KEEP = set("""東京 品川 新横浜 新宿 千葉 大宮 宇都宮 福島 仙台 盛岡 秋田 新青森 新函館北斗 長万部 東室蘭 札幌 旭川 山形 水戸
高崎 長野 上越妙高 長岡 新潟 富山 金沢 福井 敦賀 甲府 静岡 名古屋 津 岐阜 米原 大津 京都 新大阪 大阪 新神戸 奈良 和歌山
岡山 広島 新山口 新下関 小倉 博多 新鳥栖 佐賀 武雄温泉 長崎 熊本 鹿児島中央 大分 宮崎 鳥取 米子 松江 高松 徳島 宇多津 松山 高知
酒田 福知山 益田""".split())
SKIP = {"s_joetsu", "s_kyushu", "s_tohoku", "s_sanyo"}  # 列車ごとの頁と重なるまとめの頁


def cells(row):
    return [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[dh].*?</t[dh]>", row, flags=re.S)]


def mins(s):
    m = re.fullmatch(r"\D*(\d{1,2})[:：](\d{2})\D*", s)
    return int(m[1]) * 60 + int(m[2]) if m else None


best = {}
for f in sorted(TT.glob("[gs]_*.html")):
    if f.stem in SKIP:
        continue
    text = f.read_text(encoding="utf-8", errors="replace")
    for table in re.findall(r"<table.*?</table>", text, flags=re.S):
        rows = [cells(r) for r in re.findall(r"<tr.*?</tr>", table, flags=re.S)]
        if len(rows) < 4 or not rows[0] or rows[0][0] != "駅名":
            continue
        for col in range(1, len(rows[0])):
            stops = []
            for r in rows[1:]:
                if col >= len(r):
                    continue
                name = re.sub(r"[（(].*?[)）]|\s", "", r[0])
                t = mins(r[col])
                if t is None or name not in KEEP:
                    continue
                if stops and t < stops[-1][1] - 600:
                    t += 1440
                stops.append((name, t))
            if any(b[1] < a[1] for a, b in zip(stops, stops[1:])):
                continue  # 読み違えた列は使わない
            for i, (a, ta) in enumerate(stops):
                for b, tb in stops[i + 1:]:
                    if a == b or tb <= ta:
                        continue
                    k = (f.stem[2:], *sorted((a, b)))
                    if tb - ta < best.get(k, (9999,))[0]:
                        best[k] = (tb - ta, rows[0][col])
out = [(s, a, b, v, t) for (s, a, b), (v, t) in sorted(best.items())]
with open(HERE / "out/now_times.csv", "w", newline="") as g:
    w = csv.writer(g)
    w.writerow(["system", "a", "b", "minutes", "train"])
    w.writerows(out)
print(len(out))
for q in (("東京", "新大阪"), ("東京", "博多"), ("東京", "新青森"), ("東京", "新函館北斗"), ("東京", "金沢"), ("東京", "富山"), ("東京", "福井"),
          ("東京", "敦賀"), ("新大阪", "鹿児島中央"), ("岡山", "松江"), ("岡山", "松山"), ("岡山", "高知"), ("新大阪", "鳥取"), ("札幌", "新函館北斗"),
          ("小倉", "大分"), ("博多", "大分"), ("大分", "宮崎"), ("宮崎", "鹿児島中央"), ("新大阪", "敦賀"), ("大阪", "敦賀"), ("東京", "新潟"), ("高松", "徳島"), ("新青森", "秋田"), ("熊本", "大分"),("博多","佐賀"),("東京","岡山"),("東京","名古屋"),("名古屋","津"),("新大阪","和歌山"),("新宿","甲府")):
    print(q, [(s, v, t) for s, a, b, v, t in out if {a, b} == set(q)][:5])
