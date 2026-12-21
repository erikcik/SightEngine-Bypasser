# Detector-Specific Fragility and the Cost of Hardening AI-Image Detectors

Eray Baydemir, independent researcher · [eraybaydemir.com](https://eraybaydemir.com) · [GitHub](https://github.com/erikcik)

[Read the paper](main.pdf) or open the [LaTeX source](main.tex).
Build from this directory with `tectonic main.tex`. The PDF uses the repository's
[presets](../configs/) and [archived figures](../results/) directly. No detector
inference or vendor access is needed for a build.

## Measurement records

All runs are dated 22 December 2026. The analysis follows the original flags
at a threshold of 0.5 separately for [SDXL](../results/open-organika-sdxl-detector-20261222/)
and [UniversalFakeDetect](../results/open-universalfakedetect-20261222/).

| Result | Evidence |
| --- | --- |
| Preset matrix | Per-image scores in the three preset runs per detector and their noise-off counterparts |
| Stage ablation | [Both detectors, final PNG](../results/open-organika-sdxl-detector-20261222/mechanism.json) |
| Controls | [SDXL](../results/open-organika-sdxl-detector-20261222/controls_fp.json) and [UFD](../results/open-universalfakedetect-20261222/controls_fp.json) |
| Frozen-backbone recovery | [Clean and processed split](../results/open-organika-sdxl-detector-20261222/harden_results.json) |
| SightEngine | [Four pairs and eight screenshots](../results/vendor-sightengine-20261222/) |

The archived plots average all 20 inputs separately for each model. Figure 2
and the paired tables select the original flags from the per-image scores.
The PNG ablation and JPEG preset runs have different final encodings.
The head fit uses 80 training and 20 test images per class. The released
Swin head uses pooled features. The new head uses the upper-left spatial
vector before final normalization and pooling, despite the “CLS” label in
the archived JSON. We tested only the training preset, on which the photo
false-positive rate rose from 0.00 to 0.10, and the head may have learned
subject matter because every photograph came from Cats vs Dogs.

## Rebuilding the tables

Run `python3 build_tables.py` here to regenerate the sweep, per-sample rows and
plot data from the archived scores and [quality measurements](data/quality.csv).
Only the Python standard library is needed for this step.

To recompute the image metrics, the original subject PNGs and both standard
runs' saved JPEGs in their respective `processed/` directories must be available
locally. These JPEGs are excluded from Git. Run the following from this
directory with the folder of original PNGs as the argument.

```sh
python3 measure_quality.py /path/to/subjects
python3 build_tables.py
tectonic main.tex
```

The metric calculation checks the original hashes and uses a cached AlexNet
checkpoint on CPU with LPIPS 0.1.4, PyTorch 2.10.0, torchvision 0.25.0,
scikit-image 0.26.0, NumPy and Pillow. The script reads the image pairs at
native resolution. Table 7 reports the nominal standard setting, and Table 4
summarises all seven settings.
