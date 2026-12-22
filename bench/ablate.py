"""
bench.ablate - per-cue mechanism decomposition.

Applies single-stage ablation configs (``configs/ablation/``: noise-only,
fft-only, camera/JPEG-only, full-minus-noise) plus the full ``standard`` preset
to each subject, scores every output with each detector, and reports mean
AI-probability and flip count per (detector, cue) over the baseline-flagged
("eligible") subset. It answers which stage carries a detector's verdict: the
Gaussian noise, the spectral reshaping, or the camera/JPEG stage.

    # primary detector against the shipped subjects
    python -m bench.ablate --detector sdxl-detector --subjects data/subjects

    # both open detectors (the shipped mechanism.json holds both)
    python -m bench.ablate --detector sdxl-detector --detector ufd

Writes ``results/<run>/mechanism.json`` (``--run``, default
``ablation-<detector>-<YYYYMMDD>``) or the file given by ``--out``. An existing
file is never overwritten without ``--force``.

Save format: every processed variant is written as a lossless PNG before it is
scored. The preset runs (``bench.run_bench``, ``eval.run_eval``) end on a JPEG
save instead, so this script's ``full_no_noise`` cue and a ``--no-noise``
preset run use the same pipeline settings but are not the same measurement.

Detectors load through ``bench.detectors.load_detector`` (registry names such as
``sdxl-detector`` and ``ufd``, or ``module:Class``); the open detectors need the
torch/transformers stack from ``eval/detectors/hf_detectors.py``.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics as st
import sys
import tempfile
import time
from pathlib import Path

if __package__ in (None, ""):  # allow `python bench/ablate.py` as well as `-m`
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import sebp  # noqa: E402
from bench.detectors import load_detector  # noqa: E402

REPO = Path(__file__).resolve().parent.parent


def _rel(p) -> str:
    """Repo-relative path when ``p`` is inside the repo, so no machine path is recorded."""
    try:
        return str(Path(p).resolve().relative_to(REPO))
    except ValueError:
        return str(p)


ABLATION_DIR = REPO / "configs" / "ablation"

# Cue name -> preset/config. ``None`` is the unmodified subject (baseline).
CUES = {
    "baseline": None,
    "noise_only": str(ABLATION_DIR / "noise_only.yaml"),
    "fft_only": str(ABLATION_DIR / "fft_only.yaml"),
    "camera_only": str(ABLATION_DIR / "camera_only.yaml"),
    "full_no_noise": str(ABLATION_DIR / "full_no_noise.yaml"),
    "standard": "standard",
}

# Output keys for the registry names, matching the shipped mechanism.json.
# Any other detector is keyed by its ``name`` attribute.
_KEYS = {
    "sdxl-detector": "organika-sdxl-detector",
    "ufd": "universalfakedetect",
}


def _subjects(directory: Path) -> list[str]:
    files = sorted(p for p in directory.iterdir()
                   if p.name.startswith("subj_") and p.suffix == ".png")
    return [str(p) for p in files]


def _score_variant(det, subject: str, config: str, seed: int) -> float:
    args, _ = sebp.resolve_args(preset=config, seed=seed)
    fd, tmp = tempfile.mkstemp(suffix=".png", prefix="sebp_ablate_")
    os.close(fd)
    try:
        sebp.process_image(subject, tmp, args)
        return float(det.score(tmp)["ai_probability"])
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def ablate(det, key: str, subjects: list[str], seed: int, threshold: float, out: dict) -> None:
    base = {s: float(det.score(s)["ai_probability"]) for s in subjects}
    elig = [s for s in subjects if base[s] >= threshold]
    out.setdefault("baseline_flagged", {})[key] = {
        "n_flagged": len(elig), "n_total": len(subjects),
        "mean_p": round(st.mean(base.values()), 4)}
    for cue, config in CUES.items():
        if config is None:
            scores = base
        else:
            scores = {s: _score_variant(det, s, config, seed) for s in subjects}
        mean_elig = round(st.mean(scores[s] for s in elig), 4) if elig else None
        flips = sum(1 for s in elig if scores[s] < threshold)
        out["cues"].setdefault(key, {})[cue] = {
            "mean_p_all": round(st.mean(scores.values()), 4),
            "mean_p_eligible": mean_elig,
            "flips_of_eligible": flips,
            "n_eligible": len(elig)}
        print(f"{key:26s} {cue:14s} mean_p(elig)={mean_elig}  flips={flips}/{len(elig)}",
              flush=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="bench.ablate",
        description="Per-cue ablation: score single-stage configs and the full "
                    "standard preset per detector; write mechanism.json.",
    )
    ap.add_argument("--detector", action="append", default=None,
                    help="registry name (sdxl-detector, ufd, ...) or module:Class; "
                         "repeat for several detectors (default: sdxl-detector)")
    ap.add_argument("--subjects", default=str(REPO / "data" / "subjects"),
                    help="directory of subj_*.png subjects (default: data/subjects)")
    ap.add_argument("--run", default=None,
                    help="run name; output goes to results/<run>/mechanism.json "
                         "(default: ablation-<detector>-<YYYYMMDD>)")
    ap.add_argument("--out", default=None, help="explicit output path (overrides --run)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--threshold", type=float, default=0.5,
                    help="AI-probability threshold for the flagged subset and flips")
    ap.add_argument("--force", action="store_true", help="overwrite an existing output file")
    ns = ap.parse_args(argv)

    specs = ns.detector or ["sdxl-detector"]
    subjects = _subjects(Path(ns.subjects))
    if not subjects:
        ap.error(f"no subj_*.png files in {ns.subjects}")
    for config in CUES.values():
        if config and config.endswith(".yaml") and not Path(config).exists():
            ap.error(f"missing ablation config {config}")

    if ns.out:
        out_path = Path(ns.out)
    else:
        run = ns.run or f"ablation-{_KEYS.get(specs[0], specs[0])}-{time.strftime('%Y%m%d')}"
        out_path = REPO / "results" / run / "mechanism.json"
    if out_path.exists() and not ns.force:
        ap.error(f"{out_path} exists; pass --force to overwrite or choose --run/--out")

    out = {"n_subjects": len(subjects), "cues": {}}
    for spec in specs:
        det = load_detector(spec)
        key = _KEYS.get(spec, getattr(det, "name", spec))
        ablate(det, key, subjects, ns.seed, ns.threshold, out)
    out["meta"] = {
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "sebp_version": sebp.__version__,
        "detectors": specs,
        "subjects_dir": _rel(ns.subjects),
        "seed": ns.seed,
        "threshold": ns.threshold,
        "save_format": "png",
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    print("wrote", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
