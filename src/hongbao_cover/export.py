"""Fit a cover to the upload canvas and squeeze it under the byte cap."""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image

from hongbao_cover.spec import Spec, load_spec


def fit_rgb(image: Image.Image, spec: Spec | None = None) -> Image.Image:
    spec = spec or load_spec()
    from PIL import ImageOps

    return ImageOps.fit(
        image.convert("RGB"),
        (spec.width, spec.height),
        method=Image.Resampling.LANCZOS,
    )


def encode_jpeg(image: Image.Image, spec: Spec | None = None) -> tuple[bytes, int]:
    """Highest progressive JPEG quality that still fits under the byte cap."""
    spec = spec or load_spec()
    low, high = 20, 95
    best: bytes | None = None
    best_q = low
    while low <= high:
        mid = (low + high) // 2
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=mid, optimize=True, progressive=True)
        data = buffer.getvalue()
        if len(data) <= spec.max_bytes:
            best = data
            best_q = mid
            low = mid + 1
        else:
            high = mid - 1
    if best is None:
        raise ValueError(
            f"cannot fit this image into {spec.max_bytes:,} bytes; "
            "it is too detailed for the upload cap"
        )
    return best, best_q


def export_cover(image: Image.Image, dest: Path, spec: Spec | None = None) -> tuple[int, int]:
    spec = spec or load_spec()
    fitted = fit_rgb(image, spec)
    data, quality = encode_jpeg(fitted, spec)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return len(data), quality
