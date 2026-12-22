"""Check the archived quality record against the standard sweep JPEGs offline."""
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
QUALITY = RESULTS / "quality-20261222-postfix" / "quality.json"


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
    quality = json.loads(QUALITY.read_text())
    processed = HERE.parent / quality["source"]
    with (processed.parent / "results.csv").open() as stream:
        hashes = {r["sample"]: r["sha256"] for r in csv.DictReader(stream)}
    count = 0
    for name, sweep in quality["per_subject"].items():
        source = subjects / f"{name}.png"
        if hashlib.sha256(source.read_bytes()).hexdigest() != hashes[source.name]:
            raise ValueError(f"Input hash mismatch for {source}")
        original = rgb(source)
        for sigma, expected in sweep.items():
            saved = processed / f"{name}_sigma{sigma}.jpg"
            after = rgb(saved)
            if original.shape != after.shape:
                raise ValueError(f"Shape mismatch for {saved}")
            distance = model(tensor(original), tensor(after)).item()
            similarity = structural_similarity(original, after, channel_axis=2, data_range=255)
            actual = {"lpips": round(distance, 4), "ssim": round(float(similarity), 4)}
            if actual != expected:
                raise ValueError(f"{saved}: measured {actual}, archived {expected}")
            count += 1
    print(f"Verified {count} matched image pairs.")


if __name__ == "__main__":
    torch.set_num_threads(4)
    measure(Path(sys.argv[1]))
