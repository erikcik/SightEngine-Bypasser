# Limits and threat model

This project is a robustness-measurement tool. Being precise about what it does
and does not do is part of using it honestly.

## What a result here is

A number produced by `eval/` or `bench/` is: *the AI-probability one named
detector reported for one set of images, processed at one preset, on one date.*
It is a dated snapshot of one vendor's pixel classifier. It is **not**:

- a general statement that "AI images are undetectable",
- a property of the images themselves,
- stable over time (vendors update models; scores drift),
- transferable to other detectors without re-measuring.

## What the pipeline can affect

It operates on pixels, so it can affect detectors that read pixels: frequency
fingerprints, texture statistics, learned CNN features, noise-floor cues. The
central hypothesis (see [how-it-works.md](how-it-works.md)) is that moderate
Gaussian noise plus a JPEG round-trip degrades frequency-fingerprint detectors.
`bench/` is how you check whether that is true for a given detector and at what
strength.

## What the pipeline cannot affect

- **Cryptographic provenance (C2PA / Content Credentials).** A C2PA manifest is
  a signed statement that travels as metadata, not as pixel structure. This
  pipeline does not read, forge, or strip it; re-encoding may *drop* an existing
  manifest, but a dropped signature is a *missing* credential, not a valid one.
  A verifier that requires a valid signature over a provenance chain is
  unaffected by anything here. Pixel forensics and provenance answer different
  questions and neither substitutes for the other.
- **Invisible generator watermarks** (e.g. SynthID-class signals) are out of
  scope. The UnMarker-derived stage targets *defensive watermarking* in the
  sense of the cited paper; this repo does not claim to remove any specific
  deployed watermark and ships no evidence that it does.
- **Model/version drift.** A collapse measured against one model version can
  disappear the week the vendor retrains. That is the point of `DEFENSE.md`:
  the perturbations are cheap to augment against.
- **Multi-signal and human review.** Detectors increasingly combine pixel
  classifiers with provenance, metadata history, reverse search, and human
  analysis. Degrading one pixel classifier does not defeat that stack.

## The perturbation is itself detectable

The output is not a free lunch. Heavy presets introduce visible quality loss,
and the perturbation leaves its own statistical signature (an elevated,
flattened high-frequency noise floor, JPEG-cycle artifacts). A detector trained
with these perturbations in its augmentation set can learn to flag them - again,
see `DEFENSE.md`.

## Intended use

Use this to measure and harden detectors, to reproduce a robustness finding, and
to support coordinated disclosure to a detector vendor. It is published for
detector authors, forensic analysts, and the computer-vision robustness
community. It is not a service for passing synthetic media off as real, and the
honest limitations above are the reason it is a poor tool for that purpose.
