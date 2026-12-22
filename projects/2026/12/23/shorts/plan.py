"""公開順の一覧、割付の JSON、観測表、全場面の一覧画像を作る。記入済みの観測表は上書きしない。"""

from datetime import datetime
import json
import subprocess
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from PIL import Image
from trial import base, cell, features, order, stories

DAY = "2026-12-23"

book = Workbook()
a = book.active
a.title = "公開順"
b = book.create_sheet("観測")
a.append(
    [
        "順",
        "予定 JST",
        "冒頭の建物3D",
        "本体の建物3D",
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
    "# 2026年12月23日 Shorts 公開順案",
    "",
    "[全48場面](preview-2026-12-23.jpg) ・ [観測表](check-2026-12-23.xlsx)",
    "",
    "時刻は日本時間。公開は手動。タイトルをクリックすると動画が開きます。",
    "",
    "確かめる仮説: **建物の3Dは、見たくなる理由にはならないが、見始めた人を引き止める。**",
    "",
    "|順|予定|冒頭5秒の建物3D|5秒以降の建物3D|タイトル|テキスト|",
    "|---|---|---|---|---|---|",
]
records = []
for i, s in enumerate(order, 1):
    title = stories[s][0]
    when = datetime(2026, 12, 23, 9 + i)
    flags = ["○" if x == "1" else "—" for x in cell(s)]
    a.append([i, when, *flags, None, None, title])
    a[f"G{i + 1}"].hyperlink = s + "/video.mp4"
    lines.append(
        f"|{i}|{when:%H:%M}|{'|'.join(flags)}|[{title}]({s}/video.mp4)|[題]({s}/title.md)・[概要]({s}/description.txt)|"
    )
    records.append(dict(order=i, slug=s, title=title, features=features(s)))
for h in (1, 6, 24, 48):
    for i, s in enumerate(order, 1):
        r = b.max_row + 1
        ref = f"公開順!E{i + 1}"
        b.append(
            [
                i,
                cell(s),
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
    (a, [6, 21, 16, 16, 21, 19, 84], "BE", "EF"),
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
lines.append(Path("plan_notes.md").read_text())
(base / f"plan-{DAY}.md").write_text("\n".join(lines))
(base / f"design-{DAY}.json").write_text(
    json.dumps(records, ensure_ascii=False, indent=2) + "\n"
)
p = base / f"check-{DAY}.xlsx"
if not p.exists():
    book.save(p)
a, b = load_workbook(p).worksheets
assert (a.max_row, b.max_row) == (9, 33)
assert all((base / c.hyperlink.target).exists() for c in a["G"][1:])

sheet = Image.new("RGB", (6 * 160, 284 * len(order)))
for i, s in enumerate(order):
    raw = subprocess.check_output(
        [
            *("ffmpeg", "-v", "error", "-i", base / s / "video.mp4", "-an"),
            *("-vf", "select=not(mod(n-75\\,150)),scale=160:284"),
            *("-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"),
        ]
    )
    one = 160 * 284 * 3
    assert len(raw) == 6 * one, (s, len(raw) / one)
    for j in range(6):
        im = Image.frombytes("RGB", (160, 284), raw[j * one : (j + 1) * one])
        sheet.paste(im, (160 * j, 284 * i))
sheet.save(base / f"preview-{DAY}.jpg", quality=94)
