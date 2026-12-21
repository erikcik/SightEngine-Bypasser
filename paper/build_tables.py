"""Create the paper's conditional score and quality tables from local evidence."""
import csv
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RUNS = {"SDXL": "organika-sdxl-detector", "UFD": "universalfakedetect"}
SIGMAS = ["0.0", "0.004", "0.008", "0.012", "0.02", "0.035", "0.05"]


def read_scores(name, suffix=""):
    run = HERE.parent / "results" / f"open-{name}{suffix}-20261222"
    data = json.loads((run / "results.json").read_text())
    assert data["threshold"] == 0.5 and data["seed"] == 1
    return {Path(r["image"]).stem: r for r in data["samples"]}


def row(*cells):
    return " & ".join(str(c) for c in cells) + r" \\"


def display(value):
    return "$<0.001$" if value < 0.0005 else f"{value:.3f}"


with (DATA / "quality.csv").open() as stream:
    quality = {(x["detector"], x["sample"], x["sigma"]): x for x in csv.DictReader(stream)}

sweep, per_sample, curves = [], [], {sigma: [] for sigma in SIGMAS}
columns = ["sigma"]
for family, name in RUNS.items():
    original = read_scores(name)
    disabled = read_scores(name, "-standard-nonoise")
    assert len(original) == 20 and original.keys() == disabled.keys()
    eligible = {i: r for i, r in original.items() if r["baseline"] >= 0.5}
    n = len(eligible)
    assert n == {"SDXL": 11, "UFD": 9}[family]
    columns += [family + "_" + field for field in ("flip", "lpips", "ssim_inv")]
    if sweep:
        sweep.append(r"\midrule")
        per_sample.append(r"\midrule")
    sweep.append(r"\multicolumn{8}{@{}l}{\textbf{%s} ($n=%d$)} \\" % (family, n))
    per_sample.append(r"\multicolumn{11}{@{}l}{\textbf{%s} ($n=%d$)} \\" % (family, n))
    for sample, r in sorted(eligible.items()):
        assert r["baseline"] == disabled[sample]["baseline"]
        assert r["scores"]["0.0"] == disabled[sample]["scores"]["0.0"]
        cost = quality[family, sample, "0.02"]
        scores = [r["scores"][sigma] for sigma in SIGMAS]
        per_sample.append(row(sample[-2:], f'{r["baseline"]:.3f}',
                              *(f"{v:.3f}" for v in scores),
                              f'{float(cost["lpips"]):.3f}', f'{float(cost["ssim"]):.3f}'))
    flips, means, distances, similarities = [], [], [], []
    for sigma in SIGMAS:
        scores = [r["scores"][sigma] for r in eligible.values()]
        flips.append(sum(p < 0.5 for p in scores))
        means.append(mean(scores))
        distances.append(mean(float(quality[family, i, sigma]["lpips"]) for i in eligible))
        similarities.append(mean(float(quality[family, i, sigma]["ssim"]) for i in eligible))
        curves[sigma] += [flips[-1] / n, distances[-1], 1 - similarities[-1]]
    sweep += [
        row("Retained AI flags", *(f"{n-f}/{n}" for f in flips)),
        row("Flip rate", *(f"{100*f/n:.1f}\\%" for f in flips)),
        row(r"Mean $p(\mathrm{AI})$", *map(display, means)),
        row("LPIPS", *map(display, distances)),
        row("SSIM", *map(display, similarities)),
    ]

(DATA / "sweep.tex").write_text("\n".join(sweep) + "\n")
(DATA / "samples.tex").write_text("\n".join(per_sample) + "\n")
with (DATA / "sigma_sweep.dat").open("w") as stream:
    print(*columns, file=stream)
    for sigma, values in curves.items():
        print(sigma, *[f"{v:.8f}" for v in values], file=stream)
