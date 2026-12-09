"""Erzeugt das Programmsymbol (Schallwelle -> Textzeilen) als PNG und ICO.

Aufruf:  python tools/make_icon.py src/transkriptor/assets
"""

import os
import sys

from PIL import Image, ImageDraw

S = 1024  # Arbeitsgroesse (wird fuer Kantenglaettung verkleinert)


def draw_icon() -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Verlauf
    grad = Image.new("RGBA", (S, S))
    top, bottom = (59, 91, 219), (112, 72, 232)
    gd = ImageDraw.Draw(grad)
    for y in range(S):
        t = y / (S - 1)
        gd.line([(0, y), (S, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([40, 40, S - 40, S - 40], radius=220, fill=255)
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)
    white = (255, 255, 255, 255)
    # Schallwelle links
    heights = [180, 380, 560, 300, 440]
    x, bar_w, gap = 160, 56, 34
    cy = S // 2
    for h in heights:
        d.rounded_rectangle([x, cy - h // 2, x + bar_w, cy + h // 2], radius=bar_w // 2, fill=white)
        x += bar_w + gap
    # Textzeilen rechts
    lx = 675
    for i, length in enumerate([200, 200, 130]):
        y = cy - 150 + i * 150
        d.rounded_rectangle([lx, y - 30, lx + length, y + 30], radius=30, fill=white)
    return img


def main(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    icon = draw_icon()
    png = icon.resize((256, 256), Image.LANCZOS)
    png.save(os.path.join(out_dir, "icon.png"))
    icon.resize((512, 512), Image.LANCZOS).save(os.path.join(out_dir, "icon-512.png"))
    sizes = [(16, 16), (20, 20), (24, 24), (32, 32), (40, 40), (48, 48), (64, 64), (128, 128), (256, 256)]
    icon.resize((256, 256), Image.LANCZOS).save(os.path.join(out_dir, "icon.ico"), sizes=sizes)
    print("ok", out_dir)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src/transkriptor/assets")
