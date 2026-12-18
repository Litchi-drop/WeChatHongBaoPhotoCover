"""Composition check.

The subject box is pulled in by one blur radius
before the safe-zone comparison. Without that, high-contrast ink at 43.4%
is measured at 42.4% and fails. See docs/spec.md.

Texture is allowed in the forbidden bands. Subject is not.
Fine edges respond to both, so they are reported and never decide.
Coarse contrast is the range (p90-p10) after a box blur: dense pattern
collapses, strokes and type do not.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from hongbao_cover.spec import Spec, load_spec

SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


@dataclass
class Finding:
    code: str
    zone_id: str = ""
    value: float = 0.0
    limit: float = 0.0
    extra: str = ""


@dataclass
class ZoneStat:
    id: str
    name_zh: str
    name_en: str
    y0: float
    y1: float
    forbidden: bool
    coarse_max: float
    fine_mean: float

    @property
    def intrusion(self) -> bool:
        return False  # filled by the caller via the finding list


@dataclass
class SubjectBox:
    top: int
    bottom: int
    left: int
    right: int
    y0: float
    y1: float
    x0: float
    x1: float


@dataclass
class HardReport:
    path: str
    width: int
    height: int
    nbytes: int
    format: str
    upload_ready: bool
    problems: list[str] = field(default_factory=list)


@dataclass
class Composition:
    width: int
    height: int
    ratio_deviation: float
    zones: list[ZoneStat]
    subject: SubjectBox | None
    centroid: float
    issues: list[Finding]
    hints: list[Finding]

    @property
    def passed(self) -> bool:
        return not self.issues


@dataclass
class CheckResult:
    hard: HardReport
    composition: Composition

    @property
    def passed(self) -> bool:
        return self.composition.passed


def _cell_range(blur: np.ndarray, y0: int, y1: int, x0: int, x1: int) -> float:
    block = blur[y0:y1, x0:x1]
    if block.size == 0:
        return 0.0
    return float(np.percentile(block, 90) - np.percentile(block, 10))


def prepare_gray(image: Image.Image, spec: Spec) -> Image.Image:
    """Convert to grayscale first, then crop to the cover canvas."""
    return ImageOps.fit(
        image.convert("L"),
        (spec.width, spec.height),
        method=Image.Resampling.LANCZOS,
    )


def analyze_image(image: Image.Image, spec: Spec | None = None) -> Composition:
    spec = spec or load_spec()
    src_w, src_h = image.size
    ratio_dev = abs(src_w / src_h - spec.target_ratio) / spec.target_ratio
    gray = prepare_gray(image, spec)
    fine = np.asarray(gray.filter(ImageFilter.FIND_EDGES), dtype=float)
    blur = np.asarray(gray.filter(ImageFilter.BoxBlur(spec.blur_radius)), dtype=float)
    height, width = fine.shape
    x0 = int(width * spec.safe_left)
    x1 = int(width * spec.safe_right)
    cell_h = height // spec.rows
    cell_w = width // spec.cols

    coarse = np.zeros((spec.rows, spec.cols))
    for row in range(spec.rows):
        for col in range(spec.cols):
            coarse[row, col] = _cell_range(
                blur,
                row * cell_h,
                (row + 1) * cell_h,
                col * cell_w,
                (col + 1) * cell_w,
            )

    zones: list[ZoneStat] = []
    issues: list[Finding] = []
    hints: list[Finding] = []
    for zone in spec.zones:
        zy0, zy1 = int(height * zone.y0), int(height * zone.y1)
        coarse_values = []
        fine_values = []
        for row in range(spec.subgrid_rows):
            for col in range(spec.subgrid_cols):
                sy0 = zy0 + (zy1 - zy0) * row // spec.subgrid_rows
                sy1 = zy0 + (zy1 - zy0) * (row + 1) // spec.subgrid_rows
                sx0 = x0 + (x1 - x0) * col // spec.subgrid_cols
                sx1 = x0 + (x1 - x0) * (col + 1) // spec.subgrid_cols
                coarse_values.append(_cell_range(blur, sy0, sy1, sx0, sx1))
                fine_values.append(float(fine[sy0:sy1, sx0:sx1].mean()))
        coarse_max = float(np.max(coarse_values))
        zones.append(
            ZoneStat(
                id=zone.id,
                name_zh=zone.name_zh,
                name_en=zone.name_en,
                y0=zone.y0,
                y1=zone.y1,
                forbidden=zone.forbidden,
                coarse_max=coarse_max,
                fine_mean=float(np.mean(fine_values)),
            )
        )
        if zone.forbidden and coarse_max >= spec.zone_focal_threshold:
            issues.append(
                Finding(
                    code="forbidden_intrusion",
                    zone_id=zone.id,
                    value=coarse_max,
                    limit=spec.zone_focal_threshold,
                )
            )

    ys, xs = np.where(coarse >= spec.focal_cell_threshold)
    subject: SubjectBox | None = None
    if len(ys):
        top = int(ys.min()) * cell_h
        bottom = (int(ys.max()) + 1) * cell_h
        left = int(xs.min()) * cell_w
        right = (int(xs.max()) + 1) * cell_w

        def row_range(values: np.ndarray) -> float:
            return float(np.percentile(values, 90) - np.percentile(values, 10))

        for y in range(top, bottom):
            if row_range(blur[y, left:right]) >= spec.focal_cell_threshold:
                top = y
                break
        for y in range(bottom - 1, top - 1, -1):
            if row_range(blur[y, left:right]) >= spec.focal_cell_threshold:
                bottom = y + 1
                break
        for x in range(left, right):
            if row_range(blur[top:bottom, x]) >= spec.focal_cell_threshold:
                left = x
                break
        for x in range(right - 1, left - 1, -1):
            if row_range(blur[top:bottom, x]) >= spec.focal_cell_threshold:
                right = x + 1
                break

        # The blur that separates pattern from subject also spreads every edge
        # by about one radius. Comparing that spread edge to the 2% tolerance
        # still false-failed a subject whose ink started at 43.4% (measured
        # 42.4%). Pull the box back in before judging it. The forbidden-band
        # test above is unchanged and still sees real intrusions.
        bias = spec.blur_radius
        top = min(height, max(0, top + bias))
        bottom = max(top, min(height, bottom - bias))
        left = min(width, max(0, left + bias))
        right = max(left, min(width, right - bias))

        subject = SubjectBox(
            top=top,
            bottom=bottom,
            left=left,
            right=right,
            y0=top / height,
            y1=bottom / height,
            x0=left / width,
            x1=right / width,
        )
        safe = next(zone for zone in spec.zones if zone.id == "safe")
        if subject.y0 < safe.y0 - spec.safe_y_tolerance or subject.y1 > safe.y1 + spec.safe_y_tolerance:
            issues.append(
                Finding(
                    code="subject_outside_y",
                    value=subject.y0,
                    limit=subject.y1,
                )
            )
        if subject.x0 < spec.safe_left or subject.x1 > spec.safe_right:
            issues.append(
                Finding(
                    code="subject_outside_x",
                    value=subject.x0,
                    limit=subject.x1,
                )
            )
    else:
        hints.append(Finding(code="no_subject"))

    weights = coarse.sum(axis=1)
    centers = (np.arange(spec.rows) + 0.5) / spec.rows
    total = float(weights.sum())
    centroid = float((weights * centers).sum() / total) if total > 0 else 0.5
    if not (spec.centroid_lo <= centroid <= spec.centroid_hi):
        hints.append(Finding(code="centroid_off", value=centroid))

    if ratio_dev > spec.aspect_tolerance:
        hints.append(Finding(code="aspect", value=ratio_dev))

    return Composition(
        width=src_w,
        height=src_h,
        ratio_deviation=ratio_dev,
        zones=zones,
        subject=subject,
        centroid=centroid,
        issues=issues,
        hints=hints,
    )


def inspect_file(path: Path, spec: Spec | None = None) -> HardReport:
    with Image.open(path) as image:
        return inspect_image(image, path.stat().st_size, spec or load_spec(), str(path))


def inspect_image(image: Image.Image, nbytes: int, spec: Spec, path: str = "") -> HardReport:
    """Use identical file rules for in-memory and on-disk images."""
    width, height = image.size
    fmt = (image.format or Path(path).suffix.lstrip(".") or "UNKNOWN").upper()
    problems: list[str] = []
    if (width, height) != (spec.width, spec.height):
        problems.append("size")
    if fmt not in {"JPEG", "JPG"}:
        problems.append("format")
    if nbytes > spec.max_bytes:
        problems.append("bytes")
    return HardReport(
        path=path,
        width=width,
        height=height,
        nbytes=nbytes,
        format=fmt,
        upload_ready=not problems,
        problems=problems,
    )


def check_image(path: Path, spec: Spec | None = None) -> CheckResult:
    spec = spec or load_spec()
    hard = inspect_file(path, spec)
    with Image.open(path) as image:
        image.load()
        composition = analyze_image(image, spec)
    return CheckResult(hard=hard, composition=composition)


def iter_images(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(
        item
        for item in path.iterdir()
        if item.is_file() and item.suffix.lower() in SUPPORTED_EXTS
    )
