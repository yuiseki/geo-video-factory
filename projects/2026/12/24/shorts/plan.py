"""予定の表 (projects/_release/_shorts/schedule.tsv) から、日ごとの計画書、札の JSON、観測表、全場面の一覧を作る。

計画書は手で直さない。順番は schedule.tsv を、説明は notes-*.md を直して、これを流す。引数で日を限定できる。

建物の 3D の比較 8 本 (../../23/shorts) は、日を決めずに 1 月へ移した。順番と割付は変えていない。
"""

from datetime import datetime, timedelta
import json
import subprocess
import sys
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from PIL import Image
from judge import LATER, TAGS, TERRAIN, principles, quantity
from voices import ideas, schedule

base = Path("../../../../_release/_shorts")
NIGHT, NEXT, TRIAL = "2026-12-22-midnight", "2026-12-26", "2027-01-building3d"
DAYS = (NIGHT, "2026-12-23", "2026-12-24", "2026-12-25", NEXT, "2026-12-27", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01", "2027-01-02", "2027-01-03", TRIAL)
DRAWN = "新しく描いた"
FORMS = (("なぜ", "なぜ"), ("もしも", "もしも"), ("", "数量"))
ALL = TAGS | LATER | {s.split("/")[1]: (r["題材"], next(f for w, f in FORMS if w in r["題"]), DRAWN, None) for s, r in ideas.items()}
# 長編は 12 月 23 日から毎回 17:00 に公開 (お嬢様)。23 日と 24 日の 19:00 は、計画を作った時の予定のまま残す
LONG_AT = {"2026-12-23": "19:00", "2026-12-24": "19:00", "2026-12-25": "17:00", "2026-12-27": "17:00", "2026-12-29": "17:00", "2026-12-30": "17:00", "2026-12-31": "17:00", "2027-01-01": "17:00", "2027-01-02": "17:00", "2027-01-03": "17:00"}


def plan_of(at):
    """公開の日時から、載せる計画書の日付。朝 6 時までは、前の日の深夜の計画に入れる。"""
    day = (at - timedelta(hours=6)).date().isoformat()
    return NIGHT if day == NIGHT[:10] else day


def items(day):
    out = []
    if day == TRIAL:
        for i, sec in enumerate(Path("../../23/shorts/stories.txt").read_text().strip().split("\n\n")):
            head, first = sec.splitlines()[:2]
            slug, title = head.split(" ", 1)
            out.append(dict(slug=slug, title=title, at=None, time="未定", cell=first.split(" ")[-1]))
        return out
    for slug, r in schedule.items():
        at = datetime.fromisoformat(r["予定"])
        if plan_of(at) == day:
            out.append(dict(slug=slug, title=r["題"], at=at, cell=None))
    for r in out:
        r["time"] = f"{r['at']:%H:%M}"
    return sorted(out, key=lambda r: r["at"])


def label(r):
    return r["time"] if not r["at"] or r["at"].hour >= 6 else f"{r['at'].day}日 {r['time']}"


def table(day, rows):
    long = f"長編の公開は {LONG_AT[day]}。" if day in LONG_AT else ""
    lines = [
        "# 2027年1月 建物の3Dの比較 Shorts 8本 (公開日は未定)" if day == TRIAL else
        f"# {day[:4]}年{day[5:7]}月{day[8:10]}日{'の深夜の' if day == NIGHT else ''} Shorts 公開順案",
        "",
        f"[全{len(rows) * 6}場面](preview-{day}.jpg) ・ [観測表](check-{day}.xlsx)",
        "",
        f"時刻は日本時間。公開は手動。{long}タイトルをクリックすると動画が開きます。",
        "",
    ]
    if day == TRIAL:
        lines += [
            "確かめる仮説: **建物の3Dは、見たくなる理由にはならないが、見始めた人を引き止める。**",
            "",
            "|順|予定|冒頭5秒の建物3D|5秒以降の建物3D|タイトル|テキスト|",
            "|---|---|---|---|---|---|",
        ]
        kind = lambda r: ["○" if c == "1" else "—" for c in r["cell"]]  # noqa: E731
    else:
        lines += ["|順|予定|題材|原則|地形の配色|タイトル|テキスト|", "|---|---|---|---|---|---|---|"]
        kind = lambda r: [t := ALL[k := r["slug"].split("/")[1]][0], "、".join(principles(r["title"], t)), TERRAIN.get(k, "なし")]  # noqa: E731
    for i, r in enumerate(rows, 1):
        s = r["slug"]
        lines.append(
            f"|{i}|{label(r)}|{'|'.join(kind(r))}|[{r['title']}]({s}/video.mp4)|[題]({s}/title.md)・[概要]({s}/description.txt)|"
        )
    return lines


def record(i, r):
    out = dict(order=i, slug=r["slug"], title=r["title"], time=r["time"], at=r["at"] and f"{r['at']:%Y-%m-%dT%H:%M}")
    if r["cell"]:
        a, b = (c == "1" for c in r["cell"])
        return out | dict(features=dict(batch="20261223", cell=r["cell"], opening_building3d=a, body_building3d=b))
    k = r["slug"].split("/")[1]
    theme, form, source, related = ALL[k]
    probe = ideas.get(r["slug"], {}).get("仮説")
    return out | dict(
        features=dict(batch="20261224-probes" if probe else "20261226-themes" if k in LATER else "20261222-25-questions",
                      **(dict(probe=probe) if probe else {}), theme=theme, form=form, source=source,
                      opening_building3d=False, body_building3d=False, **quantity(r["title"]),
                      principles=principles(r["title"], theme),
                      terrain=TERRAIN.get(k, "なし")),
        related_long=related,
    )


def book(day, rows):
    wb = Workbook()
    a = wb.active
    a.title = "公開順"
    b = wb.create_sheet("観測")
    a.append(["順", "予定 JST", "札", "実際の公開日時", "動画ID", "タイトル・再生"])
    b.append(["順", "札", "経過h", "観測予定 JST", "実際の観測日時", "再生数", "フィード表示", "EV", "視聴選択率",
              "平均秒 (EV)", "高評価", "登録獲得", "コメント", "全再生1回の秒", "時刻判定", "最後まで見た割合"])
    tag = lambda r: r["cell"] or ALL[r["slug"].split("/")[1]][0]  # noqa: E731
    for i, r in enumerate(rows, 1):
        a.append([i, r["at"], tag(r), None, None, r["title"]])
        a[f"F{i + 1}"].hyperlink = r["slug"] + "/video.mp4"
    for h in (1, 3, 6, 24, 48):
        for i, r in enumerate(rows, 1):
            n, ref = b.max_row + 1, f"公開順!D{i + 1}"
            b.append([i, tag(r), h, f'=IF(ISNUMBER({ref}),{ref}+C{n}/24,"")', *[None] * 9,
                      f'=IF(AND(F{n}>0,ISNUMBER(H{n}),ISNUMBER(J{n})),J{n}*H{n}/F{n},"")',
                      f'=IF(COUNT(D{n}:E{n})=2,IF(ABS(D{n}-E{n})*1440<={30 if h == 3 else 15}.0001,"採用","時間外"),"")'])
    for sheet, widths, dt, edit in [(a, [6, 21, 16, 21, 19, 84], "BD", "DE"),
                                    (b, [6, 14, 10, 21, 21, 13, 17, 12, 15, 14, 10, 12, 12, 16, 13, 18], "DE", "EFGHIJKLMP")]:
        sheet.freeze_panes = "C2"
        for n, v in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(n)].width = v
        for row in sheet:
            for c in row:
                col = c.column_letter
                c.font = Font(name="Yu Gothic", size=10, bold=c.row == 1, color="FFFFFF" if c.row == 1 else "16161D")
                c.fill = PatternFill("solid", fgColor="145748" if c.row == 1 else "D8F7F0" if col in edit else "F4F4F5")
                if col in dt:
                    c.number_format = "yyyy/mm/dd hh:mm"
                if sheet == b and col in "INP":
                    c.number_format = "0.00%" if col in "IP" else "0.0"
    return wb


