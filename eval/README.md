# eval - before/after evaluation and detector adapters

Where `bench/` sweeps sigma to draw a curve, `eval/` evaluates a **single
preset** before vs after and produces the headline table and the before/after
score cards used in the project README.

## Contents

- `dataset.py` - load a dataset manifest (`.yaml` / `.json` / `.txt`).
- `detectors/base.py` - the detector contract (`score(path) -> {"ai_probability": ...}`).
- `detectors/sightengine.py` - the worked-example adapter for SightEngine's
  `genai` model. Credentials come from `SIGHTENGINE_API_USER` /
  `SIGHTENGINE_API_SECRET`; they are never logged, and requests carry a generic
  User-Agent with no user or project identity.
- `run_eval.py` - before/after runner.
- `render_cards.py` - compose before/after score cards from real results.
- `manifest.example.yaml` - manifest template.

## Run

```bash
export SIGHTENGINE_API_USER=...
export SIGHTENGINE_API_SECRET=...
python -m eval.run_eval \
    --manifest eval/manifest.example.yaml \
    --detector sightengine \
    --preset standard \
    --out results/standard-sightengine \
    --render-cards
```

Outputs under `<out>/`: `results.json` (aggregate + per-sample, with the
resolved config, date, and sebp version embedded), `processed/` (the processed
images), and `cards/` (before/after PNGs).

## A note on the SightEngine adapter

SightEngine is a third-party commercial service used here only as a worked
example; this project is not affiliated with it. The adapter targets the
documented `check.json` endpoint with `models=genai` and extracts the
AI-generated probability defensively. If the vendor changes the response shape,
the adapter raises with the raw payload so the mapping in
`_extract_ai_probability` can be corrected - please open an issue or PR.

Scores are dated snapshots and drift with model updates; see `../DISCLOSURE.md`.
