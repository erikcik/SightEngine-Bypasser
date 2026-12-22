"""
eval.make_cards - before/after score cards + a contact sheet for one sweep run.

Reads a run's ``results.json`` and its ``processed/{stem}_sigma{SIGMA}.jpg``
outputs, renders one card per subject (via eval.render_cards.score_card) and a
contact sheet of the baseline-flagged pairs, both at the preset's own Gaussian
sigma unless ``--sigma`` overrides. For the README; invents nothing.

    PYTHONPATH=. python -m eval.make_cards results/open-organika-sdxl-detector-20261222-postfix
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from eval.render_cards import score_card  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

# Each preset's own Gaussian sigma (the headline noise-on point).
PRESET_SIGMA = {"light": "0.008", "standard": "0.02", "aggressive": "0.05"}


def _font(sz):
    for n in ("/System/Library/Fonts/Supplemental/Arial.ttf",
              "/System/Library/Fonts/Helvetica.ttc", "DejaVuSans.ttf"):
        try:
            if os.path.exists(n):
                return ImageFont.truetype(n, sz)
            return ImageFont.truetype(n, sz)
        except Exception:
            continue
    return ImageFont.load_default()


def _resolve(p: str) -> str:
    return p if os.path.isabs(p) else str(REPO / p)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="eval.make_cards")
    ap.add_argument("run_dir")
    ap.add_argument("--sigma", default=None,
                    help="sigma key to use (default: the preset's own sigma)")
    ns = ap.parse_args(argv)

    rd = Path(ns.run_dir)
    d = json.loads((rd / "results.json").read_text())
    thr = d["threshold"]
    preset = d["preset"]
    sigma = ns.sigma or PRESET_SIGMA.get(preset, "0.02")
    proc = rd / "processed"
    cards = rd / "cards"
    cards.mkdir(parents=True, exist_ok=True)

    pairs = []
    for s in d["samples"]:
        orig = _resolve(s["image"])
        stem = Path(s["image"]).stem
        after = proc / f"{stem}_sigma{sigma}.jpg"
        if not after.exists():
            continue
        sb = s["baseline"]
        sa = s["scores"].get(sigma)
        score_card(orig, str(after), sb, sa, str(cards / f"{stem}.png"),
                   label=stem, threshold=thr)
        pairs.append((stem, orig, str(after), sb, sa))

    flagged = [p for p in pairs if p[3] is not None and p[3] >= thr]
    sel = (flagged or pairs)[:8]
    TW, PAD, CAP = 300, 10, 40
    f1 = _font(17)
    W = PAD * 3 + TW * 2
    thumbs, rowh = [], []
    for stem, before, after, sb, sa in sel:
        b = Image.open(before).convert("RGB")
        a = Image.open(after).convert("RGB")
        bh = int(b.height * TW / b.width)
        ah = int(a.height * TW / a.width)
        b = b.resize((TW, bh)); a = a.resize((TW, ah))
        thumbs.append((stem, b, a, sb, sa, max(bh, ah)))
        rowh.append(max(bh, ah) + CAP)
    H = PAD + 30 + sum(rowh) + PAD
    sheet = Image.new("RGB", (W, H), (248, 248, 250))
    dr = ImageDraw.Draw(sheet)
    dr.text((PAD, 8), f"{d['detector']}  —  before  |  after ({preset} preset, sigma {sigma})",
            fill=(15, 15, 15), font=f1)
    y = PAD + 30
    for stem, b, a, sb, sa, mh in thumbs:
        sheet.paste(b, (PAD, y)); sheet.paste(a, (PAD * 2 + TW, y))
        cy = y + mh + 4
        col_b = (40, 150, 70) if (sb is not None and sb >= thr) else (200, 70, 60)
        col_a = (40, 150, 70) if (sa is not None and sa >= thr) else (200, 70, 60)
        dr.text((PAD, cy), f"{stem}  p(AI)={(sb or 0):.3f} -> {'AI' if (sb is not None and sb>=thr) else 'real'}",
                fill=col_b, font=f1)
        dr.text((PAD * 2 + TW, cy),
                f"p(AI)={(sa if sa is not None else 0):.3f} -> {'AI' if (sa is not None and sa>=thr) else 'real'}",
                fill=col_a, font=f1)
        y += mh + CAP
    out = rd / "contact_sheet.png"
    sheet.save(out)
    print(f"wrote {len(pairs)} cards -> {cards}")
    print(f"contact sheet ({len(sel)} pairs, sigma {sigma}) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
