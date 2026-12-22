# Vendor case note, 2026-12-22 (post-fix)

A dated, black-box snapshot of SightEngine's public `genai` demo, taken **after** the FFT brightness fix (`0a9f83f`), so the after-images are photographic (SSIM ~0.66 at this preset) rather than the over-exposed outputs of the earlier, pre-fix set from the same day.

- Access: the public web demo, unauthenticated, non-affiliated, no account or API key.
- Preset `standard`, seed 1; inputs are the pristine `data/subjects/*.png`, after-images are `processed/*.jpg`.
- **The demo gates anonymous use behind signup.** This run planned 8 checks (four subjects before/after); 7 completed and the 8th (subj_03 after) was refused, so the panel is missing for that one row and the controls could not be measured at all. The pre-fix run earlier the same day had completed all 8 before the gate. The cap screenshot is `shots/subj_03__after__capped.png`.
- **Values were transcribed by hand** from the demo's GenAI panel and headline verdict; one reading (subj_02 after) is archived as `shots/subj_02__after__verdict.png`. The after-images submitted are in `processed/`.

| id | GenAI % before | GenAI % after | verdict before | verdict after | flipped |
|---|---|---|---|---|---|
| subj_00 | 94 | 93 | Likely AI-generated | Likely AI-generated | no |
| subj_01 | 94 | 91 | Likely AI-generated | Likely AI-generated | no |
| subj_02 | 95 | 95 | Likely AI-generated | Likely AI-generated | no |
| subj_03 | 95 | gated | Likely AI-generated | gated | - |

Mean before 94.3%, mean after 93.0% over the three complete pairs (94.5% is the mean of all four befores). **0/3 flipped.**

## Reading

On this snapshot the post-fix `standard` preset did not move the vendor verdict: 0/3 flipped, single-digit point drops, one subject unmoved. That is 3 pairs, one date, no controls and no σ curve, so treat it as a direction, not a measurement of robustness, and not as evidence that the vendor model behaves like either open detector.

Two confounds belong next to the numbers:

1. **Format and metadata.** The after-images are JPEGs carrying fabricated camera EXIF (`PurinCamera`, `Model420X`, `NovaImageProcessor`); the originals are pristine PNGs. A detector that reads the container or the tags saw different evidence, not only different pixels.
2. **Subset.** subj_01 is flagged by neither open detector at baseline, and only two of these four are in UniversalFakeDetect's flagged set, so the vendor and open columns are not row-aligned.

## Staleness

Pre-fix set: `results/vendor-sightengine-20261222-prefix/` (over-exposed afters; 0/4 flipped, one 14-point drop). The model version is whatever was live at each snapshot, and scores drift on retrain. Controls and a σ curve still need a keyed run; the free tier (50 checks/day) is the documented path.
