"""
sightengine.py - adapter for SightEngine's AI-generated-image model.

SightEngine is used here purely as a *worked example* of a detector you can plug
into the benchmark. It is a third-party commercial service; this project is not
affiliated with or endorsed by SightEngine. The scores it returns reflect the
vendor's model at the moment of the call and drift as that model is updated, so
every recorded number is a dated snapshot (see DISCLOSURE.md).

Credentials are read from the environment and never logged:
    SIGHTENGINE_API_USER
    SIGHTENGINE_API_SECRET

API shape (per SightEngine's documentation at time of writing):
    POST https://api.sightengine.com/1.0/check.json
    data = {models: "genai", api_user, api_secret}, file = {media: <image>}
    -> {"status": "success", "type": {"ai_generated": <float 0..1>}, ...}

The response field is extracted defensively; if the vendor changes it, the raw
JSON is attached to the error so the mapping can be corrected.
"""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

from .base import DetectorError, DetectorResult

ENDPOINT = "https://api.sightengine.com/1.0/check.json"
# Generic client identifier; deliberately carries no user or project identity.
_USER_AGENT = "sebp-bench/0.1 (+https://github.com/erikcik/SightEngine-Bypasser)"


def _extract_ai_probability(payload: Dict[str, Any]) -> float:
    """
    Pull the AI-generated probability out of a SightEngine response. Tries the
    documented location first, then a couple of plausible alternates, and raises
    with the raw payload if none are present.
    """
    candidates = [
        lambda p: p["type"]["ai_generated"],
        lambda p: p["type"]["ai_generated"]["prob"],  # defensive: nested variants
        lambda p: p["ai_generated"],
    ]
    for get in candidates:
        try:
            val = get(payload)
            if isinstance(val, (int, float)):
                return float(val)
        except (KeyError, TypeError):
            continue
    raise DetectorError(
        "Could not find an AI-generated probability in the SightEngine response. "
        "The response shape may have changed; check SightEngine's current docs "
        f"and update _extract_ai_probability. Raw payload: {payload!r}"
    )


class SightEngineDetector:
    """Score images with SightEngine's ``genai`` model."""

    def __init__(
        self,
        api_user: Optional[str] = None,
        api_secret: Optional[str] = None,
        models: str = "genai",
        timeout: float = 30.0,
        endpoint: str = ENDPOINT,
    ):
        self.api_user = api_user or os.environ.get("SIGHTENGINE_API_USER")
        self.api_secret = api_secret or os.environ.get("SIGHTENGINE_API_SECRET")
        if not self.api_user or not self.api_secret:
            raise DetectorError(
                "SightEngine credentials missing. Set SIGHTENGINE_API_USER and "
                "SIGHTENGINE_API_SECRET in the environment."
            )
        self.models = models
        self.timeout = timeout
        self.endpoint = endpoint
        self.name = f"sightengine:{models}"

    def score(self, image_path: str) -> DetectorResult:
        try:
            import requests
        except ImportError as e:
            raise DetectorError(
                "The 'requests' package is required for the SightEngine adapter "
                "(pip install \"sebp[eval]\")."
            ) from e

        data = {
            "models": self.models,
            "api_user": self.api_user,
            "api_secret": self.api_secret,
        }
        try:
            with open(image_path, "rb") as fh:
                resp = requests.post(
                    self.endpoint,
                    files={"media": fh},
                    data=data,
                    timeout=self.timeout,
                    headers={"User-Agent": _USER_AGENT},
                )
        except requests.RequestException as e:
            raise DetectorError(f"SightEngine request failed: {e}") from e

        try:
            payload = resp.json()
        except ValueError as e:
            raise DetectorError(
                f"SightEngine returned non-JSON (HTTP {resp.status_code}): {resp.text[:200]}"
            ) from e

        if payload.get("status") != "success":
            raise DetectorError(f"SightEngine error response: {payload.get('error', payload)}")

        prob = _extract_ai_probability(payload)
        return {
            "ai_probability": prob,
            "model": self.name,
            "raw": payload,
        }
