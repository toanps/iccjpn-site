#!/usr/bin/env python3
"""Generate the OG image (1200x630) from the current brand marks.

Composed from images/logo-mark-white.svg + logo-white.svg so a brand change
propagates here instead of drifting in a hand-written HTML block.
"""
import io
import pathlib

import cairosvg
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"
OUT = IMAGES / "og-image.jpg"

NAVY = (0x0B, 0x2A, 0x66)
W, H = 1200, 630


def load(svg_path: pathlib.Path, width: int, color: str) -> Image.Image:
    s = svg_path.read_text().replace('currentColor', color)
    tmp = pathlib.Path('/tmp/_og_part.svg')
    tmp.write_text(s)
    data = cairosvg.svg2png(url=str(tmp), output_width=width)
    tmp.unlink(missing_ok=True)
    return Image.open(io.BytesIO(data)).convert('RGBA')


def main() -> None:
    canvas = Image.new('RGBA', (W, H), NAVY + (255,))
    draw = ImageDraw.Draw(canvas)

    # soft lighter glow, mirroring the card's back face
    cx, cy = W - 180, -140
    for i in range(420, 0, -2):
        t = 1 - i / 420
        a = int(26 * t * t)
        draw.ellipse((cx - i, cy - i, cx + i, cy + i),
                     fill=(NAVY[0] + a // 4, NAVY[1] + a // 2, NAVY[2] + a // 2, 255))

    mark = load(IMAGES / "logo-mark-white.svg", 300, "#FFFFFF")
    lockup = load(IMAGES / "logo-white.svg", 660, "#FFFFFF")

    canvas.alpha_composite(mark, (84, 80))
    canvas.alpha_composite(lockup, (84, 400))

    canvas.convert("RGB").save(OUT, quality=92, optimize=True)
    px = Image.open(OUT)
    print(f"Generated: {OUT}  {px.size[0]}x{px.size[1]}")


if __name__ == "__main__":
    main()
