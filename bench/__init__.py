"""
bench - a detector-agnostic robustness harness.

Point it at *your* AI-image detector, sweep the perturbation strength, and read
back a fragility curve (mean reported AI-probability and flip rate versus
Gaussian-noise sigma). Sigma is the swept variable, and on the primary measured
detector (Organika/sdxl-detector, post-fix) Gaussian noise is also the strongest
single cue (noise-only 5/11, FFT-only 1/11), while on UniversalFakeDetect
camera/JPEG is; attribute a drop per cue with ``python -m bench.ablate``. Nothing
here is specific to any one detector or vendor; the open detectors and a
SightEngine API adapter are wired up under eval/detectors/.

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
