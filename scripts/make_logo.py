"""Generate the STYLA skill logo (512x512 PNG).

Usage: python scripts/make_logo.py
Writes dist/styla-logo.png
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIZE = 512
CREAM = (246, 241, 231)
INK = (26, 26, 26)

OUT = Path(__file__).resolve().parents[1] / "dist" / "styla-logo.png"

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\georgiab.ttf",
    r"C:\Windows\Fonts\georgia.ttf",
    r"C:\Windows\Fonts\timesbd.ttf",
    r"C:\Windows\Fonts\seguisb.ttf",
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    raise SystemExit("No suitable font found")


def draw_tracked_text(draw, text, font, y, tracking, fill):
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = (SIZE - total) / 2
    for char, width in zip(text, widths):
        draw.text((x, y), char, font=font, fill=fill)
        x += width + tracking


def sparkle(draw, center, outer, inner, fill):
    cx, cy = center
    points = []
    for i in range(8):
        angle = math.radians(i * 45 - 90)
        radius = outer if i % 2 == 0 else inner
        points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    draw.polygon(points, fill=fill)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (SIZE, SIZE), CREAM)
    draw = ImageDraw.Draw(img)

    font = load_font(78)
    draw_tracked_text(draw, "STYLA", font, y=150, tracking=14, fill=INK)

    # Hanger: hook, neck, shoulders and bar.
    width = 4
    hook_radius = 16
    hook_center = (256, 312)
    draw.arc(
        (
            hook_center[0] - hook_radius,
            hook_center[1] - hook_radius,
            hook_center[0] + hook_radius,
            hook_center[1] + hook_radius,
        ),
        start=180,
        end=345,
        fill=INK,
        width=width,
    )
    angle = math.radians(345)
    hook_end = (
        hook_center[0] + hook_radius * math.cos(angle),
        hook_center[1] + hook_radius * math.sin(angle),
    )
    apex = (256, 356)
    left, right = (132, 414), (380, 414)

    draw.line([hook_end, apex], fill=INK, width=width)
    draw.line([left, apex, right], fill=INK, width=width, joint="curve")
    draw.line([left, right], fill=INK, width=width)

    sparkle(draw, center=(314, 288), outer=14, inner=4, fill=INK)

    img.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
