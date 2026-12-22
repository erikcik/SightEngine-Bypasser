# Secondary set - double-laundering of the 8 provided images (2026-12-22, pre-fix), history, superseded

> **Historical.** This run used the pipeline from before the FFT brightness fix
> (`0a9f83f`). Its baseline scores are of the unprocessed inputs and are unchanged
> by the fix, but its re-processed scores come from the over-exposed pipeline. The
> current record is `results/secondary-double-laundering-20261222-postfix/`, which
> also states the inputs' provenance (unknown source and licence, no consent
> record); do not compare or pool the two.

**Reported separately from the open study, and not as pristine subjects**, because
these 8 `ComfyUI_0000X_.png` files are **already outputs of this bypass pipeline**,
not clean generator images. Each one's embedded ComfyUI graph is
`LoadImage -> NovaNodes + CameraOptionsNode + NSOptionsNode -> SaveImage` — the
tool's own nodes, with `non_semantic=True` (the 500-iteration UnMarker attack),
FFT, Gaussian noise, 2× JPEG and EXIF spoofing already applied. There is **no
generator** in any graph (no checkpoint / sampler / VAE), so **no
generator-provenance is claimed**; the embedded metadata is post-processing
provenance only. Their `LoadImage` sources are themselves processed artifacts
(`result.png`, `input.png`, `Image-Fixer-Stage1/Final_*` from a separate
postprocess tool, `avatar.jpg`). The 8 workflows resolve to **7 distinct
sources**: `Image-Fixer-Stage1_00002_.png` is loaded by two of the workflows, so
the 8 references are **7 distinct source filenames**. Those 7 filenames in turn
carry only **6 distinct images by content** — `result.png` and `result (5).png`
are byte-identical (same embedded content hash). So: 8 references → **7 distinct
sources** → 6 distinct images. (Verified against the workflows' embedded
`LoadImage` content hashes.)

## Result — nothing to flip

| detector | flagged AI at baseline | mean p(AI) | n |
|---|---|---|---|
| Organika/sdxl-detector | 0/8 (0%) | 0.051 | 8 |
| UniversalFakeDetect CLIP:ViT-L/14 | 0/8 (0%) | 0.027 | 8 |

Both detectors already read all 8 as **real** before any re-processing, so the
flip metric has zero eligible samples: re-laundering an already-laundered image
measures nothing. This is the "double-laundering" check — it confirms the provided
set cannot serve as baseline-flagged subjects (hence the diffusiondb subjects used
in the open study), and that the tool's own output already evades both detectors
at rest.

**Caveat:** the pre-bypass originals are not available, so this cannot attribute
the evasion to the pipeline versus the (unknown) upstream generator. It measures
the end state, not a flip. Per-run data in each detector subdirectory's
`results.json`.
