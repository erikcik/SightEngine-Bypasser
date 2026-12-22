"""
bench.build_corpus - rebuild the real/fake corpus for the hardening retrain.

  real = microsoft/cats_vs_dogs (real photographs; streamed from Hugging Face)
  fake = poloclub/diffusiondb images/part-000001.zip (Stable Diffusion), images
         AFTER the first 40 sorted names, so the retrain set does not overlap the
         20 sweep subjects.

First 100 per class with both sides >= 224 px; within each class the first 20
go to test/ and the remaining 80 to train/. Every image is saved as JPEG q95.
Writes <out>/{train,test}/{real,fake}/ and <out>/corpus_meta.json.

This is the script that produced the shipped data/corpus/ (originally run from a
scratch checkout), with only the output directory made an argument. Checked on
2026-12-22: rebuilt from the cached DiffusionDB zip, all 100 fake files match the
shipped sha256 values in data/corpus/MANIFEST.md byte for byte. The real half
streams cats_vs_dogs from the Hub and was not re-checked; compare its output
against the MANIFEST hashes before relying on it.

    PYTHONPATH=. python -m bench.build_corpus --out /tmp/corpus

WARNING: the train/ and test/ class folders under --out are deleted and
rewritten. Point --out somewhere new unless you mean to replace data/corpus/.
Needs the `datasets` and `huggingface_hub` packages and network access.
"""
import argparse
import io
import json
import os
import shutil
import zipfile
from pathlib import Path

os.environ.setdefault("HF_HUB_ENABLE_HF_TRANSFER", "0")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

REPO = Path(__file__).resolve().parent.parent
MIN, N_REAL, N_FAKE = 224, 100, 100


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench.build_corpus")
    ap.add_argument("--out", default=str(REPO / "data" / "corpus"))
    ns = ap.parse_args(argv)

    from PIL import Image
    from datasets import load_dataset
    from huggingface_hub import hf_hub_download

    corp = ns.out
    for sp in ("train", "test"):
        for cls in ("real", "fake"):
            d = os.path.join(corp, sp, cls)
            if os.path.isdir(d):
                shutil.rmtree(d)
            os.makedirs(d, exist_ok=True)

    def split_save(imgs, cls):
        nt = max(1, len(imgs) // 5)
        for i, im in enumerate(imgs):
            sp = "test" if i < nt else "train"
            im.convert("RGB").save(os.path.join(corp, sp, cls, f"{cls}_{i:04d}.jpg"), quality=95)
        return len(imgs) - nt, nt

    reals = []
    for ex in load_dataset("microsoft/cats_vs_dogs", split="train", streaming=True):
        im = ex.get("image")
        if im is None:
            continue
        try:
            if min(im.size) < MIN:
                continue
        except Exception:
            continue
        reals.append(im.copy())
        if len(reals) >= N_REAL:
            break

    zip_path = hf_hub_download("poloclub/diffusiondb", "images/part-000001.zip", repo_type="dataset")
    fakes = []
    with zipfile.ZipFile(zip_path) as z:
        names = sorted(n for n in z.namelist() if n.lower().endswith(".png"))
        for name in names[40:]:
            try:
                im = Image.open(io.BytesIO(z.read(name))).convert("RGB")
            except Exception:
                continue
            if min(im.size) < MIN:
                continue
            fakes.append(im)
            if len(fakes) >= N_FAKE:
                break

    r = split_save(reals, "real")
    f = split_save(fakes, "fake")
    with open(os.path.join(corp, "corpus_meta.json"), "w") as fh:
        json.dump({"real_src": "microsoft/cats_vs_dogs", "fake_src": "poloclub/diffusiondb part-000001 (names[40:])",
                   "real_train": r[0], "real_test": r[1], "fake_train": f[0], "fake_test": f[1]},
                  fh, indent=2)
    print("corpus real(train,test)=", r, " fake(train,test)=", f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
