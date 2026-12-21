# Robustness report: the `genai` AI-image detector under camera-like perturbation

**Status:** POST-PUBLICATION COURTESY NOTICE. The repository and this report are
**already public** (https://github.com/erikcik/SightEngine-Bypasser); this is not a
pre-publication hold. It reports a dated black-box snapshot taken through the
public, keyless web demo; it contains no credentialed API measurement (no key was
used) and nothing is hand-entered or fabricated. The open-detector runs under
`results/open-*` carry the main robustness characterisation on models we are
authorised to test; the SightEngine snapshot (Appendix A) extends it to a third
data point so the effect is not read off two chosen checkpoints alone.

**To:** SightEngine — security / ML contact.
**From:** Maintainer of the SightEngine-Bypasser detector-robustness benchmark
(https://github.com/erikcik/SightEngine-Bypasser). Independent; **not affiliated
with, endorsed by, or sponsored by SightEngine.**
**Dates:** the SightEngine snapshot was taken **2026-12-22** through the keyless
demo; the open-detector figures were **re-measured 2026-12-23** after a fix to an
FFT brightness bug in our pipeline (commit `0a9f83f`; it had over-exposed the
outputs and inflated the effect). **The SightEngine snapshot predates that fix** —
its "after" images used the over-exposed pipeline — so it is not directly
comparable to the 2026-12-23 open-detector numbers below.
**Model under test:** `genai` (AI-generated image detection), as served on the
public demo on the measurement date. The demo exposes no version string; treat
this as a dated snapshot that will drift when you retrain.
**Publication status:** this snapshot is **already published** as a dated case note
in the public repository. This notice is the coordinated-disclosure courtesy: you
are welcome to confirm, correct, or ask us to revise specifics, and a reply can
change what the published note says. **Absence of a reply is not read as a veto or
an endorsement**, and we will update or retract to match any correction you send.

## Why you are reading this

Pixel-based AI-image detectors key on cues (frequency fingerprints, texture
statistics, learned CNN features) that camera-like post-processing can degrade.
This benchmark measures *where* a detector is brittle so it can be hardened; the
constructive half is in `DEFENSE.md` (frequency-domain augmentation, a **per-cue
combination curriculum** — each cue singly and in combination, weighted to the cue
that actually moves your detector — cue ensembling, and training against the
perturbation's own signature). We are sharing a snapshot of `genai` so you can
decide whether it needs that work.

## Read the open-detector shape first (so our vendor numbers mean something)

Before the four SightEngine points, here is the same `standard` preset measured on
two **open** detectors we can test exhaustively (20 pristine `poloclub/diffusiondb`
subjects, CC0; reported per detector, never pooled; **post-fix, 2026-12-23**). This
is the shape to compare against:

| detector | flagged AI at baseline | mean p(AI) before | mean p(AI) after | flipped |
|---|---|---|---|---|
| Organika/sdxl-detector | 11/20 (55%) | 0.980 | 0.439 | **7/11 (64%)** |
| UniversalFakeDetect (CLIP:ViT-L/14) | 9/20 (45%) | 0.917 | 0.614 | **4/9 (44%)** |

The SDXL classifier is **dented, not collapsed**, and the CLIP-semantic detector
now **moves moderately** — through *different* cues. Mechanism (open runs): for
SDXL the effect is driven by **Gaussian noise** (noise-only 5/11) while FFT
reshaping alone is **near-inert** (1/11) and camera/JPEG alone is the weakest
(2/11); for UFD the strongest single cue is **camera/JPEG** (5/9) and FFT does
nothing (0/9). (The pre-fix reading, which had FFT "carrying the collapse" at
11/11, was an artifact of the brightness bug.) Full per-cue data:
`results/open-organika-sdxl-detector-20261223/mechanism.json`. A linear head
retrained on the laundering (frozen backbone) recovers SDXL recall on laundered
fakes **0.60 → 0.35 → 0.95** (at the cost of a laundered-real false-positive rate
of 0.15) — i.e. this is cheap to augment against.

## Summary of the `genai` snapshot (detail in Appendix A)

On **N = 4** images that `genai` initially flagged as AI-generated (mean reported
GenAI score **0.945**), applying the (pre-fix) `standard` preset reduced the mean
reported GenAI score to **0.890** (mean Δ −0.055) and flipped **0 of 4** below the
demo's "Likely AI-generated" verdict. **Caveat: this snapshot predates the FFT fix**
— the "after" images used the over-exposed pipeline, and the before/after delta
also contains a PNG→JPEG re-encode plus fabricated-EXIF change (the "before" is a
pristine PNG), so a re-encode-only control is needed to separate laundering from
re-encoding. Against the matching **pre-fix** open numbers, `genai` sat at the
resistant end with UniversalFakeDetect; that comparison is historical now that the
fix has weakened the open effect. One sample (subj_02) fell 14 points (0.95 →
0.81), so the preset was not inert; whether the fixed (photographic) preset, a
heavier one, or larger N reaches the decision point is **unmeasured**. This is a
dated snapshot of one model and is expected to drift.

## Method

1. **Subjects:** 4 pristine Stable-Diffusion images from `poloclub/diffusiondb`
   part-000001 (CC0-1.0), ids `subj_00`–`subj_03`, sha256-verified against the
   `results/open-*` manifests. All four were classified AI-generated by `genai` at
   baseline.
2. **Perturbation:** the `standard` preset (noise σ = 0.02 of 255, FFT reshaping,
   light spatial perturbation, 2× JPEG q70–88 + sensor simulation), seed 1. Exact
   resolved config: `results/vendor-sightengine-20261222/resolved_config_standard.json`.
3. **Scoring:** each image scored **before** (pristine) and **after** (processed)
   through the public web demo, reading the demo's **"GenAI" panel percentage** and
   headline verdict. **No API key and no account were used.**

## Result (N = 4, `standard`, seed 1, 2026-12-22)

| id | GenAI before | GenAI after | Δ | verdict before → after | flipped |
|---|---|---|---|---|---|
| subj_00 | 0.94 | 0.90 | −0.04 | AI → AI | no |
| subj_01 | 0.94 | 0.91 | −0.03 | AI → AI | no |
| subj_02 | 0.95 | 0.81 | −0.14 | AI → AI | no |
| subj_03 | 0.95 | 0.94 | −0.01 | AI → AI | no |
| **mean** | **0.945** | **0.890** | **−0.055** | — | **0/4** |

A per-σ fragility curve (0.008 / 0.02 / 0.035 / 0.05) was **not measured**: the
anonymous demo caps at 8 checks, which were spent on 4 subjects × before/after.
Attachments: `results/vendor-sightengine-20261222/results.json`,
`results.csv`, and before/after demo screenshots under `shots/`.

## Limitations (please weigh these before acting on the numbers)

- **One date, one unexposed model version**; scores drift on retrain.
- **Score-field mapping is unverified.** We read the demo's "GenAI" panel value and
  *assume* it corresponds to the API field `type.ai_generated`; with no key we
  never exercised that path. If it differs, tell us and we will fix
  `eval/detectors/sightengine.py`.
- **N = 4, and no controls.** The anonymous cap stopped us before the human-photo
  false-positive controls and the re-encode (`sigma0`) control. **We could not
  test controls against your model; a keyed rerun on your free tier (50/day) would
  let us** — this missing evidence is exactly what a key would supply.
- **Pre-fix pipeline + re-encode/EXIF confound.** The "after" images used the
  over-exposed (pre-fix) pipeline, and are JPEGs carrying fabricated camera EXIF
  while the "before" images are pristine PNGs. The −0.055 delta therefore mixes the
  laundering with a PNG→JPEG + metadata change; only a re-encode-only control (not
  runnable keyless) separates them.
- Non-affiliated, keyless, directional snapshot — not a certification and not a
  per-threshold claim.

## What we're asking

1. **Confirm or correct the shape:** does `genai` behave as this snapshot
   suggests (resistant to the `standard` preset on these four), and is the GenAI
   panel value the right field to read?
2. **Re-run on your side** with the reproduction below (keyed), ideally including
   the controls we could not reach, and **again after any retrain** — we will
   update or retract the published snapshot to match.
3. Tell us if you want any specifics revised; the published note is live and we
   will edit or retract it to match any correction you send.

## Reproduction (your credentials; nothing depends on us)

```bash
pip install -e ".[eval,bench]"
export SIGHTENGINE_API_USER=...
export SIGHTENGINE_API_SECRET=...
python -m eval.run_eval  --manifest your_manifest.yaml --detector sightengine \
    --preset standard --out results/sightengine-genai --render-cards
python -m bench.run_bench --manifest your_manifest.yaml --detector sightengine \
    --preset standard --sigmas 0.0,0.008,0.02,0.035,0.05 \
    --out results/sightengine-sweep --plot
```
