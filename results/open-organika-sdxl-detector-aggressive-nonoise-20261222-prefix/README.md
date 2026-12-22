# organika-sdxl-detector - preset 'aggressive', Gaussian-noise stage DISABLED (20261222-prefix)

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
PYTHONPATH=/Users/eraybaba/Developer/SightEngine-Bypasser:/Users/eraybaba/Developer/se-eval/scripts \
  python -m bench.run_bench --images /Users/eraybaba/Developer/se-eval/data/subjects/subj_*.png \
  --detector hf_detectors:SDXLDetector \
  --preset aggressive --no-noise --sigmas 0.0 --out results/open-organika-sdxl-detector-aggressive-nonoise-20261222-prefix --plot --seed 1
```
