#!/usr/bin/env python3
"""Channel Color Schema & Anti-AI-Mustard Linter for geo-video-factory.

Checks thumbnails, graphics, and source scripts to prevent AI-characteristic
mustard/amber yellow (HSV Hue 32-52 deg, S>=35%, V>=40%) from ever creeping
into channel visuals.

Usage:
  uv run --no-project --with numpy --with pillow python scripts/check_color_schema.py <path> [...]
  uv run --no-project --with numpy --with pillow python scripts/check_color_schema.py --max-mustard 1.5 <dir>
  uv run --no-project --with numpy --with pillow python scripts/check_color_schema.py --check-code <script.py>
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image

BANNED_HEX = {
    "#FACC15": "Tailwind yellow-400 (H=48° AI mustard)",
    "#EAB308": "Tailwind yellow-500 (H=45° AI mustard)",
    "#F59E0B": "Tailwind amber-500 (H=38° AI amber)",
    "#D97706": "Tailwind amber-600 (H=32° AI amber)",
    "#FBBF24": "Tailwind amber-400 (H=43° AI amber)",
    "#D9A441": "Muted gold/mustard (H=39° AI mustard)",
    "#CA8A04": "Tailwind yellow-600 (H=41° AI mustard)",
    "#FDE047": "Tailwind yellow-300 (H=50° muddy yellow)",
    "#EDE6D6": "Yellowed archival beige (H=42° S=10%; use Crisp Paper #F4F4F0)",
    "#0F172A": "Tailwind slate-900 (AI navy; use Eigengrau #16161D)",
    "#1E293B": "Tailwind slate-800 (AI navy; use Eigengrau #16161D)",
    "#111827": "Tailwind gray-900 (AI navy; use Eigengrau #16161D)",
    "#0A162C": "AI dark navy (use Eigengrau #16161D)",
    "#080D16": "AI dark navy (use Eigengrau #16161D)",
    "#0B0F17": "AI dark navy (use Eigengrau #16161D)",
    "#0B111A": "AI dark navy (use Eigengrau #16161D)",
    "#0E1628": "AI dark navy (use Eigengrau #16161D)",
    "#050A14": "AI dark navy (use Eigengrau #16161D)",
    "#182338": "AI slate navy (use Eigengrau #16161D)",
    "#14203A": "AI slate navy (use Eigengrau #16161D)",
}

OFFICIAL_PALETTE = {
    "EIGENGRAU": "#16161D",
    "CRISP_PAPER": "#F4F4F0",
    "PURE_WHITE": "#F5F7FA",
    "MUTED_INK": "#4A4A54",
    "SIGNAL_RED": "#D9141E",
    "INTELLECTUAL_BLUE": "#0055FF",
}


def rgb_to_hsv_vec(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    r, g, b = arr[:, 0], arr[:, 1], arr[:, 2]
    mx = np.max(arr, axis=1)
    mn = np.min(arr, axis=1)
    df = mx - mn
    h = np.zeros_like(mx)
    mask = df > 1e-6
    rm = mask & (mx == r)
    gm = mask & (mx == g)
    bm = mask & (mx == b)
    h[rm] = (60.0 * ((g[rm] - b[rm]) / df[rm]) + 360.0) % 360.0
    h[gm] = (60.0 * ((b[gm] - r[gm]) / df[gm]) + 120.0) % 360.0
    h[bm] = (60.0 * ((r[bm] - g[bm]) / df[bm]) + 240.0) % 360.0
    s = np.where(mx > 1e-6, df / np.where(mx > 1e-6, mx, 1.0), 0.0)
    return h, s, mx


def inspect_image(path: Path) -> dict[str, float]:
    im = Image.open(path).convert("RGB").resize((320, 180), Image.Resampling.BILINEAR)
    arr = np.asarray(im, dtype=np.float32).reshape(-1, 3) / 255.0
    h, s, v = rgb_to_hsv_vec(arr)

    ym = (h >= 25.0) & (h <= 70.0) & (s >= 0.30) & (v >= 0.30)
    # AI Mustard/Amber zone: Hue 32..52, S>=35%, V>=40%
    mustard = (h >= 32.0) & (h <= 52.0) & (s >= 0.35) & (v >= 0.40) & ~((s >= 0.92) & (v >= 0.95))
    pure_y = (h >= 54.0) & (h <= 64.0) & (s >= 0.80) & (v >= 0.88)
    pure_r = ((h <= 12.0) | (h >= 348.0)) & (s >= 0.80) & (v >= 0.75)

    med_h = float(np.median(h[ym])) if ym.sum() > 0 else 0.0
    return {
        "yellow_pct": float(ym.mean() * 100.0),
        "mustard_pct": float(mustard.mean() * 100.0),
        "pure_y_pct": float(pure_y.mean() * 100.0),
        "pure_r_pct": float(pure_r.mean() * 100.0),
        "med_h": med_h,
    }


def check_code_file(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    hits = []
    for hx, reason in BANNED_HEX.items():
        if re.search(re.escape(hx), text, flags=re.IGNORECASE):
            hits.append(f"{path}: banned HEX {hx} ({reason})")
    return hits


def main() -> int:
    ap = argparse.ArgumentParser(description="Check images/code against geo-video-factory Color Schema.")
    ap.add_argument("paths", nargs="+", type=Path, help="Image files, directories, or code files")
    ap.add_argument("--max-mustard", type=float, default=1.5, help="Max allowed AI mustard pixel %% (default 1.5)")
    ap.add_argument("--check-code", action="store_true", help="Scan text/code files for banned HEX codes")
    args = ap.parse_args()

    failed = False
    if args.check_code:
        files: list[Path] = []
        for p in args.paths:
            if p.is_dir():
                files.extend(q for q in sorted(p.rglob("*")) if q.suffix in {".py", ".html", ".css", ".js", ".mjs", ".json"})
            else:
                files.append(p)
        for f in files:
            hits = check_code_file(f)
            for h in hits:
                print("FAIL:", h)
                failed = True
        if not failed:
            print(f"PASS: {len(files)} code file(s) free of banned AI mustard HEX codes.")
        return 1 if failed else 0

    imgs: list[Path] = []
    for p in args.paths:
        if p.is_dir():
            imgs.extend(
                q for q in sorted(p.glob("*"))
                if q.suffix.lower() in {".jpg", ".jpeg", ".png"} and not q.name.startswith("_")
            )
        else:
            imgs.append(p)

    for img in imgs:
        m = inspect_image(img)
        ok = m["mustard_pct"] <= args.max_mustard
        status = "PASS" if ok else "FAIL"
        if not ok:
            failed = True
        print(
            f"{status} | {img.name:32s} | Must={m['mustard_pct']:5.2f}% (<= {args.max_mustard:.1f}%) "
            f"| PureY={m['pure_y_pct']:5.2f}% | PureR={m['pure_r_pct']:5.2f}% | MedH={m['med_h']:4.1f}°"
        )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
