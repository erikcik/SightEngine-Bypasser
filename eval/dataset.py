"""
dataset.py - load an image dataset manifest.

Supported manifest formats:
  * .yaml / .yml : a list of paths, a list of {path, label}, or {images: [...]}
  * .json        : same shapes as YAML
  * .txt         : one image path per line; blank lines and '#' comments ignored

Returns a list of dicts: [{"path": str, "label": Optional[str]}, ...].
``label`` is optional ground truth (e.g. "ai" or "real") and is passed through
untouched for reporting.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import yaml


def _coerce(items: Any) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    if isinstance(items, dict) and "images" in items:
        items = items["images"]
    if not isinstance(items, list):
        raise ValueError("manifest must be a list of paths or {path,label} entries")
    for it in items:
        if isinstance(it, str):
            out.append({"path": it, "label": None})
        elif isinstance(it, dict) and "path" in it:
            out.append({"path": it["path"], "label": it.get("label")})
        else:
            raise ValueError(f"unrecognised manifest entry: {it!r}")
    return out


def load_manifest(path: str) -> List[Dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"manifest not found: {path}")
    suffix = p.suffix.lower()
    if suffix in (".yaml", ".yml"):
        data = yaml.safe_load(p.read_text()) or []
        return _coerce(data)
    if suffix == ".json":
        return _coerce(json.loads(p.read_text()))
    if suffix == ".txt":
        lines = [ln.strip() for ln in p.read_text().splitlines()]
        return _coerce([ln for ln in lines if ln and not ln.startswith("#")])
    raise ValueError(f"unsupported manifest extension: {suffix}")


def existing_paths(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filter to entries whose file exists, warning about the rest."""
    kept, missing = [], []
    for it in items:
        (kept if Path(it["path"]).exists() else missing).append(it)
    for it in missing:
        print(f"  ! skipping missing image: {it['path']}")
    return kept
