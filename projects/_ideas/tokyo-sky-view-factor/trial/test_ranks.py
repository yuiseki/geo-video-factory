"""The ranking ties on hours are broken by the sky view factor at the pick (structure.md): 日暮里 and 原宿 both get
8.0 h and 日暮里's sky is wider, 上野 and 目白 both 7.67 h and 上野's is wider. Needs out/open_sky/ computed."""
import pytest

from thumbs import stations


def ranked():
    return {r["name"]: r["rank"] for r in stations()}


def test_ties_broken_by_open_sky():
    r = ranked()
    assert (r["日暮里"], r["原宿"], r["上野"], r["目白"], r["駒込"]) == (1, 2, 3, 4, 5)


def test_bottom_three():
    r = ranked()
    assert (r["渋谷"], r["有楽町"], r["神田"]) == (28, 29, 30)
