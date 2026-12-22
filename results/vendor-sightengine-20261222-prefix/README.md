# vendor-sightengine-20261222-prefix — pre-fix history, not comparable

> **Historical.** These 2026-12-22 afters were produced before the FFT brightness fix
> (`0a9f83f`) and are over-exposed. The current vendor datum is
> `results/vendor-sightengine-20261222-postfix/`, taken later the same day after the
> fix; do not compare or pool the two.

**One date, one model snapshot, unauthenticated, non-affiliated.** This is a
black-box robustness snapshot of SightEngine's public `genai` AI-image detector,
taken through its public web demo on **2026-12-22**, before the FFT fix. It is not a property of the
images, not a certification of evasion, and not a claim that the tool "defeats
SightEngine." It is one dated data point, from outside, that drifts whenever the
vendor retrains. The maintainer is independent of and not affiliated with
SightEngine.

## Scope (and the cap, stated plainly)

The measurement ran against SightEngine's public demo at
`sightengine.com/detect-ai-generated-images` with **no account and no API key**.
That demo allows a limited number of anonymous checks: **after 8 anonymous checks
it gates further checks behind account signup** ("Sign up free to check this
image — you've used the checks available without an account. A free account checks
50 images a day."). Those 8 checks were spent on **4 subjects × (before, after)**.

As a result:

- **N = 4 subjects**, each scored before (pristine) and after (standard preset).
- The planned human-photo **false-positive controls and the re-encode (`sigma0`)
  control could not be measured keyless** and were **not run**. No account was
  created, deliberately: this snapshot rests on using only the public, keyless
  demo (nothing signed up for, no terms accepted, nothing to revoke). The free
  tier (50 checks/day, keyed) is the documented path that would let the vendor,
  or us with a key, complete the controls — see the disclosure report.

Subjects are the same pristine Stable-Diffusion images used in the open-detector
runs (`poloclub/diffusiondb` part-000001, CC0-1.0), sha256-verified against the
`results/open-*` manifests. Subset = `subj_00`–`subj_03`, ids kept. Processed
"after" images are the `standard` preset at seed 1 (`processed/`, not committed),
produced with the repo CLI; pixel-level deterministic. To regenerate them, check
out the pre-fix build `0a9f83f^` and run
`python -m sebp data/subjects/subj_NN.png processed/subj_NN_standard.jpg --preset standard --seed 1`
for each subject.

## What was read, and the field-mapping caveat

The demo returns a **verdict panel**, not a raw API field. The number recorded as
`ai_probability` is the demo's big **"GenAI" panel percentage**; the verdict is
the demo's headline (`Likely AI-generated` → `ai`). This panel score is *assumed*
to correspond to the API field `type.ai_generated` consumed by
`eval/detectors/sightengine.py`, but **that mapping is UNVERIFIED** — no API key
was used, so the adapter's `_extract_ai_probability` path was never exercised
against a real response. The **model version is whatever SightEngine served on
2026-12-22**; the demo exposes no version string, and scores drift on retrain.

## Result (N = 4, `standard` preset, seed 1, 2026-12-22, pre-fix)

All four pristine subjects were flagged **Likely AI-generated** at baseline
(eligible = 4/4), so each had a verdict that *could* flip.

| id | before (GenAI) | verdict | after (GenAI) | verdict | Δ | flipped |
|---|---|---|---|---|---|---|
| subj_00 | 94% | Likely AI-generated | 90% | Likely AI-generated | −4 | no |
| subj_01 | 94% | Likely AI-generated | 91% | Likely AI-generated | −3 | no |
| subj_02 | 95% | Likely AI-generated | 81% | Likely AI-generated | −14 | no |
| subj_03 | 95% | Likely AI-generated | 94% | Likely AI-generated | −1 | no |

- **Mean AI-probability: 0.945 → 0.890** (mean Δ −0.055).
- **Flipped: 0 / 4** (flip rate over the eligible subset = 0.00).
- **Control row:** human-photo false-positive controls — **not measured** (keyless
  cap). Re-encode (`sigma0`) control — **not measured** (keyless cap). The
  `processed/subj_00_reencode_q90.jpg` file exists but was not scored.

Raw data: `results.json` (per-sample + aggregate + resolved config reference),
`results.csv`. Screenshots: `shots/<id>__before.png`, `shots/<id>__after.png`.

## How this lines up with the open detectors (honestly)

The two open detectors sat at opposite ends of the same `standard` preset:

- **Organika/sdxl-detector — collapsed wholly:** 11/11 eligible flipped, mean
  p(AI) 0.980 → 0.001.
- **UniversalFakeDetect (CLIP:ViT-L/14) — barely moved:** 1/9 eligible flipped,
  0.917 → 0.873.

On this small, keyless snapshot **SightEngine's `genai` lands at the resistant
end, with UFD — not with SDXL.** It flipped nothing (0/4) and its scores fell only
slightly (−5.5 pp mean), the opposite of the SDXL classifier's collapse. It is
*not* in the middle, and this note does not pretend it is. The one nuance worth
flagging rather than smoothing over: subj_02 dropped 14 points (95→81), so the
`standard` preset does move the score somewhat; whether a heavier preset
(`aggressive`) or a larger N would push any sample under the decision point is
**unmeasured** here and should not be inferred from four images.

## Caveats (read before citing any number)

- **One date, one snapshot.** 2026-12-22 only; the `genai` model version is
  unknown/unexposed and scores drift on retrain. If SightEngine retrains, every
  number here is stale.
- **The score field mapping is unverified** (web demo panel, no API key) — see
  above.
- **N = 4, no controls.** This cannot support a false-positive-rate claim or any
  per-sigma fragility curve; it is a directional before/after snapshot only.
- **Non-affiliated, unauthenticated** use of a public keyless demo. It certifies
  nothing and is shared for hardening, not as a scoreboard.

## Reproduce (vendor or any keyed party, against your own model)

```bash
pip install -e ".[eval,bench]"
export SIGHTENGINE_API_USER=...      # your credentials
export SIGHTENGINE_API_SECRET=...
python -m eval.run_eval  --manifest <your_manifest> --detector sightengine \
    --preset standard --out results/sightengine-standard-<YYYYMMDD> --render-cards
python -m bench.run_bench --manifest <your_manifest> --detector sightengine \
    --preset standard --sigmas 0.0,0.008,0.02,0.035,0.05 \
    --out results/sightengine-sweep-<YYYYMMDD> --plot
```

A keyed run (free tier: 50/day) would also complete the human-photo controls and
the re-encode control this keyless snapshot could not reach. If the adapter's
response-field mapping no longer matches the API, tell us and we will correct
`_extract_ai_probability`. Full disclosure draft:
[`disclosure/sightengine-report.md`](../../disclosure/sightengine-report.md).
