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
  not transferable across detectors at all: the `standard` preset that flips
  7/11 on the SDXL classifier (via Gaussian noise) flips 4/9 on the CLIP-semantic
  UniversalFakeDetect (via camera/JPEG) - different magnitude, different cue.

The published measurements carry further limits of their own:

- **One date, two sets, one fix.** The open-detector numbers were re-measured on
  2026-12-22, about an hour after the first set, following an FFT brightness fix
  (commit `0a9f83f`) that removed an over-exposure artifact; the pre-fix set is
  kept for comparison. The two vendor snapshots fall one on each side of the fix
  and are reported separately. Nothing here
  shows how the numbers move as models are retrained.
- **Two open detectors.** The per-cue findings rest on `Organika/sdxl-detector`
  and UniversalFakeDetect (CLIP:ViT-L/14) only, on 20 subjects, with flips
  counted over each detector's baseline-flagged subset (11 and 9).
- **Generator mismatch.** The subjects are Stable-Diffusion-v1.4-era images from
  diffusiondb; the primary detector is trained on SDXL output. That mismatch
  confounds the baseline rates - only 11/20 (SDXL) and 9/20 (UFD) read "AI" at
  baseline - and the flip counts should be read against it.
- **Unreliable primary detector.** On 3 real public-domain photos the SDXL
  detector calls two "AI" (p 0.999 and 0.895); UniversalFakeDetect calls none.
  Its baseline flags and its flips both carry that unreliability.
- **Vendor snapshot, three pairs.** The SightEngine numbers come from the public web
  demo, keyless and unauthenticated, transcribed by hand from the demo panel. Its
  anonymous cap refused the 8th check (7 completed; the pre-fix run that day had
  completed 8): N = 3 complete before/after pairs and a gated fourth, 0/3 flipped,
  and no real-photo or re-encode controls. Taken 2026-12-22 on the post-fix pipeline, so the afters are
  photographic; they are still JPEGs with fabricated EXIF against pristine-PNG
  befores, and the subset is not row-aligned with the open detectors. The
  panel-to-API field mapping and the model version are unverified. An earlier 2026-12-22
  pre-fix snapshot (0/4) is kept as history and is not comparable. One dated data
  point, not a measurement of the vendor's model.

## What the pipeline can affect

It operates on pixels, so it can affect detectors that read pixels: frequency
fingerprints, texture statistics, learned CNN features, noise-floor cues. The
project's original hypothesis - moderate Gaussian noise plus a JPEG round-trip
degrades frequency-fingerprint detectors - is not what the post-fix measurements
on 22 December 2026 show (see [how-it-works.md](how-it-works.md)), and neither was
the pre-fix "spectral reshaping dominates" reading (a brightness-bug artifact). For
the SDXL detector **Gaussian noise is the strongest single cue** (noise-only 5/11;
with noise off the full preset still flips 3/11), camera/JPEG alone flips 2/11, and
FFT reshaping alone is the weakest (1/11). For UniversalFakeDetect the strongest
cue is **camera/JPEG** (5/9; 4/9 with the spectral and uniform-perturbation stages added) and
FFT does nothing (0/9). Which cue moves a detector,
and whether it moves at all, depends on the detector. `bench/` is how you check that
for a given detector and preset.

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

## Visible cost, and possible traces of processing

The output is not a free lunch. Every preset changes the image visibly (SSIM 0.66
and LPIPS 0.39 against the originals at `standard`, SDXL-flagged subset), and heavy
presets degrade it further (SSIM 0.536 at σ=0.05). The processing may also leave
traces of its own (JPEG-cycle rounding structure, demosaic interpolation
correlations, a changed high-frequency noise floor). Whether those form a
signature that a detector or a forensic analyst can reliably flag is **untested**
here; training with these perturbations as a labelled class is a hypothesis to
measure, not a measured result - see `DEFENSE.md`.

## Intended use

Use this to measure and harden detectors, to reproduce a robustness finding, and
to support coordinated disclosure to a detector vendor. It is published for
detector authors, forensic analysts, and the computer-vision robustness
community. It is not a service for passing synthetic media off as real, and the
honest limitations above are the reason it is a poor tool for that purpose.
