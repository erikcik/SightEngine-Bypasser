# Post-fix remeasurement record for 22 December 2026

The paper uses `results/*-20261222-postfix/`. Each arrow below maps the historical
pre-fix value on the left to the corrected post-fix result on the right.
Commit `0a9f83f` sets the FFT radial gain at DC to one and restores each
channel's mean and contrast before blending. The earlier build clipped
highlights, overstating the SDXL effect and making spectral reshaping
appear dominant. The corrected images retain photographic detail at about
half the LPIPS on the SDXL subset.

The open runs retain the subjects, seed, detectors, threshold and noise grid.
SDXL originally flagged 11/20 with mean 0.9797 on its flags. UFD flagged
9/20 with mean 0.9168 on its flags. False positives on the unmodified
photographs remain 2/3 and 0/3. The separate [previously processed
set](../results/secondary-double-laundering-20261222-postfix/_summary.json) has
zero eligible images for either detector (0/8 each, mean scores 0.051
and 0.027), so no conditional flip rate exists for that set.

## 1. Headline table (detector × preset × noise)

Noise **on** uses the preset's own sigma (light 0.008, standard 0.02, aggressive 0.05),
eligible-subset mean & flips at that sigma. Noise **off** uses sigma 0.0 of the
`--no-noise` run. See the [summary table](../results/_summary_table_20261222-postfix.json).

| detector | preset | noise | flips OLD→NEW | mean after OLD→NEW |
|---|---|---|---|---|
| SDXL (n=11) | light | on | 3/11 → **0/11** | 0.686 → **0.982** |
| SDXL | light | off | 3/11 → **0/11** | 0.693 → **0.995** |
| SDXL | standard | on | **11/11 → 7/11** | 0.002 → **0.439** |
| SDXL | standard | off | 10/11 → **3/11** | 0.109 → **0.710** |
| SDXL | aggressive | on | 11/11 → **8/11** | 0.021 → **0.251** |
| SDXL | aggressive | off | 11/11 → **0/11** | 0.033 → **0.935** |
| UFD (n=9) | light | on | 2/9 → **4/9** | 0.723 → **0.628** |
| UFD | light | off | 2/9 → **3/9** | 0.750 → **0.671** |
| UFD | standard | on | 1/9 → **4/9** | 0.895 → **0.614** |
| UFD | standard | off | 1/9 → **3/9** | 0.868 → **0.622** |
| UFD | aggressive | on | 1/9 → **2/9** | 0.753 → **0.710** |
| UFD | aggressive | off | 0/9 → **3/9** | 0.906 → **0.658** |

Eligible-subset baseline (the "before" column) is **0.980 (SDXL) / 0.917 (UFD)**
in both sets.

## 2. Per-cue ablation

The [ablation record](../results/open-organika-sdxl-detector-20261222-postfix/mechanism.json)
reports flips and mean p(AI) on the original flags.

### SDXL (n=11), baseline 0.9797, 0/11

| cue | flips OLD→NEW | mean_p_eligible OLD→NEW |
|---|---|---|
| noise_only | 5/11 → **5/11** | 0.5497 → **0.5497** (unchanged) |
| fft_only | **5/11 → 1/11** | 0.4646 → **0.9430** |
| camera_only | 2/11 → **2/11** | 0.7970 → **0.7970** (unchanged) |
| full_no_noise | **9/11 → 2/11** | 0.1473 → **0.8066** |
| standard (full, PNG) | 11/11 → **5/11** | 0.0047 → **0.5266** |

### UFD (n=9), baseline 0.9168, 0/9

| cue | flips OLD→NEW | mean_p_eligible OLD→NEW |
|---|---|---|
| noise_only | 3/9 → **3/9** | 0.7308 → **0.7308** (unchanged) |
| fft_only | 0/9 → **0/9** | 0.9520 → **0.9397** |
| camera_only | 5/9 → **5/9** | 0.5405 → **0.5405** (unchanged) |
| full_no_noise | **0/9 → 4/9** | 0.8767 → **0.6086** |
| standard (full, PNG) | 1/9 → **5/9** | 0.8728 → **0.5158** |

Gaussian noise alone still flips 5/11 SDXL flags. FFT alone falls to
1/11, below camera/JPEG at 2/11. The remaining stages together reverse
2/11 when Gaussian noise is disabled. For UFD, camera/JPEG remains the
strongest isolated cue (5/9), and adding spectral and spatial processing
leaves four reversals.

