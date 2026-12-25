"""Audit literal colours in video sources without loading media."""
import colorsys
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOTS = ("projects", "packages/renderer/src", "packages/renderer/public", "packages/pipeline/video")
SKIP = {
    "out", "data", "assets", "node_modules", ".cache", "packaging", "_release", "__trash",
    "sfm_experiment", "photo-localize", "research",
}
# Thumbnail drafts with generic filenames, and analysis-only plots.
EXCLUDED = (
    "trial/cover.py", "trial/anomaly2.py", "trial/anomaly4.py", "trial/make_crammed_shot.py",
    "east-west-lines/trial/04_map.py", "fuji-visible-population/trial/map_png.py",
    "joya-no-kane/trial/06_map.py", "white-christmas-odds/trial/plot_map.py",
    "farthest-from-station/trial/make_maps.py", "sunless-villages/trial/s07_map.py",
    "watershed-japan/trial/map_png.py", "watershed-japan/trial/sea_totals.py",
    "trial/walk5_check.py", "trial/validate_tochi.py",
)
LITERAL = re.compile(
    r"(?:#([a-f\d]{6}(?:[a-f\d]{2})?|[a-f\d]{3,4})|0x([a-f\d]{6}))\b"
    r"|(?:rgba?\(|(?<!\w)[([]|array\()\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})(?=\s*[],)])",
    re.I,
)


def classify(rgb):
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    if rgb == (237, 230, 214):
        return "paper"
    if 32 - 1e-9 <= h * 360 <= 52 + 1e-9 and s >= .35 and v >= 102:
        return "mustard"
    # docs/channels/geo-video-factory/README.md gives examples, not bounds, for blue-black backgrounds.
    if 195 <= h * 360 < 240 and s >= .15 and v <= 110:
        return "navy"


# The same channel multiplier applied to three RGB components in Pillow / NumPy.
SCALED = (
    re.compile(r"int\((\d+) \* (\w+)\), int\((\d+) \* \2\), int\((\d+) \* \2\)"),
    re.compile(r"np\.stack\(\[(\w+) \* (\d+), \1 \* (\d+), \1 \* (\d+)"),
)


CHANNELS = re.compile(r"rgba?\[\.\.\.,\s*2\]\s*=\s*(\d+),\s*(\d+),\s*(\d+)\b")
NORMALIZED = re.compile(
    r"(?:np\.array\(|np\.full\(\([^\n()]+\),\s*|color\s*=\s*)[([]"
    r"([01]?\.\d+),\s*([01]?\.\d+),\s*([01]?\.\d+)[\])]"
)


def findings(source):
    for match in CHANNELS.finditer(source):
        rgb = tuple(map(int, match.groups()))
        if max(rgb) <= 255 and (kind := classify(rgb)):
            yield source.count("\n", 0, match.start()) + 1, kind, "#%02x%02x%02x" % rgb
    for match in NORMALIZED.finditer(source):
        rgb = tuple(round(float(c) * 255) for c in match.groups())
        if max(rgb) <= 255 and (kind := classify(rgb)):
            yield source.count("\n", 0, match.start()) + 1, kind, "#%02x%02x%02x" % rgb
    for pattern in SCALED:
        for match in pattern.finditer(source):
            rgb = tuple(int(x) for x in match.groups() if x.isdigit())
            if len(rgb) == 3 and max(rgb) <= 255 and (kind := classify(rgb)):
                yield source.count("\n", 0, match.start()) + 1, kind, "#%02x%02x%02x" % rgb
    for m in re.finditer(r'Background["\x27]\]\.inputs\[0\]\.default_value\s*=\s*\(([\d.]+),\s*([\d.]+),\s*([\d.]+),', source):
        # Blender world colours are linear RGB.
        rgb = tuple(round(255 * (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055))
                    for x in map(float, m.groups()))
        if (kind := classify(rgb)):
            yield source.count("\n", 0, m.start()) + 1, kind, "#%02x%02x%02x" % rgb
    for match in LITERAL.finditer(source):
        value = match[1] or match[2]
        if value:
            if len(value) <= 4:
                value = "".join(c * 2 for c in value)
            rgb = tuple(bytes.fromhex(value[:6]))
        else:
            before = source[max(0, match.start() - 40):match.start()]
            if re.search(r"(?:\bin|\bpad:?|\bEXAGGERATIONS =|\bLAND =|(?:labels|yticks)['\"]?:|percentile\(.+,)\s*$", before):
                continue
            if re.match(r"\s*,\s*\d+\s*,", source[match.end():match.end() + 32]):
                continue
            rgb = tuple(map(int, match.groups()[2:]))
        if max(rgb) <= 255 and (kind := classify(rgb)):
            yield source.count("\n", 0, match.start()) + 1, kind, "#%02x%02x%02x" % rgb


