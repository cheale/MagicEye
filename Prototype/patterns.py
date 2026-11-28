"""Base patterns that the autostereogram repeats and shifts by depth."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw

PALETTES_PATH = Path(__file__).with_name("palettes.json")


def load_palettes():
    """Reads palettes.json: named lists of two or more colors, such as "#0077b6"."""
    palettes = json.loads(PALETTES_PATH.read_text())
    for name, colors in palettes.items():
        if len(colors) < 2:
            raise ValueError(f"Palette '{name}' needs at least 2 colors.")
        for color in colors:
            ImageColor.getrgb(color)
    return palettes


def noise_pattern(width, height, rng):
    return (rng.random((height, width, 3)) * 255).astype(np.uint8)


def blob_pattern(width, height, rng, palette, blob_size, density):
    """Overlapping colored circles of mixed sizes; wraps horizontally so repeated strips have no seam."""
    canvas = Image.new("RGB", (width * 3, height), palette[0])
    draw = ImageDraw.Draw(canvas)
    blob_count = int(density * width * height / blob_size**2)
    for _ in range(blob_count):
        x, y = rng.random() * width, rng.random() * height
        radius = blob_size * rng.uniform(0.3, 1.0)
        color = palette[rng.integers(len(palette))]
        for copy_x in (x, x + width, x + 2 * width):
            draw.ellipse((copy_x - radius, y - radius, copy_x + radius, y + radius), fill=color)
    return np.asarray(canvas.crop((width, 0, width * 2, height)))
