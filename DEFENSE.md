# DEFENSE: hardening detectors against these perturbations

This file is the point of the repository. It is written to the people who build
and operate AI-image detectors. The perturbation suite exists so you can measure
where your detector is brittle and then close the gap.

The numbers referenced below are produced by running `bench/` and `eval/`
against your own model. Where this document says `<pending>`, it is waiting on a
measured fragility curve; fill it from your run and keep the date.

## 1. Which cue collapses under which perturbation

Run `python -m bench.run_bench --detector <yours> --sigmas 0,0.004,0.008,0.012,0.02,0.035,0.05`
and read the curve. Typical structure to look for:

- **Frequency-fingerprint detectors** (classifiers keyed on periodic spectral
  peaks from the generator's upsampler) are the most exposed. Additive Gaussian
  noise raises the noise floor across the high-frequency band; a JPEG cycle then
  removes residual periodic structure. If your detector's AI-probability drops
  sharply as sigma crosses some threshold, it is relying on this cue.
  Measured collapse point for the example detector: `<pending: sigma at which
  mean AI-prob crosses 0.5>`.
- **Texture-statistic detectors** (GLCM/LBP-style second-order features) move
  under the GLCM/LBP normalization stages when a real-photo reference is
  supplied, and under the camera simulation.
- **Learned CNN detectors** trained only on clean generator output degrade under
  the combination (noise + JPEG + camera sim) more than under any single stage.
  Ablate with single-stage presets to attribute the drop.

## 2. Which perturbations are cheap to augment against

All of them are cheap to add to a training/augmentation pipeline, which is why a
robust detector should already include them:

- **Gaussian noise** at a *range* of sigmas spanning the collapse point you
  measured. Do not augment at a single sigma; augment across the interval.
- **JPEG recompression** at a range of qualities (the example aggressive preset
  uses q43-75 over 4 cycles). Chained low-quality JPEG is the single most
  effective laundering step here and the single most important augmentation.
- **Camera-pipeline effects**: demosaic round-trips, chromatic aberration,
  vignette, read/shot noise, mild motion blur.

## 3. What a hardened detector retrains with

Concretely, for the next training run:

1. **Frequency-domain augmentation.** Train on spectra after random high-pass
   perturbation and phase jitter so the classifier cannot depend on a brittle
   periodic peak surviving intact.
2. **Noise + JPEG curriculum.** Add a Gaussian-noise + multi-cycle JPEG
   augmentation at the sigmas and qualities this tool uses, centred on the
   collapse point you measured. Reserve a held-out "post-laundering" validation
   split so you can see the robustness gap close.
3. **Ensembling across cues.** A detector that fuses a frequency head, a
   learned-texture head, and a spatial-artifact head is harder to collapse with a
   single perturbation axis than any one head alone. Measure each head
   separately against the sweep to find the weakest.
4. **Train against the perturbation's own signature.** These outputs carry a
   detectable fingerprint of their own (flattened/elevated HF noise floor,
   JPEG-cycle artifacts). Include processed images as a labelled class so the
   detector can learn "this has been laundered".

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
