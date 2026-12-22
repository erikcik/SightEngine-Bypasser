"""
bench.reproduce - regenerate the full open-detector measurement set into fresh
dated run directories under results/, using the repo's (fixed) sebp pipeline.

Stages (``--stage``, default ``all``):
  sweeps     12 sweep dirs: both detectors x {light,standard,aggressive} x
             {noise-on 7-sigma sweep, noise-off single point}. Each dir gets
             results.json + fragility.png (+ processed/ for the noise-on dirs)
             and the detector's preset-independent controls_fp.json.
  mechanism  per-cue ablation for both detectors -> mechanism.json in the SDXL
             standard dir (matches the shipped layout).

Run with the torch/transformers venv, from the repo root:
  PYTHONPATH=. .../venv/bin/python -m bench.reproduce --date "$(date +%Y%m%d)" --stage all
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import statistics as st
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import sebp  # noqa: E402
from bench import load_detector, run_sweep, save_results, plot_curve  # noqa: E402
from bench.ablate import ablate, _subjects as ablate_subjects  # noqa: E402
from eval.make_controls import make_controls, control_paths  # noqa: E402

SUBJ_DIR = REPO / "data" / "subjects"
SIGMAS_ON = [0.0, 0.004, 0.008, 0.012, 0.02, 0.035, 0.05]
PRESETS = ["light", "standard", "aggressive"]

# registry spec -> (results-dir base, controls_fp detector field, mechanism key)
DETS = [
    ("sdxl-detector", "open-organika-sdxl-detector", "organika-sdxl-detector"),
    ("ufd", "open-universalfakedetect", "universalfakedetect"),
]


def subjects() -> list[str]:
    return [str(p) for p in sorted(SUBJ_DIR.glob("subj_*.png"))]


def run_dir(base: str, preset: str, noise_on: bool, date: str) -> Path:
    # standard + noise-on keeps the bare base name, matching the shipped layout.
    if noise_on:
        name = f"{base}-{date}" if preset == "standard" else f"{base}-{preset}-{date}"
    else:
        name = f"{base}-{preset}-nonoise-{date}"
    return REPO / "results" / name


def score_controls(det, det_field: str) -> dict:
    paths = control_paths()
    rows = []
    for p in paths:
        pai = float(det.score(p)["ai_probability"])
        rows.append({"control": os.path.basename(p), "p_ai": round(pai, 4),
                     "verdict": "ai" if pai >= 0.5 else "real"})
    return {"detector": det_field,
            "note": "real public-domain photos (skimage.data); expect 'real'",
            "false_positives": sum(1 for r in rows if r["verdict"] == "ai"),
            "n": len(rows), "rows": rows}


def do_sweeps(date: str, subs: list[str]) -> dict:
    make_controls()  # materialise control pixels (idempotent, no network)
    summary = {}
    for spec, base, det_field in DETS:
        print(f"\n===== detector {spec} =====", flush=True)
        det = load_detector(spec)
        controls = score_controls(det, det_field)
        print(f"  controls false_positives={controls['false_positives']}/{controls['n']}", flush=True)
        for preset in PRESETS:
            for noise_on in (True, False):
                out = run_dir(base, preset, noise_on, date)
                out.mkdir(parents=True, exist_ok=True)
                tag = "noise-ON " if noise_on else "noise-OFF"
                print(f"--- {spec} / {preset} / {tag} ---", flush=True)
                sweep = run_sweep(
                    det, subs, SIGMAS_ON if noise_on else [0.0],
                    preset=preset, seed=1, threshold=0.5, include_baseline=True,
                    keep_outputs=noise_on, out_dir=str(out), no_noise=not noise_on,
                )
                save_results(sweep, str(out / "results.json"))
                plot_curve(sweep, str(out / "fragility.png"))
                (out / "controls_fp.json").write_text(json.dumps(controls, indent=2))
                thr = sweep.threshold
                elig = [s for s in sweep.samples
                        if s["baseline"] is not None and s["baseline"] >= thr]
                key = "0.0" if not noise_on else "0.02"
                after = [s["scores"].get(key) for s in elig if s["scores"].get(key) is not None]
                flips = sum(1 for s in elig
                            if s["scores"].get(key) is not None and s["scores"][key] < thr)
                mb = st.fmean([s["baseline"] for s in elig]) if elig else None
                ma = st.fmean(after) if after else None
                summary[f"{det_field}/{preset}/{'on' if noise_on else 'off'}"] = {
                    "n_eligible": len(elig), "flips": flips,
                    "rep_sigma": key,
                    "mean_p_before": round(mb, 4) if mb is not None else None,
                    "mean_p_after": round(ma, 4) if ma is not None else None,
                }
                print(f"    eligible={len(elig)} flips@{key}={flips}  "
                      f"mean {mb if mb is None else round(mb,4)} -> {ma if ma is None else round(ma,4)}",
                      flush=True)
    return summary


def do_mechanism(date: str, subs_dir: Path) -> Path:
    subs = ablate_subjects(subs_dir)
    out = {"n_subjects": len(subs), "cues": {}}
    for spec, _base, key in DETS:
        det = load_detector(spec)
        ablate(det, key, subs, seed=1, threshold=0.5, out=out)
    out["meta"] = {"created": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "sebp_version": sebp.__version__,
                   "detectors": [d[0] for d in DETS],
                   "subjects_dir": str(subs_dir), "seed": 1, "threshold": 0.5,
                   "save_format": "png"}
    dest = run_dir("open-organika-sdxl-detector", "standard", True, date) / "mechanism.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2))
    print("wrote", dest, flush=True)
    return dest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench.reproduce")
    ap.add_argument("--date", default=time.strftime("%Y%m%d"))
    ap.add_argument("--stage", default="all", choices=["all", "sweeps", "mechanism"])
    ns = ap.parse_args(argv)

    subs = subjects()
    if not subs:
        ap.error(f"no subj_*.png in {SUBJ_DIR}")
    print(f"date={ns.date}  subjects={len(subs)}  stage={ns.stage}", flush=True)

    if ns.stage in ("all", "sweeps"):
        summary = do_sweeps(ns.date, subs)
        (REPO / "results" / f"_reproduce_summary_{ns.date}.json").write_text(
            json.dumps(summary, indent=2))
        print("\n=== SWEEP SUMMARY ===")
        print(json.dumps(summary, indent=2), flush=True)
    if ns.stage in ("all", "mechanism"):
        do_mechanism(ns.date, SUBJ_DIR)
    return 0


if __name__ == "__main__":
    sys.exit(main())