The ablation saves PNG after internal JPEG cycles. The preset runs add a
final JPEG save. The resulting full standard counts are 5/11 versus 7/11
for SDXL and 5/9 versus 4/9 for UFD.

## 3. Quality (LPIPS / SSIM)

The [quality record](../results/quality-20261222-postfix/quality.json) gives standard
sweep means over each detector’s original flags. The historical values
come from the sweep table in commit `653723b`.

| subset / sigma | SSIM OLD→NEW | LPIPS OLD→NEW |
|---|---|---|
| SDXL (n=11), σ=0 | 0.352 → **0.691** | 0.790 → **0.333** |
| SDXL, σ=0.02 | 0.341 → **0.658** | 0.814 → **0.391** |
| UFD (n=9), σ=0 | 0.367 → **0.695** | 0.808 → **0.352** |
| UFD, σ=0.02 | 0.356 → **0.660** | 0.833 → **0.415** |

Across all 20 images, SSIM and LPIPS are 0.679 and 0.329 at σ=0,
then 0.648 and 0.380 at σ=0.02.
The standard sweep reaches 11/11 SDXL flips only at σ=0.050, where SSIM
is 0.536 and LPIPS is 0.592. The aggressive preset at the same σ changes
other stages too and reverses 8/11.

## 4. Hardening retrain (harden_results.json)

The [retraining record](../results/open-organika-sdxl-detector-20261222-postfix/harden_results.json)
now includes measured `clean_real_fpr` and `laundered_real_fpr` fields.

| metric | OLD → NEW |
|---|---|
| original head, clean overall acc | 0.75 → 0.75 |
| original head, laundered overall acc | 0.525 → **0.675** |
| original head, clean fake recall | 0.60 → 0.60 |
| original head, laundered fake recall | **0.05 → 0.35** |
| hardened head, clean overall acc | 0.90 → **0.975** |
| hardened head, laundered overall acc | 0.875 → **0.90** |
| hardened head, clean fake recall | 0.85 → **0.95** |
| hardened head, laundered fake recall | 0.85 → **0.95** |
| original head, clean real FPR | 0.10 → **0.10** |
| original head, processed real FPR | 0.00 → **0.00** |
| hardened head, clean real FPR | 0.05 → **0.00** |
| hardened head, processed real FPR | 0.10 → **0.15** |

The historical photo rates follow from the equal class sizes
(FPR = 1 − 2 × overall accuracy + generated recall). The new
run measures them directly. Training used 320 examples including augmented
copies. The 40 test images comprise 20 generated images and 20 photographs.
On the training preset alone, the gain on processed images is 12 additional
detections at the cost of three additional false positives. All real images
come from Cats vs Dogs, so subject matter is a possible shortcut.

## 5. SightEngine public demo

The [post-fix 22 December record](../results/vendor-sightengine-20261222-postfix/results.json)
supersedes the [pre-fix 22 December observation](../results/vendor-sightengine-20261222-prefix/)
for the current paper. These are separate snapshots.

| Subject | GenAI before | Standard after | Change in points | Verdict flipped |
| --- | --- | --- | --- | --- |
| 00 | 94% | 93% | −1 | No |
| 01 | 94% | 91% | −3 | No |
| 02 | 95% | 95% | 0 | No |
| 03 | 95% | Gated | — | — |
| Complete pairs | 94.33% | 93.00% | −1.33 | 0/3 |

The anonymous eight-check limit refused the eighth submission (the fourth
processed image); the other seven completed.
The paired mean excludes subject 03 on both sides. The prior build's
four complete pairs (94.5% → 89.0%, 0/4 flipped) remain historical.
No controls or σ sweep were available. The pristine PNGs became JPEGs
with fabricated EXIF. The data cannot separate format, metadata and pixel
effects or support a ranking against the open detectors.

## 6. Changes to the argument

- Both detectors lose flags at standard settings. Their clearest difference
  is which processing step causes the most reversals in isolation.
- Switching off Gaussian noise removes four SDXL reversals under standard
  and all eight under aggressive. Light has no SDXL flips either way.
  The nominal presets show no ceiling at standard.
- Noise alone matches the full SDXL PNG flip count. Camera/JPEG matches
  the full UFD count. The combined stages without noise still reverse
  4/9 UFD flags, overturning the earlier claim of complete recovery.
- Prioritise a controlled noise augmentation test for SDXL and separate
  camera/JPEG tests for UFD. The measured retrain used the full preset.
  GLCM/LBP, CNN detectors, EXIF heuristics, detection of individual presets
  and transfer to other hardened models remain untested.
