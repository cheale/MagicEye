"""Estimate depth from a photo and render a wall-eyed autostereogram."""
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import pipeline


def estimate_depth(photo):
    estimator = pipeline(
        "depth-estimation",
        model="depth-anything/Depth-Anything-V2-Small-hf",
        device=0 if torch.cuda.is_available() else -1,
    )
    depth = np.asarray(estimator(photo)["depth"], dtype=np.float32)
    return (depth - depth.min()) / (depth.max() - depth.min())  # 1 = near


def gaussian_blur(image, sigma):
    radius = int(3 * sigma)
    offsets = np.arange(-radius, radius + 1)
    kernel = np.exp(-offsets**2 / (2 * sigma**2))
    kernel /= kernel.sum()
    padded = np.pad(image, radius, mode="edge")
    rows = np.apply_along_axis(np.convolve, 1, padded, kernel, mode="valid")
    return np.apply_along_axis(np.convolve, 0, rows, kernel, mode="valid")


def random_dot_pattern(width, height, rng):
    noise = rng.random((height, width, 3))
    return (noise * 255).astype(np.uint8)


def autostereogram(depth, pattern, depth_scale, oversample=16):
    """Renders at `oversample`x width so shifts aren't rounded to whole output pixels."""
    height, width = depth.shape
    wide_depth = np.repeat(depth, oversample, axis=1)
    wide_pattern = np.repeat(pattern, oversample, axis=1)
    pattern_width = wide_pattern.shape[1]
    separation = np.rint(pattern_width * (1 - depth_scale * wide_depth)).astype(int)
    rows = np.arange(height)
    out = np.zeros((height, width * oversample, 3), dtype=np.uint8)
    for x in range(width * oversample):
        sep = separation[:, x]
        source = np.maximum(x - sep, 0)
        copied = out[rows, source]
        tiled = wide_pattern[rows % wide_pattern.shape[0], x % pattern_width]
        out[:, x] = np.where((x < sep)[:, None], tiled, copied)
    return np.asarray(Image.fromarray(out).resize((width, height), Image.LANCZOS))


def main(photo_path, out_dir, width=1200):
    photo = Image.open(photo_path).convert("RGB")
    depth = estimate_depth(photo)
    height = round(width * photo.height / photo.width)
    depth_image = Image.fromarray(depth, mode="F").resize((width, height), Image.BICUBIC)
    smooth_depth = np.clip(gaussian_blur(np.asarray(depth_image), sigma=2), 0, 1)
    out_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray((smooth_depth * 255).astype(np.uint8)).save(out_dir / "depth.png")
    rng = np.random.default_rng(7)
    pattern = random_dot_pattern(width // 9, height, rng)
    image = autostereogram(smooth_depth, pattern, depth_scale=0.3)
    Image.fromarray(image).save(out_dir / "magiceye.png")
    print("wrote", out_dir)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
