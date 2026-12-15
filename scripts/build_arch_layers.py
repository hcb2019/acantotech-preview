#!/usr/bin/env python3
"""
Synthesizes Batch C architectural z-near frames and the solid vertical wipe-column
spine at 2560x1440 RGBA WebP by sampling real photographic textures from s1-scene
and s5-scene so lighting, stone grain, and brass trim match seamlessly.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from process_layers import bleed_rgb_into_transparent

ROOT = Path(__file__).resolve().parent.parent
LAYERS_DIR = ROOT / "assets" / "layers"
W, H = 2560, 1440


def load_rgb(name: str) -> np.ndarray:
    with Image.open(LAYERS_DIR / name) as im:
        return np.array(im.convert("RGB"), dtype=np.float32)


def save_rgba_webp(rgba: np.ndarray, out_name: str) -> None:
    out_path = LAYERS_DIR / out_name
    rgba_bled = bleed_rgb_into_transparent(rgba, passes=12)
    Image.fromarray(rgba_bled, mode="RGBA").save(
        out_path, "WEBP", quality=90, alpha_quality=100, method=6
    )
    nz = rgba_bled[:, :, 3] > 16
    ys, xs = np.where(nz)
    x0 = xs.min() / W * 100.0
    x1 = xs.max() / W * 100.0
    print(f"{out_name} -> opaque_pct={np.mean(nz)*100:.1f}% | bbox_x={x0:.1f}..{x1:.1f}%")


def apply_dof_blur_masked(rgba: np.ndarray, radius: float) -> np.ndarray:
    im = Image.fromarray(rgba, mode="RGBA")
    blurred = im.filter(ImageFilter.GaussianBlur(radius=radius))
    return np.array(blurred, dtype=np.uint8)


def build_near_left(s1: np.ndarray) -> None:
    edge_x = int(round(W * 0.19))  # 486px
    canvas = np.zeros((H, W, 4), dtype=np.uint8)

    col = s1[:, :edge_x, :].copy() * 0.78
    # Subtle depth shading toward inner edge + 3px brushed brass trim
    x_idx = np.linspace(0.0, 1.0, edge_x, dtype=np.float32)[None, :, None]
    shade = 1.0 - 0.25 * (x_idx ** 2)
    col *= shade

    trim_start = edge_x - 28
    trim_end = edge_x - 24
    col[:, trim_start:trim_end, 0] = 201.0
    col[:, trim_start:trim_end, 1] = 167.0
    col[:, trim_start:trim_end, 2] = 94.0

    alpha = np.full((H, edge_x), 255.0, dtype=np.float32)
    alpha[:, edge_x - 8 :] = np.linspace(255.0, 0.0, 8, dtype=np.float32)[None, :]

    canvas[:, :edge_x, :3] = np.clip(np.round(col), 0, 255).astype(np.uint8)
    canvas[:, :edge_x, 3] = np.clip(np.round(alpha), 0, 255).astype(np.uint8)
    canvas = apply_dof_blur_masked(canvas, radius=4.2)
    # Keep outer left edge completely solid for overscan safety
    canvas[:, :40, 3] = 255
    save_rgba_webp(canvas, "near-left.webp")


def build_near_right(s1: np.ndarray) -> None:
    start_x = int(round(W * 0.81))  # 2074px
    width = W - start_x
    canvas = np.zeros((H, W, 4), dtype=np.uint8)

    col = s1[:, start_x:, :].copy() * 0.78
    x_idx = np.linspace(1.0, 0.0, width, dtype=np.float32)[None, :, None]
    shade = 1.0 - 0.25 * (x_idx ** 2)
    col *= shade

    trim_start = 24
    trim_end = 28
    col[:, trim_start:trim_end, 0] = 201.0
    col[:, trim_start:trim_end, 1] = 167.0
    col[:, trim_start:trim_end, 2] = 94.0

    alpha = np.full((H, width), 255.0, dtype=np.float32)
    alpha[:, :8] = np.linspace(0.0, 255.0, 8, dtype=np.float32)[None, :]

    canvas[:, start_x:, :3] = np.clip(np.round(col), 0, 255).astype(np.uint8)
    canvas[:, start_x:, 3] = np.clip(np.round(alpha), 0, 255).astype(np.uint8)
    canvas = apply_dof_blur_masked(canvas, radius=4.2)
    canvas[:, W - 40 :, 3] = 255
    save_rgba_webp(canvas, "near-right.webp")


def build_near_aperture(s5: np.ndarray) -> None:
    left_w = int(round(W * 0.145))  # 371px
    right_x = W - left_w
    canvas = np.zeros((H, W, 4), dtype=np.uint8)

    # Left pillar
    l_col = s5[:, :left_w, :].copy() * 0.80
    l_col[:, left_w - 14 : left_w - 11, :] = np.array([201.0, 167.0, 94.0])
    l_col[:, left_w - 6 :, :] *= 0.65
    l_alpha = np.full((H, left_w), 255.0, dtype=np.float32)
    l_alpha[:, left_w - 4 :] = np.linspace(255.0, 0.0, 4, dtype=np.float32)[None, :]
    canvas[:, :left_w, :3] = np.clip(np.round(l_col), 0, 255).astype(np.uint8)
    canvas[:, :left_w, 3] = np.clip(np.round(l_alpha), 0, 255).astype(np.uint8)

    # Right pillar
    r_col = s5[:, right_x:, :].copy() * 0.80
    r_col[:, 11:14, :] = np.array([201.0, 167.0, 94.0])
    r_col[:, :6, :] *= 0.65
    r_alpha = np.full((H, left_w), 255.0, dtype=np.float32)
    r_alpha[:, :4] = np.linspace(0.0, 255.0, 4, dtype=np.float32)[None, :]
    canvas[:, right_x:, :3] = np.clip(np.round(r_col), 0, 255).astype(np.uint8)
    canvas[:, right_x:, 3] = np.clip(np.round(r_alpha), 0, 255).astype(np.uint8)

    save_rgba_webp(canvas, "near-aperture.webp")


def build_wipe_column(s1: np.ndarray) -> None:
    x0 = int(round(W * 0.33))  # 845px
    x1 = int(round(W * 0.67))  # 1715px
    col_w = x1 - x0  # 870px
    canvas = np.zeros((H, W, 4), dtype=np.uint8)

    # Sample vertical fluted stone strip (upper wall only, avoiding floor) and mirror seamlessly
    wall_crop = s1[60:1140, 140 : 140 + 435, :].copy()
    wall_full = np.array(
        Image.fromarray(np.clip(wall_crop, 0, 255).astype(np.uint8)).resize(
            (435, H), Image.Resampling.LANCZOS
        ),
        dtype=np.float32,
    )
    tiled = np.concatenate([wall_full, wall_full[:, ::-1, :]], axis=1)[:, :col_w, :]
    # Subtle architectural directional monolith shading + subtle vertical ribs
    u = np.linspace(-1.0, 1.0, col_w, dtype=np.float32)[None, :, None]
    monolith_shade = 0.72 + 0.28 * np.cos(u * np.pi * 0.45)
    flute = 1.0 + 0.08 * np.sin(u * np.pi * 16.0)
    col = tiled * monolith_shade * flute

    # Crisp dark bevel edges and subtle brushed-brass architectural inlay
    col[:, :8, :] *= 0.45
    col[:, -8:, :] *= 0.45
    brass_x = col_w - 46
    col[:, brass_x : brass_x + 6, 0] = 201.0
    col[:, brass_x : brass_x + 6, 1] = 167.0
    col[:, brass_x : brass_x + 6, 2] = 94.0

    alpha = np.full((H, col_w), 255.0, dtype=np.float32)
    alpha[:, :3] = np.linspace(0.0, 255.0, 3, dtype=np.float32)[None, :]
    alpha[:, -3:] = np.linspace(255.0, 0.0, 3, dtype=np.float32)[None, :]

    canvas[:, x0:x1, :3] = np.clip(np.round(col), 0, 255).astype(np.uint8)
    canvas[:, x0:x1, 3] = np.clip(np.round(alpha), 0, 255).astype(np.uint8)
    save_rgba_webp(canvas, "wipe-column.webp")


def main() -> None:
    s1 = load_rgb("s1-scene.webp")
    s5 = load_rgb("s5-scene.webp")
    build_near_left(s1)
    build_near_right(s1)
    build_near_aperture(s5)
    build_wipe_column(s1)


if __name__ == "__main__":
    main()
