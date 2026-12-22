# organika-sdxl-detector - preset 'aggressive', Gaussian-noise stage DISABLED (20261222-prefix), pre-fix history, not comparable

> **Historical.** This run was produced before the FFT brightness fix
> (`0a9f83f`), so its processed outputs are over-exposed (mean luminance roughly
> doubled, SSIM ~0.34) and its numbers are not comparable to the post-fix set.
> The current run is `results/open-organika-sdxl-detector-aggressive-nonoise-20261222-postfix/`, measured later
> the same day after the fix; do not compare or pool the two. These numbers come
> from the pipeline before `0a9f83f`, run from a scratch checkout whose
> detector adapter (`hf_detectors`) is now vendored as
> `eval/detectors/hf_detectors.py`.

Crux measurement. The full 'aggressive' pipeline (FFT/spectral reshaping, CLAHE,
small spatial perturbation, camera simulation, JPEG recompression) is applied
with the additive Gaussian-noise stage **turned off** (`--no-noise`), so any
collapse here is driven by the non-noise cues, not by sensor noise.

- Subjects: 20 pristine diffusiondb (SD) images, baseline-flagged subset only
  for the flip metric. Detector threshold 0.5. Seed 1.
- Baseline-flagged (eligible): **11**; flipped to 'real' with noise off:
  **11/11**; mean p(AI) 0.9797 -> 0.033.
- Compare with the noise-ON run at this preset
  (`results/open-organika-sdxl-detector-aggressive-20261222-prefix/`,
  representative sigma) to read the noise term's marginal contribution.

Files: `results.json` (per-sample, resolved config, `meta.noise_stage=disabled`),
`fragility.png`, `controls_fp.json` (detector baseline false-positive controls,
preset-independent). Reproduce:

```bash
PYTHONPATH=. \
  python -m bench.run_bench --images data/subjects/subj_*.png \
  --detector eval.detectors.hf_detectors:SDXLDetector \
  --preset aggressive --no-noise --sigmas 0.0 --out results/open-organika-sdxl-detector-aggressive-nonoise-20261222-prefix --plot --seed 1
```
