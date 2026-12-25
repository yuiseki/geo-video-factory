from order import arrange, load, score


def test_chain():
    s, first = load("# 覚え\n*a: 海 山 川\nb: 雪 橋 坂\nc: 山 川 雪 橋\n")
    assert first == ["a"]
    assert arrange(s, first, tries=1, steps=300) == ["a", "c", "b"]
    assert score(["a", "c", "b"], s) > score(["a", "b", "c"], s)


def test_same_stories_and_opening():
    s, first = load("".join(f"{'*' if i < 3 else ''}s{i}: k{i} k{i + 1} k{i + 2}\n" for i in range(9)))
    got = arrange(s, first, tries=1, steps=5000)
    assert sorted(got) == sorted(s) and got == [f"s{i}" for i in range(9)]


def test_choose_leaves_out_the_odd_one():
    s, first = load("*a: 海 山\nb: 海 山 川\nx: 駅弁 声\nc: 山 川\n")
    assert arrange(s, first, 3, tries=1, steps=500) == ["a", "b", "c"]
