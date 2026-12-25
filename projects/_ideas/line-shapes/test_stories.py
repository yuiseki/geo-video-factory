from pathlib import Path


def blocks():
    text = (Path(__file__).parent / "stories.txt").read_text().strip()
    return [b.split("\n") for b in text.split("\n\n")]


def test_shape():
    """24 日の stories.txt と同じ形。題は 40 字以内、台詞は 6 行、字幕は 13 字以内の 2 段。"""
    for head, *rows in blocks():
        title = head.split(" ", 1)[1]
        assert title.endswith("？") and len(title) <= 40
        assert len(rows) == 6, title
        for row in rows:
            voice, caption, motion = row.split(" ")
            assert caption.count("|") == 1 and motion == "-", row
            assert max(map(len, caption.split("|"))) <= 13, row


def test_ratios():
    text = (Path(__file__).parent / "stories.txt").read_text()
    assert round(26.1 / 8.1, 1) == 3.2 and "3.2倍" in text
    assert round(16.7 / 4.3, 1) == 3.9 and "3.9倍" in text
