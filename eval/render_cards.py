"""
render_cards.py - compose before/after score cards from evaluation results.

Cards show the original and the processed image side by side with the
detector's reported AI-probability for each and the delta. They are rendered
only from real scores passed in; this module invents nothing.

Uses Pillow (a base dependency) with the default bitmap font so it has no extra
requirements.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from PIL import Image, ImageDraw, ImageFont


def _font(size: int):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "Helvetica.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _fmt(p: Optional[float]) -> str:
    return f"{p:.3f}" if isinstance(p, (int, float)) else "n/a"


def _thumb(path: str, width: int) -> Image.Image:
    im = Image.open(path).convert("RGB")
    if im.width > width:
        h = int(im.height * width / im.width)
        im = im.resize((width, h), Image.LANCZOS)
    return im


def score_card(
    original_path: str,
    processed_path: str,
    score_before: Optional[float],
    score_after: Optional[float],
    out_path: str,
    label: Optional[str] = None,
    thumb_width: int = 420,
    threshold: float = 0.5,
) -> str:
    """Render one before/after card to out_path (PNG)."""
    left = _thumb(original_path, thumb_width)
    right = _thumb(processed_path, thumb_width)
    img_h = max(left.height, right.height)
    header_h, footer_h, gap, pad = 60, 54, 16, 16

    W = pad * 2 + thumb_width * 2 + gap
    H = pad + header_h + img_h + footer_h + pad
    card = Image.new("RGB", (W, H), (18, 18, 20))
    draw = ImageDraw.Draw(card)

    title_font = _font(22)
    label_font = _font(16)
    small_font = _font(14)

    title = "before -> after"
    if label:
        title += f"   [{label}]"
    draw.text((pad, pad), title, fill=(235, 235, 235), font=title_font)

    y_img = pad + header_h
    card.paste(left, (pad, y_img))
    card.paste(right, (pad + thumb_width + gap, y_img))

    draw.text((pad, pad + 30), "original", fill=(170, 170, 170), font=label_font)
    draw.text((pad + thumb_width + gap, pad + 30), "processed", fill=(170, 170, 170), font=label_font)

    y_foot = y_img + img_h + 8

    def verdict_color(p):
        if not isinstance(p, (int, float)):
            return (150, 150, 150)
        return (210, 90, 90) if p >= threshold else (90, 180, 120)

    draw.text((pad, y_foot), f"AI-prob: {_fmt(score_before)}",
              fill=verdict_color(score_before), font=label_font)
    draw.text((pad + thumb_width + gap, y_foot), f"AI-prob: {_fmt(score_after)}",
              fill=verdict_color(score_after), font=label_font)

    if isinstance(score_before, (int, float)) and isinstance(score_after, (int, float)):
        delta = score_after - score_before
        draw.text((pad, y_foot + 24),
                  f"delta: {delta:+.3f}   (threshold {threshold})",
                  fill=(190, 190, 190), font=small_font)

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    card.save(out_path)
    return out_path


def cards_from_results(results: dict, out_dir: str, threshold: Optional[float] = None) -> List[str]:
    """
    Render a card for every sample in an eval results dict that has both a
    processed-image path and both scores. Returns the list of written paths.
    """
    thr = threshold if threshold is not None else results.get("threshold", 0.5)
    written = []
    for s in results.get("samples", []):
        processed = s.get("processed_path")
        if not processed or not Path(processed).exists():
            continue
        stem = Path(s["image"]).stem
        out_path = str(Path(out_dir) / f"{stem}.png")
        try:
            score_card(
                s["image"], processed,
                s.get("baseline"), s.get("after"),
                out_path, label=s.get("label"), threshold=thr,
            )
            written.append(out_path)
        except Exception as e:
            print(f"  ! card failed for {stem}: {e}")
    return written
