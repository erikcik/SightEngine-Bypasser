# Detector-Specific Fragility and the Cost of Hardening AI-Image Detectors

Eray Baydemir, independent researcher · [eraybaydemir.com](https://eraybaydemir.com) · [GitHub](https://github.com/erikcik)

[Read the paper](main.pdf) or open the [LaTeX source](main.tex).
Run `tectonic main.tex` from this directory. The build reads the checked-in
tables, [preset settings](../configs/) and [archived figures](../results/).
It requires no detector inference or vendor access.

## Post-fix measurements from 22 December 2026

The [revision map](REMEASURE.md) records the changes after the FFT correction
in `0a9f83f`. Of 20 DiffusionDB originals, [SDXL](../results/open-organika-sdxl-detector-20261222-postfix/)
flagged 11 and [UniversalFakeDetect](../results/open-universalfakedetect-20261222-postfix/)
flagged nine at 0.5. Each detector keeps its own denominator. The standard JPEG
preset reversed 7/11 SDXL flags and 4/9 UFD flags. Gaussian noise had the
largest isolated effect for SDXL, and camera simulation with JPEG did for UFD.
FFT alone reversed 1/11 and 0/9 respectively.

| Result | Evidence |
| --- | --- |
| Preset matrix | [Twelve runs](../results/_summary_table_20261222-postfix.json) with per-image scores in each run's `results.json` |
| Stage ablation | [Both detectors, final PNG](../results/open-organika-sdxl-detector-20261222-postfix/mechanism.json) |
| Standard sweep quality | [LPIPS and SSIM by subject and subset](../results/quality-20261222-postfix/quality.json) |
| Unmodified photo controls | [SDXL, 2/3](../results/open-organika-sdxl-detector-20261222-postfix/controls_fp.json) and [UFD, 0/3](../results/open-universalfakedetect-20261222-postfix/controls_fp.json) false positives |
| Frozen-backbone recovery | [Recall, accuracy and photo false-positive rates](../results/open-organika-sdxl-detector-20261222-postfix/harden_results.json) |
| SightEngine | [Three complete pairs, one gated check](../results/vendor-sightengine-20261222-postfix/results.json) and [two screenshots](../results/vendor-sightengine-20261222-postfix/shots/) |

Figure 2 and the paired tables use the original flags. The archived
`fragility.png` plots in Figure 3 average scores across all 20 inputs.
Figures 4 and 5 show the first eight eligible pairs per detector. The
ablation and preset runs use different final encodings. At standard settings
SDXL lost 5/11 flags with PNG and 7/11 with JPEG.

The head fit used 80 training and 20 test images per class. The released
Swin head pools features. The refitted head uses the upper-left spatial
vector before final normalisation and pooling, despite the CLS label in
the archived JSON. On the training preset alone, processed recall rose
from 0.35 to 0.95 and processed-photo false positives rose from 0/20 to
3/20. Cats vs Dogs supplied every photograph, so the head may have learned
subject matter.

The public demo retained all three paired verdicts. The anonymous limit
refused the eighth submission; seven completed. The paired means exclude the incomplete fourth
subject. The PNG-to-JPEG change and fabricated camera EXIF confound the
comparison. There were no controls or noise sweep. The [pre-fix 22 December
snapshot](../results/vendor-sightengine-20261222-prefix/) is historical.

## Rebuilding and checking the data

From this directory, run the following with Python's standard library and
Tectonic.

```sh
python3 build_tables.py
tectonic main.tex
```

The script checks the baseline scores and every zero-noise point against
the separate noise-off runs. It joins the standard scores to the archived
quality JSON by subject and noise level, checks the subset means and writes
the preset matrix, sweep, per-subject rows and plot data. The generated
[quality CSV](data/quality.csv) contains 77 SDXL and 63 UFD rows, counting
the six shared subjects in both subsets.

For an independent check, run `python3 measure_quality.py ../data/subjects`.
This verifies original hashes and recomputes all 140 unique image pairs at
native resolution against the four-decimal archive. It requires the original
PNGs, the standard SDXL run's `processed/` JPEGs (excluded from Git), a cached
AlexNet checkpoint, LPIPS, PyTorch, torchvision, scikit-image, NumPy and
Pillow. The check leaves the archive and paper data unchanged.
