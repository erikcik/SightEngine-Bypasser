# LinkedIn draft

Status: unposted draft. Numbers are from the 2026-12-22 runs in `results/`; re-read
them there before posting (see `README.md` in this folder). Paste only the text
between the rules.

---

Same image edits, opposite results on two AI-image detectors

On 2026-12-22 I ran 20 Stable Diffusion images through a camera-like processing preset and scored them with two open detectors. The SDXL-trained classifier collapsed: all 11 images it flagged as AI flipped to "real", mean score 0.98 to 0.002. The CLIP-based detector barely moved (1 of 9 flipped). In a 4-image keyless snapshot, SightEngine's genai model flipped none (mean 94.5% to 89.0%).

Noise is not what does it. With the noise stage off, the SDXL classifier still flips 10 of 11. Spectral reshaping is the strongest single cue; camera simulation plus JPEG is the weakest (2 of 11). The cues also cancel: on the CLIP detector, camera processing alone flips 5 of 9, and adding the spectral stage brings that to 0.

For detector builders: augment per cue and test per detector family. A model that leans on one cue is not a defence. The fix works: a retrained head lifted recall on processed fakes from 0.05 to 0.85.

Limits: one date, two open detectors, four vendor images, no vendor API key, and the SDXL classifier also calls 2 of 3 real photos AI. None of this touches C2PA signatures. Education-only research:
https://github.com/erikcik/SightEngine-Bypasser

#ComputerVision #MediaForensics #AIDetection #C2PA

---
