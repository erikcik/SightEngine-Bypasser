# How it works

This document describes the perturbation pipeline and what the 2026-12-22
measurements found about which of its stages carry a detector's verdict. It is
written for people who build or study AI-image detectors.

## What the 2026-12-22 measurements found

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
flip counts over each detector's baseline-flagged subset, never pooled; data in
`results/open-organika-sdxl-detector-20261222/mechanism.json` and the README
Results section):

- **Gaussian noise is a partial cue, not the driver.** Against
  `Organika/sdxl-detector`, noise alone flips 5/11 (mean p(AI) 0.98 -> 0.55). But
  the `standard` preset with the noise stage disabled still flips 10/11 (mean p
  0.98 -> 0.11). Across the detector x preset x noise-on/off matrix the noise
  term's largest marginal effect is +1 flip.
- **Camera + JPEG is the weakest single cue.** Camera simulation with its JPEG
  cycles, alone, flips only 2/11 (mean p 0.80). It does not "launder" anything
  on its own.
- **FFT spectral reshaping and the combination of stages dominate.** FFT alone
  flips 5/11 (mean p 0.46); the full pipeline minus noise flips 9/11 (mean p
  0.15); the full `standard` preset flips 11/11 (mean p 0.005). The collapse
  comes from stages acting together.
- **The cues are non-additive.** Against `UniversalFakeDetect` (CLIP:ViT-L/14),
  camera/JPEG alone flips 5/9, yet adding FFT reshaping on top returns it to 0/9.
  Stages can cancel as well as compound.
- **Fragility is detector-family-specific.** The `standard` preset that collapses
  the SDXL classifier (11/11) barely moves the CLIP-semantic detector (1/9, mean
  p 0.92 -> 0.90). A result against one family says nothing about another.

So the useful question is not "at what noise sigma does a detector collapse" but
which cues, in which combination, move which detector family. The `bench/`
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
|      <-- weakest single cue, not a "laundering" step         |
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
  frequency-based detectors read; on the SDXL detector this is the strongest
  single cue (5/11 alone) and the core of the full-pipeline collapse. On the
  CLIP-semantic detector it does nothing alone (0/9) and cancels the camera
  cue's effect when combined with it. GLCM/LBP normalization (when a real-photo
  reference is supplied) nudges second-order texture statistics toward those of
  camera imagery. The non-semantic attack is the UnMarker-style optimisation
  that maximises spectral change under a perceptual budget. CLAHE, GLCM, LBP
  and the non-semantic stage are off in the shipped presets and were not part of
  the 2026-12-22 measurements.
- **Group B** is the swept variable, but not the main one. Additive Gaussian
  noise raises the noise floor across the band where the fingerprint sits, and
  alone it moves the SDXL detector partway (5/11). In the preset matrix,
  switching it off costs at most one flip. The *preset level* (how strong the FFT and camera/JPEG
  stages are) sets where the SDXL detector collapses: `light` flips 3/11 with or
  without noise, `standard` 10-11/11, `aggressive` 11/11.
- **Group C** is the ecological step: it makes the pixel statistics resemble a
  real capture-and-share pipeline. Measured alone it is the weakest cue on the
  SDXL detector (2/11) and the strongest on the CLIP-semantic one (5/9), which is
  then undone when FFT is added. Its JPEG cycles are part of the combination that
  collapses the SDXL detector, not a step that does the work on its own.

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
