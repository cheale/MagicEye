"""Estimate depth from a photo and render a wall-eyed autostereogram."""
import argparse
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import pipeline

from patterns import blob_pattern, load_palettes, noise_pattern


def estimate_depth(photo):
    estimator = pipeline(
        "depth-estimation",
        model="depth-anything/Depth-Anything-V2-Small-hf",
        device=0 if torch.cuda.is_available() else -1,
    )
    depth = np.asarray(estimator(photo)["depth"], dtype=np.float32)
    return (depth - depth.min()) / (depth.max() - depth.min())  # 1 = near


def prepare_depth(depth, width, height):
    depth_image = Image.fromarray(depth, mode="F").resize((width, height), Image.BICUBIC)
    return np.clip(gaussian_blur(np.asarray(depth_image), sigma=2), 0, 1)


def gaussian_blur(image, sigma):
    radius = int(3 * sigma)
    offsets = np.arange(-radius, radius + 1)
    kernel = np.exp(-offsets**2 / (2 * sigma**2))
    kernel /= kernel.sum()
    padded = np.pad(image, radius, mode="edge")
    rows = np.apply_along_axis(np.convolve, 1, padded, kernel, mode="valid")
    return np.apply_along_axis(np.convolve, 0, rows, kernel, mode="valid")


BLOB_SIZE_RANGE = (4, 10)
DENSITY_RANGE = (1, 3)


def make_pattern(args, seed, width, height):
    """Returns the pattern and a description of its settings; unset blob settings are picked from the seed."""
    rng = np.random.default_rng(seed)
    if args.pattern == "noise":
        return noise_pattern(width, height, rng), f"noise, seed {seed}"
    blob_size = args.blob_size or round(rng.uniform(*BLOB_SIZE_RANGE), 1)
    density = args.density or round(rng.uniform(*DENSITY_RANGE), 1)
    pattern = blob_pattern(
        width,
        height,
        rng,
        load_palettes()[args.palette],
        blob_size,
        density,
    )
    return pattern, f"{args.palette}, blob size {blob_size}, density {density}, seed {seed}"


def autostereogram(depth, pattern, depth_strength, oversample=16):
    """Renders at `oversample`x width so shifts aren't rounded to whole output pixels."""
    if not 0 < depth_strength < 1:
        raise ValueError("depth_strength must be between 0 and 1.")
    height, width = depth.shape
    wide_depth = np.repeat(depth, oversample, axis=1)
    wide_pattern = np.repeat(pattern, oversample, axis=1)
    pattern_width = wide_pattern.shape[1]
    separation = np.rint(pattern_width * (1 - depth_strength * wide_depth)).astype(int)
    rows = np.arange(height)
    out = np.zeros((height, width * oversample, 3), dtype=np.uint8)
    for x in range(width * oversample):
        sep = separation[:, x]
        source = np.maximum(x - sep, 0)
        copied = out[rows, source]
        tiled = wide_pattern[rows % wide_pattern.shape[0], x % pattern_width]
        out[:, x] = np.where((x < sep)[:, None], tiled, copied)
    return np.asarray(Image.fromarray(out).resize((width, height), Image.LANCZOS))


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--width", type=int, default=1200)
    parser.add_argument("--pattern", choices=["noise", "blobs"], default="blobs")
    parser.add_argument("--palette", default="ocean", help="a name from palettes.json")
    parser.add_argument("--blob-size", type=float, help="largest blob radius in pixels; random 4-10 if unset")
    parser.add_argument(
        "--density",
        type=float,
        help="blobs per blob-sized area; higher packs them tighter; random 1-3 if unset",
    )
    parser.add_argument("--seed", type=int, help="random if unset; each extra image adds 1")
    parser.add_argument("--count", type=int, default=1, help="how many images to make from one depth map")
    parser.add_argument(
        "--depth-strength",
        type=float,
        default=0.45,
        help="nearest point's shift as a fraction of the pattern width; higher pops more but is harder to view",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    photo = Image.open(args.photo).convert("RGB")
    height = round(args.width * photo.height / photo.width)
    depth = prepare_depth(estimate_depth(photo), args.width, height)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray((depth * 255).astype(np.uint8)).save(args.out_dir / "depth.png")
    first_seed = args.seed if args.seed is not None else int(np.random.default_rng().integers(100000))
    for seed in range(first_seed, first_seed + args.count):
        pattern, settings = make_pattern(args, seed, args.width // 9, height)
        image = autostereogram(depth, pattern, args.depth_strength)
        Image.fromarray(image).save(args.out_dir / f"magiceye-{seed}.png")
        print(f"wrote magiceye-{seed}.png: {settings}")


if __name__ == "__main__":
    main()
