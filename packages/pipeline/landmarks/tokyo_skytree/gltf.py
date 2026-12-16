"""Write meshes as a binary glTF (.glb) with no third-party library: one mesh and one plain material per part.

The model is built z-up (x east, y north); glTF is y-up, so a point (x, y, z) is written as (x, z, -y).
"""
import json
import struct

import numpy as np


def _pad(b: bytes, fill: bytes) -> bytes:
    return b + fill * ((4 - len(b) % 4) % 4)


def to_glb(parts, extras=None) -> bytes:
    """parts: [(name, vertices (n, 3), triangles (k, 3), rgba)]."""
    buf = bytearray()
    doc = {"asset": {"version": "2.0", "generator": "geo-video-factory landmarks"},
           "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "materials": [],
           "accessors": [], "bufferViews": []}
    if extras:
        doc["asset"]["extras"] = extras
    for name, v, f, rgba in parts:
        p = np.column_stack([v[:, 0], v[:, 2], -v[:, 1]]).astype(np.float32)
        idx = np.asarray(f, dtype=np.uint32).reshape(-1)
        for data, target, acc in (
            (p.tobytes(), 34962, {"componentType": 5126, "count": len(p), "type": "VEC3",
                                  "min": [float(x) for x in p.min(0)], "max": [float(x) for x in p.max(0)]}),
            (idx.tobytes(), 34963, {"componentType": 5125, "count": len(idx), "type": "SCALAR"}),
        ):
            doc["bufferViews"].append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(data), "target": target})
            buf += _pad(data, b"\0")
            doc["accessors"].append({"bufferView": len(doc["bufferViews"]) - 1, **acc})
        doc["materials"].append({"name": name, "pbrMetallicRoughness": {
            "baseColorFactor": list(rgba), "metallicFactor": 0.0, "roughnessFactor": 0.8}})
        doc["meshes"].append({"name": name, "primitives": [{
            "attributes": {"POSITION": len(doc["accessors"]) - 2}, "indices": len(doc["accessors"]) - 1,
            "material": len(doc["materials"]) - 1}]})
        doc["nodes"].append({"name": name, "mesh": len(doc["meshes"]) - 1})
        doc["scenes"][0]["nodes"].append(len(doc["nodes"]) - 1)
    doc["buffers"] = [{"byteLength": len(buf)}]
    j = _pad(json.dumps(doc, ensure_ascii=False).encode(), b" ")
    b = bytes(buf)
    total = 12 + 8 + len(j) + 8 + len(b)
    return (struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<II", len(j), 0x4E4F534A) + j
            + struct.pack("<II", len(b), 0x004E4942) + b)
