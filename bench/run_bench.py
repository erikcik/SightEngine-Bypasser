"""
bench.run_bench - command-line fragility sweep.

    # Wiring test with the offline placeholder detector (measures nothing):
    python -m bench.run_bench --images img1.png img2.png --detector null --out /tmp/run

    # Real sweep against SightEngine (needs SIGHTENGINE_API_USER / _SECRET):
    python -m bench.run_bench --manifest eval/manifest.example.yaml \
        --detector sightengine --preset standard \
        --sigmas 0.0,0.008,0.02,0.035,0.05 --out results/sightengine-genai --plot

Writes <out>/results.json (per-image scores + aggregated fragility curve) and,
with --plot, <out>/fragility.png.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from bench import fragility_curve, load_detector, plot_curve, run_sweep, save_results
from eval.dataset import existing_paths, load_manifest


def parse_sigmas(s: str):
    return [float(x) for x in s.split(",") if x.strip() != ""]


def _print_summary(sweep):
    curve = fragility_curve(sweep)
    base = curve["baseline"]
    print("\n=== fragility curve ===")
    print(f"detector: {sweep.detector}   preset: {sweep.preset}   threshold: {sweep.threshold}")
    bm = base["mean_ai_probability"]
    print(f"baseline: n={base['n']}  mean_ai_prob="
          f"{bm:.4f}" if bm is not None else "baseline: (no scores)")
    print(f"{'sigma':>8}  {'n':>4}  {'mean_ai_prob':>12}  {'frac_flipped':>12}")
    for row in curve["by_sigma"]:
        m = row["mean_ai_probability"]
        fl = row["frac_flipped_from_ai"]
        print(f"{row['sigma']:>8}  {row['n']:>4}  "
              f"{(f'{m:.4f}' if m is not None else 'n/a'):>12}  "
              f"{(f'{fl:.4f}' if fl is not None else 'n/a'):>12}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="bench.run_bench",
        description="Sweep perturbation strength and record a detector's fragility curve.",
    )
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--manifest", help="path to a dataset manifest")
    src.add_argument("--images", nargs="+", help="explicit image paths")
    ap.add_argument("--detector", default="null",
                    help="registry name (sightengine, null) or module:Class")
    ap.add_argument("--preset", default="standard")
    ap.add_argument("--sigmas", default="0.0,0.008,0.02,0.035,0.05",
                    help="comma-separated Gaussian noise sigmas (fraction of 255)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--threshold", type=float, default=0.5,
                    help="AI-probability threshold used for the flip metric")
    ap.add_argument("--limit", type=int, default=None, help="use at most N images")
    ap.add_argument("--out", default=None, help="output directory for results.json / plot")
    ap.add_argument("--keep-outputs", action="store_true",
                    help="keep the processed images under <out>/processed/")
    ap.add_argument("--plot", action="store_true", help="also write <out>/fragility.png")
    ap.add_argument("--no-baseline", action="store_true",
                    help="skip scoring the unmodified images")
    ap.add_argument("--no-noise", action="store_true",
                    help="disable the additive Gaussian-noise stage entirely "
                         "(the swept sigma becomes a label only); isolates the "
                         "FFT/camera/JPEG cues to test whether noise is the driver")
    ns = ap.parse_args(argv)

    if ns.manifest:
        items = existing_paths(load_manifest(ns.manifest))
        images = [it["path"] for it in items]
    else:
        images = [p for p in ns.images if Path(p).exists()]
    if ns.limit:
        images = images[: ns.limit]
    if not images:
        ap.error("no existing images to process")

    detector = load_detector(ns.detector)
    sweep = run_sweep(
        detector,
        images,
        parse_sigmas(ns.sigmas),
        preset=ns.preset,
        seed=ns.seed,
        threshold=ns.threshold,
        include_baseline=not ns.no_baseline,
        keep_outputs=ns.keep_outputs,
        out_dir=ns.out,
        no_noise=ns.no_noise,
    )
    _print_summary(sweep)

    if ns.out:
        results_path = save_results(sweep, str(Path(ns.out) / "results.json"))
        print(f"\nwrote {results_path}")
        if ns.plot:
            plotted = plot_curve(sweep, str(Path(ns.out) / "fragility.png"))
            if plotted:
                print(f"wrote {plotted}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
