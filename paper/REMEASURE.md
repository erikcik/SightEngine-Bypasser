# REMEASURE — 2026-12-23 numbers mapped to the old (2026-12-22) ones

For the paper agent. Every value below is the **post-fix** re-measurement
(`results/*-20261223/`), paired with the **pre-fix** value it replaces
(`results/*-20261222/`, kept as the pre-fix record). The only code change
between them is commit `0a9f83f` (FFT keeps DC + re-matches each channel's mean
and contrast, so spectral matching is a reshaping, not an exposure lift).

**One-line summary of what moved:** the pre-fix pipeline rode up in brightness
(mean luminance ~doubled, SSIM ~0.34), and that over-exposure was doing much of
the detector's work. With it removed, the effect is **weaker but the images are
photographic**: SDXL no longer wholly collapses, Gaussian **noise** (not spectral
reshaping) is now the dominant single cue, UFD actually moves **more**, and SSIM
roughly doubles.

Seeds, subjects, thresholds, detectors, sigma grid, and derivation are unchanged.
Baseline-flagged subsets unchanged: **SDXL 11/20, UFD 9/20**; eligible-subset
baseline means **SDXL 0.9797, UFD 0.9168**. Controls unchanged (SDXL 2/3 FP, UFD
0/3). Secondary double-laundering unchanged (both 0/8 flagged at baseline, mean
p(AI) SDXL 0.051 / UFD 0.027).

## 1. Headline table (detector × preset × noise)

Noise **on** = preset's own sigma (light 0.008, standard 0.02, aggressive 0.05),
eligible-subset mean & flips at that sigma. Noise **off** = sigma 0.0 of the
`--no-noise` run. Source: `results/_summary_table_20261223.json`.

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

## 2. Per-cue ablation (mechanism.json) — the biggest shift

Eligible-subset flips and mean p(AI). Source:
`results/open-organika-sdxl-detector-20261223/mechanism.json`.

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

**Interpretation shift (state this explicitly in the paper):**
- OLD claim: *spectral/FFT reshaping dominates the SDXL collapse; Gaussian noise
  is only partial; camera/JPEG is weakest.*
- NEW finding: for SDXL, **FFT-only is now near-inert (1/11)** and the whole
  non-noise pipeline barely flips (**full_no_noise 2/11**), while **noise-only is
  unchanged at 5/11** — so **Gaussian noise is the dominant single cue**, and the
  old "FFT dominates" result was an artifact of the brightness bug. For UFD,
  **camera/JPEG remains the strongest single cue (5/9)**, unchanged.
- The **noise on/off crux inverts**: OLD "turning the Gaussian term off changes
  almost nothing (preset level sets the collapse)"; NEW the noise term is the
  main driver (SDXL standard 7/11 on vs 3/11 off; aggressive 8/11 vs 0/11).

The PNG-vs-JPEG note still holds: the ablation writes PNG, the preset runs end on
a JPEG save, so the ablation's `standard` (5/11 PNG) and the preset table's
standard-on (7/11 JPEG) are the same settings at different save formats.

## 3. Quality (LPIPS / SSIM) — now a live result

Standard-preset sweep, means over each detector's flagged subset. Source:
`results/quality-20261223/quality.json`. OLD source: `paper/data/sweep.tex`.

| subset / sigma | SSIM OLD→NEW | LPIPS OLD→NEW |
|---|---|---|
| SDXL (n=11), σ=0 | 0.352 → **0.691** | 0.790 → **0.333** |
| SDXL, σ=0.02 | 0.341 → **0.658** | 0.814 → **0.391** |
| UFD (n=9), σ=0 | 0.367 → **0.695** | 0.808 → **0.352** |
| UFD, σ=0.02 | 0.356 → **0.660** | 0.833 → **0.415** |

All-20 subset (new): σ=0 SSIM 0.679 / LPIPS 0.329; σ=0.02 SSIM 0.648 / LPIPS 0.380.
**SSIM roughly doubles and LPIPS roughly halves** — the fix removed the
over-exposure, so processed images are far closer to the originals.

## 4. Hardening retrain (harden_results.json)

Source: `results/open-organika-sdxl-detector-20261223/harden_results.json`.
`clean_real_fpr` / `laundered_real_fpr` are **new** measured fields.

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
| original head, clean real FPR | — → **0.10** (new) |
| hardened head, laundered real FPR | — → **0.15** (new) |

Train = 320 (incl. augmentation), test = 40 (20 real + 20 fake), unchanged.
**Recovery story holds and is now backed by the FPR trade:** the original head
still loses most fakes after laundering (recall 0.35), the hardened head recovers
to 0.95, and the cost is a laundered-real false-positive rate of 0.15. The three
limits travel with it: training-preset-only, photo-FPR trade (0.00→0.15 on
laundered reals / original clean FPR 0.10), real class = cats_vs_dogs only.

## 5. Vendor (SightEngine `genai`)

**Not re-measured post-fix.** The anonymous demo cap reset (fresh budget
available) but the keyless upload could not be driven programmatically this
session (see `results/vendor-sightengine-20261223/README.md`). The standing
vendor datum is the **pre-fix** 2026-12-22 snapshot: N=4, mean GenAI 0.945 →
0.890, 0/4 flipped, no controls. Flag in the paper that the vendor "after" images
used the pre-fix (over-exposed) pipeline and carry the PNG→JPEG + fabricated-EXIF
confound, so they are **not comparable** to the post-fix open-detector table;
treat the vendor line as a dated, pre-fix, lower-bound anecdote pending a keyed
re-run.

## 6. Paper elements that need a claim change, not just a number

- Abstract / intro "wholly collapses" / "11/11" for SDXL standard → **7/11, mean
  0.439**; "barely moves" for UFD → UFD now **4/9** at standard.
- The mechanism section's "spectral reshaping carries the collapse; noise is
  partial" → **noise is the dominant cue; FFT-only is near-inert; the non-noise
  pipeline barely flips** (§2 above).
- The "noise on/off changes almost nothing / preset level sets the collapse"
  paragraph → **inverted**: the noise term is now the main driver.
- The "aggressive saturates / ceiling from standard" claim → **false now**:
  aggressive-on (8/11) > standard-on (7/11); aggressive-off collapses to 0/11.
- `main.tex:41` "each reversed 5/11 SDXL flags" (FFT & noise tie) → noise 5/11,
  **FFT 1/11** (no longer a tie).
- Quality figure/table (`paper/data/sweep.tex`, `sigma_sweep.dat`) → §3 values;
  the "image distance grows after the flip count saturates" caption needs redoing
  since SDXL no longer saturates.
- Any "family-specific collapse (SDXL collapses, UFD resists)" framing → both
  detectors move moderately; the family difference is now in **which cue drives**
  (SDXL: noise; UFD: camera/JPEG), not in collapse-vs-resist magnitude. Prefer
  "detector-specific".
- Mark as **untested** wherever claimed: GLCM/LBP stages, CNN-family detectors,
  EXIF heuristics, "hardened detectors are unaffected", "heavy presets leave a
  detectable signature".
