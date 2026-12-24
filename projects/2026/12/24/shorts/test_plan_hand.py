"""手で書き換えた日の計画書を、plan.py が上書きしないことの確認。"""

import plan


def test_hand_written_day_is_never_rebuilt(tmp_path, monkeypatch):
    monkeypatch.setattr(plan, "base", tmp_path)
    (tmp_path / "plan-2026-12-24.md").write_text("手で書いた計画")
    plan.build("2026-12-24")
    assert (tmp_path / "plan-2026-12-24.md").read_text() == "手で書いた計画"
    assert [p.name for p in tmp_path.iterdir()] == ["plan-2026-12-24.md"]


def test_other_days_are_still_built():
    assert plan.HAND == {"2026-12-24"}
    assert plan.HAND < set(plan.DAYS)
