# How it works

This document describes the perturbation pipeline and what the post-fix
measurements on 22 December 2026 found about which of its stages move a
detector's verdict. It is written for people who build or study AI-image
detectors.

## What the post-fix measurements on 22 December 2026 found

Many AI-image detectors lean on a *frequency fingerprint*: generative models
(GANs, diffusion) leave characteristic, often periodic traces in an image's
Fourier spectrum that are not present in light that fell on a real sensor. A
detector that keys on those traces can be accurate on clean generator output and
yet brittle, because the fingerprint lives in exactly the high-frequency band
that ordinary camera and codec processing disturbs.

The project began from a hypothesis: that a moderate amount of Gaussian sensor
noise degrades that fingerprint, and a JPEG round-trip then "launders" the
residual high-frequency structure. The measurement supports neither clause. See
[the correction in the README](../README.md#correction-to-the-hypothesis-above).

What the per-cue ablation and the preset matrix show (20 diffusiondb subjects,
flip counts over each detector's baseline-flagged subset, never pooled;
**2026-12-22, after the FFT brightness fix `0a9f83f`**; data in
`results/open-organika-sdxl-detector-20261222-postfix/mechanism.json` and the README
Results section):

- **Gaussian noise is the strongest single cue for the SDXL detector.** Against
  `Organika/sdxl-detector`, noise alone flips 5/11 (mean p(AI) 0.98 -> 0.55). With
  the noise stage disabled the `standard` preset still flips 3/11 (mean p
  0.98 -> 0.71, JPEG save; 2/11 in the PNG ablation) - fewer than the 7/11 with
  noise on, but not zero.
- **FFT spectral reshaping alone is the weakest stage.** FFT alone flips 1/11 (mean
  p 0.94) on the SDXL detector and 0/9 on UFD; the full pipeline minus noise flips
  2/11 (mean p 0.81). The pre-fix set showed FFT "dominating" (5/11, and
  full-minus-noise 9/11) - that was a brightness-bug artifact, now removed.
- **Camera + JPEG is UFD's strongest cue and SDXL's middle one.** On the SDXL
  detector camera/JPEG alone flips 2/11 (mean p 0.80), between FFT (1/11) and noise
  (5/11); on `UniversalFakeDetect` (CLIP:ViT-L/14) it is the strongest single cue
  (5/9), while FFT alone does nothing (0/9). Single-stage counts do not add up:
  with the spectral and uniform-perturbation stages added, UFD's 5/9 becomes 4/9.
- **Fragility is detector-specific - with different strongest cues.** The
  `standard` preset dents the SDXL classifier (7/11, mean p 0.98 -> 0.44; strongest
  single cue noise) and moves the CLIP-based detector (4/9, mean p 0.92 -> 0.61;
  strongest single cue camera/JPEG). A result against one detector says nothing
  about another.

So the useful question is not "at what noise sigma does a detector collapse" but
which cue moves which detector. The `bench/`
harness still sweeps sigma and draws the *fragility curve*, and the
`--no-noise` flag on `bench.run_bench` runs the same preset with the Gaussian stage off, which is how the
noise-on/off comparison above was made. This repository ships the measurement
apparatus; the numbers above are a dated snapshot of two open detectors, not a
property of the images.

## The pipeline

The engine is `sebp.process_image`. Stages run in a fixed order; each is
individually toggled and parameterised by a preset (see
[parameter-guide.md](parameter-guide.md)). Conceptually there are three groups.

```
 input image (RGB)
      |
      v
+--------------------------------------------------------------+
| A. Spectral / statistical disruption                         |
|    - non-semantic attack (UnMarker; optional, needs torch)   |
|    - CLAHE local contrast (optional)                         |
|    - FFT spectral match + phase perturbation                 |
|      <-- weakest single cue on both (SDXL 1/11, UFD 0/9)     |
|    - GLCM texture normalization (optional, needs reference)  |
|    - LBP micro-texture normalization (optional, w/ reference)|
+--------------------------------------------------------------+
      |
      v
+--------------------------------------------------------------+
| B. Controlled Gaussian sensor noise                          |
|    - additive Gaussian noise at sigma (fraction of 255)      |
|      <-- swept variable; strongest single SDXL cue (5/11)    |
|    - small randomized spatial perturbation                   |
+--------------------------------------------------------------+
      |
      v
+--------------------------------------------------------------+
| C. Physical-camera simulation                                |
|    - Bayer mosaic + demosaic                                 |
|    - chromatic aberration, vignette                          |
|    - read/shot noise, hot pixels, banding, motion blur       |
|    - JPEG recompression cycle(s)                             |
|      <-- strongest for UFD (5/9); SDXL 2/11                  |
+--------------------------------------------------------------+
      |
      v
  save with plausible (fake) camera EXIF
```

Execution order in code: optional color blend -> non-semantic -> CLAHE -> FFT ->
GLCM -> LBP -> **Gaussian noise** -> spatial perturbation -> **camera simulation
(incl. JPEG cycles)** -> optional AWB -> optional LUT -> save with EXIF. The
noise is added *before* the JPEG round-trip because that is where sensor noise
sits in a real capture-and-share pipeline. The order mirrors a camera; it is not
evidence that the codec pass removes what the earlier stages leave behind, and
the measurements above show it does not do that on its own.

## Why each group matters to a detector

- **Group A** targets the spectrum and texture statistics directly. FFT phase
  perturbation and spectral matching reshape the magnitude/phase structure that
  frequency-based detectors read; after the brightness fix, however, FFT alone is
  the **weakest** single cue on both measured detectors (SDXL 1/11, UFD 0/9) - the pre-fix
  "strongest single cue" reading was an exposure artifact. GLCM/LBP normalization
  (when a real-photo reference is supplied) nudges second-order texture statistics
  toward those of camera imagery. The non-semantic attack is the UnMarker-style
  optimisation that maximises spectral change under a perceptual budget. CLAHE,
  GLCM, LBP and the non-semantic stage are off in the shipped presets and were not
  part of the post-fix measurements on 22 December 2026.
- **Group B** is the swept variable, and the strongest single cue for the SDXL
  detector. Additive Gaussian noise raises the noise floor across the band where
  the fingerprint sits; alone it flips the SDXL detector 5/11, and with it switched
  off the full `standard` preset flips 3/11 (vs 7/11 on) and `aggressive` 0/11 (vs
  8/11) - the inverse of the pre-fix reading. The preset level still matters at
  equal σ, and not monotonically: `aggressive`'s heavier camera/JPEG (with stronger FFT and spatial settings) cuts SDXL
  flips relative to `standard` (7 -> 4 at σ=0.02, 11 -> 8 at σ=0.05). The noise
  switch moves UFD by ±1 flip only.
- **Group C** is the ecological step: it makes the pixel statistics resemble a
  real capture-and-share pipeline. Measured alone it flips 2/11 on the SDXL
  detector (more than FFT's 1/11, fewer than noise's 5/11) and 5/9 on the
  CLIP-based UFD, the **strongest** single cue there; with the spectral and uniform-perturbation
  stages added UFD still flips 4/9.

## The EXIF caveat

The saved file carries plausible but **fabricated** camera EXIF. EXIF is trivial
to read and trivial to fake; it is not evidence of provenance and any serious
detector or forensic workflow ignores or distrusts it. It is included only so
the simulated output resembles a camera file end to end. It is not a provenance
signal and must not be read as one.

## What this does not touch

The pipeline operates entirely on pixels. It does not and cannot remove a
cryptographic provenance signal such as a C2PA manifest, because that signal is
not carried in the pixels - it travels in signed metadata. See
[limits.md](limits.md) and `DEFENSE.md`.
