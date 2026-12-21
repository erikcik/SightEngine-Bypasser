"""
sebp - a perturbation benchmark toolkit for AI-image detectors.

This package layers a well-documented image-perturbation pipeline
(``image_postprocess``) and a thin preset/CLI front-end on top of it. It exists
to *measure how robust an AI-image detector is* to camera-like perturbations,
not to help disguise synthetic media. See README.md and DEFENSE.md.

Public API:
    process_image(path_in, path_out, args)   - the underlying pipeline
    build_argparser()                        - the full low-level flag parser
    resolve_args(...)                        - build a namespace from a preset
    load_preset / apply_preset_to_args       - preset handling
    resolved_config(args)                    - JSON-serialisable config snapshot
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Optional, Tuple, Dict, Any

from .image_postprocess.processor import process_image, build_argparser
from .presets import (
    load_preset,
    apply_preset_to_args,
    resolved_config,
    list_presets,
    resolve_preset_path,
    PRESET_DIR,
    BUILTIN_PRESETS,
)

__version__ = "0.1.0"

__all__ = [
    "process_image",
    "build_argparser",
    "default_args",
    "resolve_args",
    "load_preset",
    "apply_preset_to_args",
    "resolved_config",
    "list_presets",
    "resolve_preset_path",
    "PRESET_DIR",
    "BUILTIN_PRESETS",
    "__version__",
]


def default_args() -> SimpleNamespace:
    """A namespace pre-filled with every default from ``build_argparser``."""
    return build_argparser().parse_args(["__sebp_in__", "__sebp_out__"])


def resolve_args(
    preset: str = "standard",
    config: Optional[str] = None,
    fft_ref: Optional[str] = None,
    seed: Optional[int] = None,
    noise_sigma: Optional[float] = None,
) -> Tuple[SimpleNamespace, Dict[str, Any]]:
    """
    Build a process_image argument namespace from a preset, applying optional
    overrides. Returns (args, preset_dict).
    """
    args = default_args()
    preset_dict = load_preset(config or preset)
    apply_preset_to_args(args, preset_dict)
    if fft_ref is not None:
        args.fft_ref = fft_ref
    if seed is not None:
        args.seed = seed
    if noise_sigma is not None:
        args.noise_std = float(noise_sigma)
        args.noise = True
    return args, preset_dict
