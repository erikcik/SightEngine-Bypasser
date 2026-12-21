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
- **The robustness community** - a reproducible apparatus for the
  noise/JPEG-laundering question, with dated, single-vendor measurements.

## How it works

Generative models often leave a frequency fingerprint that pixel-based detectors
key on. The hypothesis this benchmark measures: moderate Gaussian sensor noise
degrades that fingerprint, and a JPEG recompression round-trip launders the
residual high-frequency structure. The pipeline (`sebp.process_image`) runs in
three conceptual groups; the sweep in `bench/` quantifies the effect per
detector.

```
 input image (RGB)
      |
  [A] spectral / statistical disruption
      - non-semantic attack (UnMarker; optional)
      - CLAHE, FFT spectral match + phase perturbation
      - GLCM / LBP texture normalization (with a real-photo reference)
      |
  [B] controlled Gaussian sensor noise          <-- primary swept variable
      - additive Gaussian noise at sigma
      - small randomized spatial perturbation
      |
  [C] physical-camera simulation
      - Bayer mosaic/demosaic, chromatic aberration, vignette
      - read/shot noise, hot pixels, banding, motion blur
      - JPEG recompression cycle(s)              <-- the laundering step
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

**Pending.** No detector numbers have been measured and committed yet. The table
and figures below are filled from `results/` once a run exists; see
[`results/README.md`](results/README.md) for the exact protocol. Numbers are
never hand-entered - each ships with its `results.json` and a measurement date.

Before/after at the `standard` preset (SightEngine `genai`, worked example):

| metric                               | value       |
|--------------------------------------|-------------|
| images (flagged AI at baseline)      | _pending_   |
| mean AI-probability, before          | _pending_   |
| mean AI-probability, after           | _pending_   |
| samples flipped below 0.5            | _pending_ % |
| measurement date / model snapshot    | _pending_   |

Fragility curve (AI-probability vs Gaussian noise sigma): _figure pending_ -
will be `results/<run>/fragility.png`. Before/after score cards: _pending_ -
will be `results/<run>/cards/*.png`.

Reproduce (needs your own `SIGHTENGINE_API_USER` / `SIGHTENGINE_API_SECRET`):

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
augmentation, a noise + JPEG curriculum centred on the measured collapse point,
ensembling across cues, and training against the perturbation's own signature).
It also makes the structural point that cryptographic provenance (C2PA) and
pixel forensics answer different questions and neither substitutes for the
other. Disclosure practice is in [`DISCLOSURE.md`](DISCLOSURE.md).

## Threat model - what it does and does not affect

Affects (pixel-level detectors):
- frequency-fingerprint classifiers (the primary target of the hypothesis);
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
