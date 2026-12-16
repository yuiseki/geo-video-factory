"""Build Tokyo Skytree as a glb.

    python -m landmarks.tokyo_skytree.build <out.glb> [--envelope]

Parts, named so a renderer can colour or drop them: steel (the lattice, the gain tower), core (心柱), decks (天望デッキ
and 天望回廊), gain_solids (the antenna stages and the machine room). --envelope adds the closed outer surface, a
simpler stand-in for shadows. The model is z-up in metres with the origin at the centre of the foot (glTF y-up).
"""
import sys
from pathlib import Path

from . import gltf, lattice, mesh, shell

STEEL = (0.86, 0.89, 0.92, 1.0)       # Skytree's pale blue-white (藍白)
CORE = (0.62, 0.62, 0.60, 1.0)
GLASS = (0.42, 0.50, 0.58, 1.0)
CREDIT = ("Tokyo Skytree model built by geo-video-factory from published dimensions (sources in "
          "packages/pipeline/landmarks/tokyo_skytree/research/sources.md); widths measured on "
          "'Tokyo Skytree Silhouette.svg' (Wikimedia Commons, Tokyoship, public domain)")


def parts(envelope: bool = False):
    ms = lattice.members()
    steel = mesh.merge(mesh.tube(m.a, m.b, m.diameter, 8) for m in ms if m.kind != "core")
    core = mesh.merge(mesh.tube(m.a, m.b, m.diameter, 32) for m in ms if m.kind == "core")
    decks = mesh.merge(shell.band(lo, hi) for lo, hi in lattice.DECKS)
    gain = mesh.merge(shell.band(lo, hi) for lo, hi in shell.gain_solid_bands())
    out = [("steel", *steel, STEEL), ("core", *core, CORE), ("decks", *decks, GLASS), ("gain_solids", *gain, STEEL)]
    if envelope:
        out.append(("envelope", *shell.envelope(), STEEL))
    return out


def main(argv):
    out = Path(argv[0])
    blob = gltf.to_glb(parts("--envelope" in argv[1:]), extras={"credit": CREDIT, "height_m": shell.HEIGHT})
    out.write_bytes(blob)
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main(sys.argv[1:])
