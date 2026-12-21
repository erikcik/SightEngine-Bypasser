# How it works

This document describes the perturbation pipeline and the hypothesis it is built
to test. It is written for people who build or study AI-image detectors.

## The question

Many AI-image detectors lean on a *frequency fingerprint*: generative models
(GANs, diffusion) leave characteristic, often periodic traces in an image's
Fourier spectrum that are not present in light that fell on a real sensor. A
detector that keys on those traces can be accurate on clean generator output and
yet brittle, because the fingerprint lives in exactly the high-frequency band
that ordinary camera and codec processing disturbs.

The hypothesis this project measures:

> A moderate amount of Gaussian sensor noise degrades the frequency-fingerprint
> signal a detector relies on, and a JPEG recompression round-trip (as in a real
> camera/sharing pipeline) removes much of the residual high-frequency structure.

Whether that holds, and at what noise level, is an empirical question **per
detector**. The `bench/` harness answers it by sweeping the noise standard
deviation and plotting the detector's reported AI-probability against it (the
*fragility curve*). This repository ships the measurement apparatus, not a claim
about any specific detector's numbers.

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
|    - GLCM texture normalization (optional, needs reference)  |
|    - LBP micro-texture normalization (optional, w/ reference)|
+--------------------------------------------------------------+
      |
      v
+--------------------------------------------------------------+
| B. Controlled Gaussian sensor noise                          |
|    - additive Gaussian noise at sigma (fraction of 255)      |
|    - small randomized spatial perturbation                   |
+--------------------------------------------------------------+
      |
      v
+--------------------------------------------------------------+
| C. Physical-camera simulation                                |
|    - Bayer mosaic + demosaic                                 |
|    - chromatic aberration, vignette                          |
|    - read/shot noise, hot pixels, banding, motion blur       |
|    - JPEG recompression cycle(s)   <-- the "laundering" step |
+--------------------------------------------------------------+
      |
      v
  save with plausible (fake) camera EXIF
```

Execution order in code: optional color blend -> non-semantic -> CLAHE -> FFT ->
GLCM -> LBP -> **Gaussian noise** -> spatial perturbation -> **camera simulation
(incl. JPEG cycles)** -> optional AWB -> optional LUT -> save with EXIF. The
noise is therefore added *before* the JPEG round-trip, matching the hypothesis
above: perturb the spectrum, then let a codec pass launder the residue.

## Why each group matters to a detector

- **Group A** targets the spectrum and texture statistics directly. FFT phase
  perturbation and spectral matching reshape the magnitude/phase structure that
  frequency-based detectors read. GLCM/LBP normalization (when a real-photo
  reference is supplied) nudges second-order texture statistics toward those of
  camera imagery. The non-semantic attack is the UnMarker-style optimisation
  that maximises spectral change under a perceptual budget.
- **Group B** is the main independent variable. Additive Gaussian noise raises
  the noise floor across the band where the fingerprint sits. The sweep in
  `bench/` exists to find the sigma at which a given detector's score collapses
  (if it does).
- **Group C** is the ecological step: it makes the pixel statistics resemble a
  real capture-and-share pipeline. The JPEG recompression cycle is the part most
  responsible for removing leftover high-frequency structure.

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
