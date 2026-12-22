"""
bench.secondary - double-laundering secondary set.

Scores the 8 provided ComfyUI_*.png images (data/secondary/) - which are ALREADY
outputs of this bypass pipeline, not clean generator images - at baseline and
after re-processing through the (fixed) standard preset at a few sigmas, for both
open detectors. The point is that re-laundering an already-laundered image
measures nothing: both detectors read them as 'real' at rest, so the flip metric
has zero eligible samples. Reported separately, never as pristine subjects.

    PYTHONPATH=. <venv>/bin/python -m bench.secondary --date 20261222-postfix
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
import sebp  # noqa: E402
from bench import load_detector  # noqa: E402

INPUTS = REPO / "data" / "secondary"
SIGMAS = [0.0, 0.02, 0.05]
DETS = [("sdxl-detector", "organika-sdxl-detector"),
        ("ufd", "universalfakedetect-clip-vitl14")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench.secondary")
    ap.add_argument("--date", default="20261222-postfix")
    ns = ap.parse_args(argv)

    imgs = sorted(str(p) for p in INPUTS.glob("ComfyUI_*.png"))
    if not imgs:
        ap.error(f"no ComfyUI_*.png in {INPUTS}")
    out_root = REPO / "results" / f"secondary-double-laundering-{ns.date}"
    summary = {}
    for spec, name in DETS:
        det = load_detector(spec)
        samples = []
        for p in imgs:
            base = float(det.score(p)["ai_probability"])
            scores = {}
            for sg in SIGMAS:
                fd, tp = tempfile.mkstemp(suffix=".jpg")
                os.close(fd)
                try:
                    args, _ = sebp.resolve_args(preset="standard", seed=1, noise_sigma=sg)
                    sebp.process_image(p, tp, args)
                    scores[str(sg)] = float(det.score(tp)["ai_probability"])
                finally:
                    if os.path.exists(tp):
                        os.remove(tp)
            samples.append({"image": os.path.relpath(p, REPO), "baseline": base, "scores": scores})
        flagged = sum(1 for s in samples if s["baseline"] >= 0.5)
        mean_base = round(sum(s["baseline"] for s in samples) / len(samples), 4)
        det_dir = out_root / name.replace("-clip-vitl14", "")
        det_dir.mkdir(parents=True, exist_ok=True)
        (det_dir / "results.json").write_text(json.dumps({
            "detector": name, "preset": "standard", "threshold": 0.5,
            "sigmas": SIGMAS, "seed": 1, "note": "double-laundering of already-laundered inputs",
            "samples": samples}, indent=2))
        summary[name] = {"n": len(samples), "flagged_at_baseline": flagged, "mean_p_baseline": mean_base}
        print(f"{name}: baseline flagged {flagged}/{len(samples)}  mean p(AI) {mean_base}", flush=True)
    (out_root / "_summary.json").write_text(json.dumps(summary, indent=2))
    print("wrote", out_root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
