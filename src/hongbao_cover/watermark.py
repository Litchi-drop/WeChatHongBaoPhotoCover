"""Tile a diagonal preview watermark without overwriting the source file."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from hongbao_cover.fonts import load_font
from hongbao_cover.spec import Spec, load_spec


def make_layer(
    width: int,
    height: int,
    text: str,
    style: str = "gold",
    level: str = "medium",
    angle: float | None = None,
    opacity: float | None = None,
    font_path: str | None = None,
    spec: Spec | None = None,
) -> Image.Image:
    spec = spec or load_spec()
    if style not in spec.styles:
        raise ValueError(f"unknown style {style!r}; choose {', '.join(spec.styles)}")
    if level not in spec.levels:
        raise ValueError(f"unknown level {level!r}; choose {', '.join(spec.levels)}")
    if not text.strip():
        raise ValueError("watermark text is empty")

    mark = spec.styles[style]
    cfg = spec.levels[level]
    angle = spec.watermark_angle if angle is None else angle
    alpha_f = cfg.opacity + mark.boost if opacity is None else opacity
    alpha_f = max(0.02, min(0.95, alpha_f))
    alpha = int(alpha_f * 255)

    font_size = max(18, width // cfg.size_div)
    font, ok = load_font(font_size, text, font_path)
    if not ok:
        raise RuntimeError(
            "no CJK font found for this watermark text; pass --font, or use ASCII such as PREVIEW ONLY"
        )

    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    while font_size > 12:
        box = probe.textbbox((0, 0), text, font=font)
        if box[2] - box[0] <= width * 0.9:
            break
        font_size = int(font_size * 0.85)
        font, _ = load_font(font_size, text, font_path)
    box = probe.textbbox((0, 0), text, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]

    side = int(math.hypot(width, height)) + max(tw, th) * 2
    layer = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    step_x = tw + int(th * 1.6)
    step_y = max(int(th * cfg.row_gap), th + 8)
    fill = mark.color + (alpha,)
    y = 0
    row = 0
    while y < side:
        x = -(step_x // 2) if row % 2 else 0
        while x < side:
            draw.text((x - box[0], y - box[1]), text, font=font, fill=fill)
            x += step_x
        y += step_y
        row += 1

    layer = layer.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False)
    left = (side - width) // 2
    top = (side - height) // 2
    return layer.crop((left, top, left + width, top + height))


def apply_watermark(
    image: Image.Image,
    text: str,
    style: str = "gold",
    level: str = "medium",
    angle: float | None = None,
    opacity: float | None = None,
    font_path: str | None = None,
    spec: Spec | None = None,
) -> Image.Image:
    base = ImageOps.exif_transpose(image).convert("RGBA")
    layer = make_layer(base.width, base.height, text, style, level, angle, opacity, font_path, spec)
    return Image.alpha_composite(base, layer).convert("RGB")


def write_watermark(src: Path, dest: Path, **kwargs) -> None:
    if dest.resolve() == src.resolve():
        raise ValueError("refusing to overwrite the source image")
    with Image.open(src) as image:
        image.load()
        marked = apply_watermark(image, **kwargs)
    dest.parent.mkdir(parents=True, exist_ok=True)
    marked.save(dest, format="JPEG", quality=92, optimize=True)
