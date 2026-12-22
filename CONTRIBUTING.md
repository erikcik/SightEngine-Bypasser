# Contributing

Thanks for your interest. This is a detector-robustness benchmark; contributions
should serve measuring and hardening AI-image detectors.

## Scope

In scope: new detector adapters, dataset tooling, perturbation stages with a
clear robustness rationale, defence guidance (`DEFENSE.md`), reproducibility and
provenance improvements, documentation, and corrections to measured results.

Out of scope: anything whose purpose is to help pass synthetic media off as
genuine, "how to evade platform X" guides, or framing that drops the
education-only scope. PRs in that direction will be declined.

## Rules that are not negotiable

1. **No invented numbers.** Every figure in the README, `DEFENSE.md`, the
   disclosure draft, or `results/` must come from a runner and ship with its
   `results.json`. Mark anything unmeasured as `pending`. The one exception is a
   vendor demo read keyless (no runner can reach it): say that its values were
   transcribed by hand, and archive screenshots of the readings.
2. **Dated, per-detector snapshots.** Detector scores drift. Any result states
   the detector, model, dataset, and date, and is never pooled across detectors.
3. **No credentials in the tree.** API keys come from the environment
   (`SIGHTENGINE_API_USER` / `SIGHTENGINE_API_SECRET`). Never commit a `.env`,
   a key, or a captured request containing one.
4. **Keep the base install headless.** Do not add a top-level import of torch,
   PyQt, or other heavy/optional dependencies into the core pipeline; gate them
   behind the `ai` / `gui` extras and import lazily.

## Adding a detector adapter

Implement the contract in `eval/detectors/base.py`:

```python
class MyDetector:
    name = "my-model"
    def score(self, image_path: str) -> dict:
        return {"ai_probability": float_in_0_1, "raw": provider_response}
```

Register it in `bench/detectors.py::_REGISTRY` (optional) so it is available as
`--detector my-model`. Read credentials from the environment and send a generic
User-Agent with no user or project identity.

## Development

```bash
pip install -e ".[eval,bench]"      # add ai / gui if you touch those paths
python -m sebp --list-presets
python -m bench.run_bench --images <img> --detector null --out /tmp/run   # offline smoke
```

## Responsible disclosure

If your contribution measures a new detector's fragility, follow the pattern in
`DISCLOSURE.md`: measure, draft a vendor-facing report, and publish the
defender-oriented finding. Coordinate with the vendor where practical.

## License

By contributing you agree your contribution is licensed under AGPL-3.0-or-later,
consistent with the rest of the project (see `NOTICE`).
