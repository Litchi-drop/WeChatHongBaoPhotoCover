"""Find a font that can actually draw the label we were given."""

from __future__ import annotations

import platform
from pathlib import Path

from PIL import ImageFont


_CJK = {
    "Windows": [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
    ],
    "Darwin": [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
    ],
    "Linux": [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ],
}

_LATIN = [
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/Library/Fonts/Arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def _load(path: str, size: int) -> ImageFont.FreeTypeFont | None:
    if Path(path).is_file():
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            return None
    return None


def load_font(size: int, text: str, explicit: str | None = None) -> tuple[ImageFont.ImageFont, bool]:
    """Return (font, can_draw_text).

    `can_draw_text` is false when we had to fall back to a font that cannot
    draw the requested characters. Callers should switch to an ASCII label.
    """
    if explicit:
        font = _load(explicit, size)
        if font is None:
            raise FileNotFoundError(f"font not found: {explicit}")
        return font, True

    needs_cjk = any(ord(ch) > 127 for ch in text)
    if needs_cjk:
        for path in _CJK.get(platform.system(), []):
            font = _load(path, size)
            if font is not None:
                return font, True
        return ImageFont.load_default(), False

    for path in _LATIN:
        font = _load(path, size)
        if font is not None:
            return font, True
    return ImageFont.load_default(), True
