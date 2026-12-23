"""総務省の「合併協議会設置の状況」の一覧 (27 の版) から法定協議会を集め、顔ぶれが 1 つにまとまったかを調べる。

再現の手順
1. ウェブアーカイブ (web.archive.org) から http://www.soumu.go.jp/gapei/gapei3.html の版を集め、
   tmp/.cache/broken-mergers-map/wb/<14桁の時刻>_gapei3.html に置く。2001-11 から 2005-12 までの版を使った。
2. 総務省「平成11年度以降の市町村合併の実績」(https://www.soumu.go.jp/main_content/000283318.xls) を
   tmp/.cache/broken-mergers-map/src/ に置く。
3. e-Stat の令和7年国勢調査 人口等基本集計 第1-1表 (xlsx) を tmp/.cache/capital-not-largest/src/census2025_1-1.xlsx に置く。
   2000 年の市区町村ごとの、いまの市区町村のコード、2025 年の人口、2000 年の面積が入っている。
4. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/broken-mergers-map/trial/01_councils.py

出力: trial/out/old2000.csv (2000 年の市町村)、trial/out/councils.csv (協議会)
"""
import csv
import glob
import html
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import openpyxl
import xlrd

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/broken-mergers-map"
OUT = ROOT / "projects/_ideas/broken-mergers-map/trial/out"
norm = lambda s: re.sub(r"\s", "", unicodedata.normalize("NFKC", str(s or "")))
# 一覧と国勢調査で字の形が違う名前
VAR = str.maketrans({"ヶ": "ケ", "ヵ": "ケ", "ｹ": "ケ", "槇": "槙", "檜": "桧", "龍": "竜", "嶋": "島", "澤": "沢", "﨑": "崎", "塚": "塚",
                     "蘂": "蕊", "舘": "館", "鶯": "鴬", "舖": "舗", "渕": "淵", "廣": "広", "冨": "富", "柗": "松", "釡": "釜", "籠": "篭",
                     "祗": "祇", "曾": "曽", "瀧": "滝", "溪": "渓", "檮": "梼", "邊": "辺", "鰺": "鯵", "鹽": "塩", "薩": "薩", "關": "関",
                     "之": "之", "諌": "諫", "賴": "頼", "頴": "穎", "蠣": "蛎", "栁": "柳", "糀": "糀", "葛": "葛", "當": "当", "齋": "斎", "斉": "斎"})
# 一覧の書き間違いと、郡を付けて区別した名前
FIX = {("北海道", "猿仏村"): "猿払村", ("大分県", "萩町"): "荻町", ("岩手県", "肝沢町"): "胆沢町", ("佐賀県", "久保多町"): "久保田町",
       ("長崎県", "北松福島町"): "福島町", ("和歌山県", "置川町"): "日置川町", ("和歌山県", "花園町"): "花園村", ("福井県", "大飯郡大飯町"): "大飯町",
       ("秋田県", "北山村"): None, ("長崎県", "琴浦町"): "琴海町", ("秋田県", "平成16月5年11日十文字町"): "十文字町", ("山口県", "岩国市由宇町"): "由宇町"}
GUN = {("群馬県", "勢多郡東村"): "10309", ("群馬県", "吾妻郡東村"): "10422", ("群馬県", "佐波郡東村"): "10462",
       ("広島県", "神石郡三和町"): "34544", ("広島県", "双三郡三和町"): "34586"}
key = lambda s: norm(s).translate(VAR)


