# How it works

This document describes the perturbation pipeline and what the post-fix 2026-12-22
measurements found about which of its stages carry a detector's verdict. It is
written for people who build or study AI-image detectors.

## What the post-fix 2026-12-22 measurements found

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

- **Gaussian noise is the driver for the SDXL detector.** Against
  `Organika/sdxl-detector`, noise alone flips 5/11 (mean p(AI) 0.98 -> 0.55), and
  with the noise stage disabled the `standard` preset flips only 3/11 (mean p
  0.98 -> 0.71) - without the Gaussian term the pipeline barely moves it.
- **FFT spectral reshaping alone is near-inert.** FFT alone flips 1/11 (mean p
  0.94) on the SDXL detector and 0/9 on UFD; the full pipeline minus noise flips
  only 2/11 (mean p 0.81). The pre-fix set showed FFT "dominating" (5/11, and
  full-minus-noise 9/11) - that was a brightness-bug artifact, now removed.
- **Camera + JPEG is the weakest cue for SDXL but the strongest for UFD.** On the
  SDXL detector camera/JPEG alone flips only 2/11 (mean p 0.80); on
  `UniversalFakeDetect` (CLIP:ViT-L/14) it is the strongest single cue (5/9), while
  FFT alone does nothing (0/9). Stages can cancel as well as compound.
- **Fragility is detector-specific - through different cues.** The `standard`
  preset dents the SDXL classifier (7/11, mean p 0.98 -> 0.44, via noise) and
  moves the CLIP-semantic detector (4/9, mean p 0.92 -> 0.61, via camera/JPEG). A
  result against one detector says nothing about another.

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
|      <-- strongest single cue on the SDXL detector           |
|    - GLCM texture normalization (optional, needs reference)  |
|    - LBP micro-texture normalization (optional, w/ reference)|
+--------------------------------------------------------------+
      |
      v
+--------------------------------------------------------------+
| B. Controlled Gaussian sensor noise                          |
|    - additive Gaussian noise at sigma (fraction of 255)      |
|      <-- swept variable, but a partial cue (not the driver)  |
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
|      <-- weakest cue for SDXL, strongest for UFD             |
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
  **near-inert** on both measured detectors (SDXL 1/11, UFD 0/9) - the pre-fix
  "strongest single cue" reading was an exposure artifact. GLCM/LBP normalization
  (when a real-photo reference is supplied) nudges second-order texture statistics
  toward those of camera imagery. The non-semantic attack is the UnMarker-style
  optimisation that maximises spectral change under a perceptual budget. CLAHE,
  GLCM, LBP and the non-semantic stage are off in the shipped presets and were not
  part of the post-fix 2026-12-22 measurements.
- **Group B** is the swept variable, and the main cue for the SDXL detector.
  Additive Gaussian noise raises the noise floor across the band where the
  fingerprint sits; alone it flips the SDXL detector 5/11, and with it switched off
  the full `standard` preset flips only 3/11 (vs 7/11 on) and `aggressive` 0/11 (vs
  8/11). So for the SDXL classifier it is the **noise term, not the camera/FFT/JPEG
  preset level**, that sets the result - the inverse of the pre-fix reading. (UFD,
  carried by camera/JPEG, stays within ±1 flip of its cue regardless of noise.)
- **Group C** is the ecological step: it makes the pixel statistics resemble a
  real capture-and-share pipeline. Measured alone it is the weakest cue on the
  SDXL detector (2/11) and the **strongest** on the CLIP-semantic one (5/9). For
  UFD its JPEG/camera cue is the one that does the work; for SDXL it contributes
  little on its own.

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
