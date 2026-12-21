from datetime import datetime
import json
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from trial import base, order, stories, features

book = Workbook()
a = book.active
a.title = "公開順"
b = book.create_sheet("観測")
a.append(
    [
        "順",
        "予定 JST",
        "歴史",
        "交通",
        "立体地形",
        "実際の公開日時",
        "動画ID",
        "タイトル・再生",
    ]
)
b.append(
    [
        "順",
        "条件",
        "経過h",
        "観測予定 JST",
        "実際の観測日時",
        "再生数",
        "フィード表示",
        "EV",
        "視聴選択率",
        "平均秒",
        "高評価",
        "登録獲得",
        "コメント",
        "高評価／EV",
        "時刻判定",
    ]
)
lines = [
    "# 2026年12月22日 Shorts 公開順案",
    "",
    "[全60場面](preview-2026-12-22.jpg) ・ [観測表](check-2026-12-22.xlsx)",
    "",
    "時刻は日本時間。公開は手動。タイトルをクリックすると動画が開きます。",
    "",
    "|順|予定|歴史|交通|立体地形|タイトル|テキスト|",
    "|---|---|---|---|---|---|---|",
]
records = []
for i, s in enumerate(order, 1):
    title = stories[s][0]
    when = datetime(2026, 12, 22, 8 + i)
    flags = ["○" if x == "1" else "—" for x in features(s)["cell"]]
    a.append([i, when, *flags, None, None, title])
    a[f"H{i + 1}"].hyperlink = s + "/video.mp4"
    lines.append(
        f"|{i}|{when:%H:%M}|{'|'.join(flags)}|[{title}]({s}/video.mp4)|[題]({s}/title.md)・[概要]({s}/description.txt)|"
    )
    records.append(dict(order=i, slug=s, title=title, features=features(s)))
for h in (1, 6, 24, 48):
    for i, s in enumerate(order, 1):
        r = b.max_row + 1
        ref = f"公開順!F{i + 1}"
        b.append(
            [
                i,
                features(s)["cell"],
                h,
                f'=IF(ISNUMBER({ref}),{ref}+C{r}/24,"")',
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                f'=IF(AND(H{r}>0,ISNUMBER(K{r})),K{r}/H{r},"")',
                f'=IF(COUNT(D{r}:E{r})=2,IF(ABS(D{r}-E{r})*1440<=15.0001,"採用","時間外"),"")',
            ]
        )
for sheet, widths, dt, edit in [
    (a, [6, 21, 9, 9, 12, 21, 19, 84], "BF", "FG"),
    (b, [6, 9, 10, 21, 21, 13, 17, 12, 15, 10, 10, 12, 12, 16, 13], "DE", "EFGHIJKLM"),
]:
    sheet.freeze_panes = "C2"
    for n, v in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(n)].width = v
    for row in sheet:
        for c in row:
            col = c.column_letter
            c.font = Font(
                name="Yu Gothic",
                size=10,
                bold=c.row == 1,
                color="FFFFFF" if c.row == 1 else "16161D",
            )
            c.fill = PatternFill(
                "solid",
                fgColor="145748"
                if c.row == 1
                else "D8F7F0"
                if col in edit
                else "F4F4F5",
            )
            if col in dt:
                c.number_format = "yyyy/mm/dd hh:mm"
            if sheet == b and col in "IN":
                c.number_format = "0.00%"
lines.append("""
## 観測方法

緑の欄に記入。公開・観測日時は日付込みの日本時間、率は 45% のように入力。取得できない項目は空欄。観測担当は通常の BADM にも動画 ID、公開日時、タイトル、Studio の公開後累計を記録します。観測表は任意の控えです。

## 事前に決めた比較方法

- 歴史は人物・社会の過去が主題で、時代をタイトルと最初の画面に表示。交通は移動経路や交通機関が主題。立体地形は冒頭から標高データを斜め投影した映像を使用。芦ノ湖の形成は自然現象、銀座線の模式断面は平面図に分類。
- 各要因は有無5本ずつ。全8条件を含み、歴史・交通・立体地形の順に110と001を各１本追加。順番と条件を維持し、途中の成績で差し替えない。撮影素材や題材は異なり、本編と条件の偏りも残ります。
- 主指標は公開48時間後にStudioの累積再生が3,000回以上となったか。各条件に同じ Beta(1,1) を置き、成功・未達の本数で更新。他の２要因を固定した４組の差を等しく平均します。生の到達割合の差、事後平均差、90%信用区間、正の確率を算出します。
- Beta(0.5,0.5) と Beta(2,2) でも検算。３設定すべてで正の確率が95%超か5%未満なら追試候補。それ以外、または48時間の記録が１本でも欠ければ保留。３要因を探索する少数例なので因果の確定には使いません。
- 補助指標は公開１・６・24・48時間のフィード表示、視聴選択率、平均視聴秒数、実測エンゲージビュー（EV）あたりの高評価、登録獲得。各時点の前後15分で最寄りの記録を使います。再生数は推薦回数の代用にはしません。
""")
(base / "plan-2026-12-22.md").write_text("\n".join(lines))
(base / "design-2026-12-22.json").write_text(
    json.dumps(records, ensure_ascii=False, indent=2) + "\n"
)
p = base / "check-2026-12-22.xlsx"
if not p.exists():
    book.save(p)
a, b = load_workbook(p).worksheets
assert (a.max_row, b.max_row) == (11, 41)
assert all((base / c.hyperlink.target).exists() for c in a["H"][1:])
