"""
bench - a detector-agnostic robustness harness.

Point it at *your* AI-image detector, sweep the perturbation strength, and read
back a fragility curve (mean reported AI-probability and flip rate versus
Gaussian-noise sigma). The sigma is swept, not dominant: on the primary
measured detector the spectral stage carries the collapse and noise is a partial
cue, so attribute a drop per cue with ``python -m bench.ablate``. Nothing here is
specific to any one vendor; SightEngine is only the worked example wired up
under eval/detectors/.

The harness never ships measured numbers. It produces them from whatever
detector you plug in.
"""

from .detectors import (
    Detector,
    CallableDetector,
    NullDetector,
    normalize_detector,
    load_detector,
)
from .harness import (
    process_variant,
    run_sweep,
    fragility_curve,
    save_results,
    plot_curve,
)

__all__ = [
    "Detector",
    "CallableDetector",
    "NullDetector",
    "normalize_detector",
    "load_detector",
    "process_variant",
    "run_sweep",
    "fragility_curve",
    "save_results",
    "plot_curve",
]
