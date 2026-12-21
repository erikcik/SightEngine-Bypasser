# ComfyUI integration (optional)

A thin ComfyUI wrapper around the same `sebp` pipeline, for applying and
inspecting the perturbation suite interactively. It is an optional convenience,
not the core of the project; the headless CLI (`python -m sebp`) and the
`bench/`+`eval/` runners are what produce measurements.

Same education-only scope as the rest of the repository: this applies
camera-like perturbations so you can see and measure their effect on a detector.
It is not a one-click service for passing synthetic media off as real, and the
limits in `../../docs/limits.md` apply unchanged.

## Nodes

Three nodes, category `postprocessing`:

- **Camera Options (NOVA)** -> outputs `CAMERAOPT`: Bayer, JPEG cycles/quality,
  vignette, chromatic aberration, ISO/read noise, hot pixels, banding, motion
  blur.
- **Non-semantic Options (NOVA)** -> outputs `NONSEMANTICOP`: the UnMarker-style
  optimisation parameters (needs the `ai` extra: torch/torchvision/lpips).
- **Image Postprocess (NOVA NODES)** -> takes an `IMAGE` plus optional
  `CAMERAOPT` and `NONSEMANTICOP`, runs `sebp.process_image`, returns the
  processed `IMAGE` and a status `STRING`.

Typical graph:

```
Camera Options (NOVA) ------\
                             -> Image Postprocess (NOVA NODES) -> IMAGE
Non-semantic Options (NOVA) /
Load Image ----------------/
```

## Install

```bash
# 1. install the library so `sebp` is importable
pip install -e ".[ai]"        # from the repo root; 'ai' adds torch/lpips for the NS node

# 2. make this folder visible to ComfyUI
ln -s "$(pwd)/integrations/comfyui" /path/to/ComfyUI/custom_nodes/sebp_nodes
```

Then restart ComfyUI. The nodes import `sebp` from your environment; if `sebp`
is not installed the main node raises a clear ImportError instead of loading.

Derived from the ComfyUI nodes in PurinNyova's Image-Detection-Bypass-Utility
(with thanks to u/Race88 for the original ComfyUI code). See `../../NOTICE`.
