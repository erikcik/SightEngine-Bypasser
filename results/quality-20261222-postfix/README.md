# quality-20261222-postfix — perceptual cost (LPIPS / SSIM), post-fix

Now a **live result**: the FFT brightness fix (commit `0a9f83f`) changes the
processed pixels, so the distance from the pristine input moves a lot. Computed from
the already-written `processed/` images of the standard noise-on sweep
(`results/open-organika-sdxl-detector-20261222-postfix/processed/`, not committed -
regenerate with the command in that run's README) vs the pristine subjects
— no re-processing. SSIM: skimage, RGB, data_range 255. LPIPS: AlexNet backbone,
inputs in [-1, 1]. Means over all 20 subjects and over each detector's
baseline-flagged subset.

| subset / sigma | SSIM (pre-fix → post-fix) | LPIPS (pre-fix → post-fix) |
|---|---|---|
| SDXL flagged (n=11), σ=0 | 0.352 → **0.691** | 0.790 → **0.333** |
| SDXL flagged, σ=0.02 | 0.341 → **0.658** | 0.814 → **0.391** |
| UFD flagged (n=9), σ=0 | 0.367 → **0.695** | 0.808 → **0.352** |
| UFD flagged, σ=0.02 | 0.356 → **0.660** | 0.833 → **0.415** |
| all-20, σ=0 | — → **0.679** | — → **0.329** |
| all-20, σ=0.02 | — → **0.648** | — → **0.380** |

**SSIM roughly doubles and LPIPS roughly halves.** The pre-fix pipeline rode up in
brightness (SSIM ~0.34, over-exposed white blobs); the fix re-matches each channel's
mean and contrast, so the outputs read like long exposures and sit far closer to the
originals. The pre-fix values are from `paper/data/sweep.tex`. Full per-subject data:
`quality.json`.
