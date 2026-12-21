# DEFENSE: hardening detectors against these perturbations

This file is the point of the repository. It is written to the people who build
and operate AI-image detectors. The perturbation suite exists so you can measure
where your detector is brittle and then close the gap.

The numbers referenced below are produced by running `bench/` and `eval/`
against your own model. Where this document says `<pending>`, it is waiting on a
measured fragility curve; fill it from your run and keep the date.

## Headline: break the detector, then buy it back

The single most useful number here, measured on the primary detector
(`Organika/sdxl-detector`): its recall on laundered fakes collapses, and a
retrain on the *same* laundering recovers it.

| SDXL head | clean fake recall | post-laundering fake recall |
|---|---|---|
| original (released) | 0.60 | **0.05** |
| hardened (retrained on laundered augmentation) | 0.85 | **0.85** |

Caveat: "hardened" freezes the ViT backbone and retrains a linear head on CLS
features over an 80/20 real (`cats_vs_dogs`) / fake (`diffusiondb`) split, with
the standard-preset laundering as augmentation; a full fine-tune should do at
least as well. Data:
`results/open-organika-sdxl-detector-20261222/harden_results.json`.

## 1. Which cue collapses under which perturbation

Run `python -m bench.run_bench --detector <yours> --sigmas 0,0.004,0.008,0.012,0.02,0.035,0.05`
and read the curve. Typical structure to look for:

- **Frequency-fingerprint detectors** (classifiers keyed on periodic spectral
  peaks from the generator's upsampler) are the most exposed. Additive Gaussian
  noise raises the noise floor across the high-frequency band; a JPEG cycle then
  removes residual periodic structure. If your detector's AI-probability drops
  sharply as sigma crosses some threshold, it is relying on this cue.
  Measured (2026-12-22, `Organika/sdxl-detector`, 20 diffusiondb subjects, 11
  flagged at baseline, mean p(AI) 0.98): there is **no Gaussian-noise collapse
  threshold** - the detector is already below 0.5 at sigma = 0 (full preset with
  noise *off*: mean p 0.98 -> 0.06, 10/11 flipped). Per-cue mean p(AI) over the
  flagged subset: noise-only 0.55 (5/11 flip), fft-only 0.46 (5/11),
  camera/JPEG-only 0.80 (2/11, the **weakest** cue), full-minus-noise 0.15
  (9/11), full standard 0.005 (11/11). So the collapse is driven by FFT reshaping
  and the *combination* of stages, not by Gaussian noise and not by JPEG alone -
  which corrects the "noise + JPEG laundering" hypothesis in the README. The
  second-arm detector (`UniversalFakeDetect`, CLIP:ViT-L/14) barely moves under
  the full pipeline (1/9 flipped) and its cues partly cancel (camera-only 5/9, but
  +FFT back to 0/9), so **fragility is detector-specific: measure per detector,
  never pool.** Raw per-cue data:
  `results/open-organika-sdxl-detector-20261222/mechanism.json`.
- **Vendor snapshot (SightEngine `genai`, dated, keyless).** A third, black-box
  data point confirms the "measure per detector" point from the resistant side.
  Measured 2026-12-22 through SightEngine's public web demo (unauthenticated,
  non-affiliated, model version whatever was live that day; GenAI panel score,
  API field mapping unverified): on **N = 4** diffusiondb subjects all flagged
  AI-generated at baseline (mean GenAI 0.945), the full `standard` preset left
  **0/4 flipped**, mean 0.945 → 0.890 (Δ −0.055). So `genai` behaves like
  `UniversalFakeDetect`, **not** like the SDXL classifier - it resists the same
  pixel-level laundering that collapses the frequency-fingerprint head. Scope is
  thin on purpose: the anonymous demo caps at 8 checks (spent on 4×before/after),
  so false-positive and re-encode controls are **unmeasured** and there is no
  per-σ curve; a keyed rerun (free tier, 50/day) would supply both. Data:
  `results/vendor-sightengine-20261222/`; disclosure draft:
  `disclosure/sightengine-report.md`.
- **Texture-statistic detectors** (GLCM/LBP-style second-order features) move
  under the GLCM/LBP normalization stages when a real-photo reference is
  supplied, and under the camera simulation.
- **Learned CNN detectors** trained only on clean generator output degrade under
  the combination (noise + JPEG + camera sim) more than under any single stage.
  Ablate with single-stage presets to attribute the drop.

## 2. Which perturbations are cheap to augment against

