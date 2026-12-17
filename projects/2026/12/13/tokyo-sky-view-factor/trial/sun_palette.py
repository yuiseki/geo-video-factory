"""Daylight hours on the scale used by the opening and deck overlays."""
from matplotlib.colors import LinearSegmentedColormap

SUN = LinearSegmentedColormap.from_list("sun", ["#38285c", "#4b3b8f", "#c0457a", "#f58a3c", "#ffee54"])


def hcol(hours):
    return SUN((hours - 3.0) / (7.5 - 3.0))
