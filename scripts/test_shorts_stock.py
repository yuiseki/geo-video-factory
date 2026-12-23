from datetime import datetime
from shorts_stock import DATED, DROP, LATE, LATER, OUT, READY, key, principles, state

NOW = datetime(2026, 12, 23, 18)


def test_state():
    plans = {"a/late": datetime(2026, 12, 23, 17), "a/next": datetime(2026, 12, 24, 10), "a/trial": None}
    notes = {"a/drop": {"扱い": "出さない"}, "a/note": {"扱い": "", "覚え": "x"}}
    got = {s: state(s, t, {key("出た　題？")}, plans, notes, NOW)[0]
           for s, t in {"a/out": "出た 題？", "a/late": "b", "a/next": "c", "a/trial": "d", "a/drop": "e", "a/note": "f"}.items()}
    assert got == {"a/out": OUT, "a/late": LATE, "a/next": DATED, "a/trial": LATER, "a/drop": DROP, "a/note": READY}


def test_principles():
    assert principles("東北新幹線は、なぜ何度も県境を越える？") == "なぜ、新幹線"
    assert principles("もしも橋を全部つないだら、何キロ？") == "もしも、数量"
    assert principles("札幌はどこ？") == "—"
