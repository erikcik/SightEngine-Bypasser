# X drafts

Status: unposted drafts. Numbers are from the 2026-12-22 runs in `results/`; re-read
them there before posting (see `README.md` in this folder). Each is under 280
characters with the link counted as 23 (X shortens every URL to that length).

## 1. The split

2026-12-22: one camera-like preset flipped 11/11 AI-flagged images on an SDXL-trained detector (0.98 to 0.002), 1/9 on a CLIP-based one, and 0/4 on SightEngine's genai (keyless snapshot, 94.5% to 89.0%). Education-only: https://github.com/erikcik/SightEngine-Bypasser

## 2. The defender takeaway

If you build AI-image detectors, augment per cue and test per family. On 2026-12-22 noise barely mattered (10/11 flips with it off), spectral reshaping did most, and a retrained head lifted recall on processed fakes from 0.05 to 0.85. https://github.com/erikcik/SightEngine-Bypasser

## 3. The C2PA distinction

Pixel forensics and C2PA answer different questions. On 2026-12-22 processing took one open detector from 0.98 to 0.002, but it can't forge a C2PA signature, which isn't in the pixels; re-encoding only strips the manifest. Check both. https://github.com/erikcik/SightEngine-Bypasser