def load_old():
    """2000 年の市町村の一覧。old_code, 県, 名前, いまのコード, 2025 年の人口。上九一色村は南部 (いまの富士河口湖町) にまとめる。"""
    ws = openpyxl.load_workbook(ROOT / "tmp/.cache/capital-not-largest/src/census2025_1-1.xlsx", read_only=True).worksheets[0]
    now, old, ward, city = {}, [], {}, None
    for r in ws.iter_rows(values_only=True):
        lv, pref = str(r[0]), str(r[1])[3:]
        city = str(r[5]) if lv in "123" else city
        if lv == "0":  # 政令指定都市の区は、市のコードに直す
            ward[str(r[5])] = city
        if lv in "123" and r[2] and isinstance(r[7], int) and not str(r[6]).endswith("特別区部"):
            now[str(r[5])] = (pref, str(r[6]).split("_", 1)[1], r[7], str(r[2]), r[14])
        elif lv == "9" and not re.search("市.+区）", str(r[6])):
            nm = re.sub(r"［.+?］", "", re.search(r"旧：(.+?)）", str(r[6])).group(1))
            old.append([str(r[2]), pref, nm, str(r[5]), r[7], r[14]])
    merged = {}
    for o in old:
        o[3] = ward.get(o[3], o[3])
        if o[0] in merged:
            a = merged[o[0]]
            assert o[2] == "上九一色村"
            merged[o[0]] = a[:3] + ["19430", a[4] + o[4], (a[5] or 0) + (o[5] or 0)]
        else:
            merged[o[0]] = o
    done = {o[3] for o in merged.values()}
    for c, v in now.items():
        if c not in done:
            merged[v[3]] = [v[3], v[0], v[1], c, v[2], v[4]]
    for c in ("26100", "34100"):  # 旧の京都市、広島市の人口は、いまの市から、あとで編入した町を引く
        merged[c][4] -= sum(o[4] for o in merged.values() if o[3] == c and o[0] != c)
        merged[c][5] = None
    return now, list(merged.values())


def cells(f):
    t = open(f, "rb").read().decode("cp932", "replace")
    t = re.sub(r"(?s)<!--.*?-->", "", t)
    asof = re.search(r"平成(\d+)年(\d+)月(\d+)日現在", norm(re.sub(r"<[^>]+>", "", t)))
    d = "%d-%02d-%02d" % (int(asof[1]) + 1988, int(asof[2]), int(asof[3]))
    out = []
    for tr in re.split(r"(?i)<tr[^>]*>", t)[1:]:
        tr = re.split(r"(?i)</table>", tr)[0]
        cs = [html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?i)<br\s*/?>", "、", c))) for c in re.split(r"(?i)<t[dh][^>]*>", tr)[1:]]
        out.append([re.sub(r"\s+", "", unicodedata.normalize("NFKC", c)) for c in cs])
    return d, out


def jdate(s):
    m = re.search(r"(平成|H|S|昭和)(\d+)[年.](\d+)[月.](\d+)", s)
    return "%d-%02d-%02d" % (int(m[2]) + (1988 if m[1] in "平成H" else 1925), int(m[3]), int(m[4])) if m else ""


