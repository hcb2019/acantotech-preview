#!/usr/bin/env python3
"""
Extracts exact vertical, horizontal, and isolated emblem Acanto Tech logos
from the Brand Identity PDF (Pages 3, 4, and 7) at ultra-high DPI with clean
unpremultiplied transparency for dark-luxury backgrounds.
"""

from __future__ import annotations

from collections import deque
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np
from PIL import Image

PDF_PATH = Path(
    r"C:\Users\hernando\.gemini\antigravity\brain\e90d038b-5b83-4e8a-87c5-8e38cc6a06ce\.user_uploaded\media_1797345242670_f0b729dd.pdf"
)
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "brand"


def render_page_rgb(doc: fitz.Document, page_index: int, scale: float = 5.0) -> np.ndarray:
    page = doc[page_index]
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)


def find_top_left_black_plate(rgb: np.ndarray) -> tuple[int, int, int, int]:
    """Finds the bounding box (y0, x0, y1, x1) of the top-left pure black logo plate."""
    h, w, _ = rgb.shape
    # Black plates on Pages 3 & 4 begin below the subtitle (~35% height)
    y_start = int(h * 0.35)
    y_end = int(h * 0.72)
    x_end = int(w * 0.55)

    sub = rgb[y_start:y_end, :x_end]
    is_black = (sub[:, :, 0] < 12) & (sub[:, :, 1] < 12) & (sub[:, :, 2] < 12)

    # Find largest contiguous black row band (the pure black plate)
    row_counts = is_black.sum(axis=1)
    row_mask = row_counts > x_end * 0.22
    best_s, best_e, cur_s = 0, 0, None
    for idx, ok in enumerate(row_mask):
        if ok and cur_s is None:
            cur_s = idx
        elif not ok and cur_s is not None:
            if idx - cur_s > best_e - best_s:
                best_s, best_e = cur_s, idx
            cur_s = None
    if cur_s is not None and len(row_mask) - cur_s > best_e - best_s:
        best_s, best_e = cur_s, len(row_mask)

    band = is_black[best_s:best_e, :]
    col_counts = band.sum(axis=0)
    valid_cols = np.where(col_counts > (best_e - best_s) * 0.5)[0]

    y0 = y_start + best_s + 20
    y1 = y_start + best_e - 20
    x0 = int(valid_cols.min()) + 20
    x1 = int(valid_cols.max()) - 20
    return y0, x0, y1, x1


def black_to_alpha_rgba(plate: np.ndarray, pad_pct: float = 0.02) -> Image.Image:
    """Converts pure black plate background to crisp RGBA with unpremultiplied edge recovery."""
    f = plate.astype(np.float32)
    max_c = f.max(axis=2)

    # Pure black is <= 10; antialiased gold/ivory transitions cleanly across 10..48
    alpha = np.clip((max_c - 10.0) / 38.0, 0.0, 1.0)

    # Unpremultiply RGB on antialiased border pixels so dark background doesn't muddy gold/ivory
    safe_a = np.maximum(alpha, 0.08)[:, :, None]
    unpre = np.where(alpha[:, :, None] > 0.02, np.clip(f / safe_a, 0.0, 255.0), f)

    alpha_u8 = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
    alpha_u8[alpha_u8 < 6] = 0

    rgba = np.dstack([np.clip(np.round(unpre), 0, 255).astype(np.uint8), alpha_u8])

    # Tight bounding box around opaque pixels + breathing margin
    ys, xs = np.where(rgba[:, :, 3] > 10)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    crop = rgba[y0:y1, x0:x1]

    ch, cw = crop.shape[:2]
    pad = max(8, int(round(max(ch, cw) * pad_pct)))
    padded = np.zeros((ch + pad * 2, cw + pad * 2, 4), dtype=np.uint8)
    padded[pad : pad + ch, pad : pad + cw] = crop
    return Image.fromarray(padded, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(PDF_PATH)

    # Page 3 (index 2): Versão principal vertical (black plate top-left)
    p3 = render_page_rgb(doc, 2, scale=5.0)
    y0, x0, y1, x1 = find_top_left_black_plate(p3)
    vert_img = black_to_alpha_rgba(p3[y0:y1, x0:x1])
    vert_img.save(OUT_DIR / "logo-vertical.png", "PNG")
    vert_img.save(OUT_DIR / "logo-vertical.webp", "WEBP", quality=95, alpha_quality=100, method=6)
    print(f"logo-vertical -> {vert_img.size}")

    # Page 4 (index 3): Versão horizontal (black plate top-left)
    p4 = render_page_rgb(doc, 3, scale=5.0)
    y0, x0, y1, x1 = find_top_left_black_plate(p4)
    horiz_img = black_to_alpha_rgba(p4[y0:y1, x0:x1])
    horiz_img.save(OUT_DIR / "logo-horizontal.png", "PNG")
    horiz_img.save(OUT_DIR / "logo-horizontal.webp", "WEBP", quality=95, alpha_quality=100, method=6)
    print(f"logo-horizontal -> {horiz_img.size}")

    # Page 7 (index 6): Logo isolada (top-left gold-on-black square)
    p7 = render_page_rgb(doc, 6, scale=5.0)
    h7, w7, _ = p7.shape
    sub7 = p7[int(h7 * 0.30) : int(h7 * 0.65), : int(w7 * 0.36)]
    is_black7 = (sub7[:, :, 0] < 16) & (sub7[:, :, 1] < 16) & (sub7[:, :, 2] < 16)
    ys7 = np.where(is_black7.sum(axis=1) > 80)[0]
    xs7 = np.where(is_black7.sum(axis=0) > 80)[0]
    emb_plate = sub7[int(ys7.min()) + 8 : int(ys7.max()) - 8, int(xs7.min()) + 8 : int(xs7.max()) - 8]
    emb_img = black_to_alpha_rgba(emb_plate)
    emb_img.save(OUT_DIR / "emblem-gold.webp", "WEBP", quality=95, alpha_quality=100, method=6)
    print(f"emblem-gold -> {emb_img.size}")


if __name__ == "__main__":
    main()
