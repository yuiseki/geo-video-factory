"""組織令の段階の局を、地方ごと、街ごとに数える。02_office_rows.py の結果 (trial/out/office_rows.tsv) を読む。
使い方: python3 projects/_ideas/takamatsu-matsuyama/trial/07_regions.py
数えるのは、名称が局、支局、管区、委員会、支所で終わり、位置が下の街で、県の名か地方の名の範囲を受け持つ行。
運輸局は位置が県の名なので、街を手で当てた (四国運輸局は高松市、北陸信越運輸局は新潟市など)。"""
import csv, collections
from pathlib import Path
O = Path(__file__).parent / "out"
LAW = {"総務省組織令", "法務省組織令", "財務省組織令", "厚生労働省組織令", "農林水産省組織令", "経済産業省組織令", "国土交通省組織令", "環境省組織令", "防衛省組織令", "公正取引委員会事務総局組織令", "警察庁組織令"}
R = dict(東北=["仙台市","秋田市","盛岡市","青森市","塩竈市"], 北陸=["金沢市","新潟市","富山市","福井市","長野市"], 中部=["名古屋市","静岡市"], 中国=["広島市","岡山市","下関市"], 四国=["高松市","松山市","徳島市","高知市"], 九州=["福岡市","熊本市","北九州市","長崎市","鹿児島市"], 北海道=["札幌市","小樽市","函館市"])
c = collections.defaultdict(dict)
for r in csv.reader(open(O / "office_rows.tsv"), delimiter="\t"):
    if r[0] not in LAW or len(r) < 4: continue
    for k, cs in R.items():
        for x in cs:
            if r[2] == x and r[1].endswith(("局", "管区", "委員会", "支所", "事務所")): c[k].setdefault(x, []).append(r[1])
for k in c:
    print("##", k)
    for x, v in c[k].items(): print("  ", x, len(v), "、".join(v))
