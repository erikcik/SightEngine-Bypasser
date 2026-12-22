"""
bench.retrain - break-and-recover on the PRIMARY detector (Organika/sdxl-detector).

Break:   the detector's own head drops recall on fakes after the standard laundering.
Recover: freeze the Swin backbone, take token 0 of the last hidden state (Swin has
         no CLS token; the released head reads the pooled output instead), and
         train a fresh linear head on the clean corpus PLUS laundered (augmented)
         copies. Report clean and post-laundering accuracy for the original head
         vs the hardened head. Corpus, feature and head all differ from the
         released model, so the gain is not attributable to augmentation alone.

Corpus (``--corpus``, default ``data/corpus``): real=cats_vs_dogs,
fake=diffusiondb (see data/corpus/MANIFEST.md), 80 train + 20 test per class.
Augmentation = the repo's (fixed) sebp ``standard`` preset. Local; CPU.

    PYTHONPATH=. <venv>/bin/python -m bench.retrain \
        --corpus data/corpus \
        --out results/open-organika-sdxl-detector-<date>/harden_results.json

The three limits that must travel with this number wherever it is quoted:
  - it hardens against the *training* preset only (standard); other presets untested;
  - the hardened head trades photo false-positive rate up (clean real recall falls);
  - the real class is cats_vs_dogs only, not a broad natural-photo distribution.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from PIL import Image

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
import sebp  # noqa: E402

DEV = os.environ.get("SE_DEVICE", "cpu")
REPO_ID = "Organika/sdxl-detector"


def _load_backbone():
    from transformers import AutoModelForImageClassification, AutoImageProcessor
    proc = AutoImageProcessor.from_pretrained(REPO_ID)
    clf = AutoModelForImageClassification.from_pretrained(REPO_ID).to(DEV).eval()
    id2label = {int(k): v for k, v in clf.config.id2label.items()}
    hints = ("ai", "art", "fake", "synth")
    ai = [i for i, l in id2label.items() if any(h in str(l).lower() for h in hints)][0]
    return proc, clf, ai


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench.retrain")
    ap.add_argument("--corpus", default=str(REPO / "data" / "corpus"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--epochs", type=int, default=400)
    ns = ap.parse_args(argv)

    torch.manual_seed(ns.seed)
    np.random.seed(ns.seed)
    corpus = Path(ns.corpus)
    proc, clf, AI = _load_backbone()

    @torch.no_grad()
    def feat_and_p(path):
        im = Image.open(path).convert("RGB")
        x = proc(images=im, return_tensors="pt").to(DEV)
        out = clf(**x, output_hidden_states=True)
        cls = out.hidden_states[-1][:, 0, :].squeeze(0).cpu().numpy()
        p_ai = torch.softmax(out.logits.squeeze(0), dim=-1)[AI].item()
        return cls.astype(np.float32), float(p_ai)

    def imgs(split, cls):
        d = corpus / split / cls
        return [str(d / f) for f in sorted(os.listdir(d))] if d.is_dir() else []

    def launder(path):
        fd, tp = tempfile.mkstemp(suffix=".png")
        os.close(fd)
        args, _ = sebp.resolve_args(preset="standard", seed=ns.seed)
        sebp.process_image(path, tp, args)
        return tp

    def collect_train():
        X, y = [], []
        for cls, lab in [("real", 0), ("fake", 1)]:
            for p in imgs("train", cls):
                f, _ = feat_and_p(p); X.append(f); y.append(lab)
                tp = launder(p)
                try:
                    f2, _ = feat_and_p(tp); X.append(f2); y.append(lab)
                finally:
                    os.remove(tp)
        return np.array(X), np.array(y)

    def collect_test():
        rows = {"clean": [], "laundered": []}
        for cls, lab in [("real", 0), ("fake", 1)]:
            for p in imgs("test", cls):
                f, pa = feat_and_p(p); rows["clean"].append((f, pa, lab))
                tp = launder(p)
                try:
                    f2, pa2 = feat_and_p(tp)
                finally:
                    os.remove(tp)
                rows["laundered"].append((f2, pa2, lab))
        return rows

    def acc_orig(rows):
        return round(float(np.mean([(1 if pa >= 0.5 else 0) == lab for _, pa, lab in rows])), 3)

    def acc_head(head, rows):
        X = torch.tensor(np.array([f for f, _, _ in rows])).to(DEV)
        with torch.no_grad():
            p = torch.sigmoid(head(X).squeeze(-1)).cpu().numpy()
        return round(float(np.mean([(1 if pi >= 0.5 else 0) == lab
                                    for pi, (_, _, lab) in zip(p, rows)])), 3)

    def fake_recall(rows, head=None):
        f = [(x, pa, lab) for x, pa, lab in rows if lab == 1]
        if head is None:
            return round(float(np.mean([pa >= 0.5 for _, pa, _ in f])), 3)
        X = torch.tensor(np.array([x for x, _, _ in f])).to(DEV)
        with torch.no_grad():
            p = torch.sigmoid(head(X).squeeze(-1)).cpu().numpy()
        return round(float(np.mean([pi >= 0.5 for pi in p])), 3)

    def real_fpr(rows, head=None):
        """False-positive rate on the real class (fraction of reals called AI)."""
        r = [(x, pa, lab) for x, pa, lab in rows if lab == 0]
        if head is None:
            return round(float(np.mean([pa >= 0.5 for _, pa, _ in r])), 3)
        X = torch.tensor(np.array([x for x, _, _ in r])).to(DEV)
        with torch.no_grad():
            p = torch.sigmoid(head(X).squeeze(-1)).cpu().numpy()
        return round(float(np.mean([pi >= 0.5 for pi in p])), 3)

    print("extracting train features (clean + laundered augmentation)...", flush=True)
    Xtr, ytr = collect_train()
    test = collect_test()
    print(f"train={len(ytr)} (incl augmented)  test_each_split={len(test['clean'])}", flush=True)

    head = nn.Linear(Xtr.shape[1], 1).to(DEV)
    opt = torch.optim.Adam(head.parameters(), lr=1e-3, weight_decay=1e-3)
    lossf = nn.BCEWithLogitsLoss()
    Xt = torch.tensor(Xtr).to(DEV)
    yt = torch.tensor(ytr, dtype=torch.float32).to(DEV)
    for _ in range(ns.epochs):
        opt.zero_grad()
        loss = lossf(head(Xt).squeeze(-1), yt)
        loss.backward()
        opt.step()
    head.eval()

    res = {
        "detector": REPO_ID,
        "corpus": os.path.relpath(corpus, REPO),
        "n_train_incl_aug": int(len(ytr)),
        "n_test_each": len(test["clean"]),
        "original_head": {
            "clean_overall_acc": acc_orig(test["clean"]),
            "laundered_overall_acc": acc_orig(test["laundered"]),
            "clean_fake_recall": fake_recall(test["clean"]),
            "laundered_fake_recall": fake_recall(test["laundered"]),
            "clean_real_fpr": real_fpr(test["clean"]),
            "laundered_real_fpr": real_fpr(test["laundered"]),
        },
        "hardened_head": {
            "clean_overall_acc": acc_head(head, test["clean"]),
            "laundered_overall_acc": acc_head(head, test["laundered"]),
            "clean_fake_recall": fake_recall(test["clean"], head),
            "laundered_fake_recall": fake_recall(test["laundered"], head),
            "clean_real_fpr": real_fpr(test["clean"], head),
            "laundered_real_fpr": real_fpr(test["laundered"], head),
        },
        "augmentation": "sebp standard preset",
        "note": "frozen SDXL Swin backbone; linear head on token 0 of the last hidden state (Swin has no CLS token)",
        "limits": [
            "hardens against the training preset only (standard); other presets untested",
            "hardened head raises the photo false-positive rate (see clean_real_fpr)",
            "real class is cats_vs_dogs only, not a broad natural-photo distribution",
        ],
    }
    Path(ns.out).parent.mkdir(parents=True, exist_ok=True)
    Path(ns.out).write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
