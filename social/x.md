# X drafts

Status: unposted drafts. Numbers are from the 2026-12-22 runs (after the FFT
brightness fix `0a9f83f`) in `results/`; re-read them there before posting (see
`README.md` in this folder). Each is under 280 characters with the link counted as
23 (X shortens every URL to that length).

## 1. The split

2026-12-22: after fixing an FFT brightness bug, one camera-like preset dents an SDXL detector 7/11 (0.98 to 0.44) and moves a CLIP one 4/9. Outputs stay photographic but visibly changed (SSIM 0.66). A vendor snapshot moved 0.94 to 0.93. Education-only: https://github.com/erikcik/SightEngine-Bypasser

## 2. The defender takeaway

If you build AI-image detectors, augment per cue and per detector: post-fix, Gaussian noise is the strongest SDXL cue (3/11 noise-off vs 7/11 on), and a retrained head lifts laundered-fake recall 0.35 to 0.95. Education-only: https://github.com/erikcik/SightEngine-Bypasser

## 3. The C2PA distinction

Pixel forensics and C2PA answer different questions. Processing dents one open detector 0.98 to 0.44 but cannot forge a C2PA signature, which is not in the pixels. Check both. Education-only: https://github.com/erikcik/SightEngine-Bypasser
