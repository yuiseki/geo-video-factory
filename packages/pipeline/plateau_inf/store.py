"""PLATEAU Infinite's per-building cache: observations are only ever added, fused results are published by revision.

    <cache>/plateau-inf/v<PLATEAU_INF_VERSION>/<namespace>/
      buildings/<2 hex>/<building id>/
        base.json                    which PLATEAU++ building this is (version, tile, gml_id, faces)
        obs/<obs id>/                one photo's cut-out of this building: meta.json and its files
        layers/<layer>/<rev>/        one fused result (atlas.png, model.glb, report.json) and manifest.json
        layers/<layer>/current       a link to the revision in use

- An observation is one photo seen through one pose. Its id comes from the photo's ref and the pose's id, so adding
  the same again does nothing, and a better pose for the same photo is a new observation beside the old one.
- Only CC0 and public-domain photos are kept here (photos.photo_use): a photo that may only help to place the others
  leaves its pose, never its pixels.
- A revision's id comes from the observations it used and the fusion's parameters, so the same inputs give the same
  revision. Revisions are not deleted: they are the building's history (new photos, seasons, night), and current
  can be pointed back.
- Every directory is written beside its place and renamed into it, so a write that fails leaves nothing behind.

The namespace keeps sets apart that must not mix (a private set of photos that may never be published).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import tempfile
import time
from pathlib import Path
from typing import Iterable, Iterator

import shared_cache
from photos.photo_licences import is_cc0_or_public_domain
from photos.photo_use import NotPaintable, is_registration_ref

PLATEAU_INF_VERSION = "0.1.0"   # raise when a change alters what is stored: the cache lives under it
_NAME = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
_SAFE = re.compile(r"[^A-Za-z0-9._-]")
_NEEDED = ("layer", "pose", "taken")


def _plain(kind: str, name: str) -> str:
    if not isinstance(name, str) or not _NAME.match(name):
        raise ValueError(f"{kind} must be lower-case letters, digits, '-' or '_': {name!r}")
    return name


def _digest(*parts) -> str:
    return hashlib.sha1(json.dumps(parts, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def _write(path: Path, value) -> None:
    if isinstance(value, (bytes, bytearray)):
        path.write_bytes(value)
    elif isinstance(value, Path):
        shutil.copyfile(value, path)
    elif isinstance(value, (dict, list)):
        path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    else:                                   # a PIL image, or anything with save(path)
        value.save(path)


def _publish_dir(final: Path, files: dict) -> None:
    """Write files into a fresh directory beside final and rename it into place."""
    final.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".tmp-", dir=final.parent))
    try:
        for name, value in files.items():
            if "/" in name or name.startswith("."):
                raise ValueError(f"file names are plain: {name!r}")
            _write(tmp / name, value)
        os.rename(tmp, final)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


class Store:
    def __init__(self, root: Path | None = None, namespace: str = "public"):
        base = Path(root) if root else shared_cache.cache_root() / "plateau-inf" / f"v{PLATEAU_INF_VERSION}"
        self.root = base / _plain("namespace", namespace)

    def building(self, building_id: str) -> "Building":
        return Building(self, building_id)

    def buildings(self) -> Iterator[str]:
        """The ids of the buildings that have a base.json, sorted."""
        found = []
        for base in (self.root / "buildings").glob("*/*/base.json"):
            found.append(json.loads(base.read_text(encoding="utf-8"))["building_id"])
        yield from sorted(found)


class Building:
    def __init__(self, store: Store, building_id: str):
        self.id = building_id
        safe = _SAFE.sub("_", building_id)
        if safe != building_id or len(safe) > 100:
            safe = f"{safe[:80]}-{hashlib.sha1(building_id.encode()).hexdigest()[:8]}"
        self.dir = store.root / "buildings" / hashlib.sha1(building_id.encode()).hexdigest()[:2] / safe

    # base -------------------------------------------------------------------------------------------------------
    def write_base(self, meta: dict) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        tmp = self.dir / ".base.json.tmp"
        _write(tmp, {**meta, "building_id": self.id})
        os.replace(tmp, self.dir / "base.json")

    def base(self) -> dict | None:
        p = self.dir / "base.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

    # observations -----------------------------------------------------------------------------------------------
    def add_observation(self, photo_ref: str, meta: dict, files: dict) -> str:
        """Keep one photo's cut-out of this building; returns its id. Refuses a photo that may not be painted."""
        if is_registration_ref(photo_ref) or meta.get("use") == "registration":
            raise NotPaintable(f"{photo_ref} only helps to place the others; keep its pose, not its pixels")
        if not is_cc0_or_public_domain(meta.get("license", ""), meta.get("license_url", "")):
            raise NotPaintable(f"{photo_ref} is {meta.get('license')!r}, only CC0 and public domain are kept")
        for key in _NEEDED:
            if not meta.get(key):
                raise ValueError(f"an observation's meta needs {key!r}")
        _plain("layer", meta["layer"])
        oid = _digest(photo_ref, meta["pose"])
        final = self.dir / "obs" / oid
        if final.exists():
            return oid
        record = {**meta, "id": oid, "photo_ref": photo_ref, "files": sorted(files), "added": time.time()}
        _publish_dir(final, {**files, "meta.json": record})
        return oid

    def observations(self, layer: str | None = None) -> list[dict]:
        out = []
        for meta in sorted((self.dir / "obs").glob("*/meta.json")):
            m = json.loads(meta.read_text(encoding="utf-8"))
            if layer is None or m["layer"] == layer:
                out.append({**m, "dir": meta.parent})
        return sorted(out, key=lambda m: (m["added"], m["id"]))

    def layers_observed(self) -> set[str]:
        return {o["layer"] for o in self.observations()}

    # revisions --------------------------------------------------------------------------------------------------
    def publish(self, layer: str, observation_ids: Iterable[str], params: dict, files: dict) -> str:
        """Keep a fused result as a revision of the layer and make it current; returns the revision's id."""
        _plain("layer", layer)
        ids = sorted(set(observation_ids))
        known = {o["id"] for o in self.observations()}
        missing = [i for i in ids if i not in known]
        if missing:
            raise KeyError(f"no such observations: {missing}")
        rev = _digest(PLATEAU_INF_VERSION, layer, ids, params)
        final = self.dir / "layers" / layer / rev
        if not final.exists():
            manifest = {"rev": rev, "layer": layer, "observations": ids, "params": params,
                        "files": sorted(files), "published": time.time()}
            _publish_dir(final, {**files, "manifest.json": manifest})
        self.set_current(layer, rev)
        return rev

    def revisions(self, layer: str) -> list[dict]:
        """The layer's revisions, oldest first (their manifests)."""
        found = [json.loads(p.read_text(encoding="utf-8"))
                 for p in (self.dir / "layers" / _plain("layer", layer)).glob("*/manifest.json")
                 if not p.parent.is_symlink() and not p.parent.name.startswith(".")]
        return sorted(found, key=lambda m: (m["published"], m["rev"]))

    def set_current(self, layer: str, rev: str) -> None:
        d = self.dir / "layers" / _plain("layer", layer)
        if not (d / rev / "manifest.json").exists():
            raise KeyError(f"{layer} has no revision {rev}")
        tmp = d / f".current-{os.getpid()}"
        if tmp.is_symlink() or tmp.exists():
            tmp.unlink()
        os.symlink(rev, tmp)
        os.replace(tmp, d / "current")

    def current(self, layer: str) -> Path | None:
        link = self.dir / "layers" / _plain("layer", layer) / "current"
        return (link.parent / os.readlink(link)) if link.is_symlink() else None
