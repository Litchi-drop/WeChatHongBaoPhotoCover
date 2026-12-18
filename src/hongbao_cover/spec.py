"""Load the safe-zone spec. Numbers are not hardcoded anywhere else."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files

import yaml


@dataclass(frozen=True)
class Zone:
    id: str
    name_zh: str
    name_en: str
    y0: float
    y1: float
    forbidden: bool
    note: str


@dataclass(frozen=True)
class Level:
    opacity: float
    row_gap: float
    size_div: int


@dataclass(frozen=True)
class MarkStyle:
    color: tuple[int, int, int]
    boost: float


@dataclass(frozen=True)
class Spec:
    version: str
    width: int
    height: int
    max_bytes: int
    aspect_tolerance: float
    safe_left: float
    safe_right: float
    anchor_y: float
    rows: int
    cols: int
    blur_radius: int
    focal_cell_threshold: float
    zone_focal_threshold: float
    safe_y_tolerance: float
    subgrid_rows: int
    subgrid_cols: int
    centroid_lo: float
    centroid_hi: float
    zones: tuple[Zone, ...]
    sheet_card_height: int
    sheet_pad: int
    nickname_y: float
    greeting_y: float
    greeting_color: str
    button_center_y: int
    button_radius: int
    button_gold: str
    lid_color: str
    default_greeting: str
    watermark_text: str
    watermark_angle: float
    levels: dict[str, Level]
    styles: dict[str, MarkStyle]

    @property
    def target_ratio(self) -> float:
        return self.width / self.height


def _zone(raw: dict) -> Zone:
    return Zone(
        id=raw["id"],
        name_zh=raw["name_zh"],
        name_en=raw["name_en"],
        y0=float(raw["y0"]),
        y1=float(raw["y1"]),
        forbidden=bool(raw["forbidden"]),
        note=raw.get("note", ""),
    )


@lru_cache(maxsize=1)
def load_spec() -> Spec:
    text = files("hongbao_cover").joinpath("data/cover_spec.yaml").read_text(encoding="utf-8")
    raw = yaml.safe_load(text)
    canvas = raw["canvas"]
    horizontal = raw["horizontal"]
    analysis = raw["analysis"]
    preview = raw["preview"]
    button = preview["open_button"]
    watermark = raw["watermark"]
    return Spec(
        version=str(raw["version"]),
        width=int(canvas["width"]),
        height=int(canvas["height"]),
        max_bytes=int(canvas["max_bytes"]),
        aspect_tolerance=float(canvas["aspect_tolerance"]),
        safe_left=float(horizontal["safe_left"]),
        safe_right=float(horizontal["safe_right"]),
        anchor_y=float(raw["anchor_y"]),
        rows=int(analysis["rows"]),
        cols=int(analysis["cols"]),
        blur_radius=int(analysis["blur_radius"]),
        focal_cell_threshold=float(analysis["focal_cell_threshold"]),
        zone_focal_threshold=float(analysis["zone_focal_threshold"]),
        safe_y_tolerance=float(analysis["safe_y_tolerance"]),
        subgrid_rows=int(analysis["subgrid_rows"]),
        subgrid_cols=int(analysis["subgrid_cols"]),
        centroid_lo=float(analysis["centroid_lo"]),
        centroid_hi=float(analysis["centroid_hi"]),
        zones=tuple(_zone(item) for item in raw["zones"]),
        sheet_card_height=int(preview["sheet_card_height"]),
        sheet_pad=int(preview["sheet_pad"]),
        nickname_y=float(preview["nickname_y"]),
        greeting_y=float(preview["greeting_y"]),
        greeting_color=str(preview["greeting_color"]),
        button_center_y=int(button["center_y"]),
        button_radius=int(button["radius"]),
        button_gold=str(button["gold"]),
        lid_color=str(preview["lid_color"]),
        default_greeting=str(preview["default_greeting_zh"]),
        watermark_text=str(watermark["default_text"]),
        watermark_angle=float(watermark["angle"]),
        levels={
            name: Level(float(cfg["opacity"]), float(cfg["row_gap"]), int(cfg["size_div"]))
            for name, cfg in watermark["levels"].items()
        },
        styles={
            name: MarkStyle(tuple(cfg["color"]), float(cfg["boost"]))
            for name, cfg in watermark["styles"].items()
        },
    )


def pixel(size: int, fraction: float) -> int:
    """Truncate fractional pixel positions consistently across the checker."""
    return int(size * fraction)
