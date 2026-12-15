from narration import lines_from_script, check

MD = """# 台本

## 全体の決めごと

- 「これは語りではない」

## 1. 東西南北の端で測る (約 60 秒)

語り:
- 「まずは、いちばん素朴な測り方からです。」
- 「円の中心は、海の上になりました。」

画:
- 写真: 「最西端之地」の碑

## 9. 結び (約 50 秒)

語り:
- 「チャンネル登録を。」
"""


def test_lines_only_under_narration_headings():
    got = lines_from_script(MD)
    assert got == [("1", "まずは、いちばん素朴な測り方からです。"), ("1", "円の中心は、海の上になりました。"),
                   ("9", "チャンネル登録を。")]


def test_rule_fails_when_reading_missing():
    assert check("関市の山の中", "セ'キシノ/ヤマノ/ナ'カ") == []
    assert check("関市の山の中", "カ'ンシノ/ヤマノ/ナ'カ") == ["関市 -> セキシ"]


def test_wrong_kana_anywhere():
    assert check("日本の中心", "ニッポンノ/チューシン") == ["wrong ニッポン"]


def test_uses_the_openings_voice():
    import narration
    assert narration.op.__name__ == "opening_narration" and narration.op.VOICE == 52


def test_fraction_read_as_minutes_is_wrong():
    assert "wrong ジュップン" in check("10分の1", "ジュッ'プンノ/イチ")
    assert check("10分の1", "ジュウブンノ/イチ") == []


def test_nippon_is_wrong_anywhere():
    assert "wrong ニッポン" in check("日本列島", "ニッポンレ'ットオ")
    assert check("日本列島", "ニホンレ'ットオ") == []
