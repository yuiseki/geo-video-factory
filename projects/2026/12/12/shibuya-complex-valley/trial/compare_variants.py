"""Render the tinted valley at the same camera for each DEM x exaggeration, and tile them into out/compare/sheet.jpg.

    python projects/2026/12/12/shibuya-complex-valley/trial/compare_variants.py

Run it from the repository root, under the host's resource limits. Buildings are hidden and the tint is on.
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RENDER = ROOT / "packages" / "renderer" / "dist" / "src" / "render.js"
DEMS = ["gsi", "gsi5a"]
EXAGGERATIONS = [1, 3, 5]

base = json.loads((HERE / "shots" / "valley-tint.json").read_text(encoding="utf-8"))
camera = base["shots"][0]["to"]
out_root = HERE / "out" / "compare"
(out_root / "shots").mkdir(parents=True, exist_ok=True)
tiles = []
for dem in DEMS:
    for ex in EXAGGERATIONS:
        name = f"{dem}-x{ex}"
        spec = dict(base, dem=dem, exaggeration=ex, credits=[])
        spec.pop("plateauBuildings")
        spec["colorRelief"] = dict(base["colorRelief"], opacity=1)
        spec["shots"] = [{"duration": 1, "from": camera, "to": camera, "overlays": []}]
        path = out_root / "shots" / f"{name}.json"
        path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        code = subprocess.call(["node", str(RENDER), str(path), "--project", str(HERE),
                                "--out", str(out_root / name), "--stills", "1", "--no-voice"], cwd=ROOT)
        if code:
            sys.exit(f"render failed: {name}")
        tiles.append((name, out_root / name / "frames" / "00000.jpg"))

w, h = 960, 540
sheet = Image.new("RGB", (w * len(EXAGGERATIONS), h * len(DEMS)), "black")
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 40)
for i, (name, frame) in enumerate(tiles):
    img = Image.open(frame).convert("RGB").resize((w, h), Image.LANCZOS)
    draw = ImageDraw.Draw(img)
    dem, ex = name.split("-x")
    label = f"{'10 m' if dem == 'gsi' else '5 m'} DEM, {ex} 倍"
    draw.rectangle((0, 0, 420, 64), fill="black")
    draw.text((16, 6), label, font=font, fill="white")
    sheet.paste(img, ((i % len(EXAGGERATIONS)) * w, (i // len(EXAGGERATIONS)) * h))
sheet.save(out_root / "sheet.jpg", quality=90)
print(out_root / "sheet.jpg")
