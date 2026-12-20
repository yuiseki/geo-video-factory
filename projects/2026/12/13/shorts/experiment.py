from pathlib import Path

BASE = Path(__file__).resolve().parents[4] / "_release/_shorts"
K = "tokyo-konbini/"
S = "tokyo-sunshine-sta/"
order = [
    K + "neighbors",
    S + "shadow-race",
    K + "density",
    S + "kanda-lunch",
    K + "office",
    S + "sky-duel",
    S + "meeting",
    K + "chains",
    S + "six-stations",
    K + "long-walk",
    S + "ueno-excerpt",
    K + "yutenji-excerpt",
]


def group(i):
    return "人" if i in (1, 4, 5, 7, 10) else "技巧" if i <= 10 else "その他"


def check():
    assert len(set(order)) == 12
    for i, s in enumerate(order, 1):
        p = BASE / s
        assert all(
            (p / f).is_file() for f in ["title.md", "description.txt", "video.mp4"]
        ), s
        assert ("いらすとや" in (p / "description.txt").read_text()) == (
            group(i) == "人"
        ), s
    assert [group(i) for i in range(1, 13)].count("人") == 5


def plan():
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter as col
    from datetime import datetime

    w = Workbook()
    a = w.active
    a.title = "投稿順"
    a.append(
        [
            "順",
            "区分",
            "題材",
            "予定 JST",
            "実際の公開日時",
            "動画ID",
            "タイトル（動画リンク）",
        ]
    )
    b = w.create_sheet("観測")
    b.append(
        [
            "順",
            "区分",
            "題材",
            "経過h",
            "観測予定",
            "実際の観測日時",
            "フィード表示",
            "視聴回数",
            "視聴選択率",
            "平均秒",
            "平均再生率",
            "エンゲージビュー",
            "高評価",
            "高評価率",
            "コメント",
            "登録増減",
            "メモ",
        ]
    )
    c = w.create_sheet("比較")
    c.append(
        [
            "区分",
            "経過h",
            "題材",
            "表示入力済み",
            "平均表示回数",
            "平均視聴選択率",
            "平均再生率",
            "合計高評価/合計EV",
        ]
    )
    md = [
        "# 12月21日（月）Shorts 投稿順案（日本時間）",
        "",
        "番号順に手動公開。各作品名から動画を開けます。[検証表](check-2026-12-21.xlsx) の「投稿順」に実際の公開日時と動画IDを記入します。",
        "",
        "|順|予定|区分|動画|投稿用テキスト|",
        "|---|---|---|---|---|",
    ]
    for i, s in enumerate(order, 1):
        title = (BASE / s / "title.md").read_text().strip()
        a.append(
            [
                i,
                group(i),
                "コンビニ" if s.startswith(K) else "山手線",
                datetime(2026, 12, 21, 7 + i),
                None,
                None,
                title,
            ]
        )
        a[f"G{i + 1}"].hyperlink = s + "/video.mp4"
        md.append(
            f"|{i}|{7 + i:02}:00|{group(i)}|[{title}]({s}/video.mp4)|[題]({s}/title.md)・[概要]({s}/description.txt)|"
        )
    for h in (1, 6, 24, 48):
        first = b.max_row + 1
        for i in range(1, 13):
            r = b.max_row + 1
            ref = f"投稿順!E{i + 1}"
            b.append(
                [
                    i,
                    group(i),
                    a[f"C{i + 1}"].value,
                    h,
                    f'=IF(ISNUMBER({ref}),{ref}+D{r}/24,"")',
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    f'=IF(AND(L{r}>0,ISNUMBER(M{r})),M{r}/L{r},"")',
                ]
            )
        for g in ["人", "技巧", "その他"]:
            for topic in ["全体", "コンビニ", "山手線"]:
                rows = [
                    first + i - 1
                    for i in range(1, 13)
                    if group(i) == g and topic in ("全体", a[f"C{i + 1}"].value)
                ]

                def fn(op, k):
                    return op + "(" + ",".join(f"観測!{k}{r}" for r in rows) + ")"

                def mean(k):
                    return f'=IF({fn("COUNT", k)}={len(rows)},{fn("AVERAGE", k)},"")'

                rate = f'=IF(AND({fn("COUNT", "M")}={len(rows)},{fn("COUNT", "L")}={len(rows)},{fn("SUM", "L")}>0),{fn("SUM", "M")}/{fn("SUM", "L")},"")'
                c.append(
                    [
                        g,
                        h,
                        topic,
                        "=" + fn("COUNT", "G"),
                        mean("G"),
                        mean("I"),
                        mean("K"),
                        rate,
                    ]
                )
    for sheet, widths, dates, pcts, edit in [
        (a, [6, 10, 14, 20, 21, 19, 85], "DE", "", "EF"),
        (
            b,
            [6, 10, 14, 9, 20, 21, 16, 13, 15, 11, 15, 21, 11, 14, 12, 13, 37],
            "EF",
            "IKN",
            "FGHIJKLMOPQ",
        ),
        (c, [11, 10, 15, 18, 18, 20, 17, 26], "", "FGH", ""),
    ]:
        sheet.freeze_panes = "D2"
        for j, v in enumerate(widths, 1):
            sheet.column_dimensions[col(j)].width = v
        for row in sheet:
            for x in row:
                k = x.column_letter
                head = x.row == 1
                x.fill = PatternFill(
                    "solid",
                    fgColor="164943"
                    if head
                    else "D7F7ED"
                    if k in edit
                    else "F1F2F4"
                    if x.row % 2 == 0
                    else "FFFFFF",
                )
                x.font = Font(
                    name="Yu Gothic",
                    size=10,
                    bold=head,
                    color="FFFFFF" if head else "16161D",
                )
                if k in dates:
                    x.number_format = "yyyy/mm/dd hh:mm"
                if k in pcts:
                    x.number_format = "0.00%"
    md.append("""
## 記入と読み方

- 緑の欄に記入します。公開・観測日時は年と日付を含む日本時間で入力します。観測予定は実際の公開時刻から自動計算します。日付をまたいでも同じ経過時間で比較し、深夜などに取得できなかった値は空欄にします。確認できたゼロだけ 0 とします。
- 公開後の累計を1・6・24・48時間で記録します。割合は 56.3% のように入力します。平均再生率が表示されない場合は平均秒÷Studio表示尺で求め、メモに推計と記します。EV はエンゲージビューの実数です。
- 主指標は24時間後の視聴選択率。1〜10番を対象に題材別の単純平均を先に確認します。平均再生率と高評価合計÷EV合計は別々に読みます。比較欄は該当全作品の値が揃うと表示されます。表示が少ない作品を含む集計は参考値です。
- 11・12番はフィード表示回数を9・10番と比較します。翌日以降に伸びたら配信遅延の可能性を残します。投稿時刻や横長切り抜きの影響もあり、低再生だけで1日10本の上限は確定できません。追試では通常編集の作品を11・12番にも入れ、切り抜きを前半に移します。
""")
    (BASE / "plan-2026-12-21.md").write_text("\n".join(md))
    dest = BASE / "check-2026-12-21.xlsx"
    if dest.exists():
        raise FileExistsError("記入済み表の上書き防止。既存の表を退避してください")
    w.save(dest)
    assert [s.max_row for s in load_workbook(dest)] == [13, 49, 37]


if __name__ == "__main__":
    check()
    plan()
