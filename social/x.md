# X drafts

Status: unposted drafts. Numbers are from the 2026-12-23 runs (after the FFT
brightness fix `0a9f83f`) in `results/`; re-read them there before posting (see
`README.md` in this folder). Each is under 280 characters with the link counted as
23 (X shortens every URL to that length).

## 1. The split

2026-12-23: after fixing an FFT brightness bug, one camera-like preset dents an SDXL-trained detector 7/11 (0.98→0.44) and moves a CLIP-based one 4/9 (0.92→0.61). Weaker than before, but the outputs look photographic, not over-exposed. Education-only: https://github.com/erikcik/SightEngine-Bypasser

## 2. The defender takeaway

If you build AI-image detectors, augment per cue and per detector. Post-fix: Gaussian noise, not spectral reshaping, carries the SDXL result (3/11 flips noise-off vs 7/11 on); a retrained head lifts laundered-fake recall 0.35→0.95. https://github.com/erikcik/SightEngine-Bypasser

## 3. The C2PA distinction

Pixel forensics and C2PA answer different questions. Post-fix, processing dents one open detector 0.98→0.44, but it can't forge a C2PA signature, which isn't in the pixels; re-encoding only strips the manifest. Check both. https://github.com/erikcik/SightEngine-Bypasser
