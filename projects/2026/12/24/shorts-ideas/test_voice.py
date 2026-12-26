"""台詞を変えた回だけ、いまの声で作り直す。声をそろえるためだけには作り直さない。"""

import json
import engine
import narrator
import numpy as np
import pytest

SAYS = [f"台詞{i}" for i in range(6)]


@pytest.fixture
def work(tmp_path, monkeypatch):
    class M:
        WORKS = {"b": dict(lines=[(s, "", "") for s in SAYS])}

    made = []
    monkeypatch.setattr(engine, "OUT", tmp_path)
    monkeypatch.setattr(engine, "module", lambda idea: M)
    monkeypatch.setattr(narrator, "speak", lambda say: made.append(say) or np.full(72000, 9000, "<i2"))
    p = tmp_path / "a/b"
    p.mkdir(parents=True)
    return p, made


def test_finished_old_voice_is_kept(work):
    p, made = work
    (p / "mix.mp3").write_bytes(b"old")
    (p / "says.json").write_text(json.dumps(SAYS, ensure_ascii=False))
    engine.voice("a/b")
    assert not made and (p / "mix.mp3").read_bytes() == b"old"
    assert narrator.credit(p) == "声　VOICEVOX:雀松朱司"


def test_changed_script_gets_the_channel_voice(work):
    p, made = work
    (p / "mix.mp3").write_bytes(b"old")
    (p / "says.json").write_text(json.dumps(["前の台詞"] * 6))
    engine.voice("a/b")
    assert made == SAYS and (p / "mix.mp3").stat().st_size > 1000
    assert narrator.used(p) == ("四国めたん", SAYS)
    engine.voice("a/b")
    assert len(made) == 6
    assert engine.frames("a/b") == [101] * 6
