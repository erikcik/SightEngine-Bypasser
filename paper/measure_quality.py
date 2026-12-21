"""Recompute image metrics offline from the archived standard sweep JPEGs."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import lpips
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity
import torch

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
RUNS = {"SDXL": "organika-sdxl-detector", "UFD": "universalfakedetect"}


def rgb(path):
    with Image.open(path) as image:
        return np.array(image.convert("RGB"))


def tensor(image):
    return torch.from_numpy(image).permute(2, 0, 1)[None].float() / 127.5 - 1


@torch.inference_mode()
def measure(subjects):
    weights = Path(torch.hub.get_dir()) / "checkpoints/alexnet-owt-7be5be79.pth"
    if not weights.is_file():
        raise FileNotFoundError("This offline calculation requires " + str(weights))
    model = lpips.LPIPS(net="alex", version="0.1").cpu().eval()
    for detector, name in RUNS.items():
        run = RESULTS / f"open-{name}-20261222"
        scores = json.loads((run / "results.json").read_text())
        with (run / "results.csv").open() as stream:
            hashes = {r["sample"]: r["sha256"] for r in csv.DictReader(stream)}
        for sample in scores["samples"]:
            if sample["baseline"] < scores["threshold"]:
                continue
            source = subjects / Path(sample["image"]).name
            if hashlib.sha256(source.read_bytes()).hexdigest() != hashes[source.name]:
                raise ValueError(f"Input hash mismatch for {source}")
            original = rgb(source)
            for sigma in sample["scores"]:
                saved = run / "processed" / f"{source.stem}_sigma{sigma}.jpg"
                after = rgb(saved)
                if original.shape != after.shape:
                    raise ValueError(f"Shape mismatch for {saved}")
                distance = model(tensor(original), tensor(after)).item()
                similarity = structural_similarity(original, after, channel_axis=2, data_range=255)
                yield detector, source.stem, sigma, f"{distance:.8f}", f"{similarity:.8f}"


if __name__ == "__main__":
    torch.set_num_threads(4)
    rows = list(measure(Path(sys.argv[1])))
    with (HERE / "data/quality.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["detector", "sample", "sigma", "lpips", "ssim"])
        writer.writerows(rows)
    print(f"Computed {len(rows)} matched image pairs.")
