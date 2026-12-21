"""
eval.run_eval - evaluate one preset, before vs after, over a dataset.

This produces the headline Results table (mean reported AI-probability before
and after, and the fraction of samples whose verdict flipped) and, optionally,
before/after score cards for the README.

    # Offline wiring check (NullDetector measures nothing):
    python -m eval.run_eval --images a.png b.png --detector null --out /tmp/run

    # Real run against SightEngine (needs SIGHTENGINE_API_USER / _SECRET):
    python -m eval.run_eval --manifest eval/manifest.example.yaml \
        --detector sightengine --preset standard \
        --out results/standard-sightengine --render-cards

All numbers come from the detector. With a real detector and a real dataset
this is what fills the "pending" cells in results/ and in the README table.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

import sebp
from bench import load_detector
from eval.dataset import existing_paths, load_manifest
from eval.render_cards import cards_from_results


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.fmean(xs) if xs else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="eval.run_eval",
        description="Before/after evaluation of one preset over a dataset.",
    )
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--manifest", help="path to a dataset manifest")
    src.add_argument("--images", nargs="+", help="explicit image paths")
    ap.add_argument("--detector", default="null",
                    help="registry name (sightengine, null) or module:Class")
    ap.add_argument("--preset", default="standard")
    ap.add_argument("--config", default=None, help="preset YAML path (overrides --preset)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--noise-sigma", type=float, default=None,
                    help="override the preset's Gaussian noise sigma")
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--render-cards", action="store_true",
                    help="render before/after score cards under <out>/cards/")
    ap.add_argument("--no-keep-outputs", action="store_true",
                    help="delete processed images after scoring (cards need them, so "
                         "they are kept by default)")
    ns = ap.parse_args(argv)

    out_dir = Path(ns.out)
    processed_dir = out_dir / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    if ns.manifest:
        items = existing_paths(load_manifest(ns.manifest))
    else:
        items = [{"path": p, "label": None} for p in ns.images if Path(p).exists()]
    if ns.limit:
        items = items[: ns.limit]
    if not items:
        ap.error("no existing images to process")

    detector = load_detector(ns.detector)
    args, preset_dict = sebp.resolve_args(
        preset=ns.preset, config=ns.config, seed=ns.seed, noise_sigma=ns.noise_sigma
    )
    keep = not ns.no_keep_outputs

    samples = []
    for i, it in enumerate(items):
        img = it["path"]
        print(f"[{i + 1}/{len(items)}] {img}")
        stem = Path(img).stem
        processed_path = str(processed_dir / f"{stem}.jpg")
        sebp.process_image(img, processed_path, args)

        def safe_score(path):
            try:
                return float(detector.score(path)["ai_probability"])
            except Exception as e:
                print(f"  ! detector error: {e}")
                return None

        before = safe_score(img)
        after = safe_score(processed_path)
        samples.append({
            "image": img,
            "label": it.get("label"),
            "baseline": before,
            "after": after,
            "processed_path": processed_path if keep else None,
        })
        if not keep:
            Path(processed_path).unlink(missing_ok=True)

    thr = ns.threshold
    befores = [s["baseline"] for s in samples]
    afters = [s["after"] for s in samples]
    flips = [
        1.0 if (s["baseline"] is not None and s["after"] is not None
                and s["baseline"] >= thr and s["after"] < thr) else 0.0
        for s in samples
        if s["baseline"] is not None and s["after"] is not None and s["baseline"] >= thr
    ]

    results = {
        "detector": getattr(detector, "name", ns.detector),
        "preset": preset_dict.get("name"),
        "preset_source": preset_dict.get("_source_path"),
        "threshold": thr,
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "sebp_version": sebp.__version__,
        "resolved_config": sebp.resolved_config(args),
        "n": len(samples),
        "aggregate": {
            "mean_ai_probability_before": _mean(befores),
            "mean_ai_probability_after": _mean(afters),
            "frac_flagged_ai_before": _mean(
                [1.0 if (b is not None and b >= thr) else 0.0 for b in befores if b is not None]
            ),
            "frac_flipped_from_ai": (_mean(flips) if flips else None),
            "n_flip_eligible": len(flips),
        },
        "samples": samples,
    }

    results_path = out_dir / "results.json"
    results_path.write_text(json.dumps(results, indent=2, default=str))
    print(f"\nwrote {results_path}")

    agg = results["aggregate"]
    print("\n=== summary ===")
    print(f"detector={results['detector']}  preset={results['preset']}  n={results['n']}  threshold={thr}")
    print(f"mean AI-prob before: {agg['mean_ai_probability_before']}")
    print(f"mean AI-prob after:  {agg['mean_ai_probability_after']}")
    print(f"frac flipped (AI->not): {agg['frac_flipped_from_ai']} of {agg['n_flip_eligible']} eligible")

    if ns.render_cards:
        written = cards_from_results(results, str(out_dir / "cards"), threshold=thr)
        print(f"rendered {len(written)} card(s) under {out_dir / 'cards'}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
