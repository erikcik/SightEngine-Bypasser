# Disclosure

This project is a coordinated robustness report, not an exploit drop. This file
states what was measured and how the finding is being communicated to the
affected vendor.

## Semantics of a measurement here

Every number in `results/` is a dated snapshot with this scope:

- **One detector per result.** The measured subjects are two open detectors,
  `Organika/sdxl-detector` and UniversalFakeDetect (CLIP:ViT-L/14); SightEngine's
  `genai` model appears only as a dated three-pair case note from its public demo.
  The method generalises to any detector you plug into `bench/`, but a result is
  only ever about the detector that produced it.
- **One date.** Detector vendors update models continuously. A score is valid
  for the model as served on the stated date and is expected to drift.
- **Non-affiliated.** This project is independent of SightEngine and every other
  vendor named. No endorsement is claimed or implied.
- **Measured, not asserted.** Open-detector numbers come from the runners in
  `bench/` and `eval/` against a stated dataset at a stated preset, with the
  resolved config embedded in the result file. The vendor values are the
  exception: they were transcribed by hand from the demo's panel, and one reading
  (subj_02 after) is archived as a screenshot.

## Coordinated disclosure

The SightEngine case note is being shared with the vendor as a robustness report
(draft in [`disclosure/sightengine-report.md`](disclosure/sightengine-report.md)).
The report contains the method, the three before/after pairs, the open-detector
results for context, the exact reproduction command, and an offer to re-run after
any model change. It contains no fragility curve for the vendor model: the
anonymous cap left no room for one. Publication does not
depend on a reply: the point of publishing is to let detector authors reproduce
and harden, and the `DEFENSE.md` guidance is addressed to exactly that audience.

## If you are a detector vendor

- Reproduce with the command in the report; it needs only your own API
  credentials and a dataset of your choosing.
- The hardening steps in `DEFENSE.md` are the constructive half of this report.
- To report a correction (e.g. the response-field mapping in the adapter has
  changed, or a number no longer reproduces), open an issue; corrections to the
  adapter and dated re-measurements are welcome.

## Scope limits restated

This is a pixel-forensics robustness measurement. It says nothing about
cryptographic provenance (C2PA), which it does not touch. See `docs/limits.md`.
