"""
bench.run_readme <run_dir> [date] - emit results.csv + README.md for one sweep
run, from its results.json and the subjects' sha256 manifest. Keeps the dataset
labels (name/revision/licence) and per-input sha256 with the numbers so the run
is reconstructable from the repo alone.

    PYTHONPATH=. python -m bench.run_readme results/open-organika-sdxl-detector-20261222-postfix 20261222-postfix
"""

from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PRESET_SIGMA = {"light": 0.008, "standard": 0.02, "aggressive": 0.05}
# registry spec for the reproduce command, by detector name substring
_SPEC = {"sdxl": "sdxl-detector", "universalfake": "ufd"}


def _spec_for(det: str) -> str:
    for k, v in _SPEC.items():
        if k in det:
            return v
    return det


def main(argv=None) -> int:
    rd = Path(argv[0]) if argv else Path(sys.argv[1])
    date = (argv[1] if argv and len(argv) > 1 else
            (sys.argv[2] if len(sys.argv) > 2 else "20261222-postfix"))
    meta = json.loads((REPO / "data" / "subjects" / "subjects_meta.json").read_text())
    sha = {r["file"]: r["sha256"] for r in meta["subjects"]}
    d = json.loads((rd / "results.json").read_text())
    det, preset, thr, sigmas = d["detector"], d["preset"], d["threshold"], d["sigmas"]
    fc = d["fragility_curve"]
    noise_off = d.get("meta", {}).get("noise_stage") == "disabled"

    # results.csv: one row per (sample, sigma)
    rows = []
    for s in d["samples"]:
        fn = os.path.basename(s["image"])
        b = s["baseline"]
        for sg in sigmas:
            p = s["scores"].get(str(sg))
            rows.append({
                "sample": fn, "sha256": sha.get(fn, ""), "detector": det,
                "preset": preset, "noise": "off" if noise_off else "on", "sigma": sg,
                "p_ai_baseline": round(b, 5) if b is not None else None,
                "verdict_baseline": ("ai" if b is not None and b >= thr else "real"),
                "p_ai_after": round(p, 5) if p is not None else None,
                "verdict_after": ("ai" if p is not None and p >= thr else "real"),
                "flipped": bool(b is not None and p is not None and b >= thr and p < thr),
            })
    with open(rd / "results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # headline sigma + eligible-subset after-mean/flips for the README
    head_sigma = 0.0 if noise_off else PRESET_SIGMA.get(preset, 0.02)
    elig = [s for s in d["samples"] if s["baseline"] is not None and s["baseline"] >= thr]
    base_elig = (sum(s["baseline"] for s in elig) / len(elig)) if elig else None
    aft = [s["scores"].get(str(head_sigma)) for s in elig
           if s["scores"].get(str(head_sigma)) is not None]
    aft_mean = (sum(aft) / len(aft)) if aft else None
    flips = sum(1 for s in elig
                if s["scores"].get(str(head_sigma)) is not None
                and s["scores"][str(head_sigma)] < thr)

    L = []
    noise_tag = "Gaussian-noise stage DISABLED" if noise_off else "noise on (preset sigma)"
    L.append(f"# {det} — {preset} preset, {noise_tag} ({date})\n")
    L.append(f"Detector: **{det}**. Preset: **{preset}**. Threshold: {thr}. Seed: {d['seed']}. "
             f"Noise stage: **{'disabled' if noise_off else 'enabled'}**.\n")
    L.append("## Subjects (pristine AI images)\n")
    L.append(f"- Dataset: `{meta['dataset']}`, unit `{meta.get('unit', meta.get('subset',''))}`, "
             f"licence `{meta.get('license')}`.\n"
             f"- {meta.get('n', len(meta['subjects']))} images, {meta.get('content','')}. "
             f"Selection: {meta.get('selection','first distinct, min side >=224')}.\n"
             f"- Subjects are selected by the dataset's ground-truth AI label, not by any detector score.\n")
    L.append("## Baseline and headline\n")
    bl = fc["baseline"]
    L.append(f"Baseline: n={bl['n']}, mean p(AI)={bl['mean_ai_probability']:.4f}, "
             f"flag rate {bl['frac_flagged_ai']:.2f} at threshold {thr} "
             f"({round(bl['frac_flagged_ai']*bl['n'])}/{bl['n']}).\n")
    if base_elig is not None:
        L.append(f"Over the baseline-flagged (eligible) subset (n={len(elig)}), at the headline "
                 f"sigma **{head_sigma}**: mean p(AI) **{base_elig:.4f} -> {aft_mean:.4f}**, "
                 f"**{flips}/{len(elig)}** flipped to 'real'.\n")
    L.append("## Fragility curve\n")
    L.append(f"| sigma (frac 255) | n eligible | mean p(AI), all {bl['n']} | median p(AI), all {bl['n']} "
             "| flip rate (of n eligible) |")
    L.append("|---|---|---|---|---|")
    for r in fc["by_sigma"]:
        L.append(f"| {r['sigma']} | {r['n_flip_eligible']} | "
                 f"{(r['mean_ai_probability'] or 0):.4f} | {(r['median_ai_probability'] or 0):.4f} | "
                 f"{(r['frac_flipped_from_ai'] if r['frac_flipped_from_ai'] is not None else 0):.3f} |")
    L.append("\n*Flip rate is over samples flagged AI at baseline (`n eligible`); the mean and "
             f"median columns are over all {bl['n']} subjects. The baseline flag rate is itself "
             "reported and never pooled across detectors.*\n")
    L.append("## Reproduce\n```bash")
    if noise_off:
        L.append(f"PYTHONPATH=. <venv>/bin/python -m bench.run_bench \\")
        L.append(f"  --images data/subjects/subj_*.png --detector {_spec_for(det)} \\")
        L.append(f"  --preset {preset} --no-noise --sigmas 0.0 \\")
        L.append(f"  --out results/{rd.name} --plot --seed {d['seed']}")
    else:
        L.append(f"PYTHONPATH=. <venv>/bin/python -m bench.run_bench \\")
        L.append(f"  --images data/subjects/subj_*.png --detector {_spec_for(det)} \\")
        L.append(f"  --preset {preset} --sigmas {','.join(str(s) for s in sigmas)} \\")
        L.append(f"  --out results/{rd.name} --plot --keep-outputs --seed {d['seed']}")
    L.append("```")
    L.append("\n(The full 20261222-postfix set is regenerated in one pass by "
             "`python -m bench.reproduce --date 20261222-postfix`.)\n")
    L.append("## Inputs (sha256)\n")
    L.append("| subject | sha256 |")
    L.append("|---|---|")
    for r in meta["subjects"]:
        L.append(f"| {r['file']} | `{r['sha256']}` |")
    L.append(f"\nDataset revision: `{meta.get('revision','(see dataset card)')}`.\n")
    files = "`results.json`, `results.csv`, `fragility.png`, `controls_fp.json`"
    if not noise_off:
        files += (", `processed/` (not committed - regenerate with the command below), "
                  "`cards/`, `contact_sheet.png`")
    L.append(f"Files: {files}.\n")
    (rd / "README.md").write_text("\n".join(L))
    print("wrote", rd / "results.csv", "and README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
