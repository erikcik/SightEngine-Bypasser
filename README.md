# AI-image detector robustness benchmark

A ComfyUI node pack and Python library that applies camera-like perturbations to
images - physical-sensor simulation, spectral/statistical disruption, and
controlled Gaussian noise - together with a detector-agnostic harness that
sweeps the perturbation strength and reports how an AI-image detector's score
responds. It exists to measure where a detector is brittle and to inform
hardening, using SightEngine's public model as a worked example. The repository
slug (`SightEngine-Bypasser`) is historical; the project is a robustness
benchmark, and its guidance is addressed to the people who build detectors.

> **Education-only; robustness research.** Not affiliated with, endorsed by, or
> sponsored by SightEngine or any other vendor. Every score it reports is a
> dated snapshot of one detector on one date and drifts as that model is
> updated. It is a surviving-evidence (pixel-forensics) measurement only: it does
> **not** read, forge, or strip cryptographic provenance, and it will **not**
> defeat a C2PA / Content Credentials signature, because that signal is not in
> the pixels at all. It is published for detector authors, forensic analysts,
> and the computer-vision robustness community, not to pass synthetic media off
> as genuine - and the honest limits below make it a poor tool for the latter.

## Who this is for

**The study:** [Detector-Specific Fragility and the Cost of Hardening](paper/main.pdf)
(source in [`paper/`](paper/)) - the paper this repository supports, with the
protocol, the per-cue ablation, the hardening retrain and its limits.

- **Detector authors** - draw your model's fragility curve, find the collapse
  point, and harden against it. Start with [`DEFENSE.md`](DEFENSE.md).
- **Forensic analysts** - understand what camera-like processing does to the
  cues a classifier reads, and why pixel forensics needs provenance beside it.
- **The robustness community** - a reproducible per-cue ablation (on the primary
  detector **Gaussian noise is the dominant single cue** and FFT-only is
  near-inert; the CLIP-semantic detector is carried by camera/JPEG instead), with
  dated measurements per detector.

## How it works

