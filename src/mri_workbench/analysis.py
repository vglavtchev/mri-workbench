"""ML / AI analysis entry point — replace stub with MONAI or custom models."""

from __future__ import annotations

from typing import Any

import numpy as np


def run_dummy_analysis(volume: np.ndarray) -> dict[str, Any]:
    """
    Placeholder analysis: intensity stats. Swap for e.g. MONAI SlidingWindowInferer.

    Expects volume shape (Z, Y, X) float32, same as VolumeData.array from io.py.
    """
    flat = volume.reshape(-1)
    return {
        "model": "dummy-stats",
        "voxels": int(flat.size),
        "min": float(np.min(flat)),
        "max": float(np.max(flat)),
        "mean": float(np.mean(flat)),
        "std": float(np.std(flat)),
    }
