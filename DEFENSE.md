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
Swin backbone and fits a new linear head over **80 train + 20 test per class**,
real (`cats_vs_dogs`) / fake (`diffusiondb`), with the standard-preset laundering
as augmentation. The new head reads token 0 of the last hidden state (Swin has no
CLS token, despite the "CLS features" note in the committed result file); the released head
reads the pooled output. Corpus, feature and head all changed, so the gain cannot
be credited to augmentation alone. Whether a full fine-tune does as well is
untested. Data:
`results/open-organika-sdxl-detector-20261222-postfix/harden_results.json`.

## 1. Which cue moves which detector

Run `python -m bench.run_bench --detector <yours> --sigmas 0,0.004,0.008,0.012,0.02,0.035,0.05`
and read the curve. Typical structure to look for:

- **Swin and CLIP-ViT classifiers** (the two measured: the Swin-based
  `Organika/sdxl-detector` and the CLIP-ViT-L/14 UniversalFakeDetect probe) are
  exposed, but *which* cue moves them is detector-specific and must be measured,
  not assumed. On the primary SDXL classifier the strongest single cue is
  **additive Gaussian noise** (noise-only 5/11), while FFT magnitude matching alone
  moves it least (1/11) and camera/JPEG alone flips 2/11. If your detector's
  AI-probability drops most with the noise-only cue and changes less with the
  noise stage off (`run_bench --no-noise`), noise is its weak point; run
  `python -m bench.ablate --detector <yours>` to find your own ranking.
  Measured (2026-12-22, after the FFT brightness fix `0a9f83f`;
  `Organika/sdxl-detector`, 20 diffusiondb subjects, 11 flagged at baseline, mean
  p(AI) 0.98): the Gaussian-noise stage is now the **strongest single cue**.
  Per-cue mean p(AI) over the flagged subset: noise-only 0.55 (5/11 flip),
  fft-only **0.94 (1/11, the weakest)**, camera/JPEG-only 0.80 (2/11),
  full-minus-noise **0.81 (2/11)**, full standard 0.53 (5/11, PNG). With the noise
  stage **off** the full `standard` preset still flips 3/11 (mean 0.980 -> 0.710,
  JPEG) - fewer than with noise on (7/11), and the opposite of the pre-fix reading,
  where the over-exposed FFT output flipped 10/11 with noise off. So noise is the
  strongest SDXL cue and the non-noise stages contribute less (3/11 JPEG, 2/11
  PNG) - which corrects *both* the original "noise + JPEG laundering" hypothesis and
  the pre-fix "spectral reshaping dominates" reading (that was a brightness-bug
  artifact). The second-arm detector (`UniversalFakeDetect`, CLIP:ViT-L/14) now
  moves 4/9 under the full pipeline, and its strongest single cue is a *different*
  one - camera/JPEG-only 5/9; with the spectral and uniform-perturbation stages added, 4/9;
  FFT-only 0/9 - so **fragility is detector-specific: measure per detector, never
  pool.** Raw per-cue data:
  `results/open-organika-sdxl-detector-20261222-postfix/mechanism.json`.
- **Vendor snapshot (SightEngine `genai`, dated, keyless).** Measured 2026-12-22,
  after the FFT fix, through SightEngine's public web demo (unauthenticated,
  non-affiliated, model version whatever was live that day; GenAI panel score
  transcribed by hand, API field mapping unverified). The anonymous cap refused the
  8th check, so 7 completed (the pre-fix run that day had completed 8), leaving
  **3 complete before/after pairs** and a gated 4th: the `standard` preset flipped
  **0/3**, GenAI 94/94/95% → 93/91/95% (mean 94.3% → 93.0%), and one subject did
  not move. What it means for a defender: an open detector's result neither
  predicts nor stands in for a vendor model's; **test each separately**. No
  inference about the vendor model's architecture follows from these three pairs.
  That is a direction from N=3, not a robustness measurement: one date,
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
- **CNN detectors** trained only on clean generator output: **untested** (neither
  measured detector is a CNN; one is Swin, one a probe on CLIP-ViT). Ablate with
  the single-stage configs to attribute the drop for your own:
  `python -m bench.ablate --detector <yours>`.

## 2. Which perturbations are cheap to augment against

All of them are cheap to add to a training/augmentation pipeline, which is why a
robust detector should already include them. The per-cue ablation
(`mechanism.json`, 2026-12-22, post-fix) sets the priorities: augment each cue on its own
and in combination, and rank the cues per detector, because the ranking differs
between detectors.

- **Gaussian noise** at a *range* of sigmas, not a single one. On the primary SDXL
  detector this is the strongest single cue: noise alone flips 5/11 (mean p(AI)
  0.55), and with the noise stage off the full `standard` preset flips 3/11 instead
  of 7/11. For the SDXL head it is the first augmentation to test.
