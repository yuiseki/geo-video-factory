"""Audit literal colours in video sources without loading media."""
import colorsys
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = (
    "2026/12/16/roads-to-the-moon",
    "2026/12/12/shibuya-complex-valley",
    "2026/12/16/tokyo-flat-or-tall",
)
RENDERER = (
    "public/flyover.css", "src/overlay-position.ts", "src/page/overlays.ts",
    "src/page/overlay-widgets.ts", "src/page/overlay-charts.ts", "src/page/map-style.ts",
)
SKIP = {"out", "data", "node_modules", "__pycache__", "assets", ".cache"}
LITERAL = re.compile(
    r"(?:#|0x)([a-f\d]{6}(?:[a-f\d]{2})?|[a-f\d]{3,4})\b"
    r"|(?:rgba?\(|(?<!\w)[([]|array\()\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})(?=\s*[],)])",
    re.I,
)


def classify(rgb):
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    if rgb == (237, 230, 214):
        return "paper"
    if 32 - 1e-9 <= h * 360 <= 52 + 1e-9 and s >= .35 and v >= 102:
        return "mustard"
    # AGENTS.md gives examples, not bounds, for blue-black backgrounds.
    if 195 <= h * 360 < 240 and s >= .15 and v <= 110:
        return "navy"


def findings(source):
    for match in LITERAL.finditer(source):
        value = match[1]
        if value:
            if len(value) <= 4:
                value = "".join(c * 2 for c in value)
            rgb = tuple(bytes.fromhex(value[:6]))
        else:
            before = source[max(0, match.start() - 40):match.start()]
            if re.search(r"(?:\bin|\bpad:|\bEXAGGERATIONS =)\s*$", before):
                continue
            if re.match(r"\s*,\s*\d+\s*,", source[match.end():match.end() + 32]):
                continue
            rgb = tuple(map(int, match.groups()[1:]))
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
    yield from findings(source)


def is_source(path):
    if not path.parts or path.parts[0] not in {"body", "opening", "trial"}:
        return False
    if "thumb" in str(path).lower() or SKIP.intersection(path.parts):
        return False
    return path.suffix in {".py", ".js", ".mjs", ".ts", ".css", ".html", ".sh"} or (
        path.suffix == ".json" and "shots" in path.parts
    )


def sources():
    for project in PROJECTS:
        root = ROOT / "projects" / project
        if not root.is_dir():
            raise FileNotFoundError(root)
        for folder in ("body", "opening", "trial"):
            for parent, dirs, files in os.walk(root / folder):
                dirs[:] = sorted(d for d in dirs if d not in SKIP and "thumb" not in d.lower())
                for name in sorted(files):
                    path = Path(parent) / name
                    if is_source(path.relative_to(root)):
                        yield path
    for name in RENDERER:
        yield ROOT / "packages/renderer" / name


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
