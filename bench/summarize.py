"""
bench.summarize - build the authoritative detector x preset x noise table from
the dated run directories, using the exact derivation the README/paper use:
  noise ON  -> eligible-subset mean & flips at the preset's own sigma
               (light 0.008, standard 0.02, aggressive 0.05)
  noise OFF -> eligible-subset mean & flips at sigma 0.0 of the --no-noise run.

Writes results/_summary_table_<date>.json and prints a Markdown table. One
source of truth for the prose update and paper/REMEASURE.md.

    PYTHONPATH=. python -m bench.summarize --date 20261222-postfix
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PRESET_SIGMA = {"light": 0.008, "standard": 0.02, "aggressive": 0.05}
DETS = [("open-organika-sdxl-detector", "Organika/sdxl-detector"),
        ("open-universalfakedetect", "UniversalFakeDetect (CLIP:ViT-L/14)")]
PRESETS = ["light", "standard", "aggressive"]


def run_dir(base, preset, noise_on, date):
    if noise_on:
        name = f"{base}-{date}" if preset == "standard" else f"{base}-{preset}-{date}"
    else:
        name = f"{base}-{preset}-nonoise-{date}"
    return REPO / "results" / name


def cell(base, preset, noise_on, date):
    rd = run_dir(base, preset, noise_on, date)
    d = json.loads((rd / "results.json").read_text())
    thr = d["threshold"]
    elig = [s for s in d["samples"] if s["baseline"] is not None and s["baseline"] >= thr]
    be = round(sum(s["baseline"] for s in elig) / len(elig), 4) if elig else None
    sg = 0.0 if not noise_on else PRESET_SIGMA[preset]
    aft = [s["scores"].get(str(sg)) for s in elig if s["scores"].get(str(sg)) is not None]
    am = round(sum(aft) / len(aft), 4) if aft else None
    flips = sum(1 for s in elig if s["scores"].get(str(sg)) is not None and s["scores"][str(sg)] < thr)
    return {"dir": rd.name, "n_eligible": len(elig), "sigma": sg,
            "before": be, "after": am, "flips": flips}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench.summarize")
    ap.add_argument("--date", default="20261222-postfix")
    ns = ap.parse_args(argv)

    table = {}
    rows_md = ["| detector | preset | noise | flipped | mean p(AI) before -> after | sigma |",
               "|---|---|---|---|---|---|"]
    for base, label in DETS:
        for preset in PRESETS:
            for noise_on in (True, False):
                c = cell(base, preset, noise_on, ns.date)
                table[f"{label}|{preset}|{'on' if noise_on else 'off'}"] = c
                rows_md.append(
                    f"| {label} | {preset} | {'on' if noise_on else 'off'} | "
                    f"{c['flips']}/{c['n_eligible']} | {c['before']} -> {c['after']} | {c['sigma']} |")
    out = {"date": ns.date, "preset_sigma": PRESET_SIGMA, "cells": table}
    (REPO / "results" / f"_summary_table_{ns.date}.json").write_text(json.dumps(out, indent=2))
    print("\n".join(rows_md))
    print("\nwrote", REPO / "results" / f"_summary_table_{ns.date}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
