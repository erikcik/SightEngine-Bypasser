"""
sebp CLI - apply a measurement preset to an image.

    python -m sebp INPUT OUTPUT --preset standard
    python -m sebp INPUT OUTPUT --config configs/aggressive.yaml --print-config
    python -m sebp INPUT OUTPUT --noise-sigma 0.03 --seed 1
    python -m sebp --list-presets

This is the preset-driven front door. The full set of ~40 low-level flags
remains available on the underlying engine:

    python -m sebp.image_postprocess.processor INPUT OUTPUT --fft --noise --sim-camera ...
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import (
    __version__,
    list_presets,
    load_preset,
    process_image,
    resolve_args,
    resolved_config,
)


def _provenance(preset_dict, cfg):
    return {
        "preset": preset_dict.get("name"),
        "source": preset_dict.get("_source_path"),
        "config": cfg,
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="sebp",
        description=(
            "Apply a perturbation preset to an image. Front-end over "
            "image_postprocess for the detector-robustness benchmark."
        ),
    )
    p.add_argument("input", nargs="?", help="input image path")
    p.add_argument("output", nargs="?", help="output image path")
    p.add_argument("--preset", default="standard",
                   help="preset name resolved under configs/ (default: standard)")
    p.add_argument("--config", default=None,
                   help="path to a preset YAML (overrides --preset)")
    p.add_argument("--fft-ref", default=None,
                   help="optional real-photo reference for FFT / GLCM / LBP matching")
    p.add_argument("--seed", type=int, default=None, help="override the preset seed")
    p.add_argument("--noise-sigma", type=float, default=None,
                   help="override Gaussian noise sigma (fraction of 255) and enable the noise stage")
    p.add_argument("--print-config", action="store_true",
                   help="print the resolved config as JSON and write <output>.sebp.json")
    p.add_argument("--list-presets", action="store_true", help="list available presets and exit")
    p.add_argument("--version", action="version", version=f"sebp {__version__}")
    ns = p.parse_args(argv)

    if ns.list_presets:
        for name in list_presets():
            try:
                desc = (load_preset(name).get("description") or "").strip()
                first = desc.splitlines()[0] if desc else ""
            except Exception:
                first = ""
            print(f"{name:12} {first}")
        return 0

    if not ns.input or not ns.output:
        p.error("input and output are required (unless --list-presets)")
    if not Path(ns.input).exists():
        p.error(f"input not found: {ns.input}")

    args, preset_dict = resolve_args(
        preset=ns.preset,
        config=ns.config,
        fft_ref=ns.fft_ref,
        seed=ns.seed,
        noise_sigma=ns.noise_sigma,
    )
    cfg = resolved_config(args)

    if ns.print_config:
        print(json.dumps(_provenance(preset_dict, cfg), indent=2, default=str))

    process_image(ns.input, ns.output, args)
    print(
        f"Saved: {ns.output}  "
        f"(preset={preset_dict.get('name')}, noise_sigma={args.noise_std}, seed={args.seed})"
    )

    if ns.print_config:
        sidecar = Path(str(ns.output) + ".sebp.json")
        sidecar.write_text(json.dumps(_provenance(preset_dict, cfg), indent=2, default=str))
        print(f"Wrote provenance: {sidecar}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
