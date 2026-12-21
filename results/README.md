# results

This directory holds measured evidence. The figures in the top-level README are
filled from here once a run has been done; each run keeps its own `results.json`
so it can be reproduced and dated.

Runs committed:

- `open-organika-sdxl-detector-20261222/` — primary open detector (SDXL).
- `open-universalfakedetect-20261222/` — second open detector (UFD).
- `secondary-double-laundering-20261222/` — secondary study.
- `vendor-sightengine-20261222/` — **SightEngine `genai` vendor case note:
  conducted 2026-12-22** (dated, unauthenticated, non-affiliated public-demo
  snapshot; N=4, keyless anonymous cap, no controls). Previously "not conducted".

Do not hand-enter numbers into this directory or the README. Every value must
come from a runner (`eval/run_eval.py`, `bench/run_bench.py`, or
`bench/ablate.py` for `mechanism.json`) and must arrive with its result file so
it can be reproduced and dated.

Ablation and preset runs are not interchangeable. The per-cue `full_no_noise`
row in `open-organika-sdxl-detector-20261222/mechanism.json` (9/11) and the
`--no-noise` preset run in `open-organika-sdxl-detector-standard-nonoise-20261222/`
(10/11) use the same pipeline settings and differ only in the final save format:
`bench/ablate.py` writes PNG, the preset runs end on a JPEG save. They are not
two measurements of one thing.

## Layout (one subdirectory per run)

```
results/
  <detector>-<preset>-<YYYYMMDD>/
    results.json        # aggregate + per-sample scores, resolved config, date
    fragility.png       # bench sweep plot (if produced)
    cards/*.png         # before/after score cards (if produced)
    processed/*.jpg     # processed images (optional)
```

## Protocol to produce it

1. Assemble a dataset the target detector flags as AI-generated at baseline
   (otherwise the flip metric measures nothing). Record its source and licence.
2. Set credentials: `SIGHTENGINE_API_USER`, `SIGHTENGINE_API_SECRET`.
3. Headline before/after table + cards:
   ```bash
   python -m eval.run_eval --manifest <your_manifest> --detector sightengine \
       --preset standard --out results/sightengine-standard-<YYYYMMDD> --render-cards
   ```
4. Fragility curve across noise sigma:
   ```bash
   python -m bench.run_bench --manifest <your_manifest> --detector sightengine \
       --preset standard --sigmas 0.0,0.008,0.02,0.035,0.05 \
       --out results/sightengine-sweep-<YYYYMMDD> --plot
   ```
5. Commit the `results.json`, `fragility.png`, and representative `cards/*.png`.
   Update the README Results table and the `<pending>` fields in
   `DEFENSE.md` and `disclosure/sightengine-report.md` from these files, and note
   the measurement date next to every number.

## For the evidence agent

When you add real evidence here, record for each run: the detector and model
version, the dataset (size, source, licence), the measurement date, and the
exact command. Keep the raw `results.json`; the README and the disclosure draft
cite it. Numbers without a committed `results.json` should not be published.
