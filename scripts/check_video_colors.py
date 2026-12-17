"""Audit literal colours in video sources without loading media."""
import colorsys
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
        for line, kind, color in findings(path.read_text()):
            print(f"{path.relative_to(ROOT)}:{line} {kind} {color}")
            count += 1
    print(f"{len(paths)} files, {count} findings")
    return int(count > 0)


if __name__ == "__main__":
    raise SystemExit(main())
