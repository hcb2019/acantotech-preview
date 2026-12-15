#!/usr/bin/env python3
"""
Processes 16:9 parallax base plates and #00FF00 chroma-key foreground cutouts
into crisp WebP assets with clean alpha edges and 8-neighbor RGB edge color bleed.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def fit_cover(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if abs(src_ratio - target_ratio) > 1e-3:
        if src_ratio > target_ratio:
            crop_w = int(round(src_h * target_ratio))
            left = (src_w - crop_w) // 2
            img = img.crop((left, 0, left + crop_w, src_h))
        else:
            crop_h = int(round(src_w / target_ratio))
            top = (src_h - crop_h) // 2
            img = img.crop((0, top, src_w, top + crop_h))

    if img.size != (target_w, target_h):
        img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    return img


def cmd_export_base(args: argparse.Namespace) -> None:
    src = Path(args.src)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as img:
        rgb = fit_cover(img.convert("RGB"), args.width, args.height)
        rgb.save(out, "WEBP", quality=88, method=6)
    print(f"export-base -> {out} ({args.width}x{args.height})")


def bleed_rgb_into_transparent(rgba: np.ndarray, passes: int = 12) -> np.ndarray:
    """Propagates RGB from opaque border pixels into transparent neighbors to avoid haloing."""
    rgb = rgba[:, :, :3].astype(np.float32)
    valid = rgba[:, :, 3] > 24

    shifts = [
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1),           (0, 1),
        (1, -1),  (1, 0),  (1, 1),
    ]

    for _ in range(passes):
        if np.all(valid):
            break
        acc = np.zeros_like(rgb)
        cnt = np.zeros(valid.shape, dtype=np.float32)
        h, w = valid.shape
        for dy, dx in shifts:
            y0_s = max(0, -dy)
            y1_s = min(h, h - dy)
            x0_s = max(0, -dx)
            x1_s = min(w, w - dx)

            y0_d = max(0, dy)
            y1_d = min(h, h + dy)
            x0_d = max(0, dx)
            x1_d = min(w, w + dx)

            mask_slice = valid[y0_s:y1_s, x0_s:x1_s]
            acc[y0_d:y1_d, x0_d:x1_d][mask_slice] += rgb[y0_s:y1_s, x0_s:x1_s][mask_slice]
            cnt[y0_d:y1_d, x0_d:x1_d][mask_slice] += 1.0

        fill = (~valid) & (cnt > 0)
        if not np.any(fill):
            break
        rgb[fill] = acc[fill] / cnt[fill][:, None]
        valid[fill] = True

    out = rgba.copy()
    out[:, :, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    return out


def cmd_clean_chroma(args: argparse.Namespace) -> None:
    src = Path(args.src)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src) as img:
        base = fit_cover(img.convert("RGBA"), args.width, args.height)
        if args.flip_x:
            base = base.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        arr = np.array(base, dtype=np.uint8)

    r = arr[:, :, 0].astype(np.float32)
    g = arr[:, :, 1].astype(np.float32)
    b = arr[:, :, 2].astype(np.float32)
    orig_a = arr[:, :, 3].astype(np.float32) / 255.0

    max_rb = np.maximum(r, b)
    g_excess = g - max_rb

    # Soft alpha ramp where bright green screen dominates
    key_mask = (g > 110.0) & (g_excess > 24.0)
    ramp = np.clip(1.0 - (g_excess - 24.0) / 56.0, 0.0, 1.0)
    alpha_f = np.where(key_mask, ramp, 1.0) * orig_a

    # Suppress residual green spill on translucent and edge pixels
    spill_mask = g_excess > 12.0
    g_cleaned = np.where(spill_mask, max_rb + (g_excess - 12.0) * 0.12, g)
    g_cleaned = np.where((alpha_f < 0.98) & (g_excess > 6.0), np.minimum(g_cleaned, max_rb), g_cleaned)

    # Remove tiny isolated semi-transparent speck noise in background
    alpha_u8 = np.clip(np.round(alpha_f * 255.0), 0, 255).astype(np.uint8)
    alpha_u8[alpha_u8 < 6] = 0

    rgba = np.stack(
        [
            np.clip(np.round(r), 0, 255).astype(np.uint8),
            np.clip(np.round(g_cleaned), 0, 255).astype(np.uint8),
            np.clip(np.round(b), 0, 255).astype(np.uint8),
            alpha_u8,
        ],
        axis=-1,
    )

    rgba = bleed_rgb_into_transparent(rgba, passes=12)

    out_img = Image.fromarray(rgba, mode="RGBA")
    out_img.save(out, "WEBP", quality=90, alpha_quality=100, method=6)

    nz = rgba[:, :, 3] > 16
    opaque_pct = float(np.mean(nz) * 100.0)
    ys, xs = np.where(nz)
    if len(xs) > 0:
        x0 = xs.min() / args.width * 100.0
        x1 = xs.max() / args.width * 100.0
        y0 = ys.min() / args.height * 100.0
        y1 = ys.max() / args.height * 100.0
        bbox_str = f"x={x0:.1f}..{x1:.1f}%, y={y0:.1f}..{y1:.1f}%"
    else:
        bbox_str = "EMPTY"

    print(f"clean-chroma -> {out} | opaque_pct={opaque_pct:.1f}% | bbox_pct: {bbox_str}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Acanto Tech 2.5D Layer Processor")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_base = sub.add_parser("export-base")
    p_base.add_argument("--src", required=True)
    p_base.add_argument("--out", required=True)
    p_base.add_argument("--width", type=int, default=2560)
    p_base.add_argument("--height", type=int, default=1440)

    p_chroma = sub.add_parser("clean-chroma")
    p_chroma.add_argument("--src", required=True)
    p_chroma.add_argument("--out", required=True)
    p_chroma.add_argument("--width", type=int, default=2560)
    p_chroma.add_argument("--height", type=int, default=1440)
    p_chroma.add_argument("--flip-x", action="store_true")

    args = parser.parse_args()
    if args.cmd == "export-base":
        cmd_export_base(args)
    elif args.cmd == "clean-chroma":
        cmd_clean_chroma(args)


if __name__ == "__main__":
    main()
