#!/usr/bin/env python3
"""Compose the original Android launcher icons for the W2IN packages.

The upstream adaptive icon is a solid background (#00E5FF, from the apps'
colors.xml) plus a 108dp foreground bitmap. The W2IN package icon is a
256x256 square, so the foreground is scaled to the full adaptive canvas.
No redesign or regeneration is performed.

Run from the repository root:
    python verification/icons/make_icons.py
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
UPSTREAM = ROOT / "verification" / "icons" / "upstream"
OUTPUT = ROOT / "verification" / "icons" / "icon-comparison.png"
SIZE = 256
BACKGROUND = (0, 229, 255)

APPS = (
    ("VN", UPSTREAM / "vn", ROOT / "packages" / "vn" / "assets" / "icon.png"),
    ("FX", UPSTREAM / "fx", ROOT / "packages" / "fx" / "assets" / "icon.png"),
)


def compose(source: Path) -> Image.Image:
    foreground = Image.open(source / "ic_launcher_foreground.png").convert("RGBA")
    background = Image.new("RGBA", foreground.size, BACKGROUND + (255,))
    composed = Image.alpha_composite(background, foreground)
    return composed.resize((SIZE, SIZE), Image.Resampling.LANCZOS).convert("RGB")


def legacy(source: Path) -> Image.Image:
    return Image.open(source / "ic_launcher.png").convert("RGB").resize(
        (SIZE, SIZE), Image.Resampling.LANCZOS)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    rows = []
    for label, source, output in APPS:
        icon = compose(source)
        output.parent.mkdir(parents=True, exist_ok=True)
        icon.save(output, format="PNG", optimize=True)
        old = legacy(source)
        diff = ImageChops.difference(old, icon).point(lambda value: min(255, value * 3))
        rows.append((label, old, icon, diff))
        print(f"{label}: {output} {icon.width}x{icon.height} "
              f"{output.stat().st_size} bytes sha256={sha256(output)}")

    margin = 12
    header = 26
    caption = 18
    width = margin + 3 * (SIZE + margin)
    height = header + len(rows) * (caption + SIZE + margin)
    sheet = Image.new("RGB", (width, height), (32, 36, 42))
    draw = ImageDraw.Draw(sheet)
    for index, title in enumerate(("upstream legacy ic_launcher", "adaptive composition", "difference x3")):
        draw.text((margin + index * (SIZE + margin), 6), title, fill=(255, 255, 255))
    for row, (label, old, icon, diff) in enumerate(rows):
        top = header + row * (caption + SIZE + margin)
        draw.text((margin, top), label, fill=(255, 255, 255))
        top += caption
        for column, image in enumerate((old, icon, diff)):
            sheet.paste(image, (margin + column * (SIZE + margin), top))
    sheet.save(OUTPUT)
    print(f"comparison: {OUTPUT}")


if __name__ == "__main__":
    main()
