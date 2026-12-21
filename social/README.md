# social

Unposted drafts (LinkedIn, X) about this benchmark. Nothing here has been posted.

- **Numbers are as of 2026-12-22.** Before posting, re-read every figure from the
  committed runs in `results/` (the `open-*-20261222/` folders, `mechanism.json`,
  `controls_fp.json`, `harden_results.json`, and `vendor-sightengine-20261222/`).
  If a newer run exists, use it and change the date in the post.
- **The vendor figure is N=4 and keyless.** SightEngine's `genai` result (0/4
  flipped, mean 94.5% to 89.0%) comes from the public web demo's anonymous cap, with
  no account, no API key and no controls. Any post that quotes it must say so; never
  present it as a measured vendor robustness figure or pool it with the open-detector
  numbers.
- **When a claim goes stale.** If a posting is scheduled, re-check on the day. The
  vendor claim is stale once SightEngine retrains or updates `genai` (the demo shows
  no version, so any gap of more than a few days counts as unknown). The open-detector
  claims are stale if `Organika/sdxl-detector` or the UniversalFakeDetect weights
  change, or if a later run in `results/` supersedes the 2026-12-22 set.
