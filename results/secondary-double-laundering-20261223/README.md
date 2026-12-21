# Secondary set — double-laundering of the 8 provided images (2026-12-23, post-fix)

Re-measurement of the double-laundering check through the **fixed** pipeline
(commit `0a9f83f`). **Reported separately from the open study, and not as pristine
subjects**, because these 8 `ComfyUI_0000X_.png` files (in `data/secondary/`) are
**already outputs of a bypass pipeline**, not clean generator images: each embeds a
`LoadImage -> NovaNodes + CameraOptionsNode + NSOptionsNode -> SaveImage` graph
(non-semantic attack, FFT, Gaussian noise, JPEG, EXIF spoofing already applied).
There is **no generator** in any graph, so **no generator-provenance is claimed**.
The 8 references resolve to **7 distinct source filenames** and **6 distinct images
by content** (`result.png` and `result (5).png` are byte-identical; one
`Image-Fixer-Stage1` source is loaded twice).

## Result — nothing to flip (unchanged by the fix)

| detector | flagged AI at baseline | mean p(AI) | n |
|---|---|---|---|
| Organika/sdxl-detector | 0/8 (0%) | 0.051 | 8 |
| UniversalFakeDetect CLIP:ViT-L/14 | 0/8 (0%) | 0.027 | 8 |

Both detectors already read all 8 as **real** before any re-processing, so the flip
metric has zero eligible samples: re-laundering an already-laundered image measures
nothing. The FFT brightness fix does not change this — the baseline scores are of
the *input* images, which the fix does not touch; re-processing them through the
fixed `standard` preset (sigmas 0.0 / 0.02 / 0.05) only drives the scores lower
still (see each detector subdir's `results.json`). This confirms the provided set
cannot serve as baseline-flagged subjects (hence the diffusiondb subjects used in
the open study), and that the tool's own output already evades both detectors at
rest.

**Caveat:** the pre-bypass originals are not available, so this cannot attribute the
evasion to the pipeline versus the (unknown) upstream generator. It measures the end
state, not a flip.
