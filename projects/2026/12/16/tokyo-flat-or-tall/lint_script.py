"""このディレクトリで python3 lint_script.py を実行。--all で例外も表示する。

yomiyasu 3.5.1 の allow.txt が扱わない書式と素材指定だけを判定する。
標準の lint と check の記録は変更しない。
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LINT = HERE.parents[4] / "skill-registry/.agents/skills/yomiyasu/scripts/yomiyasu_lint.py"
FILES = ("opening.md", "script.md")
PHOTO = (
    "- 年表のカード: 1963 年、容積地区。前の道路の幅 x 0.6 の図 (狭い道路の土地は低い箱、広い道路の土地は大きな箱)。"
    "写真を使うなら法律の官報ではなく、狭い路地と広い通りの写真 (CC0 か CC BY)。"
)


def exempt(name, rule, line):
    if name not in FILES:
        return False
    # 1行1発話の箇条書き。読み上げ原稿では最後の文にも句点を打つ。
    if rule == "excess_list" or (name == "script.md" and rule == "dialogue_period"):
        return True
    if name == "script.md":
        if rule == "trailing_colon":
            return line in {"語り:", "画:", "数字と出典:"}
        if rule == "negative_parallelism":
            return line == PHOTO
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    for name in FILES:
        path = HERE / name
        lines = path.read_text(encoding="utf-8").splitlines()
        report = json.loads(subprocess.check_output(
            [sys.executable, str(LINT), "--json", "--doc-type", "script", str(path)],
            cwd=HERE.parents[4],
        ))
        findings = report["findings"]
        skipped = 0
        for item in findings:
            row, rule = item["line"], item["rule"]
            skip = item["severity"] != "error" and exempt(name, rule, lines[row - 1])
            skipped += int(skip)
            if args.all or not skip:
                print(name, row, "例外" if skip else "候補", rule, item["message"])
        print(f"{name}  検出 {len(findings)}件  例外 {skipped}件  要確認 {len(findings)-skipped}件")


if __name__ == "__main__":
    main()
