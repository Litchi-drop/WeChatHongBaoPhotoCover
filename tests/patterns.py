"""Synthetic cover patterns for reproducible safe-zone tests."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from hongbao_cover.spec import load_spec

SPEC = load_spec()
H = SPEC.height
W = SPEC.width


def _image(arr: np.ndarray) -> Image.Image:
    return Image.fromarray(arr, mode="L").convert("RGB")


def save(arr: np.ndarray, path: Path) -> Path:
    _image(arr).save(path, format="PNG")
    return path


def flat(value: int = 146) -> np.ndarray:
    return np.full((H, W), value, dtype=np.uint8)


def checker(arr: np.ndarray, y0: int, y1: int, amp: int = 36) -> None:
    band = arr[y0:y1]
    paint = np.indices(band.shape)
    band[paint[0] % 2 == paint[1] % 2] = np.clip(band[paint[0] % 2 == paint[1] % 2].astype(int) + amp, 0, 255)
    arr[y0:y1] = band


def bars(arr: np.ndarray, y0: int, y1: int, x0: int, x1: int, on: int = 28, off: int = 28) -> None:
    """Vertical strokes. Flat fills are invisible to this checker; strokes are not."""
    period = on + off
    for x in range(x0, x1):
        if (x - x0) % period < on:
            arr[y0:y1, x] = 250


def safe_subject() -> np.ndarray:
    arr = flat()
    checker(arr, 0, H, amp=28)
    bars(arr, int(0.52 * H), int(0.70 * H), int(0.28 * W), int(0.72 * W))
    return arr


def intrusion_top() -> np.ndarray:
    arr = flat()
    bars(arr, int(0.06 * H), int(0.16 * H), int(0.30 * W), int(0.70 * W))
    return arr


def edge_case(start: float) -> np.ndarray:
    arr = flat(132)
    bars(arr, int(start * H), int(0.70 * H), int(0.30 * W), int(0.68 * W), on=22, off=26)
    return arr
