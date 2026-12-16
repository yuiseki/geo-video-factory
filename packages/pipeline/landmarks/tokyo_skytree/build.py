"""Build Tokyo Skytree as a glb.

    python -m landmarks.tokyo_skytree.build <out.glb> [--rotation=<deg clockwise from the triangle's south side
                                                      running east-west>]

The parts are named so a renderer can colour or drop them: envelope (the closed outer surface, for shadows).
"""
import sys
from pathlib import Path

from . import gltf, shell

COLOUR = (0.80, 0.84, 0.88, 1.0)     # Skytree's pale blue-white (藍白)
CREDIT = ("Tokyo Skytree model built by geo-video-factory from published dimensions; widths measured on "
          "'Tokyo Skytree Silhouette.svg' (Wikimedia Commons, Tokyoship, public domain)")


def parts(rotation_deg: float = 0.0):
    v, f = shell.envelope(rotation_deg=rotation_deg)
    return [("envelope", v, f, COLOUR)]


def main(argv):
    out = Path(argv[0])
    rot = next((float(a.split("=", 1)[1]) for a in argv[1:] if a.startswith("--rotation=")), 0.0)
    out.write_bytes(gltf.to_glb(parts(rot), extras={"credit": CREDIT, "height_m": shell.HEIGHT}))
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main(sys.argv[1:])
