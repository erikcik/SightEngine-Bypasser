# DEFENSE: hardening detectors against these perturbations

This file is the point of the repository. It is written to the people who build
and operate AI-image detectors. The perturbation suite exists so you can measure
where your detector is brittle and then close the gap.

The numbers referenced below are produced by running `bench/` and `eval/`
against your own model. Where this document says `<pending>`, it is waiting on a
measured fragility curve; fill it from your run and keep the date.

## Headline: break the detector, then buy it back

The single most useful number here, measured on the primary detector
(`Organika/sdxl-detector`, 2026-12-22, post-fix): its recall on laundered fakes drops, and a
retrain on the *same* laundering recovers it.

| SDXL head | clean fake recall | post-laundering fake recall | laundered-real FPR |
|---|---|---|---|
| original (released) | 0.60 | **0.35** | 0.00 |
| hardened (retrained on laundered augmentation) | 0.95 | **0.95** | 0.15 |

The break is smaller than the pre-fix 0.60→0.05 because the post-fix laundering is
weaker; the recovery is near-total but has a cost, and that cost travels with the
number: **(1)** it hardens against the training preset only (`standard`); **(2)**
it raises the photo false-positive rate - laundered-real FPR goes 0.00→0.15 (the
original head's clean-real FPR is already 0.10); **(3)** the real class is
`cats_vs_dogs` only, not a broad natural-photo distribution. "Hardened" freezes the
ViT backbone and retrains a linear head on CLS features over **80 train + 20 test
per class**, real (`cats_vs_dogs`) / fake (`diffusiondb`), with the standard-preset
laundering as augmentation; a full fine-tune should do at least as well. Data:
`results/open-organika-sdxl-detector-20261222-postfix/harden_results.json`.

## 1. Which cue moves which detector

Run `python -m bench.run_bench --detector <yours> --sigmas 0,0.004,0.008,0.012,0.02,0.035,0.05`
and read the curve. Typical structure to look for:

- **Frequency-fingerprint / CNN classifiers** (keyed on periodic spectral peaks or
  learned pixel statistics) are exposed, but *which* cue moves them is detector-
  specific and must be measured, not assumed. On the primary SDXL classifier the
  cue that does the work is **additive Gaussian noise** (noise-only 5/11), while
  FFT magnitude matching alone is near-inert (1/11) and camera/JPEG alone moves the
  score least (2/11). If your detector's AI-probability drops most with the
  noise-only cue and barely changes with the noise stage off (`run_bench
  --no-noise`), it is relying on noise robustness; run
  `python -m bench.ablate --detector <yours>` to find your own ranking.
  Measured (2026-12-22, after the FFT brightness fix `0a9f83f`;
  `Organika/sdxl-detector`, 20 diffusiondb subjects, 11 flagged at baseline, mean
  p(AI) 0.98): the Gaussian-noise stage is now the **main driver**. Per-cue mean
  p(AI) over the flagged subset: noise-only 0.55 (5/11 flip), fft-only **0.94
  (1/11, near-inert)**, camera/JPEG-only 0.80 (2/11, the weakest), full-minus-noise
  **0.81 (2/11)**, full standard 0.53 (5/11, PNG). With the noise stage **off** the
  full `standard` preset flips only 3/11 (mean 0.980 -> 0.710, JPEG) - the opposite
  of the pre-fix reading, where the over-exposed FFT output flipped 10/11 with
  noise off. So the SDXL result is driven by Gaussian noise, with FFT-only and the
  whole non-noise pipeline near-inert - which corrects *both* the original "noise +
  JPEG laundering" hypothesis and the pre-fix "spectral reshaping dominates"
  reading (that was a brightness-bug artifact). The second-arm detector
  (`UniversalFakeDetect`, CLIP:ViT-L/14) now moves 4/9 under the full pipeline and
  is carried by a *different* cue - camera/JPEG-only 5/9 (its strongest), FFT-only
  0/9 - so **fragility is detector-specific: measure per detector, never pool.**
  Raw per-cue data: `results/open-organika-sdxl-detector-20261222-postfix/mechanism.json`.
- **Vendor snapshot (SightEngine `genai`, dated, keyless).** Measured 2026-12-22,
  after the FFT fix, through SightEngine's public web demo (unauthenticated,
  non-affiliated, model version whatever was live that day; GenAI panel score,
  API field mapping unverified). The anonymous cap (8 checks) left **3 complete
  before/after pairs** and a gated 4th: the `standard` preset flipped **0/3**,
  GenAI 94/94/95% → 93/91/95% (mean 94.3% → 93.0%), and one subject did not move.
  What it means for a defender: a semantic or provenance-like detector (this
  panel also names the generator family) was not reached on this snapshot by the
  pixel cues this pipeline adds - noise, spectral reshaping, camera/JPEG - so
  a pixel classifier's result neither predicts nor stands in for it; **test it
  separately**. That is a direction from N=3, not a robustness measurement: one date,
  no controls, no σ curve. Two confounds apply. (1) The "after" files are JPEGs
  with fabricated camera EXIF while the "before" files are pristine PNGs, so the
  delta mixes the pixel changes with a container and metadata change; a
  re-encode-only control separates them. (2) The subset is not row-aligned with the
  open detectors: subj_01 is flagged by neither at baseline, and only two of the
  four are in UniversalFakeDetect's flagged set. A keyed rerun (free tier, 50/day)
  is the way to add controls and a curve. Data:
  `results/vendor-sightengine-20261222-postfix/`; pre-fix history (over-exposed afters,
  not comparable): `results/vendor-sightengine-20261222-prefix/`; disclosure draft:
  `disclosure/sightengine-report.md`.
