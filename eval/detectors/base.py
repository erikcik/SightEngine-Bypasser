"""
base.py - the detector contract shared by the eval adapters.

A detector exposes a ``name`` and a ``score(image_path) -> dict`` method. The
returned dict must contain ``ai_probability`` (a float in [0, 1]) and should
carry the raw provider response under ``raw`` for provenance. This matches the
duck-typed contract the bench harness expects, so any adapter here can be passed
straight to ``bench.run_sweep``.
"""

from __future__ import annotations

from typing import Any, Dict, Protocol, runtime_checkable

DetectorResult = Dict[str, Any]


class DetectorError(RuntimeError):
    """Raised when a detector backend fails or returns an unparseable response."""


@runtime_checkable
class Detector(Protocol):
    name: str

    def score(self, image_path: str) -> DetectorResult:
        ...
