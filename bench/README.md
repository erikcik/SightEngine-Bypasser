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
- `<out>/fragility.png` - mean reported AI-probability vs sigma (needs the
  `bench` extra: matplotlib).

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
