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


def wave_pattern(width, height, rng, palette, line_width, density, max_tilt):
    """Overlapping sine-wave lines; `max_tilt` is the largest angle in degrees from vertical."""
    canvas = Image.new("RGB", (width * 3, height), palette[0])
    draw = ImageDraw.Draw(canvas)
    line_count = int(density * width * height / (line_width * height))
    for _ in range(line_count):
        points = wave_points(rng, width, height, line_width, max_tilt)
        color = palette[rng.integers(len(palette))]
        for shift in (0, width, 2 * width):
            shifted = [(x + shift, y) for x, y in points]
            draw.line(shifted, fill=color, width=max(1, round(line_width)), joint="curve")
    return np.asarray(canvas.crop((width, 0, width * 2, height)))


def wave_points(rng, width, height, line_width, max_tilt):
    angle = np.radians(90 + rng.uniform(-max_tilt, max_tilt))
    direction = np.array([np.cos(angle), np.sin(angle)])
    across = np.array([-direction[1], direction[0]])
    length = rng.uniform(0.2, 0.6) * height
    amplitude = line_width * rng.uniform(1, 4)
    wavelength = line_width * rng.uniform(6, 16)
    phase = rng.uniform(0, 2 * np.pi)
    start = np.array([rng.random() * width, rng.random() * height]) - direction * length / 2
    steps = np.linspace(0, length, max(2, int(length / 2)))
    offsets = amplitude * np.sin(2 * np.pi * steps / wavelength + phase)
    return [tuple(start + direction * t + across * o) for t, o in zip(steps, offsets)]