def filled(path):
    """人が書き込んだ欄があるか。"""
    a, b = load_workbook(path).worksheets
    head = [c.value for c in a[1]]
    cols = [head.index(k) for k in ("実際の公開日時", "動画ID")]
    return any(r[c].value for r in a.iter_rows(min_row=2) for c in cols) or any(
        c.value for r in b.iter_rows(min_row=2, min_col=5, max_col=16) for c in r if c.column not in (14, 15))


def preview(day, rows):
    sheet = Image.new("RGB", (6 * 160, 284 * len(rows)))
    one = 160 * 284 * 3
    for i, r in enumerate(rows):
        frames = int(subprocess.check_output([
            *("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0"), base / r["slug"] / "video.mp4"]))
        step = frames // 6  # 長さは回ごとに違うので、6 等分した真ん中のコマを並べる
        raw = subprocess.check_output([
            *("ffmpeg", "-v", "error", "-i", base / r["slug"] / "video.mp4", "-an"),
            *("-vf", f"select=not(mod(n-{step // 2}\\,{step})),scale=160:284", "-frames:v", "6"),
            *("-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-")])
        assert len(raw) == 6 * one, (r["slug"], len(raw) / one)
        for j in range(6):
            sheet.paste(Image.frombytes("RGB", (160, 284), raw[j * one : (j + 1) * one]), (160 * j, 284 * i))
    sheet.save(base / f"preview-{day}.jpg", quality=94)


def build(day):
    rows = items(day)
    for r in rows:
        assert all((base / r["slug"] / f).exists() for f in ("video.mp4", "title.md", "description.txt")), r["slug"]
    notes = Path(f"notes-{day[5:]}.md").read_text()
    if day == TRIAL:
        notes += Path("../../23/shorts/plan_notes.md").read_text()
    (base / f"plan-{day}.md").write_text("\n".join(table(day, rows)) + "\n" + notes)
    (base / f"design-{day}.json").write_text(
        json.dumps([record(i, r) for i, r in enumerate(rows, 1)], ensure_ascii=False, indent=2) + "\n")
    p = base / f"check-{day}.xlsx"
    if p.exists() and filled(p):
        print(p.name, "は記入済みなので変えない")
    else:
        book(day, rows).save(p)
    preview(day, rows)
    print(day, len(rows), "本", flush=True)


if __name__ == "__main__":
    for d in DAYS:
        if not sys.argv[1:] or d in sys.argv[1:]:
            build(d)