class Names:
    """県と名前から、2000 年の市町村のコードの組を返す。合併で生まれた市町村の名前は、合併の実績の表で元の市町村に戻す。"""

    def __init__(self, old):
        self.d = defaultdict(set)
        self.raw = defaultdict(list)
        for o in old:
            self.raw[(o[1], key(o[2]))].append(o[0])
        s = xlrd.open_workbook(CACHE / "src/000283318.xls").sheet_by_index(0)
        self.new, self.log = defaultdict(list), []
        for i in range(3, s.nrows):
            r = s.row_values(i)
            if not isinstance(r[2] if r[0] == "" else r[2], float) and not r[1]:
                continue
            pref, day, name, how, mem = [x for x in r if x != ""][-5:] if len([x for x in r if x != ""]) >= 5 else (None,) * 5
            if pref is None:
                continue
            got, gun = set(), ""
            for m in [re.sub(r"[()]", "", x) for x in re.split("[、,]", norm(mem)) if x]:
                nm = key(re.sub(r"^(同郡|.+?郡)", "", m)) if m not in ("郡山市", "蒲郡市", "大和郡山市", "郡上市", "小郡市", "小郡町", "上郡町") else key(m)
                q = re.sub(r"\(.*", "", norm(pref))
                full = m.replace("同郡", gun) if "同郡" in m else m
                gun = re.match(r".+?郡|", full)[0]
                f = {GUN[(q, full)]} if (q, full) in GUN else self.find(q, nm, float(day), group=got) or self.find("長野県", nm, float(day))
                if not f:
                    print("実績の表で読めない", pref, name, m)
                got |= f
            self.new[(re.sub(r"\(.*", "", norm(pref)), key(name))].append((float(day), frozenset(got)))
            self.log.append((norm(pref), float(day), norm(name), len(got)))

    def find(self, pref, nm, day=1e9, group=()):
        """day (Excel の日付) より前にできた市町村なら、元の市町村の組に戻す。"""
        done = [x for x in self.new.get((pref, nm), []) if x[0] < day]
        if done:
            return set().union(*[x[1] for x in done])
        c = self.raw.get((pref, nm), [])
        if not c and nm.endswith("市"):  # 町村から単独で市になった所
            for suf in ("町", "村"):
                c = c or self.raw.get((pref, nm[:-1] + suf), [])
        if not c and nm.endswith(("町", "村")):
            c = next((self.raw[(pref, nm[:-1] + e)] for e in "市町村" if (pref, nm[:-1] + e) in self.raw), [])
        if len(c) > 1:  # 同じ県の同じ名前は、コード (郡) がいちばん近い仲間で選ぶ
            g = [int(x) for x in group if x not in c]
            c = sorted(c, key=lambda x: min([abs(int(x) - y) for y in g] or [0]))[:1]
        return set(c)


PREFS = "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()


