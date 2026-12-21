"""
harness.py - apply the perturbation suite at a grid of strengths and record what
a detector reports, yielding a fragility curve.

No numbers are hard-coded here. Everything returned is computed from the
detector you pass in.
"""

from __future__ import annotations

import json
import os
import statistics
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import sebp

from .detectors import normalize_detector


@dataclass
class SweepResult:
    detector: str
    preset: str
    threshold: float
    sigmas: List[float]
    seed: int
    samples: List[Dict[str, Any]] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "detector": self.detector,
            "preset": self.preset,
            "threshold": self.threshold,
            "sigmas": self.sigmas,
            "seed": self.seed,
            "samples": self.samples,
            "fragility_curve": fragility_curve(self),
            "meta": self.meta,
        }


def process_variant(
    image_path: str,
    preset: str = "standard",
    noise_sigma: Optional[float] = None,
    seed: int = 1,
    out_path: Optional[str] = None,
    no_noise: bool = False,
) -> str:
    """
    Apply a preset (with an optional noise_sigma override) to one image and
    return the path to the processed output. If out_path is None a temp JPEG is
    created and the caller is responsible for cleanup.

    ``no_noise=True`` disables the additive Gaussian-noise stage [B] entirely
    (``args.noise = False``) regardless of any ``noise_sigma`` override. This
    isolates the rest of the pipeline (FFT/spectral reshaping, camera sim, JPEG)
    so the per-cue question "is the Gaussian noise term the driver?" can be
    measured directly, matching the ``full_no_noise`` ablation config.
    """
    args, _ = sebp.resolve_args(preset=preset, seed=seed, noise_sigma=noise_sigma)
    if no_noise:
        args.noise = False
        args.noise_std = 0.0
    if out_path is None:
        fd, out_path = tempfile.mkstemp(suffix=".jpg", prefix="sebp_bench_")
        os.close(fd)
    sebp.process_image(image_path, out_path, args)
    return out_path


def _score(detector, path: str) -> Optional[float]:
    try:
        r = detector.score(path)
        return float(r["ai_probability"])
    except Exception as e:  # keep the sweep going; record the failure
        print(f"  ! detector error on {os.path.basename(path)}: {e}")
        return None


def run_sweep(
    detector: Any,
    images: Sequence[str],
    sigmas: Sequence[float],
    preset: str = "standard",
    seed: int = 1,
    threshold: float = 0.5,
    include_baseline: bool = True,
    keep_outputs: bool = False,
    out_dir: Optional[str] = None,
    progress: bool = True,
    no_noise: bool = False,
) -> SweepResult:
    """
    For each image, score the unmodified file (baseline) and then the file
    processed at each sigma using ``preset``. ``sigma = 0`` is treated as the
    preset default; pass it explicitly to measure the preset "as is".

    With ``no_noise=True`` the Gaussian-noise stage is disabled for every point
    (the swept sigma becomes a label only), which measures the preset's
    non-noise cues (FFT/camera/JPEG) in isolation.

    Returns a SweepResult. Each sample records the baseline probability and the
    per-sigma probabilities so the fragility curve can be recomputed later.
    """
    detector = normalize_detector(detector)
    result = SweepResult(
        detector=getattr(detector, "name", "detector"),
        preset=preset,
        threshold=threshold,
        sigmas=[float(s) for s in sigmas],
        seed=seed,
        meta={
            "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "sebp_version": sebp.__version__,
            "n_images": len(images),
            "noise_stage": "disabled" if no_noise else "enabled",
        },
    )
    keep_dir = Path(out_dir) / "processed" if (keep_outputs and out_dir) else None
    if keep_dir:
        keep_dir.mkdir(parents=True, exist_ok=True)

    for idx, img in enumerate(images):
        if progress:
            print(f"[{idx + 1}/{len(images)}] {img}")
        sample: Dict[str, Any] = {"image": img, "baseline": None, "scores": {}}

        if include_baseline:
            sample["baseline"] = _score(detector, img)

        for sigma in result.sigmas:
            stem = Path(img).stem
            out_path = (
                str(keep_dir / f"{stem}_sigma{sigma}.jpg") if keep_dir else None
            )
            processed = process_variant(
                img, preset=preset, noise_sigma=sigma, seed=seed,
                out_path=out_path, no_noise=no_noise,
            )
            sample["scores"][str(sigma)] = _score(detector, processed)
            if not keep_dir and processed and os.path.exists(processed):
                os.remove(processed)

        result.samples.append(sample)

    return result


def _mean(values: List[float]) -> Optional[float]:
    vals = [v for v in values if v is not None]
    return statistics.fmean(vals) if vals else None


def fragility_curve(sweep: SweepResult) -> Dict[str, Any]:
    """
    Aggregate a SweepResult into a curve. For each sigma: number of scored
    samples, mean and median reported AI-probability, and the fraction of
    samples whose baseline was >= threshold but dropped below it after
    processing (i.e. detector verdict flipped from "AI" to "not AI").
    """
    baselines = [s["baseline"] for s in sweep.samples]
    curve = {
        "baseline": {
            "n": len([b for b in baselines if b is not None]),
            "mean_ai_probability": _mean(baselines),
            "frac_flagged_ai": (
                _mean([1.0 if (b is not None and b >= sweep.threshold) else 0.0
                       for b in baselines if b is not None])
            ),
        },
        "by_sigma": [],
    }
    for sigma in sweep.sigmas:
        key = str(sigma)
        scores = [s["scores"].get(key) for s in sweep.samples]
        flips = []
        for s in sweep.samples:
            b = s["baseline"]
            p = s["scores"].get(key)
            if b is None or p is None:
                continue
            if b >= sweep.threshold:
                flips.append(1.0 if p < sweep.threshold else 0.0)
        curve["by_sigma"].append({
            "sigma": sigma,
            "n": len([p for p in scores if p is not None]),
            "mean_ai_probability": _mean(scores),
            "median_ai_probability": (
                statistics.median([p for p in scores if p is not None])
                if any(p is not None for p in scores) else None
            ),
            "frac_flipped_from_ai": (_mean(flips) if flips else None),
            "n_flip_eligible": len(flips),
        })
    return curve


def save_results(sweep: SweepResult, path: str) -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(sweep.to_dict(), f, indent=2, default=str)
    return path


def plot_curve(sweep: SweepResult, path: str) -> Optional[str]:
    """
    Plot mean reported AI-probability versus sigma (with the baseline as a
    reference line). Requires matplotlib (the ``bench`` extra). Returns the path
    or None if matplotlib is unavailable.
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skipping plot (pip install 'sebp[bench]').")
        return None

    curve = fragility_curve(sweep)
    xs = [row["sigma"] for row in curve["by_sigma"]]
    ys = [row["mean_ai_probability"] for row in curve["by_sigma"]]
    base = curve["baseline"]["mean_ai_probability"]

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(xs, ys, marker="o", label="processed")
    if base is not None:
        ax.axhline(base, linestyle="--", label=f"baseline ({base:.2f})")
    ax.axhline(sweep.threshold, color="grey", linewidth=0.8, label=f"threshold ({sweep.threshold})")
    ax.set_xlabel("Gaussian noise sigma (fraction of 255)")
    ax.set_ylabel("mean reported AI-probability")
    ax.set_title(f"{sweep.detector} fragility - preset '{sweep.preset}'")
    ax.set_ylim(0, 1)
    ax.legend()
    fig.tight_layout()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path
