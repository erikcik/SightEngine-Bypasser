"""Rebuild the paired JPEG tables and plot from the post-fix 22 December records."""
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RESULTS = HERE.parent / "results"
DATE = "20261222-postfix"
RUNS = {"SDXL": "organika-sdxl-detector", "UFD": "universalfakedetect"}
SIGMAS = ["0.0", "0.004", "0.008", "0.012", "0.02", "0.035", "0.05"]
PRESETS = {"light": "0.008", "standard": "0.02", "aggressive": "0.05"}


def read_scores(name, preset, off=False):
    suffix = f"-{preset}-nonoise" if off else ("" if preset == "standard" else f"-{preset}")
    run = RESULTS / f"open-{name}{suffix}-{DATE}"
    data = json.loads((run / "results.json").read_text())
    assert data["threshold"] == 0.5 and data["seed"] == 1 and data["preset"] == preset
    assert list(map(str, data["sigmas"])) == (["0.0"] if off else SIGMAS)
    return {Path(r["image"]).stem: r for r in data["samples"]}


def row(*cells):
    return " & ".join(str(c) for c in cells) + r" \\"


def display(value):
    # Preserve decimal half-up rounding of the archived four-place metrics.
    return str(Decimal(str(value)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))


def scores_at(samples, eligible, sigma):
    scores = [samples[i]["scores"][sigma] for i in eligible]
    return sum(p < 0.5 for p in scores), mean(scores)


quality = json.loads((RESULTS / f"quality-{DATE}/quality.json").read_text())
assert quality["date"] == DATE and quality["preset"] == "standard"
metrics = quality["per_subject"]
sweep, per_sample, matrix, pairs = [], [], [], []
curves = {sigma: [] for sigma in SIGMAS}
columns = ["sigma"]
for detector, name in RUNS.items():
    original = read_scores(name, "standard")
    assert len(original) == 20 and original.keys() == metrics.keys()
    eligible = sorted(i for i, r in original.items() if r["baseline"] >= 0.5)
    n = len(eligible)
    assert n == {"SDXL": 11, "UFD": 9}[detector]
    baseline = mean(original[i]["baseline"] for i in eligible)
    columns += [detector + "_" + field for field in ("flip", "lpips", "ssim")]
    if sweep:
        for table in (sweep, per_sample, matrix):
            table.append(r"\midrule")
    for preset, nominal in PRESETS.items():
        on = original if preset == "standard" else read_scores(name, preset)
        off = read_scores(name, preset, off=True)
        assert original.keys() == on.keys() == off.keys()
        for i in original:
            assert original[i]["baseline"] == on[i]["baseline"] == off[i]["baseline"]
            assert on[i]["scores"]["0.0"] == off[i]["scores"]["0.0"]
        cells = [detector if preset == "light" else "", preset.title(), display(baseline)]
        for run, sigma in ((on, nominal), (off, "0.0")):
            flips, after = scores_at(run, eligible, sigma)
            cells.extend([f"{flips}/{n}", display(after)])
        matrix.append(row(*cells))

    sweep.append(r"\multicolumn{8}{@{}l}{\textbf{%s} ($n=%d$)} \\" % (detector, n))
    per_sample.append(r"\multicolumn{11}{@{}l}{\textbf{%s} ($n=%d$)} \\" % (detector, n))
    for sample in eligible:
        record = original[sample]
        cost = metrics[sample][PRESETS["standard"]]
        scores = [record["scores"][sigma] for sigma in SIGMAS]
        per_sample.append(row(sample[-2:], display(record["baseline"]), *map(display, scores),
                              display(cost["lpips"]), display(cost["ssim"])))
        for sigma in SIGMAS:
            pair = metrics[sample][sigma]
            pairs.append([detector, sample, sigma, f'{pair["lpips"]:.4f}', f'{pair["ssim"]:.4f}'])

    flips, means, distances, similarities = [], [], [], []
    for sigma in SIGMAS:
        count, score = scores_at(original, eligible, sigma)
        summary = quality["by_sigma"][detector.lower() + "_flagged"][sigma]
        assert summary["n"] == n
        for metric in ("lpips", "ssim"):
            paired = mean(metrics[i][sigma][metric] for i in eligible)
            assert abs(summary["mean_" + metric] - paired) <= 0.00005001
        flips.append(count)
        means.append(score)
        distances.append(summary["mean_lpips"])
        similarities.append(summary["mean_ssim"])
        curves[sigma] += [count / n, distances[-1], similarities[-1]]
    sweep += [
        row("Retained AI flags", *(f"{n-f}/{n}" for f in flips)),
        row("Flip rate", *(f"{100*f/n:.1f}\\%" for f in flips)),
        row(r"Mean $p(\mathrm{AI})$", *map(display, means)),
        row("LPIPS", *map(display, distances)),
        row("SSIM", *map(display, similarities)),
    ]

for table, rows in (("matrix", matrix), ("sweep", sweep), ("samples", per_sample)):
    (DATA / f"{table}.tex").write_text("\n".join(rows) + "\n")
with (DATA / "quality.csv").open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["detector", "sample", "sigma", "lpips", "ssim"])
    writer.writerows(pairs)
with (DATA / "sigma_sweep.dat").open("w") as stream:
    print(*columns, file=stream)
    for sigma, values in curves.items():
        print(sigma, *[f"{v:.8f}" for v in values], file=stream)
