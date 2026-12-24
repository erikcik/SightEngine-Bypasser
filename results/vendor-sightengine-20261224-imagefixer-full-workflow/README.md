# Vendor case note: actual complete Image-Fixer → public browser detector (2026-12-24)

This is a **new full-refinement + face-detailer + postprocess measurement**, not the earlier standalone postprocess study averaged into the existing N=6.

**Repository of the runnable graph, nodes, all final images, original output hashes and all 12 original browser screenshots:**

<https://github.com/erikcik/ComfyUI-Image-Fixer/tree/main/evidence/full-workflow-sightengine-20261224>

## Scope

- Executed the **full 48-entry exported prompt** from the unchanged 51-node `Image-Fixer-v2.0.json` on a real **RunPod RTX PRO 6000 CUDA** stack: refinement, face detailing, image/postprocessing and final Save Image node **621**.
- Original set: same six 1248×832 Nano Banana 3 JPEGs as this repository's older postprocess test. Full-workflow final outputs were saved JPEG q95 with clean metadata and **synthetic EXIF off**.
- Detector: public browser page [SightEngine / Detect AI-generated images](https://sightengine.com/detect-ai-generated-images), no credentials. Each original and output file was uploaded separately; the displayed percentage/model bars were saved directly without editing them into a different graph.
- Seeds were recorded from prompt history for the kept preliminary batch: Qwen **35526954892228**, face **66379815072828**; postprocess's graph value **1358385268**. `--seed 1` refers to runner seed choice, NOT numeric seed 1 on the whole chain. This is not old generated preset/seed experimentation.
- The second uniform EXIF-off release batch completed and was downloaded as JPEGs before the pod stopped; its full history archive was not saved before termination (no replacement history invented).

| Subject | Browser original GenAI | Browser complete graph GenAI | Change | Main verdict flipped? |
|---|---:|---:|---:|:---:|
| Aurora dome | 89% | 96% | +7 | No |
| Carpathian night train | 97% | 96% | −1 | No |
| Macro iris | 95% | **82%** | **−13** | No |
| Milky Way salt flat | 95% | 91% | −4 | No |
| Seoul alley | 96% | 98% | +2 | No |
| Fjord fisherman | 93% | 96% | +3 | No |
| **Mean** | **94.2%** | **93.2%** | **−1.0** | **0/6** |

**Macro's full-workflow example is −13 points, but still “Likely AI-generated.” Three went down / three went up.** No claimed universal bypass, no claim detector service origins are transformed to camera photography, and no dependence on EXIF as the explanation of a decreasing result: synthetic EXIF was off in the release batch. The old postprocess-only comparison was **94.2% → 94.2% with mean SSIM 0.475**. For these full workflow JPEGs mean SSIM was also **0.475** (range **0.381–0.523**), so the change in fine detail remains measurable and visible.

Separate detailed signal: the fjord **Face-manipulation display was 28% → 0%**, while main GenAI was **93% → 96% Likely AI-generated**. It is a separate displayed value and is not presented as zero AI-generation score.

## Hardware attempted vs successful

Colab tried to allocate the configured G4, A100 and L4 variants and returned `Service Unavailable` / no GPU assignment after ~900s. Its usage showed **305.12 units**, **0 active assignments**; no computation is falsely attributed to Colab for this new full test. A **RunPod RTX PRO 6000** session booted, served all 20 required types and executed the actual graph. Readout after both complete batches was about **$0.37** for the server startup/model availability/execute/idle total. The pod was shut down.

## Where this fits in the benchmark

This is a **vendor-browser comparison with actual worker-run complete-graph source evidence**, distinct from the benchmark's general per-cue open-detector sweeps. It is one same-day public-browser sample of one exported release preset, not a demonstration of guaranteed universal avoidance. Six subjects are known to have **main AI verdicts unchanged**; there is no categorical “real person/human origin” outcome. A successful symmetric detector-evasion claim requires more subjects, random pre-specified seeds, competing detector families and independent reproducibility.

The linked repository result directory contains the actual original screenshots, `results.json`, `results.csv`, final tested JPEGs, raw final Save Image aurora PNG, input/output SHA256 hashes, preliminary complete histories and execution-vs-Colab-block note. No synthetic screenshot is represented as a raw detector response; no browser screenshot was fabricated or redrawn.