All of them are cheap to add to a training/augmentation pipeline, which is why a
robust detector should already include them:

- **Gaussian noise** at a *range* of sigmas spanning the collapse point you
  measured. Do not augment at a single sigma; augment across the interval.
- **JPEG recompression** at a range of qualities (the example aggressive preset
  uses q43-75 over 4 cycles). Chained low-quality JPEG is the single most
  effective laundering step here and the single most important augmentation.
- **Camera-pipeline effects**: demosaic round-trips, chromatic aberration,
  vignette, read/shot noise, mild motion blur.

## 3. What a hardened detector retrains with

Concretely, for the next training run:

1. **Frequency-domain augmentation.** Train on spectra after random high-pass
   perturbation and phase jitter so the classifier cannot depend on a brittle
   periodic peak surviving intact.
2. **Noise + JPEG curriculum.** Add a Gaussian-noise + multi-cycle JPEG
   augmentation at the sigmas and qualities this tool uses, centred on the
   collapse point you measured. Reserve a held-out "post-laundering" validation
   split so you can see the robustness gap close.
3. **Ensembling across cues.** A detector that fuses a frequency head, a
   learned-texture head, and a spatial-artifact head is harder to collapse with a
   single perturbation axis than any one head alone. Measure each head
   separately against the sweep to find the weakest.
4. **Train against the perturbation's own signature.** These outputs carry a
   detectable fingerprint of their own (flattened/elevated HF noise floor,
   JPEG-cycle artifacts). Include processed images as a labelled class so the
   detector can learn "this has been laundered".

## 4. The structural point: provenance is a different question

Pixel forensics (what this tool stresses) and cryptographic provenance (C2PA /
Content Credentials) answer different questions, and **neither substitutes for
the other**:

- Pixel forensics asks: *does this image look generated?* It is probabilistic,
  degrades under processing, and drifts with model updates - exactly the
  fragility this tool measures.
- Provenance asks: *is this image accompanied by a valid signed statement of how
  it was made?* It does not live in the pixels, so nothing in this pipeline
  affects a valid signature. But it only covers content that was signed at
  creation and whose chain survived, so it cannot answer the question for the
  vast unsigned majority.

A resilient integrity posture uses both: provenance to *confirm* signed content,
pixel forensics (hardened as above) to *triage* unsigned content, and neither
treated as sufficient alone. If your product currently rests on a single pixel
classifier, the fragility curve this tool draws is the argument for adding the
other layers.

## 5. Reproduce and re-measure

Robustness is not a one-time checkbox. Re-run the sweep after each retrain,
keep the dated `results.json`, and watch the collapse point move. The intended
end state is a detector whose fragility curve stays flat across the sigma range
this tool sweeps.

## 6. What the per-cue measurement here implies (2026-12-22)

The ablation in `results/open-organika-sdxl-detector-20261222/mechanism.json`
sharpens the augmentation advice above from "add these perturbations" to:

- **Augment per cue, not per single perturbation.** Gaussian noise alone flips
  only 5/11 of the primary detector's eligible subjects; training against noise
  alone teaches the *wrong* invariance and misses the cue that actually carries
  the collapse (FFT/spectral reshaping, and the combinations). Put each cue -
  spectral reshaping, JPEG/camera, noise - **and their combinations** in the
  augmentation set. The noise-on/off ladder confirms this directly: with the
  Gaussian stage **disabled** the `standard` preset still flips 10/11 (vs 11/11
  with noise on), and at the `light` preset the flip count is identical with or
  without noise (3/11) - the **preset level (camera/FFT/JPEG strength), not the
  noise term, sets the collapse**. A detector hardened only against Gaussian
  noise would keep its exposure to the cue that does the work. Noise-off runs:
  `results/open-organika-sdxl-detector-{light,standard,aggressive}-nonoise-20261222/`.
- **Augment per detector family.** The same pipeline collapses the SDXL
  classifier (11/11) but barely moves the CLIP-semantic probe (1/9). A curriculum
  tuned to one family's weak cue does nothing for another's; measure and augment
  each family to its own weak cue.
- **Non-additivity breaks single-cue ensembles.** Cues interact and can cancel:
  on the CLIP probe, camera-only flips 5/9 but adding FFT restores it to 0/9. An
  ensemble of heads that all read the *same* cue type is therefore not a defence -
  the attacker picks the cue, or cue combination, the whole ensemble shares.
  Ensemble across *independent* cue types and validate against cue combinations,
  not single axes.
