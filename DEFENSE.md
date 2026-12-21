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
  peaks from the generator's upsampler) are the most exposed. The spectral stage
  (FFT magnitude matching plus phase perturbation) is what reshapes those peaks,
  and together with the rest of the pipeline it carries the collapse. Additive
  Gaussian noise only partly masks them, and the camera/JPEG stage alone moves
  the score least. If your detector's AI-probability is already low with the
  noise stage off (`run_bench --no-noise`) and the fft-only cue moves it most
  (`python -m bench.ablate --detector <yours>`), it is relying on this cue.
  Measured (2026-12-22, `Organika/sdxl-detector`, 20 diffusiondb subjects, 11
  flagged at baseline, mean p(AI) 0.98): there is **no Gaussian-noise collapse
  threshold** - the detector is already below 0.5 with the noise stage off (full
  `standard` preset, `--no-noise`: mean p 0.980 -> 0.109 over the flagged subset,
  10/11 flipped; the ablation's 9/11 is the same settings saved as PNG instead of
  JPEG). Per-cue mean p(AI) over the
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
  the combination (spectral reshaping + camera sim/JPEG, with or without noise)
  more than under any single stage. Ablate with the single-stage configs to
  attribute the drop: `python -m bench.ablate --detector <yours>`.

## 2. Which perturbations are cheap to augment against

All of them are cheap to add to a training/augmentation pipeline, which is why a
robust detector should already include them. The per-cue ablation
(`mechanism.json`, 2026-12-22) sets the priorities: augment each cue on its own
and in combination, and rank the cues per detector family, because the
ranking flips between families.

- **Spectral reshaping** (FFT magnitude matching, phase jitter). On the primary
  SDXL detector this is the stage that carries the collapse: FFT alone flips
  5/11 (mean p(AI) 0.46), and the full-minus-noise ablation flips 9/11. For a
  frequency-fingerprint head it is the most important augmentation.
- **Gaussian noise** at a *range* of sigmas, not a single one. It is a partial
  cue (alone 5/11, mean 0.55), and switching it off moves the `standard` preset
  by one flip (10/11 vs 11/11), so it belongs in the set but cannot stand in
  for the spectral stage.
- **JPEG recompression and camera-pipeline effects** at a range of qualities
  (the example aggressive preset uses q43-75 over 4 cycles), with demosaic
  round-trips, chromatic aberration, vignette, read/shot noise and mild motion
  blur. On the SDXL detector camera/JPEG alone is the weakest single cue (2/11,
  mean 0.80); on the CLIP-semantic UniversalFakeDetect it is the strongest
  (5/9), and adding FFT on top cancels it (0/9). Include it, and measure where
  it ranks for your detector family before weighting it.

## 3. What a hardened detector retrains with

Concretely, for the next training run:

1. **Frequency-domain augmentation.** Train on spectra after random high-pass
   perturbation and phase jitter so the classifier cannot depend on a brittle
   periodic peak surviving intact.
2. **Per-cue combination curriculum.** Add the spectral, camera/JPEG and noise
   stages as augmentations at the settings this tool uses, singly and in the
   combinations the ablation shows working together (for the SDXL head,
   spectral + camera/JPEG: the full-minus-noise ablation flips 9/11). Weight
   it toward the cue combination that collapses your detector family, not
   toward noise. Reserve a held-out "post-laundering" validation split so you
   can see the robustness gap close.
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
