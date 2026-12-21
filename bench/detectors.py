"""
Detector contract for the benchmark harness.

A detector is any object exposing::

    name: str
    def score(self, image_path: str) -> dict   # must contain 'ai_probability' in [0, 1]

or a plain callable ``fn(image_path) -> float`` (the float is read as the
AI-probability). ``normalize_detector`` coerces either form into the object
contract so the harness can treat every backend the same way.

Real network-backed adapters (e.g. SightEngine) live under eval/detectors/.
This module keeps only the contract plus two trivial, offline detectors used
for wiring tests.
"""

from __future__ import annotations

import importlib
from typing import Any, Callable, Dict, Protocol, runtime_checkable


@runtime_checkable
class Detector(Protocol):
    name: str

    def score(self, image_path: str) -> Dict[str, Any]:
        """Return a dict containing at least ``ai_probability`` in [0, 1]."""
        ...


class CallableDetector:
    """Wrap a ``fn(image_path) -> float`` as a Detector."""

    def __init__(self, fn: Callable[[str], float], name: str = "callable"):
        self._fn = fn
        self.name = name

    def score(self, image_path: str) -> Dict[str, Any]:
        p = float(self._fn(image_path))
        return {"ai_probability": p, "raw": None}


class NullDetector:
    """
    Offline placeholder that returns a constant probability. Only for exercising
    the harness plumbing without hitting a network API; it measures nothing.
    """

    def __init__(self, value: float = 0.5, name: str = "null"):
        self.value = float(value)
        self.name = name

    def score(self, image_path: str) -> Dict[str, Any]:
        return {"ai_probability": self.value, "raw": {"note": "NullDetector constant"}}


def normalize_detector(detector: Any) -> Detector:
    """Coerce a callable or an object into the Detector contract."""
    if callable(detector) and not hasattr(detector, "score"):
        return CallableDetector(detector)
    if not hasattr(detector, "score"):
        raise TypeError(
            "detector must be a callable fn(path)->float or expose .score(path)->dict"
        )
    if not hasattr(detector, "name"):
        try:
            detector.name = detector.__class__.__name__
        except Exception:
            pass
    return detector


# Registry of named backends. Values are "module:attribute" strings imported
# lazily so that `bench` has no hard dependency on `eval` or on `requests`.
_REGISTRY = {
    "sightengine": "eval.detectors.sightengine:SightEngineDetector",
    "sdxl-detector": "eval.detectors.hf_detectors:SDXLDetector",
    "ai-image-detector": "eval.detectors.hf_detectors:AIDetector",
    "ufd": "eval.detectors.hf_detectors:UFDDetector",
    "null": "bench.detectors:NullDetector",
}


def load_detector(spec: str, **kwargs) -> Detector:
    """
    Instantiate a detector from a registry name (e.g. ``sightengine``) or a
    ``module:Attribute`` path. Extra kwargs are passed to the constructor.
    """
    target = _REGISTRY.get(spec, spec)
    if ":" not in target:
        raise ValueError(
            f"Unknown detector '{spec}'. Use a registry name "
            f"({', '.join(sorted(_REGISTRY))}) or 'module:Attribute'."
        )
    module_name, attr = target.split(":", 1)
    module = importlib.import_module(module_name)
    obj = getattr(module, attr)
    inst = obj(**kwargs) if isinstance(obj, type) else obj
    return normalize_detector(inst)
