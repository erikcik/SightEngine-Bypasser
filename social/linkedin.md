# LinkedIn draft

Status: unposted draft. Numbers are from the 2026-12-22 runs (after the FFT
brightness fix `0a9f83f`) in `results/`; re-read them there before posting (see
`README.md` in this folder). Paste only the text between the rules.

---

Same image edits, different results on two AI-image detectors

On 2026-12-22, after fixing an FFT brightness bug that had been over-exposing my pipeline, I re-ran 20 Stable Diffusion images through a camera-like processing preset and scored them with two open detectors. The SDXL-trained classifier was dented: 7 of the 11 images it flagged as AI flipped to "real", mean score 0.98 to 0.44. The CLIP-based detector moved more than before (4 of 9 flipped, 0.92 to 0.61). A keyless SightEngine snapshot the same day moved nothing much either: 94/94/95% to 93/91/95%, no flips, and its anonymous cap refused the 8th check, so the fourth pair is incomplete.

The honest part: fixing the brightness bug made the effect weaker but the images photographic (SSIM ~0.34 to ~0.66), and it flipped the mechanism story. For the SDXL detector, Gaussian noise, not spectral reshaping, is the strongest single cue (noise alone flips 5 of 11, FFT alone 1 of 11; with noise off the preset still flips 3 of 11). For the CLIP detector the strongest cue is camera/JPEG (5 of 9). Different detector, different cue.

For detector builders: augment per cue and test per detector, weighting the cue that actually moves your model. A model that leans on one cue is not a defence. Recovery works: a retrained head lifted recall on laundered fakes from 0.35 to 0.95 (at the cost of a laundered-real false-positive rate of 0.15).

Limits: a same-day re-run after one fix, two open detectors, three vendor pairs, no vendor API key, and the SDXL classifier also calls 2 of 3 real photos AI. None of this touches C2PA signatures. Education-only research:
https://github.com/erikcik/SightEngine-Bypasser

#ComputerVision #MediaForensics #AIDetection #C2PA

---
