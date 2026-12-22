# social

Unposted drafts (LinkedIn, X) about this benchmark. Nothing here has been posted.

- **Numbers are as of 2026-12-22 (post the FFT brightness fix `0a9f83f`).** Before
  posting, re-read every figure from the committed runs in `results/` (the
  `open-*-20261222-postfix/` folders, `mechanism.json`, `controls_fp.json`,
  `harden_results.json`, `quality-20261222-postfix/`). The pre-fix `-20261222-prefix` set is kept
  only for comparison; do not quote it as current.
- **The vendor figure is N=3, keyless, and weak.** SightEngine's `genai` result
  (0/3 flipped, 0.943 to 0.930, one subject unmoved) comes from the public web
  demo, cut short by its anonymous cap (7 of 8 checks completed) - 3 complete pairs and a gated fourth, no account, no API
  key, no controls. Any post that quotes it must say so; never present it as a
  measured vendor robustness figure, pool it with the open numbers, or drop the
  cap and the JPEG-plus-fabricated-EXIF confound.
- **When a claim goes stale.** If a posting is scheduled, re-check on the day. The
  vendor claim is stale once SightEngine retrains or updates `genai` (the demo shows
  no version, so any gap of more than a few days counts as unknown). The open-detector
  claims are stale if `Organika/sdxl-detector` or the UniversalFakeDetect weights
  change, or if a later run in `results/` supersedes the post-fix 2026-12-22 set.