- **Texture-statistic detectors** (GLCM/LBP-style second-order features): the
  pipeline includes GLCM/LBP normalization and camera simulation stages, but **no
  GLCM/LBP detector was in the measured set, so their effect on such a detector is
  untested** here.
- **Learned CNN detectors** trained only on clean generator output: **untested
  beyond the two measured detectors** (the SDXL classifier and the CLIP-semantic
  UFD). Ablate with the single-stage configs to attribute the drop for your own:
  `python -m bench.ablate --detector <yours>`.

## 2. Which perturbations are cheap to augment against

All of them are cheap to add to a training/augmentation pipeline, which is why a
robust detector should already include them. The per-cue ablation
(`mechanism.json`, 2026-12-22, post-fix) sets the priorities: augment each cue on its own
and in combination, and rank the cues per detector, because the ranking differs
between detectors.

- **Gaussian noise** at a *range* of sigmas, not a single one. On the primary SDXL
  detector this is the cue that carries the result: noise alone flips 5/11 (mean
  p(AI) 0.55), and with the noise stage off the full `standard` preset flips only
  3/11. For a frequency-fingerprint head it is the most important augmentation.
- **Spectral reshaping** (FFT magnitude matching, phase jitter). After the
  brightness fix, FFT alone is **near-inert** on the SDXL detector (1/11, mean 0.94)
  and does nothing on UFD (0/9) - the pre-fix "FFT carries the collapse" number was
  an exposure artifact. Keep it in the augmentation set (a different detector may
  key on it), but do not weight it as the primary cue for these two.
- **JPEG recompression and camera-pipeline effects** at a range of qualities
  (the example aggressive preset uses q43-75 over 4 cycles), with demosaic
  round-trips, chromatic aberration, vignette, read/shot noise and mild motion
  blur. On the SDXL detector camera/JPEG alone is the weakest single cue (2/11,
  mean 0.80); on the CLIP-semantic UniversalFakeDetect it is the **strongest**
  (5/9). Include it, and measure where it ranks for your detector before weighting
  it.

## 3. What a hardened detector retrains with

Concretely, for the next training run:

1. **Frequency-domain augmentation.** Train on spectra after random high-pass
   perturbation and phase jitter so the classifier cannot depend on a brittle
   periodic peak surviving intact.
2. **Per-cue combination curriculum.** Add the spectral, camera/JPEG and noise
   stages as augmentations at the settings this tool uses, singly and in
   combination. Weight toward the cue the ablation shows carrying *your* detector:
   for the SDXL head that is Gaussian noise (noise-only 5/11; non-noise pipeline
   only 2/11), for the CLIP-semantic head it is camera/JPEG (5/9). Reserve a
   held-out "post-laundering" validation split so you can see the robustness gap
   close.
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

## 6. What the per-cue measurement here implies (2026-12-22, post-fix)

The ablation in `results/open-organika-sdxl-detector-20261222-postfix/mechanism.json`
sharpens the augmentation advice above from "add these perturbations" to:

- **Augment per cue, and know which cue carries your detector.** For the SDXL
  head, Gaussian noise is the cue that does the work (noise-only 5/11) while
  FFT-only is near-inert (1/11) and the non-noise pipeline barely moves it (2/11);
  a detector hardened only against FFT/JPEG would keep its exposure to noise. The
  noise-on/off ladder confirms it directly: with the Gaussian stage **disabled**
  the `standard` preset flips only 3/11 (vs 7/11 with noise on) and `aggressive`
  0/11 (vs 8/11) - the **noise term, not the preset's camera/FFT/JPEG strength,
  sets the SDXL result** (the inverse of the pre-fix reading, which was driven by a
  brightness artifact). Still put every cue and its combinations in the set, but
  weight toward the one that moves your detector. Noise-off runs:
  `results/open-organika-sdxl-detector-{light,standard,aggressive}-nonoise-20261222-postfix/`.
- **Augment per detector.** The same pipeline dents the SDXL classifier (7/11,
  via noise) and moves the CLIP-semantic probe (4/9, via camera/JPEG) through
  *different* cues. A curriculum tuned to one detector's weak cue does nothing for
  another's; measure and augment each to its own weak cue.
- **Non-additivity breaks single-cue ensembles.** Cues interact and can cancel:
  on the CLIP probe, camera-only flips 5/9 but adding FFT restores it to 0/9. An
  ensemble of heads that all read the *same* cue type is therefore not a defence -
  the attacker picks the cue, or cue combination, the whole ensemble shares.
  Ensemble across *independent* cue types and validate against cue combinations,
  not single axes.
