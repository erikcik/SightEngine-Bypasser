"""
eval.make_controls - write three genuine real photographs as false-positive controls.

Source: scikit-image's bundled sample images (public-domain / CC real photos).
Chosen because they are real camera photographs, redistributable (so they can live
in a public results repo without leaking anyone's private photos), and need no
network. We do NOT fabricate "phone-like" reals: a synthetic image dressed as a
photo is not a false-positive control and would invalidate the measurement.

    python -m eval.make_controls              # writes data/controls/*.png + provenance

The controls are scored by a detector (see eval.score_controls) to produce each
run's ``controls_fp.json``; this module only materialises the pixels + provenance.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "data" / "controls"

# key -> (skimage.data attribute, human description/provenance)
ITEMS = {
    "astronaut": ("astronaut", "NASA photograph of astronaut Eileen Collins (public domain)"),
    "coffee": ("coffee", "photograph of a cup of coffee (scikit-image sample; CC0 by the photographer, Rachel Michetti)"),
    "chelsea": ("chelsea", "photograph of a cat (scikit-image sample; CC0 by the photographer, Stefan van der Walt)"),
}


def _rel(p: Path) -> str:
    """Repo-relative path when ``p`` is inside the repo, so no machine path is recorded."""
    try:
        return str(Path(p).resolve().relative_to(REPO))
    except ValueError:
        return str(p)


def make_controls(out_dir: Path = OUT) -> dict:
    from skimage import data
    from PIL import Image

    out_dir.mkdir(parents=True, exist_ok=True)
    prov = {}
    for key, (fn, desc) in ITEMS.items():
        arr = getattr(data, fn)()
        im = Image.fromarray(arr).convert("RGB")
        p = out_dir / f"control_real_{key}.png"
        im.save(p)
        prov[f"control_real_{key}"] = {
            "source": "scikit-image.data", "item": fn, "size": list(im.size),
            "label": "real", "provenance": desc, "path": _rel(p),
        }
    (out_dir / "controls_provenance.json").write_text(json.dumps(prov, indent=2))
    return prov


def control_paths(out_dir: Path = OUT) -> list[str]:
    return [str(out_dir / f"control_real_{k}.png") for k in ITEMS]


if __name__ == "__main__":
    prov = make_controls()
    for k, v in prov.items():
        print(k, v["size"], "-", v["provenance"])
