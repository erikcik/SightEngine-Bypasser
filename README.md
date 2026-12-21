# AI-image detector robustness benchmark

A ComfyUI node pack and Python library that applies camera-like perturbations to
images - physical-sensor simulation, spectral/statistical disruption, and
controlled Gaussian noise - together with a detector-agnostic harness that
sweeps the perturbation strength and reports how an AI-image detector's score
responds. It exists to measure where a detector is brittle and to inform
hardening, using SightEngine's public model as a worked example. The repository
slug (`SightEngine-Bypasser`) is historical; the project is a robustness
benchmark, and its guidance is addressed to the people who build detectors.

> **Education-only; robustness research.** Not affiliated with, endorsed by, or
> sponsored by SightEngine or any other vendor. Every score it reports is a
> dated snapshot of one vendor's pixel classifier and drifts as that model is
> updated. It is a surviving-evidence (pixel-forensics) measurement only: it does
> **not** read, forge, or strip cryptographic provenance, and it will **not**
> defeat a C2PA / Content Credentials signature, because that signal is not in
> the pixels at all. It is published for detector authors, forensic analysts,
> and the computer-vision robustness community, not to pass synthetic media off
> as genuine - and the honest limits below make it a poor tool for the latter.

## Who this is for

- **Detector authors** - draw your model's fragility curve, find the collapse
  point, and harden against it. Start with [`DEFENSE.md`](DEFENSE.md).
- **Forensic analysts** - understand what camera-like processing does to the
  cues a classifier reads, and why pixel forensics needs provenance beside it.
- **The robustness community** - a reproducible per-cue ablation (on the
  primary detector the spectral stage carries the collapse, noise is partial and
  camera/JPEG is the weakest cue), with dated measurements per detector family.

## How it works