- **JPEG recompression and camera-pipeline effects** at a range of qualities
  (the example aggressive preset uses q43-75 over 4 cycles), with demosaic
  round-trips, chromatic aberration, vignette, read/shot noise and mild motion
  blur. On the CLIP-based UniversalFakeDetect this is the **strongest** single cue
  (5/9); on the SDXL detector camera/JPEG alone flips 2/11 (mean 0.80). Include it,
  and measure where it ranks for your detector before weighting it.
- **Spectral reshaping** (FFT magnitude matching, phase jitter). After the
  brightness fix, FFT alone is the **weakest** measured cue on both detectors
  (SDXL 1/11, mean 0.94; UFD 0/9) - the pre-fix "FFT carries the collapse" number
  was an exposure artifact. Keep it in the augmentation set (a different detector
  may key on it), but do not weight it as the primary cue for these two.

## 3. What a hardened detector retrains with

Concretely, for the next training run, in the order the measurements support:

1. **Noise augmentation first, for the SDXL head.** Gaussian noise is its strongest
   single cue (noise-only 5/11; FFT-only 1/11; the non-noise pipeline 2/11 PNG,
   3/11 JPEG). Start with a controlled comparison: clean training against training
   with Gaussian noise applied to both classes, holding split, features, head and
   optimisation fixed, then compare noise alone with the full augmentation.
   **Whether noise augmentation alone recovers recall is untested** - the recovery
   above trained on the full `standard` preset.
2. **An independent camera/JPEG validation case, for UFD.** Camera simulation with
   JPEG is UFD's strongest single cue (5/9), and the full pipeline without Gaussian
   noise still flips 4/9. Keep it as a separate validation case, and vary JPEG
   quality and cycle count independently of the camera effects to separate their
   contributions.
3. **Per-cue combination curriculum.** Add the spectral, camera/JPEG and noise
   stages as augmentations at the settings this tool uses, singly and in
   combination, weighted toward the cue that moves *your* detector. Reserve a
   held-out "post-laundering" validation split, with whole processing chains and
   noise levels held out, so you can see the robustness gap close. The SDXL gap
   between `standard` and `aggressive` at equal σ (11/11 vs 8/11 at σ=0.05) is why a
   noise sweep alone is not enough.
4. **Ensembling across cues, checked for joint failures.** Before combining
   detectors, check how often the same operation makes them miss the same images;
   a vote cannot recover a flag every member lost. Measure each head separately
   against the sweep to find the weakest.
5. **Frequency-domain augmentation.** Spectra after random high-pass perturbation
   and phase jitter, so a classifier cannot depend on a brittle periodic peak. FFT
   reshaping is the weakest measured cue on both detectors here, so this ranks
   below the two above for them.
6. **Possible traces of the perturbation itself.** Processed outputs may carry
   traces of their own (JPEG-cycle rounding structure, demosaic interpolation
   correlations, changed relations between frequency bands). Whether these form a
   signature a classifier can reliably learn to flag is **untested** here; adding
   processed images as a labelled class is a hypothesis to measure, not a
   measured defence.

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

- **Augment per cue, and know which cue moves your detector.** For the SDXL head,
  Gaussian noise is the strongest single cue (noise-only 5/11), FFT-only the
  weakest (1/11), and the non-noise pipeline flips 2/11 (PNG) to 3/11 (JPEG); a
  detector hardened only against FFT/JPEG would keep its exposure to noise. The
  noise-on/off ladder agrees: with the Gaussian stage **disabled** the `standard`
  preset flips 3/11 (vs 7/11 with noise on) and `aggressive` 0/11 (vs 8/11) - the
  inverse of the pre-fix reading, which was driven by a brightness artifact. But
  the preset level is not a monotone dial on top of that: at equal σ `aggressive`'s heavier
  camera/JPEG (with stronger FFT and spatial settings) *cuts* SDXL flips (7 -> 4 at σ=0.02, 11 -> 8 at
  σ=0.05). Put every cue and its combinations in the set, weighted toward the one
  that moves your detector. Noise-off runs:
  `results/open-organika-sdxl-detector-{light,standard,aggressive}-nonoise-20261222-postfix/`.
- **Augment per detector.** The same pipeline dents the SDXL classifier (7/11;
  strongest single cue noise) and moves the CLIP-ViT probe (4/9; strongest single
  cue camera/JPEG), and the noise switch moves UFD by ±1 flip only. A curriculum
  tuned to one detector's weak cue does little for another's; measure and augment
  each to its own weak cue.
- **Validate against combinations, not single axes.** Single-cue counts do not
  add: on the CLIP probe camera-only flips 5/9, and with the spectral and uniform-perturbation
  stages added the count is 4/9; on SDXL, `aggressive`'s heavier camera/JPEG, FFT and spatial
  settings lower the count at equal noise. An ensemble of heads that all read the *same* cue type is not a
  defence - the attacker picks the cue, or cue combination, the whole ensemble
  shares. Ensemble across *independent* cue types and validate against cue
  combinations.
