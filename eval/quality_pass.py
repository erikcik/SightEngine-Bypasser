"""
eval.quality_pass - perceptual cost (SSIM + LPIPS) of the standard-preset sweep.

Now a LIVE result: the FFT brightness fix changes the processed images, so the
distance from pristine moves. Reads the already-written processed outputs of the
standard noise-on sweep (``<run>/processed/{stem}_sigma{sigma}.jpg``) and compares
each to its pristine subject - no re-processing. Reports, per sigma, mean SSIM and
LPIPS over all 20 subjects and over each detector's baseline-flagged subset (SDXL
n=11, UFD n=9), matching the paper's two quality blocks.

    PYTHONPATH=. <venv>/bin/python -m eval.quality_pass --date 20261222-postfix

SSIM: skimage, RGB, data_range 255. LPIPS: AlexNet backbone, inputs in [-1, 1].
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parent.parent
SUBJ = REPO / "data" / "subjects"


def _subset(results_json: Path, thr: float = 0.5) -> set[str]:
    d = json.loads(results_json.read_text())
    return {Path(s["image"]).stem for s in d["samples"]
            if s["baseline"] is not None and s["baseline"] >= thr}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.quality_pass")
    ap.add_argument("--date", default="20261222-postfix")
    ap.add_argument("--run", default=None,
                    help="standard noise-on run dir (default: results/open-organika-sdxl-detector-<date>)")
    ap.add_argument("--out", default=None)
    ns = ap.parse_args(argv)

    from skimage.metrics import structural_similarity as ssim
    import torch
    import lpips

    run = Path(ns.run) if ns.run else REPO / "results" / f"open-organika-sdxl-detector-{ns.date}"
    proc = run / "processed"
    sdxl_res = REPO / "results" / f"open-organika-sdxl-detector-{ns.date}" / "results.json"
    ufd_res = REPO / "results" / f"open-universalfakedetect-{ns.date}" / "results.json"
    sdxl_elig = _subset(sdxl_res)
    ufd_elig = _subset(ufd_res)

    sigmas = json.loads(sdxl_res.read_text())["sigmas"]
    subjects = sorted(SUBJ.glob("subj_*.png"))

    dev = "cpu"
    lp = lpips.LPIPS(net="alex").to(dev).eval()

    def to_t(arr):
        return torch.from_numpy(arr.astype("float32")).permute(2, 0, 1)[None] / 127.5 - 1.0

    per_subject = {}
    pristine = {}
    for s in subjects:
        pristine[s.stem] = np.asarray(Image.open(s).convert("RGB"))

    for s in subjects:
        stem = s.stem
        a = pristine[stem]
        per_subject[stem] = {}
        for sg in sigmas:
            f = proc / f"{stem}_sigma{sg}.jpg"
            if not f.exists():
                continue
            b = np.asarray(Image.open(f).convert("RGB"))
            if b.shape != a.shape:
                b = np.asarray(Image.open(f).convert("RGB").resize((a.shape[1], a.shape[0])))
            ss = float(ssim(a, b, channel_axis=2, data_range=255))
            with torch.no_grad():
                ll = float(lp(to_t(a), to_t(b)).item())
            per_subject[stem][str(sg)] = {"ssim": round(ss, 4), "lpips": round(ll, 4)}

    def agg(stems):
        out = {}
        for sg in sigmas:
            ks = str(sg)
            ssv = [per_subject[st][ks]["ssim"] for st in stems if ks in per_subject.get(st, {})]
            llv = [per_subject[st][ks]["lpips"] for st in stems if ks in per_subject.get(st, {})]
            out[ks] = {"n": len(ssv),
                       "mean_ssim": round(sum(ssv) / len(ssv), 4) if ssv else None,
                       "mean_lpips": round(sum(llv) / len(llv), 4) if llv else None}
        return out

    all_stems = [s.stem for s in subjects]
    result = {
        "date": ns.date,
        "preset": "standard",
        "source": f"results/{run.name}/processed",
        "metric_notes": "SSIM skimage RGB data_range=255; LPIPS AlexNet, inputs [-1,1]",
        "by_sigma": {
            "all20": agg(all_stems),
            "sdxl_flagged": agg(sorted(sdxl_elig)),
            "ufd_flagged": agg(sorted(ufd_elig)),
        },
        "headline": {
            "note": "sigma 0.0 = preset as-is (no added Gaussian noise); 0.02 = standard's own sigma",
        },
        "per_subject": per_subject,
    }
    for subset in ("all20", "sdxl_flagged", "ufd_flagged"):
        bs = result["by_sigma"][subset]
        result["headline"][subset] = {
            "sigma0": bs.get("0.0"), "sigma0.02": bs.get("0.02"),
        }

    out_dir = Path(ns.out) if ns.out else REPO / "results" / f"quality-{ns.date}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "quality.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({"headline": result["headline"]}, indent=2))
    print("wrote", out_dir / "quality.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
