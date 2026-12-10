"""Bringt Bildschirmfotos einer Gruppe auf exakt gleiche Maße (für GitHub-READMEs).

Kürzere Bilder werden unten mit ihrer eigenen Hintergrundfarbe (Pixel unten links)
aufgefüllt, längere oben links beginnend zugeschnitten.
Aufruf:  python tools/equalize_images.py <breite> <hoehe> bild1.png bild2.png ...
"""

import sys

from PIL import Image


def equalize(width: int, height: int, paths):
    for path in paths:
        im = Image.open(path).convert("RGB")
        bg = im.getpixel((2, im.height - 2))
        canvas = Image.new("RGB", (width, height), bg)
        canvas.paste(im.crop((0, 0, min(width, im.width), min(height, im.height))), (0, 0))
        canvas.save(path)


if __name__ == "__main__":
    equalize(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3:])
