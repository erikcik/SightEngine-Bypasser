# organika-sdxl-detector — aggressive preset, noise on (preset sigma) (20261222-postfix)

Detector: **organika-sdxl-detector**. Preset: **aggressive**. Threshold: 0.5. Seed: 1. Noise stage: **enabled**.

## Subjects (pristine AI images)

- Dataset: `poloclub/diffusiondb`, unit `images/part-000001.zip`, licence `CC0-1.0`.
- 20 images, Stable Diffusion generations (photorealistic, varied prompts). Selection: first N distinct PNGs with min side >=224.
- Subjects are selected by the dataset's ground-truth AI label, not by any detector score.

## Baseline and headline

Baseline: n=20, mean p(AI)=0.5536, flag rate 0.55 at threshold 0.5 (11/20).

Over the baseline-flagged (eligible) subset (n=11), at the headline sigma **0.05**: mean p(AI) **0.9797 -> 0.2506**, **8/11** flipped to 'real'.

## Fragility curve

| sigma (frac 255) | n eligible | mean p(AI), all 20 | median p(AI), all 20 | flip rate (of n eligible) |
|---|---|---|---|---|
| 0.0 | 11 | 0.6635 | 0.9439 | 0.000 |
| 0.004 | 11 | 0.6425 | 0.9456 | 0.000 |
| 0.008 | 11 | 0.6093 | 0.9174 | 0.091 |
| 0.012 | 11 | 0.6006 | 0.8582 | 0.182 |
| 0.02 | 11 | 0.4468 | 0.2591 | 0.364 |
| 0.035 | 11 | 0.3127 | 0.0152 | 0.455 |
| 0.05 | 11 | 0.1405 | 0.0002 | 0.727 |

*Flip rate is over samples flagged AI at baseline (`n eligible`); the mean and median columns are over all 20 subjects. The baseline flag rate is itself reported and never pooled across detectors.*

## Reproduce
```bash
PYTHONPATH=. <venv>/bin/python -m bench.run_bench \
  --images data/subjects/subj_*.png --detector sdxl-detector \
  --preset aggressive --sigmas 0.0,0.004,0.008,0.012,0.02,0.035,0.05 \
  --out results/open-organika-sdxl-detector-aggressive-20261222-postfix --plot --keep-outputs --seed 1
```

(The full 20261222-postfix set is regenerated in one pass by `python -m bench.reproduce --date 20261222-postfix`.)

## Inputs (sha256)

| subject | sha256 |
|---|---|
| subj_00.png | `55a2fc48c23e30c9d5f2ffb9c7bb7d1478d651c00b24e078ffd1b5c22e31b5f0` |
| subj_01.png | `8d7ffc626781bf3766529846b3a294c8449c8cebcb1001b7944169832038afbf` |
| subj_02.png | `b5e51f7c764fe5fb6065a1ac5c45bc1e9c5feb7e3bfb630fdb92e79a61aa8fa0` |
| subj_03.png | `63a09b7f008ec6c3fbc46bf5054bf92dfe693d46a952854edc1c35e1dea52615` |
| subj_04.png | `b676a41673b3f4386daefdc689503889207471837bca6a9d2addb320135bb52f` |
| subj_05.png | `33aa2e8b27f3a00e584682775d2950ca92f771a386a306f0a732cb18c03ddb05` |
| subj_06.png | `224139496f20c2afc4025bb257c2b199e2e4660e9ddc431deb49b51c5261fc51` |
| subj_07.png | `6ec353c63b6a943569b06702293cd6ce8c6a6753d2e5d8a3a5402723fd52758e` |
| subj_08.png | `30cd66f0a5370ec65197b36a8a310f0100122179a1e6241c982c970baace343f` |
| subj_09.png | `3604900d41bc347a665b8e9364fe9a795b4727e2eef3e59c4c394450e7fc92ca` |
| subj_10.png | `627a4e3125e4e85ec28891a8851d83e11c712da3ae5efa89c098647a1f101552` |
| subj_11.png | `8e590a97b32f6268139ab04546a83b4617c57561f910ff2d8c11466c4ae7c77a` |
| subj_12.png | `a5691a25b3d2c9fa9fd0700466223839a52475047dffcefabd17fbe33aebb076` |
| subj_13.png | `a9a8e44f827cc36b2d8ceab84258e4da96e6513cf8142dda31512b73ff649beb` |
| subj_14.png | `61e44dce6441882feabc00aed3673f841151ffd6bded10c62652e8ce6d639a1f` |
| subj_15.png | `2be9aaf036e7030b8f48e6d9afe37a5abca5aa914a9a762589746e6601ca0c11` |
| subj_16.png | `a57a745e33b07749df274d07ca51ef2657f89d6146353dbc5787bc92d607b7ed` |
| subj_17.png | `6f85b98cff6ae6dd3102150c705208dbcdcfed83550dc8dd98e06b0f166cbd93` |
| subj_18.png | `860b5dafa8daab32fe3f479596912cad14000d45148f74167c4d34d2b070d4d5` |
| subj_19.png | `72ce2948ae118dd939119d2edb919535bc7aeea44d047fec89b864658939fc39` |

Dataset revision: `(see dataset card)`.

Files: `results.json`, `results.csv`, `fragility.png`, `controls_fp.json`, `processed/` (not committed - regenerate with the command below), `cards/`, `contact_sheet.png`.
