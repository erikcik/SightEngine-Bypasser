# Limits and threat model

This project is a robustness-measurement tool. Being precise about what it does
and does not do is part of using it honestly.

## What a result here is

A number produced by `eval/` or `bench/` is: *the AI-probability one named
detector reported for one set of images, processed at one preset, on one date.*
It is a dated snapshot of one detector's pixel classifier. It is **not**:

- a general statement that "AI images are undetectable",
- a property of the images themselves,
- stable over time (vendors update models; scores drift),
- transferable to other detectors without re-measuring - and, on the evidence,
  not transferable across detector families at all: the `standard` preset that
  flips 11/11 on the SDXL classifier flips 1/9 on the CLIP-semantic
  UniversalFakeDetect.

The published measurements carry further limits of their own:

- **Single date.** Every number was taken on 2026-12-22. Nothing here shows
  how they move as models are retrained.
- **Two open detectors.** The per-cue findings rest on `Organika/sdxl-detector`
  and UniversalFakeDetect (CLIP:ViT-L/14) only, on 20 subjects, with flips
  counted over each detector's baseline-flagged subset (11 and 9).
- **Generator mismatch.** The subjects are Stable-Diffusion-v1.4-era images from
  diffusiondb; the primary detector is trained on SDXL output. That mismatch is
  why only 11/20 (SDXL) and 9/20 (UFD) read "AI" at baseline, and the flip
  counts should be read against it.
- **Unreliable primary detector.** On 3 real public-domain photos the SDXL
  detector calls two "AI" (p 0.999 and 0.895); UniversalFakeDetect calls none.
  Its baseline flags and its flips both carry that unreliability.
- **Four-image vendor snapshot.** The SightEngine numbers come from the public
  web demo, keyless and unauthenticated, capped at 8 anonymous checks: N = 4
  subjects, 0/4 flipped, and no real-photo or re-encode controls. The
  panel-to-API field mapping and the model version are unverified. It is one
  dated data point, not a measurement of the vendor's model.

## What the pipeline can affect

It operates on pixels, so it can affect detectors that read pixels: frequency
fingerprints, texture statistics, learned CNN features, noise-floor cues. The
project's original hypothesis - moderate Gaussian noise plus a JPEG round-trip
degrades frequency-fingerprint detectors - is not what the 2026-12-22
measurements show (see [how-it-works.md](how-it-works.md)). Gaussian noise is a
partial cue (in the preset matrix, switching it off costs at most one flip);
camera/JPEG alone is the
weakest cue on the SDXL detector; FFT reshaping and the combination of stages
carry the collapse; and the cues are non-additive (on UniversalFakeDetect,
camera/JPEG alone flips 5/9 and adding FFT returns it to 0/9). Which cues move a
detector, and whether it moves at all, depends on its family. `bench/` is how
you check that for a given detector and preset.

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
