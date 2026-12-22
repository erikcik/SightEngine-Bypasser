# Robustness report: the `genai` AI-image detector under camera-like perturbation

**Status:** POST-PUBLICATION COURTESY NOTICE. The repository and this report are
**already public** (https://github.com/erikcik/SightEngine-Bypasser); this is not a
pre-publication hold. It reports a dated black-box snapshot taken through the
public, keyless web demo; it contains no credentialed API measurement (no key was
used). The vendor values were transcribed by hand from the demo's panel, and one
reading (subj_02 after) is archived as a screenshot. The open-detector runs under
`results/open-*` carry the main robustness characterisation on models we are
authorised to test; the SightEngine snapshot (Appendix A) extends it to a third
data point so the effect is not read off two chosen checkpoints alone.

**To:** SightEngine — security / ML contact.
**From:** Maintainer of the SightEngine-Bypasser detector-robustness benchmark
(https://github.com/erikcik/SightEngine-Bypasser). Independent; **not affiliated
with, endorsed by, or sponsored by SightEngine.**
**Dates:** the SightEngine snapshot of record was taken **2026-12-22** through the
keyless demo, after a fix to an FFT brightness bug in our pipeline (commit
`0a9f83f`; it had over-exposed the outputs and inflated the effect), so its "after"
images come from the same fixed pipeline as the post-fix 2026-12-22 open-detector numbers
below. An earlier 2026-12-22 snapshot, taken before the fix, used the pre-fix, over-exposed images; it is
kept as history in Appendix A and is not comparable.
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
constructive half is in `DEFENSE.md`, ordered by what the open-detector data
supports: Gaussian-noise augmentation first for the SDXL classifier (its strongest
single cue), an independent camera/JPEG validation case for UniversalFakeDetect
(its strongest), then a **per-cue combination curriculum** and ensembles checked
for joint failures. Whether noise augmentation alone recovers recall is untested.
We are sharing a snapshot of `genai` so you can decide whether it needs that
work.

## Read the open-detector shape first (so our vendor numbers mean something)

Before the three SightEngine pairs, here is the same `standard` preset measured on
two **open** detectors we can test exhaustively (20 pristine `poloclub/diffusiondb`
subjects, CC0; reported per detector, never pooled; **post-fix, 2026-12-22**). This
is the shape to compare against:

| detector | flagged AI at baseline | mean p(AI) before | mean p(AI) after | flipped |
|---|---|---|---|---|
| Organika/sdxl-detector | 11/20 (55%) | 0.980 | 0.439 | **7/11 (64%)** |
| UniversalFakeDetect (CLIP:ViT-L/14) | 9/20 (45%) | 0.917 | 0.614 | **4/9 (44%)** |

The SDXL classifier is **dented, not collapsed**, and the CLIP-semantic detector
now **moves moderately**, with *different* strongest cues. Mechanism (open runs):
for SDXL the strongest single cue is **Gaussian noise** (noise-only 5/11), while
camera/JPEG alone flips 2/11 and FFT reshaping alone is the weakest (1/11); for
UFD the strongest single cue is **camera/JPEG** (5/9; 4/9 with the spectral and
uniform-perturbation stages added) and FFT does nothing (0/9). (The pre-fix reading, which had
FFT "carrying the collapse" at 11/11, was an artifact of the brightness bug.) Full
per-cue data:
`results/open-organika-sdxl-detector-20261222-postfix/mechanism.json`. A new
linear head on the frozen Swin backbone, trained with the laundering as
augmentation, recovers SDXL recall on laundered fakes **0.60 → 0.35 → 0.95** (at
the cost of a laundered-real false-positive rate of 0.15); it also reads a
different feature from the released head, so the gain is not attributable to
augmentation alone.

## Summary of the `genai` snapshot (detail in Appendix A)

On 2026-12-22, four images that `genai` flagged as AI-generated were scored before
and after the post-fix `standard` preset; the anonymous cap refused the last check,
so there are **3 complete pairs**. Scores went 0.94/0.94/0.95 → 0.93/0.91/0.95
(mean **0.943 → 0.930**, Δ −0.013), **0 of 3** flipped below the demo's "Likely
AI-generated" verdict, and one image (subj_02) did not move. That is a direction,
not a robustness measurement: a single date, N=3, no controls, no σ curve. Two
confounds apply. (1) The "after" files are JPEGs carrying fabricated camera EXIF,
while the "before" files are pristine PNGs, so the delta mixes the pixel changes
with a container and metadata change; a re-encode-only control would separate
them. (2) The subset is not row-aligned with the open detectors above: subj_01 is
flagged by neither open detector at baseline, and only two of the four are in
UniversalFakeDetect's flagged set. So we do not claim `genai` behaves like either
open detector; we report that this preset did not move it on these three images.
This is a dated snapshot of one model and is expected to drift.

## Method

1. **Subjects:** 4 pristine Stable-Diffusion images from `poloclub/diffusiondb`
   part-000001 (CC0-1.0), ids `subj_00`–`subj_03`, sha256-verified against the
   `results/open-*` manifests. All four were classified AI-generated by `genai` at
   baseline; the after-check for subj_03 was refused by the anonymous cap.
2. **Perturbation:** the post-fix `standard` preset (noise σ = 0.02 of 255, FFT
   reshaping, light spatial perturbation, 2× JPEG q70–88 + sensor simulation),
   seed 1. Exact resolved config:
   `results/vendor-sightengine-20261222-postfix/resolved_config_standard.json`.
3. **Scoring:** each image scored **before** (pristine) and **after** (processed)
   through the public web demo, reading the demo's **"GenAI" panel percentage** and
   headline verdict. **No API key and no account were used.**

## Appendix A - the `genai` snapshot (N = 3 complete pairs, post-fix `standard`, seed 1, 2026-12-22)

| id | GenAI before | GenAI after | Δ | verdict before → after | flipped |
|---|---|---|---|---|---|
| subj_00 | 0.94 | 0.93 | −0.01 | AI → AI | no |
| subj_01 | 0.94 | 0.91 | −0.03 | AI → AI | no |
| subj_02 | 0.95 | 0.95 | 0.00 | AI → AI | no |
| subj_03 | 0.95 | gated | - | AI → gated | - |
| **mean (3 pairs)** | **0.943** | **0.930** | **−0.013** | - | **0/3** |

A per-σ fragility curve (0.008 / 0.02 / 0.035 / 0.05) was **not measured**: the
anonymous cap refused the 8th of the 8 planned checks (4 subjects × before/after),
so 7 completed; the pre-fix run earlier that day had completed all 8.
Attachments: `results/vendor-sightengine-20261222-postfix/results.json`,
`results.csv`, and two demo screenshots under `shots/` (the subj_02 after verdict
panel and the cap screen on the subj_03 after check).

**Pre-fix history (2026-12-22, not comparable).** An earlier keyless snapshot ran
the pre-fix, over-exposed "after" images (SSIM ~0.34) through the same demo: 0/4
flipped, mean 0.945 → 0.890, one 14-point drop (subj_02). Those afters are a
different image set, so the two snapshots should not be compared or pooled. Data:
`results/vendor-sightengine-20261222-prefix/`.

## Limitations (please weigh these before acting on the numbers)

- **One date, one unexposed model version**; scores drift on retrain.
- **Score-field mapping is unverified.** We read the demo's "GenAI" panel value and
  *assume* it corresponds to the API field `type.ai_generated`; with no key we
  never exercised that path. If it differs, tell us and we will fix
  `eval/detectors/sightengine.py`.
- **N = 3, and no controls.** The anonymous cap stopped us at 3 complete pairs,
  before the human-photo false-positive controls and the re-encode (`sigma0`)
  control. **We could not test controls against your model; a keyed rerun on your
  free tier (50/day) would let us** - this missing evidence is exactly what a key
  would supply.
- **Re-encode/EXIF confound.** The "after" images are JPEGs carrying fabricated
  camera EXIF (`PurinCamera`, `Model420X`, `NovaImageProcessor`) while the
  "before" images are pristine PNGs. The −0.013 delta therefore mixes the pixel
  changes with a PNG→JPEG + metadata change; only a re-encode-only control (not
  runnable keyless) separates them.
- **Subset not row-aligned with the open detectors.** subj_01 is flagged by
  neither open detector at baseline, and only two of the four (subj_02, subj_03)
  are in UniversalFakeDetect's flagged set, so the vendor rows cannot be read
  against the open-detector rows subject by subject.
- Non-affiliated, keyless, directional snapshot — not a certification and not a
  per-threshold claim.

## What we're asking

1. **Confirm or correct the shape:** does `genai` behave as this snapshot
   suggests (unmoved by the post-fix `standard` preset on these three pairs, with
   single-digit drops), and is the GenAI panel value the right field to read?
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
