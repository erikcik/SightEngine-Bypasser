# LinkedIn draft

Status (2026-12-21): not ready to post. Fill every `[bracket]` from a committed
`results/<run>/results.json`. If that run shows no verdict flip, the opening is
false: rewrite it instead of filling it in. Paste only the text between the rules.

---

A few cheap, camera-like edits move a commercial AI-image detector's verdict: Gaussian sensor noise, a light spectral nudge, a simulated camera sensor and two JPEG saves. I ran [N] images it flagged as AI-generated through them, and [X] dropped below its 0.5 threshold (standard preset, measured [YYYY-MM-DD]).

Why it likely works: many generators leave a periodic pattern in the frequency spectrum, and pixel classifiers lean on it. The noise and spectral nudge bury that pattern under a camera-like noise floor, and JPEG recompression throws away much of what is left.

If you build detectors, all of these edits are cheap to train on: augment across a range of noise levels and JPEG qualities centred on where your own score collapses, and keep a held-out processed split to watch the gap close.

Limits: one vendor, one date, and the number will drift when the model is retrained. It is pixel evidence only and does not touch provenance. A C2PA signature isn't in the pixels, so nothing here can forge one; re-encoding can only strip a manifest, leaving no credential. A pixel score belongs beside a C2PA check, not in place of one.

Education-only robustness research, written for detector authors: https://github.com/erikcik/SightEngine-Bypasser

#ComputerVision #MediaForensics #ContentAuthenticity #C2PA

---
