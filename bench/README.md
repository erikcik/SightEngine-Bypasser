# bench - detector fragility harness

Plug in a detector, sweep the perturbation strength, read back a fragility
curve. The harness is detector-agnostic: it works with any object exposing
`score(image_path) -> {"ai_probability": float}` or any `fn(path) -> float`.

## Quick start (offline wiring check)

```bash
# NullDetector returns a constant; this only proves the plumbing works.
python -m bench.run_bench --images a.png b.png --detector null --out /tmp/run --plot
```

## Real sweep

```bash
export SIGHTENGINE_API_USER=...
export SIGHTENGINE_API_SECRET=...
python -m bench.run_bench \
    --manifest eval/manifest.example.yaml \
    --detector sightengine \
    --preset standard \
    --sigmas 0.0,0.008,0.02,0.035,0.05 \
    --out results/sightengine-genai --plot
```

Outputs:
- `<out>/results.json` - per-image baseline + per-sigma scores, plus the
  aggregated fragility curve and run metadata (date, sebp version, detector).
- `<out>/fragility.png` - mean reported AI-probability over *all* input images
  (not only the baseline-flagged ones) vs sigma, drawn against the threshold line
  and the all-image baseline (needs the `bench` extra: matplotlib).

## Per-cue ablation

`bench/ablate.py` attributes a detector's drop to each stage. It runs the
single-stage configs in `configs/ablation/` (noise-only, fft-only,
camera/JPEG-only, full-minus-noise) and the full `standard` preset over a
subject directory, and writes mean AI-probability and flip counts per cue over
the baseline-flagged subset. This is how
`results/open-organika-sdxl-detector-20261222-postfix/mechanism.json` was produced; the
20 subjects it used ship in `data/subjects/` (see its `MANIFEST.md`).

```bash
# primary detector, shipped subjects -> results/ablation-organika-sdxl-detector-<YYYYMMDD>/mechanism.json
python -m bench.ablate --detector sdxl-detector --subjects data/subjects

# both open detectors, named run -> results/my-ablation/mechanism.json
python -m bench.ablate --detector sdxl-detector --detector ufd --run my-ablation
```

The open detectors need torch and transformers (`eval/detectors/hf_detectors.py`).
An existing output file is not overwritten without `--force`.

Save format matters when comparing numbers: the ablation writes each processed
variant as PNG, while `run_bench` and `eval.run_eval` end on a JPEG save. Its
`full_no_noise` cue and a `run_bench --no-noise` run at `standard` use the same
pipeline settings, so read them as two pipelines that differ in the final
encode, not as two measurements of one thing.

## Regenerate the full dated result set

`bench/reproduce.py` drives the whole open-detector set in one pass (both
detectors × {light, standard, aggressive} × {noise-on 7-σ sweep, noise-off},
controls, and the per-cue ablation) into fresh `results/*-<date>/` directories,
using the repo's fixed `sebp` pipeline. Give it a fresh tag (today's date is the
default); reusing a committed tag such as `20261222-postfix` would write into the
committed run directories and `results/_reproduce_summary_20261222-postfix.json`:

```bash
DATE=$(date +%Y%m%d)
PYTHONPATH=. python -m bench.reproduce --date "$DATE" --stage all
```

The per-run `results.csv` + `README.md`, before/after cards + contact sheets, the
authoritative detector × preset × noise table, the LPIPS/SSIM quality pass, and the
double-laundering secondary set are produced by:

```bash
python -m bench.run_readme results/<run-dir> <date>     # results.csv + README.md
python -m eval.make_cards  results/<run-dir>            # cards/ + contact_sheet.png
python -m bench.summarize  --date "$DATE"             # results/_summary_table_<date>.json
python -m eval.quality_pass --date "$DATE"            # results/quality-<date>/quality.json
python -m bench.secondary   --date "$DATE"            # double-laundering of data/secondary/
```

## Hardening retrain (break and recover)

`bench/retrain.py` runs the break-and-recover on the primary detector: it freezes
the SDXL Swin backbone, takes token 0 of the last hidden state as the feature (Swin
has no CLS token; the released head reads the pooled output instead), and trains a
fresh linear head on the clean corpus plus laundered (standard-preset) copies,
then reports clean and post-laundering accuracy / fake-recall / real-FPR for the
original vs the hardened head. Corpus, feature and head all differ from the
released model, so the gain is not attributable to augmentation alone. The corpus
(80 train + 20 test per class, real = `cats_vs_dogs`, fake = `diffusiondb`) ships
in `data/corpus/` (see its `MANIFEST.md`); `bench/build_corpus.py` rebuilds it.

```bash
PYTHONPATH=. python -m bench.retrain \
    --corpus data/corpus \
    --out results/open-organika-sdxl-detector-20261222-postfix/harden_results.json
```

The three limits travel with the recovery number: it hardens against the *training*
preset only (`standard`); it raises the photo false-positive rate (see
`laundered_real_fpr`); and the real class is `cats_vs_dogs` only, not a broad
natural-photo distribution.

## Plug in your own detector

```python
from bench import run_sweep, save_results

class MyDetector:
    name = "my-model"
    def score(self, image_path):
        return {"ai_probability": my_model_predict(image_path)}  # float in [0,1]

sweep = run_sweep(MyDetector(), ["img1.png", "img2.png"],
                  sigmas=[0.0, 0.02, 0.05], preset="standard")
save_results(sweep, "results/my-model/results.json")
```

Or point the CLI at it with `--detector your.module:MyDetector`.

## What the metrics mean

- `mean_ai_probability` - mean of the detector's reported AI-probability over
  the sample set, at each sigma.
- `frac_flipped_from_ai` - of the samples the detector flagged at baseline
  (>= threshold), the fraction that dropped below threshold after processing.
- The curve is only as meaningful as the dataset: use images the detector
  actually flags at baseline, or the flip metric has nothing to measure.

No numbers are baked into this code. Everything comes from the detector you
pass. See `../DEFENSE.md` for how to use the curve to harden a detector.
