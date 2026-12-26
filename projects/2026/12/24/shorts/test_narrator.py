"""声の決まり (docs/channels/geo-video-factory/README.md の「声」) を、合成のプログラムが守るか。VOICEVOX は呼ばない。"""

from io import BytesIO
import json
import numpy as np
import pytest
from scipy.io import wavfile
import narrator


class Reply:
    def __init__(self, body=None, content=b""):
        self.body, self.content = body, content

    def json(self):
        return self.body

    def raise_for_status(self):
        pass


@pytest.fixture
def engine(monkeypatch):
    """1 字 0.1 秒で話す、にせの VOICEVOX。呼ばれ方を calls に残す。"""
    calls = []

    def post(url, params, json=None, timeout=0):
        calls.append((url.rsplit("/", 1)[1], params["speaker"], json and dict(json)))
        if url.endswith("audio_query"):
            moras = [dict(consonant_length=None, vowel_length=0.1)] * len(params["text"])
            return Reply(dict(accent_phrases=[dict(moras=moras, pause_mora=None)], speedScale=1.3, kana=params["text"]))
        n = len(json["accent_phrases"][0]["moras"]) * 0.1 / json["speedScale"] + json["prePhonemeLength"] + json["postPhonemeLength"]
        f = BytesIO()
        wavfile.write(f, narrator.RATE, np.full(round(n * narrator.RATE), 9000, "<i2"))
        return Reply(content=f.getvalue())

    monkeypatch.setattr(narrator.requests, "post", post)
    return calls


def test_voice_and_speed_are_fixed(engine):
    y = narrator.speak("あ" * 40)
    assert [c[:2] for c in engine] == [("audio_query", 2), ("synthesis", 2)]
    assert engine[1][2]["speedScale"] == 1.0
    assert len(y) / narrator.RATE == pytest.approx(4.16, abs=0.01)


def test_estimate_matches_the_sound(engine):
    assert narrator.ask("あ" * 40)[1] == pytest.approx(4.16)


def test_readings_mark_lines_near_the_limit(engine, capsys):
    narrator.readings([("a", 0, "あ" * 44), ("a", 1, "い" * 46)])
    out = capsys.readouterr().out
    assert "a 0 4.6\n" in out and "a 1 4.8 長い" in out


def test_long_lines_are_refused_not_hurried(engine):
    with pytest.raises(ValueError) as e:
        narrator.speak_all(["あ" * 40, "い" * 50, "う" * 60])
    assert "い" * 50 in str(e.value) and "う" * 60 in str(e.value) and "あ" * 40 not in str(e.value)
    assert all(c[2]["speedScale"] == 1.0 for c in engine if c[0] == "synthesis")


def test_scenes_follow_the_voice():
    sec = lambda s: np.full(round(s * narrator.RATE), 9000, "<i2")  # noqa: E731
    clips = [sec(1.0), sec(3.0), sec(7.5)]
    frames = narrator.timeline(clips)
    assert frames == [60, 101, 236]  # 短い台詞は 2 秒、ほかは声 + 0.35 秒
    out = narrator.mix(clips, frames)
    assert len(out) == sum(frames) * narrator.RATE // 30
    assert abs(out[int(2.5 * narrator.RATE)]) > 1000  # 2 つ目の声は 2 秒から始まる
    assert len(narrator.mix(clips[:2])) == 10 * narrator.RATE  # 枠が固定の回は 5 秒ずつ


def test_frames_of_old_works_are_five_seconds(tmp_path):
    assert narrator.frames(tmp_path, 6) == [150] * 6
    narrator.record(tmp_path, ["あ", "い"], [70, 90])
    assert narrator.frames(tmp_path, 2) == [70, 90]


def test_record_keeps_the_voice_that_was_used(tmp_path):
    assert narrator.used(tmp_path) == ("雀松朱司", None)  # 記録の無い、昔の音声
    (tmp_path / "says.json").write_text(json.dumps(["昔"]))
    assert narrator.used(tmp_path) == ("雀松朱司", ["昔"])
    narrator.record(tmp_path, ["新"])
    assert narrator.used(tmp_path) == ("四国めたん", ["新"])
    assert narrator.credit(tmp_path) == "声　VOICEVOX:四国めたん"
