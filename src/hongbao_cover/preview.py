"""Schematic proof sheet.

Left: the safe-zone ruler. Right: a redrawn open-packet popup.
Neither panel is a WeChat screenshot, and neither is an upload file.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from hongbao_cover.export import fit_rgb
from hongbao_cover.fonts import load_font
from hongbao_cover.spec import Spec, load_spec, pixel


def _hex(value: str) -> tuple[int, int, int]:
    raw = value.lstrip("#")
    return int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16)


def _dashed(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    fill: tuple[int, int, int, int],
    width: int = 2,
    dash: int = 12,
    gap: int = 8,
) -> None:
    x1, y1 = start
    x2, y2 = end
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    while pos < dist:
        seg = min(pos + dash, dist)
        draw.line(
            [(int(x1 + ux * pos), int(y1 + uy * pos)), (int(x1 + ux * seg), int(y1 + uy * seg))],
            fill=fill,
            width=width,
        )
        pos += dash + gap


def _center_text(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font: ImageFont.ImageFont,
    fill: tuple[int, ...],
) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    draw.text((cx - tw / 2, cy - th / 2 - box[1]), text, font=font, fill=fill)


def _labels(spec: Spec, cjk: bool) -> dict[str, str]:
    if cjk:
        return {
            "crop": "0%–20% 详情页会裁掉（底纹可以，主体和字不行）",
            "ui": "20%–43% 头像 / 昵称 / 祝福语（底纹可以，主体和字不行）",
            "safe": "45%–78% 主体必须在这个框里",
            "anchor": "61% 锚点",
            "buffer": "78%–85% 只留呼吸",
            "lid": "85%–100% 開按钮和弧线（底纹可以，主体和字不行）",
            "foot_l": "左：安全区标尺，不是上传文件",
            "foot_r": "右：弹窗示意，不是微信截图",
            "nick": "预览",
            "open": "開",
        }
    return {
        "crop": "0-20% CROPPED ON THE DETAIL PAGE",
        "ui": "20-43% AVATAR / NAME / GREETING",
        "safe": "45-78% SUBJECT STAYS IN THIS BOX",
        "anchor": "61% ANCHOR",
        "buffer": "78-85% BREATHING ROOM",
        "lid": "85-100% OPEN BUTTON AND LID",
        "foot_l": "LEFT: SAFE-ZONE RULER, NOT AN UPLOAD",
        "foot_r": "RIGHT: REDRAWN POPUP, NOT A SCREENSHOT",
        "nick": "Preview",
        "open": "OPEN",
    }


def blueprint(cover: Image.Image, spec: Spec | None = None) -> Image.Image:
    spec = spec or load_spec()
    w, h = spec.width, spec.height
    card_h = spec.sheet_card_height
    base = Image.new("RGBA", (w, card_h), (24, 24, 28, 255))
    base.paste(cover.convert("RGBA"), (0, 0))
    overlay = Image.new("RGBA", (w, card_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font, cjk = load_font(26, "预览")
    small, _ = load_font(22, "预览" if cjk else "A")
    text = _labels(spec, cjk)

    y_crop = pixel(h, 0.20)
    y_ui = pixel(h, 0.43)
    y_safe_top = pixel(h, 0.45)
    y_anchor = pixel(h, spec.anchor_y)
    y_safe_bot = pixel(h, 0.78)
    y_lid = pixel(h, 0.85)
    x_l = pixel(w, spec.safe_left)
    x_r = pixel(w, spec.safe_right)
    cx = w // 2

    draw.rectangle([(0, 0), (w, y_crop)], fill=(180, 30, 30, 125))
    draw.rectangle([(0, y_crop), (w, y_ui)], fill=(235, 110, 20, 95))
    draw.rectangle([(0, y_ui), (x_l, y_lid)], fill=(0, 0, 0, 75))
    draw.rectangle([(x_r, y_ui), (w, y_lid)], fill=(0, 0, 0, 75))
    draw.rectangle([(0, y_lid), (w, h)], fill=(180, 30, 30, 125))
    draw.rectangle([(x_l, y_safe_top), (x_r, y_safe_bot)], outline=(50, 235, 120, 240), width=4)
    _dashed(draw, (0, y_crop), (w, y_crop), (255, 100, 100, 220))
    _dashed(draw, (0, y_ui), (w, y_ui), (255, 180, 60, 220))
    _dashed(draw, (0, y_lid), (w, y_lid), (255, 100, 100, 220))
    _dashed(draw, (x_l, y_anchor), (x_r, y_anchor), (50, 235, 120, 160))
    draw.line([(cx - 26, y_anchor), (cx + 26, y_anchor)], fill=(255, 240, 80, 255), width=3)
    draw.line([(cx, y_anchor - 26), (cx, y_anchor + 26)], fill=(255, 240, 80, 255), width=3)

    _center_text(draw, cx, y_crop // 2, text["crop"], font, (255, 220, 220, 245))
    _center_text(draw, cx, (y_crop + y_ui) // 2, text["ui"], font, (255, 240, 200, 245))
    _center_text(draw, cx, y_safe_top + 28, text["safe"], small, (130, 255, 175, 245))
    draw.text((cx + 18, y_anchor - 32), text["anchor"], font=small, fill=(255, 245, 120, 245))
    _center_text(draw, cx, (y_safe_bot + y_lid) // 2, text["buffer"], small, (230, 230, 230, 210))
    _center_text(draw, cx, (y_lid + h) // 2, text["lid"], font, (255, 220, 220, 245))
    _center_text(draw, cx, (h + card_h) // 2, text["foot_l"], font, (190, 195, 205, 255))
    return Image.alpha_composite(base, overlay).convert("RGB")


def popup(cover: Image.Image, greeting: str | None = None, spec: Spec | None = None) -> Image.Image:
    spec = spec or load_spec()
    w, h = spec.width, spec.height
    card_h = spec.sheet_card_height
    card = Image.new("RGBA", (w, card_h), _hex(spec.lid_color) + (255,))

    mask = Image.new("L", (w, card_h), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rectangle([(0, 0), (w, 840)], fill=255)
    cx = w // 2
    mdraw.ellipse([(cx - 900, 840 - 400), (cx + 900, 840 + 400)], fill=255)

    layer = Image.new("RGBA", (w, card_h), (0, 0, 0, 0))
    layer.paste(cover.convert("RGBA"), (0, 0))
    card.paste(layer, (0, 0), mask)

    overlay = Image.new("RGBA", (w, card_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    probe, cjk = load_font(44, greeting or spec.default_greeting)
    text = _labels(spec, cjk)
    greet_font, _ = load_font(56, spec.default_greeting if cjk else "A")
    open_font, _ = load_font(72 if cjk else 48, text["open"])
    hint_font, _ = load_font(24, text["foot_r"])
    cream = _hex(spec.greeting_color) + (255,)

    nick = text["nick"]
    y_nick = int(h * spec.nickname_y)
    box = draw.textbbox((0, 0), nick, font=probe)
    tw = box[2] - box[0]
    avatar = 54
    start = int(cx - (avatar + 16 + tw) / 2)
    draw.rounded_rectangle(
        [(start, y_nick - avatar // 2), (start + avatar, y_nick + avatar // 2)],
        radius=10,
        fill=(7, 193, 96, 255),
    )
    draw.text((start + avatar + 16, y_nick - (box[3] - box[1]) / 2 - box[1]), nick, font=probe, fill=cream)

    greet = (greeting or spec.default_greeting) if cjk else "Best wishes"
    _center_text(draw, cx, int(h * spec.greeting_y), greet, greet_font, cream)

    btn_cy = spec.button_center_y
    btn_r = spec.button_radius
    gold = _hex(spec.button_gold)
    draw.ellipse(
        [(cx - btn_r - 4, btn_cy - btn_r + 6), (cx + btn_r + 4, btn_cy + btn_r + 12)],
        fill=(80, 15, 10, 85),
    )
    draw.ellipse(
        [(cx - btn_r, btn_cy - btn_r), (cx + btn_r, btn_cy + btn_r)],
        fill=gold + (255,),
        outline=(210, 178, 118, 255),
        width=4,
    )
    _center_text(draw, cx, btn_cy - 4, text["open"], open_font, (58, 48, 36, 255))
    _center_text(draw, cx, card_h - 46, text["foot_r"], hint_font, (255, 225, 215, 220))
    return Image.alpha_composite(card, overlay).convert("RGB")


def proof_sheet(cover: Image.Image, greeting: str | None = None, spec: Spec | None = None) -> Image.Image:
    spec = spec or load_spec()
    left = blueprint(cover, spec)
    right = popup(cover, greeting, spec)
    pad = spec.sheet_pad
    card_h = spec.sheet_card_height
    sheet = Image.new("RGB", (spec.width * 2 + pad * 3, card_h + pad * 2), (18, 18, 22))
    sheet.paste(left, (pad, pad))
    sheet.paste(right, (spec.width + pad * 2, pad))
    return sheet


def write_proof(image: Image.Image, dest: Path, greeting: str | None = None, spec: Spec | None = None) -> None:
    spec = spec or load_spec()
    sheet = proof_sheet(fit_rgb(image, spec), greeting, spec)
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, format="JPEG", quality=88, optimize=True)