# Only the route-identifying fields in the Shibuya generators and their shots.
TRIAL = ROOT / "projects/2026/12/12/shibuya-complex-valley/trial"
GINZA = "#f39700"
GINZA_LABELS = {"東京メトロ銀座線", "線路が空中に出る", "3階の高さ", "3階  銀座線"}
# First OSM vertex of each Ginza Line segment shared by the opening and chapters 3/8.
GINZA_STARTS = {
    (139.700058, 35.6586014), (139.7119689, 35.6645599), (139.7120061, 35.6645353),
    (139.7024251, 35.6590617), (139.7033231, 35.6592946), (139.704667, 35.6596308),
    (139.7020315, 35.6588006), (139.7019703, 35.6589316), (139.7046526, 35.6596648),
    (139.7003773, 35.6586142),
}
GINZA_FIELDS = {
    "make_ch1_shot.py": ["'text': '" + text + "', 'style': 'tag', 'color': '" for text in GINZA_LABELS],
    "make_ch2_shot.py": ["'3階  銀座線', '"],
    "make_ch3_shot.py": ["GINZA = '", "GINZA, HANZOMON, FUKUTOSHIN, DENTO = '"],
    "make_opening_shot.py": ["('東京メトロ銀座線', '"],
    "make_crammed_shot.py": ["'東京メトロ銀座線': '"],
    "make_ginza_ribbon.py": ['COLOUR = "'],
    "make_ginza_viaduct.py": ['COLOUR = "'],
    "make_platform_plates.py": ['("ginza", 3, 40, "'],
}


def audit(path, source):
    if path.parent == TRIAL:
        for prefix in GINZA_FIELDS.get(path.name, ()):
            source = source.replace(prefix + GINZA + prefix[-1], prefix + "GINZA" + prefix[-1])
    elif path.parent == TRIAL / "shots" and GINZA in source:
        spec = json.loads(source)
        for shot in spec.get("shots", []):
            for item in shot.get("overlays", []):
                if item.get("color") != GINZA:
                    continue
                if item.get("type") == "label" and item.get("text") in GINZA_LABELS:
                    item["color"] = "GINZA"
                if item.get("type") == "line" and item.get("coords") and tuple(item["coords"][0]) in GINZA_STARTS:
                    item["color"] = "GINZA"
        # The generators use indent=1. Keep their line numbers in diagnostics.
        source = json.dumps(spec, ensure_ascii=False, indent=1 if "\n" in source else None)
    # Input masks, chart tick indices and the actual colour being explained.
    if path.name == "make_charts.py" and "moyashi" in path.parts:
        source = source.replace(", [0, 9, 23])", ", [])").replace(", [3, 5, 10])", ", [])")
    if path.as_posix().endswith("largest-empty-circle/body/ch06/render.py"):
        source = source.replace("np.abs(a - np.array([65, 79, 85]))", "missing_tile_mask")
    if path.as_posix().endswith("santa-delivers-japan/body/ch07/render.py"):
        source = source.replace("GOLD = (190, 130, 40)", "GOLD = summer_eye")
    yield from findings(source)


def is_source(path):
    if "thumb" in str(path).lower() or SKIP.intersection(path.parts):
        return False
    if path.as_posix().endswith(EXCLUDED):
        return False
    return path.suffix in {".py", ".js", ".mjs", ".ts", ".css", ".html", ".sh", ".json"}


def sources():
    # Include new work before commit, without walking ignored frames or caches.
    files = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *SOURCE_ROOTS],
        cwd=ROOT,
    )
    for name in files.decode().split("\0"):
        path = Path(name)
        if is_source(path) and (ROOT / path).is_file():
            yield ROOT / path


def main():
    count = 0
    paths = list(sources())
    for path in paths:
        for line, kind, color in audit(path, path.read_text()):
            print(f"{path.relative_to(ROOT)}:{line} {kind} {color}")
            count += 1
    print(f"{len(paths)} files, {count} findings")
    return int(count > 0)


if __name__ == "__main__":
    raise SystemExit(main())