Generative models often leave cues a pixel-based detector keys on - a frequency
fingerprint from the generator's upsampler, texture statistics, learned CNN
features. This benchmark decomposes *which* of those cues actually carry a
detector's verdict, per cue and per detector, with a dated per-cue
ablation (2026-12-22, post-fix; see [Results](#results) and
[`mechanism.json`](results/open-organika-sdxl-detector-20261222-postfix/mechanism.json)).

The lead finding is that **the cues are non-additive, do not sit on a single
strength dial, and differ by detector**. For the primary `Organika/sdxl-detector`:

- **Gaussian noise is the dominant single cue; FFT spectral reshaping alone is
  near-inert.** Noise alone flips 5/11 of the baseline-flagged subjects (mean
  p(AI) 0.98 -> 0.55); FFT alone only 1/11 (mean 0.94); camera/JPEG alone 2/11
  (mean 0.80). With the Gaussian stage *off* the full `standard` preset flips only
  3/11 (mean 0.98 -> 0.71) and the full-minus-noise ablation 2/11 - without noise
  the pipeline barely moves the detector.
- **The full `standard` preset dents, it does not collapse: 7/11 (mean 0.98 ->
  0.44).** `aggressive` (more noise) reaches 8/11, `light` (less) 0/11, so the flip
  count tracks the noise sigma - the signature of a noise-driven, not a
  spectral-driven, effect.
- **The CLIP-semantic detector is carried by a different cue and now moves more
  than before.** On UniversalFakeDetect, camera/JPEG alone flips 5/9 (its strongest
  single cue) while FFT alone flips 0/9; the full `standard` preset flips 4/9 (mean
  0.92 -> 0.61). So fragility is **detector-specific**: SDXL is a noise problem,
  UFD a camera/JPEG problem - not one strength knob.

This is a second correction to the project's framing. The original hypothesis
(moderate Gaussian noise degrades the fingerprint, a JPEG round-trip launders the
residual) was already wrong; the pre-fix 2026-12-22 set then over-stated the spectral
stage because a brightness bug in the FFT reconstruction over-exposed the outputs
(mean luminance ~doubled, SSIM ~0.34), and that over-exposure - not the reshaping
itself - was doing the work. The fix (commit `0a9f83f`) keeps the DC term and
re-matches each channel's mean and contrast, so the outputs look like long
exposures instead of white blobs (SSIM ~0.34 -> ~0.66). The honest trade: the
effect is **weaker** but the images are **photographic**, and with the exposure
artifact gone **Gaussian noise, not FFT reshaping, carries the SDXL result.** See
[the correction below](#correction-to-the-hypothesis-above).

The pipeline (`sebp.process_image`) runs in three conceptual groups; the sweep in
`bench/` quantifies the effect per detector.

```
 input image (RGB)
      |
  [A] spectral / statistical disruption
      - non-semantic attack (UnMarker; optional)
      - CLAHE, FFT spectral match + phase perturbation
      - GLCM / LBP texture normalization (with a real-photo reference)
      |
  [B] controlled Gaussian sensor noise          <-- swept variable, and the
      - additive Gaussian noise at sigma              DOMINANT cue for the SDXL
      - small randomized spatial perturbation         classifier (see Results)
      |
  [C] physical-camera simulation
      - Bayer mosaic/demosaic, chromatic aberration, vignette
      - read/shot noise, hot pixels, banding, motion blur
      - JPEG recompression cycle(s)              <-- weakest cue for SDXL, but the
                                                     STRONGEST for UFD (see Results)
      |
  save with plausible (fabricated) camera EXIF
```

Details: [`docs/how-it-works.md`](docs/how-it-works.md). Parameters:
[`docs/parameter-guide.md`](docs/parameter-guide.md). Limits and threat model:
[`docs/limits.md`](docs/limits.md).

## Install

```bash
git clone https://github.com/erikcik/SightEngine-Bypasser
cd SightEngine-Bypasser
pip install -e .                 # base, headless (no torch, no PyQt)
# optional extras:
pip install -e ".[eval]"         # requests - network detector adapters (SightEngine)
pip install -e ".[bench]"        # matplotlib - fragility-curve plots
pip install -e ".[ai]"           # torch/torchvision/lpips - non-semantic attack stage
pip install -e ".[gui]"          # PyQt5 - optional desktop parameter explorer
```

The base install is headless and torch-free; heavy dependencies are gated behind
extras and imported lazily. The non-semantic stage selects cuda -> mps -> cpu, so
it runs on Apple Silicon and CPU-only machines.

## CLI usage

```bash
# apply a preset to one image
python -m sebp input.png output.jpg --preset standard

# override the swept variable, record the exact resolved config
python -m sebp input.png output.jpg --noise-sigma 0.03 --seed 1 --print-config

# list presets
python -m sebp --list-presets
```

The full low-level engine (every stage flag) remains available:

```bash
python -m sebp.image_postprocess.processor input.png output.jpg \
    --fft --noise --noise-std 0.02 --sim-camera --jpeg-cycles 2 --seed 1
```

## ComfyUI usage

Optional; see [`integrations/comfyui/`](integrations/comfyui/). Three nodes in
the `postprocessing` category:

```
Camera Options (NOVA) ------\
                             -> Image Postprocess (NOVA NODES) -> IMAGE, STRING
Non-semantic Options (NOVA) /
Load Image ----------------/
```

- **Camera Options (NOVA)** -> `CAMERAOPT` (Bayer, JPEG cycles/quality, vignette,
  chromatic aberration, ISO/read noise, hot pixels, banding, motion blur).
- **Non-semantic Options (NOVA)** -> `NONSEMANTICOP` (UnMarker-style optimiser;
  needs the `ai` extra).
- **Image Postprocess (NOVA NODES)** -> runs the pipeline on the input `IMAGE`.

Install `sebp`, then symlink `integrations/comfyui` into ComfyUI's
`custom_nodes/`.

## Presets

Three measurement points (`configs/`). They name the configuration at which a
number was recorded; they are not "recommended attack strengths".

| preset     | noise_sigma | camera simulation                 | intended use                     |
|------------|-------------|-----------------------------------|----------------------------------|
| light      | 0.008       | 1 high-quality JPEG, no Bayer     | low end of the fragility curve   |
| standard   | 0.02        | 2 JPEG cycles (q70-88), Bayer     | mid point; README figures        |
| aggressive | 0.05        | 4 JPEG cycles (q43-75), Bayer     | high end; visible quality loss   |

## Results

Measured 2026-12-22 on 20 pristine Stable-Diffusion subjects
(`poloclub/diffusiondb` part-000001, CC0; selected by the dataset's ground-truth
AI label, sha256-listed per run), after the FFT brightness fix (commit `0a9f83f`;
see [What the FFT fix changed](#what-the-fft-fix-changed)). Two detectors, reported
**per detector, never pooled**. Full data:
[`results/open-organika-sdxl-detector-20261222-postfix/`](results/open-organika-sdxl-detector-20261222-postfix/)
(primary) and
[`results/open-universalfakedetect-20261222-postfix/`](results/open-universalfakedetect-20261222-postfix/)
(second arm). The pre-fix 2026-12-22 set (run about an hour earlier) is kept for comparison; a keyless, dated,
**post-fix** (2026-12-22) SightEngine snapshot is in the "Vendor case note (dated)"
subsection below - reported separately and never pooled with these.

**Headline (2026-12-22, post-fix).** On 20 diffusiondb subjects - Stable-Diffusion-v1.4-era
generations scored by an SDXL-specialised detector, a train/test generator
mismatch that is itself why only **11/20** (SDXL) and **9/20** (UFD) read "AI" at
baseline - the `standard` preset **dents** `Organika/sdxl-detector` from mean
p(AI) **0.980 -> 0.439 (7/11 flipped)**, and now moves `UniversalFakeDetect` more
than before (**0.917 -> 0.614, 4/9**). (Means here and in the table below are over
each detector's baseline-flagged subset; the all-20-subjects means are lower, e.g.
0.242 / 0.416 at `standard`.) Fragility is **detector-specific**, but not as a
collapse-vs-resist split: both detectors move moderately, driven by *different*
cues - SDXL by Gaussian noise, UFD by camera/JPEG.

Full matrix, **detector x preset x noise-on/off**, over the baseline-flagged
("eligible") subset. "noise on" is the preset's own Gaussian sigma (light 0.008,
standard 0.02, aggressive 0.05); "noise off" disables the Gaussian stage entirely
(`--no-noise`) and leaves FFT/camera/JPEG intact:

| detector | preset | noise | flipped | mean p(AI) before -> after |
|---|---|---|---|---|
| Organika/sdxl-detector | light | on | 0/11 | 0.980 -> 0.982 |
| Organika/sdxl-detector | light | off | 0/11 | 0.980 -> 0.995 |
| Organika/sdxl-detector | standard | on | **7/11** | 0.980 -> 0.439 |
| Organika/sdxl-detector | standard | off | 3/11 | 0.980 -> 0.710 |
| Organika/sdxl-detector | aggressive | on | **8/11** | 0.980 -> 0.251 |
| Organika/sdxl-detector | aggressive | off | 0/11 | 0.980 -> 0.935 |
| UniversalFakeDetect (CLIP:ViT-L/14) | light | on | 4/9 | 0.917 -> 0.628 |
| UniversalFakeDetect (CLIP:ViT-L/14) | light | off | 3/9 | 0.917 -> 0.671 |
| UniversalFakeDetect (CLIP:ViT-L/14) | standard | on | 4/9 | 0.917 -> 0.614 |
| UniversalFakeDetect (CLIP:ViT-L/14) | standard | off | 3/9 | 0.917 -> 0.622 |
| UniversalFakeDetect (CLIP:ViT-L/14) | aggressive | on | 2/9 | 0.917 -> 0.710 |
| UniversalFakeDetect (CLIP:ViT-L/14) | aggressive | off | 3/9 | 0.917 -> 0.658 |

*Flip counts are over the baseline-flagged subset only (SDXL n=11, UFD n=9) and
are never pooled across detectors. Per-run data in each
`results/open-*-<preset>[-nonoise]-20261222-postfix/results.json`; noise-off runs
cross-check the σ=0 column of the noise-on sweeps. The per-cue `full_no_noise`
row in `mechanism.json` (SDXL 2/11) and the `standard` noise-off row here (3/11)
use the same pipeline settings and differ only in the final save format (the
ablation writes PNG, these preset runs end on a JPEG save), so they are not two
measurements of one thing.*

**Noise on vs off - the crux (now the main driver).** With the exposure artifact
gone, turning the Gaussian-noise term off changes the result a lot: the SDXL flips
track the noise sigma, not the preset's camera/FFT/JPEG strength. SDXL `standard`
is **3/11 (off) vs 7/11 (on)**, `aggressive` **0/11 (off) vs 8/11 (on)**, and
`light` 0/11 either way (its sigma 0.008 is too small to move the detector). UFD is
within ±1 flip of its camera/JPEG cue regardless of noise. So for the SDXL
classifier the Gaussian stage is the cue that carries the result - the opposite of
the pre-fix reading - while UFD is carried by camera/JPEG; a detector hardened
against only one of these keeps its exposure to the other (see
[`DEFENSE.md`](DEFENSE.md)).

**No saturation; the preset ladder is a noise dial for SDXL.** Post-fix the
pipeline does *not* saturate: `aggressive` (noise σ=0.05) flips **8/11**, more than
`standard`'s **7/11** (σ=0.02), and `light` (σ=0.008) flips **0/11**. With the
Gaussian stage off, every preset drops to 0-3/11 - so the extra flips come from the
noise term, not the heavier camera/FFT/JPEG. `aggressive` is the ceiling only in
the sense of most noise (and most visible quality loss); UFD, carried by its
camera/JPEG cue, stays in the 2-4/9 band across all three presets.

**Controls (real photos, expect "real").** Read these flip numbers against the
detectors' baseline reliability on genuine photographs. On 3 real public-domain
photos (scikit-image samples), `Organika/sdxl-detector` **false-positives 2/3** -
it calls two real photos "AI" at p 0.999 and 0.895 - while `UniversalFakeDetect`
is 0/3. The SDXL detector both over-flags real photos *and* is dented under
processing; its 55% baseline flag rate and its flips should both be read with that
unreliability in mind.
[`controls_fp.json`](results/open-organika-sdxl-detector-20261222-postfix/controls_fp.json).

**Break and recover (primary detector).** The SDXL head's recall on laundered
fakes drops 0.60 -> 0.35 (a smaller break than the pre-fix 0.05, because the
laundering is now weaker); a linear head retrained on the same laundering (frozen
backbone) recovers it to 0.95 (clean recall 0.95), at the cost of a laundered-real
false-positive rate of 0.15. That recovery carries three limits: it hardens against
the training preset only (`standard`), it raises the photo false-positive rate, and
the real class is cats-vs-dogs only. See
[`harden_results.json`](results/open-organika-sdxl-detector-20261222-postfix/harden_results.json)
and [`DEFENSE.md`](DEFENSE.md).

![SDXL fragility curve](results/open-organika-sdxl-detector-20261222-postfix/fragility.png)

![before/after contact sheet](results/open-organika-sdxl-detector-20261222-postfix/contact_sheet.png)

Before/after score cards:
[`results/open-organika-sdxl-detector-20261222-postfix/cards/`](results/open-organika-sdxl-detector-20261222-postfix/cards/).
Determinism is **pixel-level**: identical input + preset + seed give bit-identical
pixels; output *file* bytes differ only because the fabricated EXIF stamps the
current time, so compare decoded pixels, not file hashes.

### What the FFT fix changed

The pre-fix 2026-12-22 set ran a pipeline whose FFT reconstruction rode up in brightness
(the 1/√f target diverges at DC), so the outputs clipped toward white - mean
luminance roughly doubled, SSIM ~0.34 - and that over-exposure was doing part of
the detector's work. Commit `0a9f83f` keeps the input's DC term and re-matches each
channel's mean and contrast, so spectral matching is a reshaping, not an exposure
lift. **The honest one line: the fix makes the effect weaker but the images
photographic** - outputs now read like long exposures instead of white blobs (SSIM
~0.34 -> ~0.66, LPIPS ~0.81 -> ~0.39 over the SDXL subset) - and, with the exposure
artifact gone, Gaussian noise rather than FFT reshaping is the cue that carries the
SDXL result. The `-20261222-prefix` directories are kept as the pre-fix record.

### Correction to the hypothesis above

The "How it works" hypothesis - *moderate Gaussian noise degrades the fingerprint
and a JPEG round-trip launders the residual* - is **not** what the measurement
shows for these detectors (2026-12-22, post-fix), and the pre-fix "spectral reshaping
dominates" reading was itself an artifact of the brightness bug:

- **Gaussian noise *is* the SDXL driver now.** Noise alone flips 5/11 of the SDXL
  detector's eligible subjects (mean p 0.98 -> 0.55); FFT alone flips only 1/11
  (mean 0.94), and with noise *off* the full `standard` preset flips just 3/11
  (mean 0.98 -> 0.71). Without the Gaussian term the pipeline barely moves the
  detector.
- **JPEG does not "launder the residual" either.** Camera/JPEG alone is the
  *weakest* single SDXL cue (2/11 flipped, mean 0.80), and the non-noise
  combination (full-minus-noise) flips only 2/11 - the pre-fix 9/11 for that same
  ablation was driven by the over-exposure, now removed.
- **The cues are non-additive and detector-specific.** For UFD, camera/JPEG alone
  is the *strongest* single cue (5/9), FFT alone does nothing (0/9), and the full
  `standard` preset flips 4/9. Per-cue data:
  [`mechanism.json`](results/open-organika-sdxl-detector-20261222-postfix/mechanism.json).

Regenerate the per-cue data from the shipped subjects
([`data/subjects/`](data/subjects/MANIFEST.md)) with
`python -m bench.ablate --detector sdxl-detector --subjects data/subjects`
(add `--detector ufd` for the second arm; see
[`bench/README.md`](bench/README.md#per-cue-ablation)).

### Vendor case note (dated)

A **dated black-box snapshot** of SightEngine's public `genai` detector, taken
through its public web demo on **2026-12-22**, **unauthenticated and
non-affiliated**, **after the FFT brightness fix** (`0a9f83f`), so the "after"
images are the photographic post-fix outputs (SSIM ~0.66 at this preset), the same
pipeline as the open-detector table above. It is one dated data point that drifts
whenever the vendor retrains - not a property of the images, not a certification,
and **not** a claim that the tool "defeats SightEngine." This is the
robustness-report framing; the report addressed to the vendor is
[`disclosure/sightengine-report.md`](disclosure/sightengine-report.md) and this is
its Appendix A. Full data + caveats:
[`results/vendor-sightengine-20261222-postfix/`](results/vendor-sightengine-20261222-postfix/).

**The cap is part of the result, not a footnote.** The public demo allows only
**8 anonymous checks**, then gates further use behind account signup. Those 8 went
on **4 subjects × (before, after)**, and the 8th (subj_03 after) was refused
mid-submission, so there are **3 complete pairs** and a gated 4th. We **did not
create an account** - keeping the snapshot to the public, keyless demo (nothing
signed up for, no terms accepted) is deliberate. The human-photo false-positive
controls and the re-encode (`sigma0`) control **could not be measured keyless** and
were not run. The free tier (50/day, keyed) is the documented path that would
complete them.

All four pristine subjects were flagged *Likely AI-generated* at baseline. Score =
the demo's big **"GenAI" panel percentage**; verdict = the demo headline. The
panel-to-API (`type.ai_generated`) **field mapping is unverified** (no key used),
and the `genai` model **version is whatever was live that day** (the demo exposes
none).

| id | GenAI before | GenAI after (`standard`) | Δ | flipped |
|---|---|---|---|---|
| subj_00 | 94% | 93% | −1 | no |
| subj_01 | 94% | 91% | −3 | no |
| subj_02 | 95% | 95% | 0 | no |
| subj_03 | 95% | gated (anonymous cap) | - | - |
| **mean (3 complete pairs)** | **94.3%** | **93.0%** | **−1.3** | **0 / 3** |

Control row: human-photo FP controls and `sigma0` re-encode control - **not
measured (keyless cap)**.

**What it shows, and what it doesn't.** On these three pairs nothing came close to
the decision point: 0/3 flipped, drops of 1 and 3 points, and subj_02 did not move
at all. Read that as a direction, not a robustness measurement: N=3, a single date,
no controls, no σ curve, and the subset is not row-aligned with the open detectors
(below). It does not show that `genai` resists this processing the way any open
detector does; it shows that this preset did not move it on these three images
that day.

Two confounds sit next to these numbers:

1. **Format and metadata.** The "after" files are JPEGs carrying fabricated camera
   EXIF (`PurinCamera`, `Model420X`, `NovaImageProcessor`); the "before" files are
   pristine PNGs. A detector that reads the container or the tags saw different
   evidence, not only different pixels, and only a re-encode-only control separates
   the two.
2. **Subset.** subj_01 is flagged by neither open detector at baseline, and only
   two of the four (subj_02, subj_03) are in UniversalFakeDetect's flagged set -
   of the three complete pairs, only subj_02. The vendor and open columns are not
   row-aligned, so they cannot be compared subject by subject.

**Pre-fix history (2026-12-22, not comparable).** An earlier keyless snapshot ran
the pre-fix, over-exposed "after" images through the same demo: 0/4 flipped, mean
GenAI 0.945 → 0.890, with one 14-point drop (subj_02). Those afters are a different
image set (SSIM ~0.34, clipped toward white), so the two snapshots are not
comparable and should not be pooled. Data:
[`results/vendor-sightengine-20261222-prefix/`](results/vendor-sightengine-20261222-prefix/).

The measurement and its bound, 2026-12-22 (post-fix) - a verdict panel (subj_02 after,
95%, unmoved) and the anonymous cap that stopped the 8th check (subj_03 after):

<table>
<tr><th>verdict panel (subj_02, after)</th><th>cap reached (subj_03, after)</th></tr>
<tr><td><img src="results/vendor-sightengine-20261222-postfix/shots/subj_02__after__verdict.png" width="380"></td><td><img src="results/vendor-sightengine-20261222-postfix/shots/subj_03__after__capped.png" width="380"></td></tr>
</table>

Reproduce against your own model (needs your own `SIGHTENGINE_API_USER` /
`SIGHTENGINE_API_SECRET`; a keyed run also reaches the controls this snapshot
could not):

```bash
python -m eval.run_eval  --manifest <your_manifest> --detector sightengine \
    --preset standard --out results/sightengine-standard-<YYYYMMDD> --render-cards
python -m bench.run_bench --manifest <your_manifest> --detector sightengine \
    --preset standard --sigmas 0.0,0.008,0.02,0.035,0.05 \
    --out results/sightengine-sweep-<YYYYMMDD> --plot
```

## For defenders

[`DEFENSE.md`](DEFENSE.md) is the constructive half of this project: which cue
collapses under which perturbation, which perturbations are cheap to augment
against, and what a hardened detector retrains with (frequency-domain
augmentation, a per-cue combination curriculum rather than a noise + JPEG one,
ensembling across cues, and training against the perturbation's own signature).
The ablation is why the curriculum is per-cue: for the SDXL classifier the
Gaussian-noise stage carries the effect while FFT-only is near-inert, and for the
CLIP-semantic detector the camera/JPEG stage is the strongest single cue - a
detector hardened against one leaves the other open.
It also makes the structural point that cryptographic provenance (C2PA) and
pixel forensics answer different questions and neither substitutes for the
other. Disclosure practice is in [`DISCLOSURE.md`](DISCLOSURE.md).

## Threat model - what it does and does not affect

Affects (pixel-level detectors):
- frequency-fingerprint / CNN classifiers (the two measured: the SDXL detector
  dents to 7/11 at `standard`, carried by the Gaussian-noise stage; the
  CLIP-semantic UFD moves 4/9, carried by camera/JPEG);
- texture-statistic features (GLCM/LBP) - **plausibly affected but untested** (no
  GLCM/LBP detector was in the measured set);
- learned CNN detectors trained only on clean generator output - **untested**
  beyond the two above;
- metadata/EXIF heuristics (EXIF is trivially faked and should carry no weight) -
  **untested** (no EXIF-based detector was measured).

Does not affect:
- cryptographic provenance (C2PA / Content Credentials) - not in the pixels;
- specific deployed invisible watermarks (no evidence of removal is claimed);
- multi-signal pipelines that fuse provenance, reverse search, and human review;
- a detector hardened per `DEFENSE.md` - **not separately tested**; the claim that
  a hardened detector is unaffected, and that heavy presets leave their own
  detectable signature, is a design expectation here, not a measured result.

## Limitations

The output is a dated, single-vendor snapshot, not a property of the images;
heavy presets degrade image quality visibly; the perturbation is itself
detectable; and results do not transfer across detectors without re-measuring.
Full discussion: [`docs/limits.md`](docs/limits.md).

## Citation

See [`CITATION.cff`](CITATION.cff). This work is derived from PurinNyova's
[Image-Detection-Bypass-Utility](https://github.com/PurinNyova/Image-Detection-Bypass-Utility)
and adapts the non-semantic attack from **UnMarker: A Universal Attack on
Defensive Image Watermarking** (Kassis & Hengartner, IEEE S&P 2025). Attribution
and the license discussion are in [`NOTICE`](NOTICE).

## License

GNU AGPL-3.0-or-later. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). The
upstream project ships an AGPLv3 license file and states future updates are
AGPLv3; this derivative adopts AGPL-3.0-or-later accordingly.
