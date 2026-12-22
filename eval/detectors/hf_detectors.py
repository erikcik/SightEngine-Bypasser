"""
hf_detectors.py - local open-detector adapters for the bench harness, registered
in bench/detectors.py so the repo reproduces its runs with no scratch directory.

Each exposes the repo contract: ``name`` + ``score(path) -> {"ai_probability", "raw"}``.

  SDXLDetector  Organika/sdxl-detector        (primary; flags diffusion output)
  AIDetector    umm-maybe/AI-image-detector   (fallback image classifier)
  UFDDetector   UniversalFakeDetect, CLIP:ViT-L/14 linear probe (Ojha et al.)

UFDDetector is the study's SECOND ARM. Post-fix (2026-12-22) it flags 9/20
subjects at baseline (SDXL: 11/20), and its strongest single cue is camera/JPEG
(5/9) where the SDXL detector's is Gaussian noise (5/11); the `standard` preset
flips 4/9 here and 7/11 there. That per-detector difference is a result, not a
bug, so its numbers are always reported separately, never pooled.

HF classifier weights load over the working ``resolve`` path (hf_transfer / xet
disabled). The UFD CLIP:ViT-L/14 backbone is the original OpenAI checkpoint,
fetched from OpenAI's CDN (not HF) on first use; its linear probe (fc_weights.pth)
and the CLIP code are vendored under ``_ufd_clip/``. CPU by default (SE_DEVICE).
"""
import os
os.environ.setdefault("HF_HUB_ENABLE_HF_TRANSFER", "0")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import torch
import torch.nn as nn
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.environ.get("SE_DEVICE", "cpu")
_AI_HINTS = ("ai", "artificial", "fake", "synthetic", "generated", "diffusion", "midjourney", "sdxl")
_CLIP_MEAN = [0.48145466, 0.4578275, 0.40821073]
_CLIP_STD = [0.26862954, 0.26130258, 0.27577711]


class _HFImageClassifier:
    REPO = None
    NAME = None

    def __init__(self):
        from transformers import AutoModelForImageClassification, AutoImageProcessor
        self.proc = AutoImageProcessor.from_pretrained(self.REPO)
        self.model = AutoModelForImageClassification.from_pretrained(self.REPO).to(DEV).eval()
        self.id2label = {int(k): v for k, v in self.model.config.id2label.items()}
        ai = [i for i, l in self.id2label.items() if any(h in str(l).lower() for h in _AI_HINTS)]
        if not ai:
            raise RuntimeError(f"{self.REPO}: cannot identify AI class in id2label={self.id2label}")
        self.ai_idx = ai[0]
        self.name = self.NAME

    @torch.no_grad()
    def score(self, image_path):
        im = Image.open(image_path).convert("RGB")
        x = self.proc(images=im, return_tensors="pt").to(DEV)
        probs = torch.softmax(self.model(**x).logits.squeeze(0), dim=-1)
        return {"ai_probability": float(probs[self.ai_idx].item()),
                "raw": {"id2label": self.id2label, "ai_idx": self.ai_idx,
                        "probs": [round(float(p), 5) for p in probs.tolist()]}}


class SDXLDetector(_HFImageClassifier):
    REPO = "Organika/sdxl-detector"
    NAME = "organika-sdxl-detector"


class AIDetector(_HFImageClassifier):
    REPO = "umm-maybe/AI-image-detector"
    NAME = "umm-maybe-ai-image-detector"


def _build_fc(sd):
    w = next(v for k, v in sd.items() if k.endswith("weight") and getattr(v, "ndim", 0) == 2)
    b = sd.get("bias", sd.get("fc.bias"))
    lin = nn.Linear(w.shape[1], w.shape[0])
    with torch.no_grad():
        lin.weight.copy_(w.float())
        lin.bias.copy_(b.float()) if b is not None else lin.bias.zero_()
    return lin


class UFDDetector:
    """UniversalFakeDetect (Ojha et al.), CLIP:ViT-L/14 + linear probe. The study's
    SECOND ARM (flags far fewer modern-diffusion images than the SDXL detector, by
    design); reported per-family, never pooled."""
    NAME = "universalfakedetect-clip-vitl14"

    def __init__(self):
        from ._ufd_clip import load as clip_load  # vendored OpenAI CLIP loader
        from torchvision import transforms as T
        self.model, _ = clip_load("ViT-L/14", device=DEV)  # backbone from OpenAI CDN on first use
        self.model = self.model.float().eval()
        self.fc = _build_fc(torch.load(os.path.join(HERE, "_ufd_clip", "fc_weights.pth"),
                                       map_location="cpu")).to(DEV).eval()
        # Exact UFD eval transform: CenterCrop(224), no resize, OpenAI-CLIP norm.
        self.preprocess = T.Compose([T.CenterCrop(224), T.ToTensor(),
                                     T.Normalize(_CLIP_MEAN, _CLIP_STD)])
        self.name = self.NAME

    @torch.no_grad()
    def score(self, image_path):
        x = self.preprocess(Image.open(image_path).convert("RGB")).unsqueeze(0).to(DEV)
        feat = self.model.encode_image(x).float()
        p = torch.sigmoid(self.fc(feat).squeeze()).item()
        return {"ai_probability": float(p), "raw": {"detector": "ufd"}}
