# X drafts

Status (2026-12-21): variant 1 is not ready to post until its `[brackets]` are
filled from a committed `results/<run>/results.json`. Variants 2 and 3 carry no
measured number. Each is under 280 characters with the link counted as 23 (X
shortens every URL to that length).

## 1. The finding

Cheap camera-like edits (noise, a spectral nudge, sensor simulation, two JPEG saves) pushed [X] of [N] images a commercial detector flagged as AI below its 0.5 threshold (one vendor, [YYYY-MM-DD]). Pixel evidence only. Education-only benchmark: https://github.com/erikcik/SightEngine-Bypasser

## 2. The defender takeaway

If you build an AI-image detector: sensor noise and JPEG recompression are cheap to train on, so train on them. Augment across a range centred on where your score collapses, and don't let one frequency cue decide. Education-only sweep harness: https://github.com/erikcik/SightEngine-Bypasser

## 3. The C2PA distinction

Pixel detectors and C2PA answer different questions. Noise and JPEG saves can move a classifier's score but can't forge a C2PA signature, which isn't in the pixels; stripping a manifest only leaves no credential. Check both. Education-only benchmark: https://github.com/erikcik/SightEngine-Bypasser
