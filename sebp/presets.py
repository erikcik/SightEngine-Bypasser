"""
presets.py - load YAML measurement presets and map them onto the argument
namespace consumed by ``image_postprocess.process_image``.

A preset is a readable YAML description of one pipeline configuration. Each
preset makes the Gaussian-noise standard deviation explicit via ``noise_sigma``
(a fraction of 255), because the fragility sweep in bench/ steps over it. The
per-cue ablation (bench/ablate.py) shows noise is also the strongest single cue
on the SDXL detector, while camera/JPEG is the strongest on UniversalFakeDetect.
The remaining stages mirror the flags exposed by
``image_postprocess.processor.build_argparser``.

Presets are *measurement points*, not "recommended attack strengths": each names
the exact configuration at which a number in results/ was recorded.
"""

from __future__ import annotations

import os
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, Optional

import yaml


# configs/ lives at the repository root, next to the sebp/ package.
PRESET_DIR = Path(
    os.environ.get("SEBP_CONFIG_DIR", Path(__file__).resolve().parent.parent / "configs")
)

BUILTIN_PRESETS = ("light", "standard", "aggressive")


def resolve_preset_path(name_or_path: str) -> Path:
    """Resolve a preset name (e.g. ``standard``) or a filesystem path to a YAML file."""
    p = Path(name_or_path)
    if p.suffix in (".yaml", ".yml") and p.exists():
        return p
    candidate = PRESET_DIR / f"{name_or_path}.yaml"
    if candidate.exists():
        return candidate
    raise FileNotFoundError(
        f"Could not resolve preset '{name_or_path}'. Looked for a YAML file at "
        f"'{p}' and '{candidate}'. Available built-ins: {', '.join(list_presets())}."
    )


def list_presets() -> list[str]:
    """Names of the YAML presets found in PRESET_DIR."""
    if not PRESET_DIR.exists():
        return list(BUILTIN_PRESETS)
    return sorted(f.stem for f in PRESET_DIR.glob("*.yaml"))


def load_preset(name_or_path: str) -> Dict[str, Any]:
    """Load a preset YAML into a dict."""
    path = resolve_preset_path(name_or_path)
    with open(path, "r") as f:
        data = yaml.safe_load(f) or {}
    data.setdefault("name", path.stem)
    data["_source_path"] = str(path)
    return data


def _stage(preset: Dict[str, Any], key: str) -> Dict[str, Any]:
    stages = preset.get("stages", {}) or {}
    return stages.get(key, {}) or {}


