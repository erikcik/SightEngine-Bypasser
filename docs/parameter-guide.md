# Parameter guide

Every stage below maps to a block in the preset YAML (`configs/*.yaml`) and to a
flag on the low-level engine (`python -m sebp.image_postprocess.processor`). The
preset is the reproducible unit: it records the exact configuration at which a
number in `results/` was measured.

The three shipped presets are **measurement points**, not tuned "attack
strengths". Their defining values:

| stage / key          | light   | standard | aggressive |
|----------------------|---------|----------|------------|
| `noise_sigma`        | 0.008   | 0.02     | 0.05       |
| fft.strength         | 0.5     | 0.8      | 0.9        |
| fft.randomness       | 0.03    | 0.07     | 0.12       |
| fft.phase_perturb    | 0.05    | 0.1      | 0.2        |
| perturb.magnitude    | 0.006   | 0.01     | 0.02       |
| camera.bayer         | false   | true     | true       |
| camera.jpeg_cycles   | 1       | 2        | 4          |
| camera.jpeg_qmin/max | 88/96   | 70/88    | 43/75      |
| camera.chroma        | 0.5     | 1.0      | 1.2        |

## Primary variable

- **`noise_sigma`** - standard deviation of additive Gaussian noise as a
  fraction of 255 (so 0.02 ~= 5 gray levels). This is the axis `bench/` sweeps.
  Override it directly with `--noise-sigma` on either CLI.

## Group A - spectral / statistical disruption

### CLAHE (`stages.clahe`)
- `clip` - Contrast Limited Adaptive Histogram Equalization clip limit.
- `tile` - number of tiles in the CLAHE grid; larger = finer local contrast.
Off in all shipped presets.

### FFT spectral matching (`stages.fft`)
- `mode` - `auto` (use a reference if provided, else model), `ref` (use the
  `references.fft_ref` image), or `model` (a 1/f-style analytic spectrum).
- `alpha` - slope of the analytic spectrum in `model` mode.
- `cutoff` - frequency cutoff (0..1); lower keeps only low frequencies.
- `strength` - blend ratio for the spectral reshaping (0 = off, 1 = full).
- `randomness` - stochastic variation injected into the spectrum.
- `phase_perturb` - random phase perturbation in radians.
- `radial_smooth` - bins for radial spectrum smoothing.

### GLCM texture normalization (`stages.glcm`)
Matches Gray-Level Co-occurrence Matrix statistics toward a reference image.
- `distances`, `angles`, `levels` - GLCM construction parameters.
- `strength` - blend factor (0..1).
Needs a `references.fft_ref`; off in all shipped presets.

### LBP micro-texture normalization (`stages.lbp`)
Matches Local Binary Pattern histograms toward a reference image.
- `radius`, `n_points`, `method` (`default|ror|uniform|var`), `strength`.
Needs a `references.fft_ref`; off in all shipped presets.

### Non-semantic attack (`stages.non_semantic`)
The UnMarker-style optimisation (maximise spectral change under an LPIPS + L2
budget). Requires the `ai` extra (torch, torchvision, lpips) and runs on
cuda/mps/cpu.
- `iterations`, `learning_rate` - optimiser schedule.
- `t_lpips`, `t_l2` - perceptual / geometric thresholds.
- `c_lpips`, `c_l2` - penalty weights.
- `grad_clip` - gradient clip value.
Off by default (slow, and optional dependency).

## Group B - controlled Gaussian sensor noise

### Noise (`stages.noise`)
- `enabled` - toggles the Gaussian noise stage, which uses `noise_sigma`.

### Spatial perturbation (`stages.perturb`)
- `magnitude` - per-pixel jitter as a fraction of range.

## Group C - physical-camera simulation (`stages.camera`)

- `bayer` - apply a Bayer mosaic + demosaic round-trip.
- `jpeg_cycles` - number of JPEG recompression passes (the laundering step).
- `jpeg_qmin` / `jpeg_qmax` - quality range sampled per cycle.
- `vignette_strength` - lens vignette (0..1).
- `chroma_strength` - chromatic aberration shift in pixels.
- `iso_scale` - exposure/ISO scale for shot noise.
- `read_noise` - read-noise sigma.
- `hot_pixel_prob` - per-pixel hot-pixel probability.
- `banding_strength` - horizontal banding amplitude.
- `motion_blur_kernel` - motion-blur kernel size (1 = none).

## Other stages

- `stages.awb` - auto white balance (grey-world, or toward `awb.ref`).
- `stages.blend` - k-means color region blend (off by default).
- `stages.lut` - apply a 1D/3D LUT from `lut.file` at `lut.strength`.
- `references.fft_ref` - a real-photo reference used by FFT/GLCM/LBP matching.
- `seed` - RNG seed; set for reproducible outputs.

## Reproducibility

With a fixed `seed`, the pipeline is deterministic in its **pixels**: the same
input, preset, and seed produce bit-identical image data (verified: zero
per-pixel difference across repeated runs). One caveat - the fabricated camera
EXIF embeds a wall-clock `DateTime` (`datetime.now()`) at save time, so the
encoded *file bytes* differ by that timestamp between runs even though the pixels
match. Compare decoded pixels, not file hashes, to check reproducibility.

Pass `--print-config` to `python -m sebp` to dump the fully resolved parameter
set (and write a `<output>.sebp.json` sidecar). Result files written by
`eval/` and `bench/` embed the same resolved config, the date, the detector
name, and the `sebp` version.