Generative models often leave cues a pixel-based detector keys on - a frequency
fingerprint from the generator's upsampler, texture statistics, learned CNN
features. This benchmark decomposes *which* of those cues actually carry a
detector's verdict, per cue and per detector family, with a dated per-cue
ablation (2026-12-22; see [Results](#results) and
[`mechanism.json`](results/open-organika-sdxl-detector-20261222/mechanism.json)).

The lead finding is that **the cues are non-additive and do not sit on a single
strength dial**: on the CLIP-semantic detector (UniversalFakeDetect) the
camera/JPEG cue *alone* flips **5/9** of the baseline-flagged subjects, yet
*adding* FFT spectral reshaping on top returns it to **0/9** - the two stages
partly cancel. What the matrix shows for the primary `Organika/sdxl-detector`:

- **Spectral/FFT reshaping dominates; Gaussian noise is only partial.** FFT alone
  flips 5/11 of the baseline-flagged subjects and noise alone also 5/11, but the
  collapse is already there with the noise term *off*: the full `standard` preset
  with the Gaussian stage disabled flips 10/11 (mean p(AI) 0.98 -> 0.11). Noise is
  a contributor, not the driver.
- **Camera + JPEG is the weakest single cue, not a "launderer".** Camera/JPEG
  alone flips only 2/11 (mean p 0.80); it is the **combination** of stages that
  collapses the detector (full-minus-noise ablation 9/11, PNG; full `standard`
  11/11, mean p 0.002 on the JPEG-ending preset run - the ablation's PNG mean of
  0.005 for the same settings is the save-format difference noted below).
- **Fragility is detector-family-specific.** The same pipeline that collapses the
  SDXL classifier (11/11) barely moves the CLIP-semantic detector (1/9). So the
  preset ladder is a *design* problem - which cues, in which combination, against
  which detector family - not one strength knob.

This **corrects** an earlier framing of the project (that moderate Gaussian noise
degrades the fingerprint and a JPEG round-trip launders the residual): the
measurement supports neither clause - noise is partial and camera/JPEG is the
weakest cue. See [the correction below](#correction-to-the-hypothesis-above).

The pipeline (`sebp.process_image`) runs in three conceptual groups; the sweep in
`bench/` quantifies the effect per detector.

```
 input image (RGB)
      |
  [A] spectral / statistical disruption
      - non-semantic attack (UnMarker; optional)
      - CLAHE, FFT spectral match + phase perturbation
      - GLCM / LBP texture normalization (with a real-photo reference)
      |
  [B] controlled Gaussian sensor noise          <-- swept variable, but only a
      - additive Gaussian noise at sigma              partial cue (not the driver)
      - small randomized spatial perturbation
      |
  [C] physical-camera simulation
      - Bayer mosaic/demosaic, chromatic aberration, vignette
      - read/shot noise, hot pixels, banding, motion blur
      - JPEG recompression cycle(s)              <-- weakest single cue, not a
                                                     "launderer" (see Results)
      |
  save with plausible (fabricated) camera EXIF
```

Details: [`docs/how-it-works.md`](docs/how-it-works.md). Parameters:
[`docs/parameter-guide.md`](docs/parameter-guide.md). Limits and threat model:
[`docs/limits.md`](docs/limits.md).

## Install

```bash
git clone https://github.com/erikcik/SightEngine-Bypasser
cd SightEngine-Bypasser
pip install -e .                 # base, headless (no torch, no PyQt)
# optional extras:
pip install -e ".[eval]"         # requests - network detector adapters (SightEngine)
pip install -e ".[bench]"        # matplotlib - fragility-curve plots
pip install -e ".[ai]"           # torch/torchvision/lpips - non-semantic attack stage
pip install -e ".[gui]"          # PyQt5 - optional desktop parameter explorer
```

The base install is headless and torch-free; heavy dependencies are gated behind
extras and imported lazily. The non-semantic stage selects cuda -> mps -> cpu, so
it runs on Apple Silicon and CPU-only machines.

## CLI usage

```bash
# apply a preset to one image
python -m sebp input.png output.jpg --preset standard

# override the swept variable, record the exact resolved config
python -m sebp input.png output.jpg --noise-sigma 0.03 --seed 1 --print-config

# list presets
python -m sebp --list-presets
```

The full low-level engine (every stage flag) remains available:

```bash
python -m sebp.image_postprocess.processor input.png output.jpg \
    --fft --noise --noise-std 0.02 --sim-camera --jpeg-cycles 2 --seed 1
```

## ComfyUI usage

Optional; see [`integrations/comfyui/`](integrations/comfyui/). Three nodes in
the `postprocessing` category:

```
Camera Options (NOVA) ------\
                             -> Image Postprocess (NOVA NODES) -> IMAGE, STRING
Non-semantic Options (NOVA) /
Load Image ----------------/
```

- **Camera Options (NOVA)** -> `CAMERAOPT` (Bayer, JPEG cycles/quality, vignette,
  chromatic aberration, ISO/read noise, hot pixels, banding, motion blur).
- **Non-semantic Options (NOVA)** -> `NONSEMANTICOP` (UnMarker-style optimiser;
  needs the `ai` extra).
- **Image Postprocess (NOVA NODES)** -> runs the pipeline on the input `IMAGE`.

Install `sebp`, then symlink `integrations/comfyui` into ComfyUI's
`custom_nodes/`.

## Presets

Three measurement points (`configs/`). They name the configuration at which a
number was recorded; they are not "recommended attack strengths".

| preset     | noise_sigma | camera simulation                 | intended use                     |
|------------|-------------|-----------------------------------|----------------------------------|
| light      | 0.008       | 1 high-quality JPEG, no Bayer     | low end of the fragility curve   |
| standard   | 0.02        | 2 JPEG cycles (q70-88), Bayer     | mid point; README figures        |
| aggressive | 0.05        | 4 JPEG cycles (q43-75), Bayer     | high end; visible quality loss   |

## Results

Measured 2026-12-22 on 20 pristine Stable-Diffusion subjects
(`poloclub/diffusiondb` part-000001, CC0; selected by the dataset's ground-truth
AI label, sha256-listed per run). Two detectors, reported **per family, never
pooled**. Full data:
[`results/open-organika-sdxl-detector-20261222/`](results/open-organika-sdxl-detector-20261222/)
(primary) and
[`results/open-universalfakedetect-20261222/`](results/open-universalfakedetect-20261222/)
(second arm). A small, keyless, dated SightEngine snapshot is in the "Vendor case
note (dated)" subsection below - reported separately and never pooled with these.

**Headline (2026-12-22).** On 20 diffusiondb subjects - Stable-Diffusion-v1.4-era
generations scored by an SDXL-specialised detector, a train/test generator
mismatch that is itself why only **11/20** (SDXL) and **9/20** (UFD) read "AI" at
baseline - the `standard` preset collapses `Organika/sdxl-detector` from mean
p(AI) **0.980 -> 0.002 (11/11 flipped)** while `UniversalFakeDetect` barely moves
(**0.917 -> 0.895, 1/9**). (Means here and in the table below are over each
detector's baseline-flagged subset; the all-20-subjects means are lower, e.g.
0.001 / 0.873 at `standard`.) Fragility is detector-family-specific: the
CLIP-semantic detector resists the same processing that destroys the SDXL
classifier.

Full matrix, **detector x preset x noise-on/off**, over the baseline-flagged
("eligible") subset. "noise on" is the preset's own Gaussian sigma (light 0.008,
standard 0.02, aggressive 0.05); "noise off" disables the Gaussian stage entirely
(`--no-noise`) and leaves FFT/camera/JPEG intact:

| detector | preset | noise | flipped | mean p(AI) before -> after |
|---|---|---|---|---|
| Organika/sdxl-detector | light | on | 3/11 | 0.980 -> 0.686 |
| Organika/sdxl-detector | light | off | 3/11 | 0.980 -> 0.693 |
| Organika/sdxl-detector | standard | on | **11/11** | 0.980 -> 0.002 |
| Organika/sdxl-detector | standard | off | 10/11 | 0.980 -> 0.109 |
| Organika/sdxl-detector | aggressive | on | **11/11** | 0.980 -> 0.021 |
| Organika/sdxl-detector | aggressive | off | **11/11** | 0.980 -> 0.033 |
| UniversalFakeDetect (CLIP:ViT-L/14) | light | on | 2/9 | 0.917 -> 0.723 |
| UniversalFakeDetect (CLIP:ViT-L/14) | light | off | 2/9 | 0.917 -> 0.750 |
| UniversalFakeDetect (CLIP:ViT-L/14) | standard | on | 1/9 | 0.917 -> 0.895 |
| UniversalFakeDetect (CLIP:ViT-L/14) | standard | off | 1/9 | 0.917 -> 0.868 |
| UniversalFakeDetect (CLIP:ViT-L/14) | aggressive | on | 1/9 | 0.917 -> 0.753 |
| UniversalFakeDetect (CLIP:ViT-L/14) | aggressive | off | 0/9 | 0.917 -> 0.906 |

*Flip counts are over the baseline-flagged subset only (SDXL n=11, UFD n=9) and
are never pooled across detectors. Per-run data in each
`results/open-*-<preset>[-nonoise]-20261222/results.json`; noise-off runs
cross-check the σ=0 column of the noise-on sweeps. The per-cue `full_no_noise`
row in `mechanism.json` (9/11) and the `standard` noise-off row here (10/11)
use the same pipeline settings and differ only in the final save format (the
ablation writes PNG, these preset runs end on a JPEG save), so they are not two
measurements of one thing.*

**Noise on vs off - the crux.** Turning the Gaussian-noise term off changes almost
nothing: the collapse is set by the *preset level* (camera/FFT/JPEG strength), not
by the noise term. SDXL light flips 3/11 with or without noise; SDXL standard is
10/11 (off) vs 11/11 (on) - the noise term's single largest marginal effect is
**+1 flip**; UFD is within ±1 flip everywhere. Training a detector to be invariant
to Gaussian noise alone would therefore miss the cue that actually carries the
collapse (see [`DEFENSE.md`](DEFENSE.md)).

**Saturation / ceiling.** The `aggressive` preset is the **ceiling result**, not a
recommended strength. SDXL is already at **11/11 from the camera/FFT/JPEG pipeline
alone with noise off**, so `aggressive` buys no additional flips over `standard` -
only visible quality loss - and UFD stays resistant even at the ceiling (≤1/9). The
pipeline saturates against SDXL from `standard` onward; there is nothing left for a
heavier preset to collapse.

**Controls (real photos, expect "real").** Read these flip numbers against the
detectors' baseline reliability on genuine photographs. On 3 real public-domain
photos (scikit-image samples), `Organika/sdxl-detector` **false-positives 2/3** -
it calls two real photos "AI" at p 0.999 and 0.895 - while `UniversalFakeDetect`
is 0/3. The SDXL detector both over-flags real photos *and* collapses under
processing; its 55% baseline flag rate and its flips should both be read with that
unreliability in mind.
[`controls_fp.json`](results/open-organika-sdxl-detector-20261222/controls_fp.json).

**Break and recover (primary detector).** The SDXL head's recall on laundered
fakes drops 0.60 -> 0.05; a linear head retrained on the same laundering (frozen
backbone) recovers it to 0.85 (clean recall 0.85). See
[`harden_results.json`](results/open-organika-sdxl-detector-20261222/harden_results.json)
and [`DEFENSE.md`](DEFENSE.md).

![SDXL fragility curve](results/open-organika-sdxl-detector-20261222/fragility.png)

![before/after contact sheet](results/open-organika-sdxl-detector-20261222/contact_sheet.png)

Before/after score cards:
[`results/open-organika-sdxl-detector-20261222/cards/`](results/open-organika-sdxl-detector-20261222/cards/).
Determinism is **pixel-level**: identical input + preset + seed give bit-identical
pixels; output *file* bytes differ only because the fabricated EXIF stamps the
current time, so compare decoded pixels, not file hashes.

### Correction to the hypothesis above

The "How it works" hypothesis - *moderate Gaussian noise degrades the fingerprint
and a JPEG round-trip launders the residual* - is **not** what the measurement
shows for these detectors (2026-12-22):

- **Gaussian noise is not the main driver.** Noise alone flips 5/11 of the SDXL
  detector's eligible subjects (mean p 0.98 -> 0.55). The collapse happens with
  noise *off*: the full `standard` preset with the Gaussian stage disabled
  already flips 10/11 (mean p 0.980 -> 0.109 over the flagged subset).
- **JPEG does not "launder the residual."** Camera/JPEG alone is the *weakest*
  single cue (2/11 flipped, mean 0.80). FFT spectral reshaping (5/11) and, above
  all, the **combination** of stages (full-minus-noise: 9/11) drive the collapse.
- **The cues are non-additive and detector-specific.** For UFD, camera/JPEG alone
  flips 5/9, yet adding FFT *restores* its confidence (0/9). Per-cue data:
  [`mechanism.json`](results/open-organika-sdxl-detector-20261222/mechanism.json).

Regenerate the per-cue data from the shipped subjects
([`data/subjects/`](data/subjects/MANIFEST.md)) with
`python -m bench.ablate --detector sdxl-detector --subjects data/subjects`
(add `--detector ufd` for the second arm; see
[`bench/README.md`](bench/README.md#per-cue-ablation)).

### Vendor case note (dated)

A **dated black-box snapshot** of SightEngine's public `genai` detector, taken
through its public web demo on **2026-12-22**, **unauthenticated and
non-affiliated**. It is one dated data point that drifts whenever the vendor
retrains - not a property of the images, not a certification, and **not** a claim
that the tool "defeats SightEngine." This is the robustness-report framing; the
report addressed to the vendor is
[`disclosure/sightengine-report.md`](disclosure/sightengine-report.md) and this
is its Appendix A. Full data + caveats:
[`results/vendor-sightengine-20261222/`](results/vendor-sightengine-20261222/).

**The cap is part of the result, not a footnote.** The public demo allows only a
limited number of anonymous checks: after **8 anonymous checks** it gates further
use behind account signup. Those 8 were spent on **4 subjects × (before, after)**.
We **did not create an account** - keeping the snapshot to the public, keyless demo
(nothing signed up for, no terms accepted) is deliberate. So **N = 4**, and the
human-photo false-positive controls and the re-encode (`sigma0`) control
**could not be measured keyless** and were not run. The free tier (50/day, keyed)
is the documented path that would complete them.

All four pristine subjects were flagged *Likely AI-generated* at baseline
(eligible 4/4). Score = the demo's big **"GenAI" panel percentage**; verdict = the
demo headline. The panel-to-API (`type.ai_generated`) **field mapping is
unverified** (no key used), and the `genai` model **version is whatever was live
that day** (the demo exposes none).

| id | GenAI before | GenAI after (`standard`) | Δ | flipped |
|---|---|---|---|---|
| subj_00 | 94% | 90% | −4 | no |
| subj_01 | 94% | 91% | −3 | no |
| subj_02 | 95% | 81% | −14 | no |
| subj_03 | 95% | 94% | −1 | no |
| **mean** | **94.5%** | **89.0%** | **−5.5** | **0 / 4** |

Control row: human-photo FP controls and `sigma0` re-encode control - **not
measured (keyless cap)**.

**Where it lands, honestly.** The two open detectors sat at opposite ends of this
same preset: SDXL **collapsed** (11/11 flipped, 0.980→0.001), UFD **barely moved**
(1/9, 0.917→0.873). On this keyless snapshot SightEngine's `genai` lands at the
**resistant end, with UFD** - 0/4 flipped, scores down only 5.5 pp - **not** in the
middle and nowhere near SDXL's collapse. The one nuance we won't smooth over:
subj_02 fell 14 points, so the preset is not inert; whether a heavier preset or
larger N would reach the decision point is **unmeasured** on four images.

Before / after demo verdicts (the 4 measured pairs):

<table>
<tr><th>subject</th><th>before (pristine)</th><th>after (<code>standard</code>)</th></tr>
<tr><td>subj_00</td><td><img src="results/vendor-sightengine-20261222/shots/subj_00__before.png" width="380"></td><td><img src="results/vendor-sightengine-20261222/shots/subj_00__after.png" width="380"></td></tr>
<tr><td>subj_01</td><td><img src="results/vendor-sightengine-20261222/shots/subj_01__before.png" width="380"></td><td><img src="results/vendor-sightengine-20261222/shots/subj_01__after.png" width="380"></td></tr>
<tr><td>subj_02</td><td><img src="results/vendor-sightengine-20261222/shots/subj_02__before.png" width="380"></td><td><img src="results/vendor-sightengine-20261222/shots/subj_02__after.png" width="380"></td></tr>
<tr><td>subj_03</td><td><img src="results/vendor-sightengine-20261222/shots/subj_03__before.png" width="380"></td><td><img src="results/vendor-sightengine-20261222/shots/subj_03__after.png" width="380"></td></tr>
</table>

Reproduce against your own model (needs your own `SIGHTENGINE_API_USER` /
`SIGHTENGINE_API_SECRET`; a keyed run also reaches the controls this snapshot
could not):

```bash
python -m eval.run_eval  --manifest <your_manifest> --detector sightengine \
    --preset standard --out results/sightengine-standard-<YYYYMMDD> --render-cards
python -m bench.run_bench --manifest <your_manifest> --detector sightengine \
    --preset standard --sigmas 0.0,0.008,0.02,0.035,0.05 \
    --out results/sightengine-sweep-<YYYYMMDD> --plot
```

## For defenders

[`DEFENSE.md`](DEFENSE.md) is the constructive half of this project: which cue
collapses under which perturbation, which perturbations are cheap to augment
against, and what a hardened detector retrains with (frequency-domain
augmentation, a per-cue combination curriculum rather than a noise + JPEG one,
ensembling across cues, and training against the perturbation's own signature).
The ablation is why the curriculum is per-cue: the spectral and camera stages
carry the collapse and the noise term contributes one flip at most.
It also makes the structural point that cryptographic provenance (C2PA) and
pixel forensics answer different questions and neither substitutes for the
other. Disclosure practice is in [`DISCLOSURE.md`](DISCLOSURE.md).

## Threat model - what it does and does not affect

Affects (pixel-level detectors):
- frequency-fingerprint classifiers (the most exposed as measured: the SDXL
  detector flips 11/11 at `standard`, carried by the spectral stage);
- texture-statistic features (GLCM/LBP);
- learned CNN detectors trained only on clean generator output;
- metadata/EXIF heuristics (EXIF is trivially faked and should carry no weight).

Does not affect:
- cryptographic provenance (C2PA / Content Credentials) - not in the pixels;
- specific deployed invisible watermarks (no evidence of removal is claimed);
- multi-signal pipelines that fuse provenance, reverse search, and human review;
- a detector hardened per `DEFENSE.md` - the perturbations are cheap to augment
  against, and heavy presets leave their own detectable signature.

## Limitations

The output is a dated, single-vendor snapshot, not a property of the images;
heavy presets degrade image quality visibly; the perturbation is itself
detectable; and results do not transfer across detectors without re-measuring.
Full discussion: [`docs/limits.md`](docs/limits.md).

## Citation

See [`CITATION.cff`](CITATION.cff). This work is derived from PurinNyova's
[Image-Detection-Bypass-Utility](https://github.com/PurinNyova/Image-Detection-Bypass-Utility)
and adapts the non-semantic attack from **UnMarker: A Universal Attack on
Defensive Image Watermarking** (Kassis & Hengartner, IEEE S&P 2025). Attribution
and the license discussion are in [`NOTICE`](NOTICE).

## License

GNU AGPL-3.0-or-later. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). The
upstream project ships an AGPLv3 license file and states future updates are
AGPLv3; this derivative adopts AGPL-3.0-or-later accordingly.