def apply_preset_to_args(args: SimpleNamespace, preset: Dict[str, Any]) -> SimpleNamespace:
    """
    Overlay a loaded preset dict onto an argparse-style namespace that already
    holds the defaults from ``build_argparser``. Only keys present in the preset
    are written; anything omitted keeps its default. Returns ``args`` for chaining.
    """
    # The swept variable: Gaussian sensor noise sigma (fraction of 255).
    if "noise_sigma" in preset:
        args.noise_std = float(preset["noise_sigma"])
    if "seed" in preset:
        args.seed = preset["seed"]

    refs = preset.get("references", {}) or {}
    if "fft_ref" in refs:
        args.fft_ref = refs["fft_ref"]

    noise = _stage(preset, "noise")
    if "enabled" in noise:
        args.noise = bool(noise["enabled"])

    clahe = _stage(preset, "clahe")
    if "enabled" in clahe:
        args.clahe = bool(clahe["enabled"])
    if "clip" in clahe:
        args.clahe_clip = float(clahe["clip"])
    if "tile" in clahe:
        args.tile = int(clahe["tile"])

    fft = _stage(preset, "fft")
    if "enabled" in fft:
        args.fft = bool(fft["enabled"])
    if "mode" in fft:
        args.fft_mode = str(fft["mode"])
    if "alpha" in fft:
        args.fft_alpha = float(fft["alpha"])
    if "cutoff" in fft:
        args.cutoff = float(fft["cutoff"])
    if "strength" in fft:
        args.fstrength = float(fft["strength"])
    if "randomness" in fft:
        args.randomness = float(fft["randomness"])
    if "phase_perturb" in fft:
        args.phase_perturb = float(fft["phase_perturb"])
    if "radial_smooth" in fft:
        args.radial_smooth = int(fft["radial_smooth"])

    perturb = _stage(preset, "perturb")
    if "enabled" in perturb:
        args.perturb = bool(perturb["enabled"])
    if "magnitude" in perturb:
        args.perturb_magnitude = float(perturb["magnitude"])

    glcm = _stage(preset, "glcm")
    if "enabled" in glcm:
        args.glcm = bool(glcm["enabled"])
    if "distances" in glcm:
        args.glcm_distances = list(glcm["distances"])
    if "angles" in glcm:
        args.glcm_angles = list(glcm["angles"])
    if "levels" in glcm:
        args.glcm_levels = int(glcm["levels"])
    if "strength" in glcm:
        args.glcm_strength = float(glcm["strength"])

    lbp = _stage(preset, "lbp")
    if "enabled" in lbp:
        args.lbp = bool(lbp["enabled"])
    if "radius" in lbp:
        args.lbp_radius = int(lbp["radius"])
    if "n_points" in lbp:
        args.lbp_n_points = int(lbp["n_points"])
    if "method" in lbp:
        args.lbp_method = str(lbp["method"])
    if "strength" in lbp:
        args.lbp_strength = float(lbp["strength"])

    cam = _stage(preset, "camera")
    if "enabled" in cam:
        args.sim_camera = bool(cam["enabled"])
    if "bayer" in cam:
        # process_image computes bayer = (not args.no_no_bayer); invert here so
        # the readable preset key `bayer: true` actually enables the Bayer step.
        args.no_no_bayer = not bool(cam["bayer"])
    if "jpeg_cycles" in cam:
        args.jpeg_cycles = int(cam["jpeg_cycles"])
    if "jpeg_qmin" in cam:
        args.jpeg_qmin = int(cam["jpeg_qmin"])
    if "jpeg_qmax" in cam:
        args.jpeg_qmax = int(cam["jpeg_qmax"])
    if "vignette_strength" in cam:
        args.vignette_strength = float(cam["vignette_strength"])
    if "chroma_strength" in cam:
        args.chroma_strength = float(cam["chroma_strength"])
    if "iso_scale" in cam:
        args.iso_scale = float(cam["iso_scale"])
    if "read_noise" in cam:
        args.read_noise = float(cam["read_noise"])
    if "hot_pixel_prob" in cam:
        args.hot_pixel_prob = float(cam["hot_pixel_prob"])
    if "banding_strength" in cam:
        args.banding_strength = float(cam["banding_strength"])
    if "motion_blur_kernel" in cam:
        args.motion_blur_kernel = int(cam["motion_blur_kernel"])

    ns = _stage(preset, "non_semantic")
    if "enabled" in ns:
        args.non_semantic = bool(ns["enabled"])
    if "iterations" in ns:
        args.ns_iterations = int(ns["iterations"])
    if "learning_rate" in ns:
        args.ns_learning_rate = float(ns["learning_rate"])
    if "t_lpips" in ns:
        args.ns_t_lpips = float(ns["t_lpips"])
    if "t_l2" in ns:
        args.ns_t_l2 = float(ns["t_l2"])
    if "c_lpips" in ns:
        args.ns_c_lpips = float(ns["c_lpips"])
    if "c_l2" in ns:
        args.ns_c_l2 = float(ns["c_l2"])
    if "grad_clip" in ns:
        args.ns_grad_clip = float(ns["grad_clip"])

    awb = _stage(preset, "awb")
    if "enabled" in awb:
        args.awb = bool(awb["enabled"])
    if "ref" in awb:
        args.ref = awb["ref"]

    blend = _stage(preset, "blend")
    if "enabled" in blend:
        args.blend = bool(blend["enabled"])
    if "tolerance" in blend:
        args.blend_tolerance = float(blend["tolerance"])
    if "min_region" in blend:
        args.blend_min_region = int(blend["min_region"])
    if "max_samples" in blend:
        args.blend_max_samples = int(blend["max_samples"])
    if "n_jobs" in blend:
        args.blend_n_jobs = blend["n_jobs"]

    lut = _stage(preset, "lut")
    if lut.get("enabled"):
        args.lut = lut.get("file")
    if "strength" in lut:
        args.lut_strength = float(lut["strength"])

    return args


def resolved_config(args: SimpleNamespace) -> Dict[str, Any]:
    """
    A JSON-serialisable snapshot of the effective pipeline configuration, for
    provenance in result files and ``--print-config``. Excludes the input/output
    path fields (which process_image ignores on the namespace).
    """
    d = {k: v for k, v in vars(args).items() if k not in ("input", "output")}
    # Record the effective bayer flag in human terms alongside the raw value.
    d["_bayer_enabled"] = (not getattr(args, "no_no_bayer", True))
    return d
