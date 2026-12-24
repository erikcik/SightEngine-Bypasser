# results

This directory holds measured evidence. The figures in the top-level README are
filled from here once a run has been done; each run keeps its own `results.json`
so it can be reproduced and dated.

## The FFT brightness fix (why there are two sets from one day)

The `-20261222-prefix` runs were produced **before** the FFT reconstruction fix (commit
`0a9f83f`). That pipeline rode up in brightness (the 1/√f target diverges at DC),
so the outputs clipped toward white - mean luminance roughly doubled, SSIM ~0.34 -
and the over-exposure was doing part of the detector's work. The fix keeps the DC
term and re-matches each channel's mean and contrast, so spectral matching is a
reshaping, not an exposure lift. **The honest one line: the fix makes the effect
weaker but the images photographic** (SSIM ~0.34 → ~0.66), and with the exposure
artifact gone Gaussian noise rather than FFT reshaping carries the SDXL result.

The `-20261222-postfix` set is the **post-fix** re-measurement and is what the top-level
README, `DEFENSE.md` and `mechanism.json` now cite. The `-20261222-prefix` set is **kept
unchanged as the pre-fix record**; `paper/REMEASURE.md` maps every new number to
the old one it replaces.

Both sets are from 2026-12-22 (local time, UTC+3). The pre-fix runs' `meta.created`
stamps fall between 00:07 and 00:48, `0a9f83f` was committed at 01:28, and the
post-fix re-measurement ran 01:39-01:49. The `-prefix` / `-postfix` suffix, not
the date, tells the two sets apart.

## Full-workflow browser case (24 December 2026)

See `vendor-sightengine-20261224-imagefixer-full-workflow/` for the **actually executed full Qwen refinement → face-detailed → postprocess chain**. The six same-day original/output browser pairs (macro **95% → 82%**, mean **94.2% → 93.2%**, **0/6 main GenAI verdicts flipped**) are linked to the exact final JPEGs and unchanged screens in [ComfyUI-Image-Fixer's published evidence](https://github.com/erikcik/ComfyUI-Image-Fixer/tree/main/evidence/full-workflow-sightengine-20261224). GPU host was RunPod after Colab refused assignment, not a completed Colab test. This distinct test does not replace the older postprocess-only N=6 study.

## Runs committed (post-fix, `-20261222-postfix`)

- `open-organika-sdxl-detector-20261222-postfix/` — primary open detector (SDXL), standard
  preset noise-on sweep; also holds `mechanism.json` (both detectors) and
  `harden_results.json`.
- `open-organika-sdxl-detector-{light,aggressive}-20261222-postfix/` and
  `open-organika-sdxl-detector-{light,standard,aggressive}-nonoise-20261222-postfix/`.
- `open-universalfakedetect-20261222-postfix/` and its `{light,aggressive}` +
  `{...}-nonoise` runs — second open detector (UFD).
- `quality-20261222-postfix/` — LPIPS/SSIM perceptual-cost pass (now a live result).
- `secondary-double-laundering-20261222-postfix/` — double-laundering of the 8 provided
  ComfyUI images (both read "real" at baseline; re-measured through the fixed
  pipeline).
- `vendor-sightengine-20261222-postfix/` - **SightEngine `genai` vendor case note,
  2026-12-22, post-fix** (dated, unauthenticated, non-affiliated public-demo
  snapshot). This is the vendor data of record: 3 complete before/after pairs and
  a 4th gated by the anonymous cap (it refused the 8th check, so 7 completed;
  the pre-fix run had completed 8), 0/3 flipped, GenAI 94/94/95% → 93/91/95%,
  values transcribed by hand from the demo panel. Holds `results.json`/`results.csv`, the post-fix `processed/` images,
  the resolved config, and two screenshots (a verdict panel and the cap). A
  direction, not a robustness measurement: no controls, no σ curve, a JPEG+EXIF vs
  PNG confound, and a subset not row-aligned with the open detectors; see its
  `README.md`.

## Pre-fix record (kept, `-20261222-prefix`)

- `open-*-20261222-prefix/` — the pre-fix open-detector runs (SDXL + UFD, all presets,
  noise on/off), kept for comparison.
- `secondary-double-laundering-20261222-prefix/` — pre-fix secondary study.
- `vendor-sightengine-20261222-prefix/` - **pre-fix SightEngine history, 2026-12-22**
  (dated, unauthenticated, non-affiliated public-demo snapshot; N=4, keyless
  anonymous cap, no controls). Its "after" images used the over-exposed pipeline,
  so it is not comparable to the `-20261222-postfix` numbers, vendor or open; superseded by
  `vendor-sightengine-20261222-postfix/`.

Do not hand-enter numbers into this directory or the README. Every value must
come from a runner (`eval/run_eval.py`, `bench/run_bench.py`, or
`bench/ablate.py` for `mechanism.json`) and must arrive with its result file so
it can be reproduced and dated.
The vendor case notes are the one exception: no runner can reach a keyless public
demo, so their values were transcribed by hand from the demo panel, with one
post-fix reading (subj_02 after) archived as a screenshot under `shots/`.

Ablation and preset runs are not interchangeable. The per-cue `full_no_noise`
row in `open-organika-sdxl-detector-20261222-postfix/mechanism.json` (SDXL 2/11) and the
`--no-noise` preset run in `open-organika-sdxl-detector-standard-nonoise-20261222-postfix/`
(3/11) use the same pipeline settings and differ only in the final save format:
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