def members(raw, pref, N, day):
    t = re.sub(r"(平成|H)\d+[年.]\d+[月.]\d+日?(付で|に|より|から)?", "、", raw)
    t = re.sub(r"(の?加入|が?離脱|規約改正|解散|予定|設置|から|\(|\)|（|）|[・･,，.。\s※→])", "、", t)
    got, miss, p = set(), [], pref
    toks = [x for x in t.split("、") if x]
    for rnd in (0, 1):  # 2 周目で、同じ名前の町を仲間の近さで選び直す
        got2, miss, p = set(), [], pref
        for x in toks:
            for q in PREFS:
                if x.startswith(q):
                    p, x = q, x[len(q):]
            if not x:
                continue
            x = re.sub(r"(?<=[市町村])(が|追加|日|は|と)$", "", x)
            if x in ("日", "が") or (p, x) in FIX and FIX[(p, x)] is None:
                continue
            f = {GUN[(p, x)]} if (p, x) in GUN else N.find(p, key(FIX.get((p, x), x)), day, group=got)
            if not f:
                miss.append(x)
            got2 |= f
        got = got2
    return got, miss


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    now, old = load_old()
    O = {o[0]: o for o in old}
    print("いまの市町村", len(now), "2000 年の市町村", len(old))
    with open(OUT / "old2000.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["old_code", "pref", "old_name", "now_code", "now_name", "pop2025", "area2000"])
        w.writerows(sorted([o[:4] + [now[o[3]][1]] + o[4:] for o in old]))
    N = Names(old)
    print("合併の実績", len(N.log), "元の市町村が 1 つ以下", [x for x in N.log if x[3] < 2])
    seen, missed, recs, versions, undated = set(), Counter(), [], [], defaultdict(list)
    for f in sorted(glob.glob(str(CACHE / "wb/*_gapei3.html"))):
        asof, rows = cells(f)
        if asof in seen:
            continue
        seen.add(asof)
        xl = (date.fromisoformat(asof) - date(1899, 12, 30)).days
        pref, n = None, 0
        for c in rows:
            new = len(c) == 6 and not re.match(r"\d*$", c[0] or "x")or (len(c) == 6 and c[0] == "")
            if len(c) >= 7 and any(p in c[1] for p in PREFS):
                pref, mem, day, note, target, name = c[1], c[2], c[3], c[4], c[5], c[6]
                pref = next(p for p in PREFS if p in pref)
                hatsugi = "住民発議" in note
                extra = note if re.search("加入|離脱", note) else ""
            elif new and jdate(c[1]):
                pref = next((p for p in PREFS if p in c[0]), pref)
                day, mem, target, name, hatsugi, extra = c[1], c[2], c[3], c[4], "条" in c[5], ""
            else:
                if len(c) in (6, 7, 8) and re.search("[市町村]、", " ".join(c)):
                    undated[c[2]].append(asof)
                continue
            got, miss = members(mem + "、" + extra, pref, N, xl)
            missed.update((pref, x) for x in miss)
            n += 1
            recs.append(dict(asof=asof, pref=pref, day=jdate(day) or day, mem=got, target=jdate(target), future=(jdate(day) > asof), name=name if re.search("[市町村]$", name) else "",
                             hatsugi=hatsugi, dis="解散" in day + note if len(c) >= 7 else False, raw=mem))
        versions.append((asof, n))
    print("版", len(versions), versions)
    print("設置日が決まっていない行 (数えない)", {k: len(v) for k, v in undated.items()})
    print("読めない名前", missed.most_common(60))
    # 同じ設置日で顔ぶれが重なる物は、同じ協議会
    G = []
    for r in recs:
        if len(r["mem"]) < 2 and len(r["mem"]) == 0:
            continue
        # 同じ版に 2 度は載らないので、その版でまだ使っていない協議会のうち、顔ぶれがいちばん近い物を選ぶ
        cand = [(len(g["last"] & r["mem"]) / len(g["last"] | r["mem"]), i) for i, g in enumerate(G) if g["pref"] == r["pref"] and g["to"] != r["asof"]
                and ((g["day"] == r["day"] and g["last"] & r["mem"]) or g["last"] == r["mem"])]
        if cand:
            g = G[max(cand)[1]]
            g["mem"] |= r["mem"]; g["sets"].add(frozenset(r["mem"])); g["last"] = set(r["mem"]); g["to"] = r["asof"]; g["day"] = r["day"]
            g["hatsugi"] |= r["hatsugi"]; g["name"] = r["name"] or g["name"]; g["target"] = r["target"] or g["target"]
            g["n"] += 1; g["future"] &= r["future"]
        else:
            G.append(dict(pref=r["pref"], day=r["day"], mem=set(r["mem"]), last=set(r["mem"]), fr=r["asof"], to=r["asof"], name=r["name"],
                          target=r["target"], hatsugi=r["hatsugi"], n=1, future=r["future"], sets={frozenset(r["mem"])}))
    print("協議会", len(G))
    for g in G:
        if frozenset(g["mem"]) not in g["sets"]:
            print("一度に並んだことのない顔ぶれ", g["pref"], g["day"], [len(x) for x in g["sets"]], len(g["mem"]), "・".join(O[m][2] for m in sorted(g["mem"])))
    out = []
    for g in G:
        nows = {O[m][3] for m in g["mem"]}
        cnt = Counter(O[m][3] for m in g["mem"])
        st = "実現" if len(nows) == 1 else ("一部だけ実現" if max(cnt.values()) > 1 else "全員が別々")
        out.append([g["pref"], g["day"], g["fr"], g["to"], len(g["mem"]), st, g["name"], g["target"], int(g["hatsugi"]), int(g["future"]),
                    "・".join(O[m][2] for m in sorted(g["mem"])), " ".join(sorted(g["mem"]))])
    out.sort(key=lambda r: (PREFS.index(r[0]), r[1]))
    with open(OUT / "councils.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("pref set_on first_list last_list n status name target resident_petition only_planned members codes".split()); w.writerows(out)
    print(Counter(r[5] for r in out), "予定のまま消えた", [(r[0], r[1], r[-2], r[5]) for r in out if r[9]], "1 市町村だけ", [r for r in out if r[4] < 2][:20])


if __name__ == "__main__":
    main()
