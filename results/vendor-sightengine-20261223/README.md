# vendor-sightengine-20261223 — re-shoot attempt (post-fix)

**Status: not completed this session. The 2026-12-22 snapshot remains the standing
vendor data point, and it predates the FFT brightness fix (commit `0a9f83f`).**

## What this directory holds

- `processed/subj_0{0..3}_standard.jpg` — the **post-fix** `standard`-preset
  "after" images (seed 1), regenerated with the fixed pipeline, ready to upload.
- `resolved_config_standard.json` — the resolved pipeline config for those images.

There is **no** `results.json`/`results.csv`/`shots/` here because no scores were
read from the vendor this session (see below).

## The anonymous cap HAS reset

The public demo at `sightengine.com/detect-ai-generated-images` was reachable and
showed **no gating** — the full upload widget (drop / Upload / Paste), not the
"you've used the checks available without an account" wall the 2026-12-22 note
hit. So a fresh anonymous budget (documented as 8 checks) is available for a
re-shoot.

## Why the re-shoot was not completed programmatically

The keyless demo accepts an image only through a browser file-drop / file-input /
clipboard-paste. With the automation tooling available this session none of these
could be driven into the page:

- **Clipboard paste** (synthetic and real OS `⌘V`): the page's paste/drop handler
  did not capture the injected image (the paste path needs a genuine
  user-gesture + focused dropzone that the tools could not reproduce).
- **Local file-server injection** (`fetch('http://127.0.0.1:…')` → `DataTransfer`
  → `input.files`): blocked by Chrome's **Private Network Access** policy
  (public https page → localhost is refused even with
  `Access-Control-Allow-Private-Network: true`).
- **Direct `file_upload`**: the dropzone's `<input id="file_input" type="file">`
  never enters the accessibility tree, so the upload tool had no element ref.
- **Native OS file picker**: the accessibility press focused the "Upload image"
  button without firing its JS `onclick`, so no OS dialog opened.

No account was created (same keyless constraint as the 2026-12-22 note), and the
user's own browser tabs/session were left untouched.

## The standing vendor result (2026-12-22, pre-fix)

See `results/vendor-sightengine-20261222/`. N=4 subjects (`subj_00`–`subj_03`),
keyless, `standard` preset: mean GenAI **0.945 → 0.890** (Δ −0.055), **0/4
flipped**, no controls (keyless cap). **This "after" set used the pre-fix,
over-exposed pipeline**, so it is not comparable to the post-fix open-detector
re-measurement in `results/open-*-20261223/`. The open-detector figures were
re-measured after the FFT fix; the vendor stream was not.

### Confound to state wherever the vendor number is quoted

The "after" files are **JPEGs carrying fabricated camera EXIF** while the "before"
subjects are **pristine PNGs**. Any before/after delta therefore also contains a
PNG→JPEG re-encode + metadata change, not the laundering pipeline alone. A keyed
re-run should include a re-encode-only (`sigma0`, JPEG, no pipeline) control to
separate the two — it could not be run keyless.

## To finish the re-shoot manually (≈2 min, cap is open)

Drag each pair into the demo and read the GenAI panel %:

1. before: `data/subjects/subj_0{0..3}.png`
2. after:  `results/vendor-sightengine-20261223/processed/subj_0{0..3}_standard.jpg`

Spend the first 8 checks on the 4 subjects × (before, after); if any budget
remains, add the 3 controls (`data/controls/control_real_*.png`). Record the
panel % per image and whether the verdict flipped, then add `results.json` /
`results.csv` here following the 2026-12-22 note's format.
