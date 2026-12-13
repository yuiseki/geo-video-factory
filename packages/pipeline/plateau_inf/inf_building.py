"""python -m plateau_inf.inf_building <cams.json> <photos.json> --building=<gml_id> --origin=<lon,lat>
       [--layer=day] [--pose-id=<name>] [--texel=0.05] [--radius=300] [--masks=<dir>] [--namespace=public]

One building of PLATEAU Infinite from placed photos: its triangles and the scene around it from the PLATEAU++ tile
store, each photo's cut-out of it (plateau_inf.cutout) added to the store (plateau_inf.store) as an observation, the
layer's observations fused (building_fuse) and published with a textured model (building_model).

<cams.json> holds {key: camera} (eye, Rw, params, width, height, photo, optional distortion) in metres east, north and
up (ellipsoid) from --origin. <photos.json> holds {key: {license, license_url, taken, photo_ref}}: a photo that is
not CC0 or public domain is skipped and named in the report, never kept. --masks=<dir> holds <key>.png per photo,
bright where the building is (SAM's cut of it); a photo with a mask keeps only those pixels.
--pose-id names the poses, so a better pose of the same photo later becomes a new observation, not a clash.
Prints the report (observed, skipped with the reason, revision) as JSON.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from photos.photo_use import NotPaintable
from plateau_inf import building_fuse, building_model, cutout
from plateau_inf import store as st

MIN_SEEN = 0.005     # a photo that shows less of the building than this share of its frame adds nothing usable


def build(building, target, scene, cams, photo_meta, layer="day", pose_id="pose", texel=0.05, masks_dir=None,
          base=None):
    faces = cutout.building_faces(target, texel=texel)
    building.write_base({**(base or {}), "texel": texel,
                         "faces": [{"normal": f["normal"].tolist(), "triangles": [int(i) for i in f["triangles"]],
                                    "shape": list(f["mask"].shape)} for f in faces]})
    report = {"observed": [], "skipped": {}, "faces": [f["mask"].shape for f in faces]}
    for key, cam in sorted(cams.items()):
        meta = photo_meta.get(key)
        if meta is None:
            report["skipped"][key] = "no licence or time for this photo"
            continue
        if cutout.target_mask(cam, target, scene).mean() < MIN_SEEN:
            report["skipped"][key] = "does not see the building"
            continue
        mask = None
        if masks_dir is not None and (Path(masks_dir) / f"{key}.png").exists():
            mask = np.asarray(Image.open(Path(masks_dir) / f"{key}.png").convert("L")) > 127
        image = np.asarray(Image.open(cam["photo"]).convert("RGB"))
        res = cutout.cut(image, cam, faces, scene, building_mask=mask)
        if not res:
            report["skipped"][key] = "nothing left after the masks"
            continue
        record = {k: meta[k] for k in ("license", "license_url", "taken") if k in meta}
        record.update(layer=layer, pose=pose_id, camera={k: cam[k] for k in cam if k != "photo"}, key=key)
        try:
            building.add_observation(meta.get("photo_ref", key), record, cutout.observation_files(res))
        except NotPaintable as e:
            report["skipped"][key] = str(e)
            continue
        report["observed"].append(key)
    obs = [o for o in building.observations(layer) if o["pose"] == pose_id]
    if not obs:
        return report
    fused = building_fuse.fuse([building_fuse.read_observation(o["dir"]) for o in obs])
    files = building_fuse.face_files(fused)
    files.update(building_model.model_files(target, faces, fused))
    report["revision"] = building.publish(layer, [o["id"] for o in obs], {"top": 3, "pose": pose_id}, files)
    return report


def main(argv):  # pragma: no cover - reads PLATEAU++ and photos
    from plateau_pp.plateau_building import area_triangles, building_triangles
    from plateau_pp.plateau_pp import PLATEAU_PP_VERSION
    args = [a for a in argv if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)
    if len(args) != 2 or "building" not in opts or "origin" not in opts:
        sys.exit(__doc__)
    origin = tuple(float(v) for v in opts["origin"].split(","))
    gid = opts["building"]
    target = building_triangles([gid], origin)[gid]
    scene = area_triangles(origin, tuple(target.reshape(-1, 3)[:, :2].mean(0)), float(opts.get("radius", 300)))
    b = st.Store(namespace=opts.get("namespace", "public")).building(gid)
    report = build(b, target, scene, json.loads(Path(args[0]).read_text()), json.loads(Path(args[1]).read_text()),
                   layer=opts.get("layer", "day"), pose_id=opts.get("pose-id", "pose"),
                   texel=float(opts.get("texel", 0.05)), masks_dir=opts.get("masks"),
                   base={"plateau_pp": PLATEAU_PP_VERSION, "origin": list(origin),
                         "frame": "metres east, north, up (ellipsoid) from origin"})
    report["current"] = str(b.current(opts.get("layer", "day")))
    print(json.dumps({**report, "faces": len(report["faces"])}, ensure_ascii=False, indent=1))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
