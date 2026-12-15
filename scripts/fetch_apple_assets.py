#!/usr/bin/env python3
"""
Downloads official Apple Brazil high-resolution (_large_2x) product and hardware
assembly images for the 5-Act dark scroll theater, and converts all 17 Vitrine
product images into dark-mode-ready transparent RGBA WebPs (preferring official
transparent cutouts and applying exterior flood-fill background removal on
white-studio Apple photos).
"""

from __future__ import annotations

import io
import json
import urllib.request
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
APPLE_DIR = ROOT / "assets" / "apple"
PRODUCTS_DIR = ROOT / "assets" / "products"
DATA_FILE = ROOT / "data" / "catalog.js"

APPLE_ASSETS: dict[str, str] = {
    # Act 1 & 2: iPhone 18 Pro real before/after + camera + chip + durability
    "iphone-hero-start.webp": "https://www.apple.com/v/iphone-18-pro/d/images/overview/media-hero/hero_startframe__ck15fj8f67hy_large_2x.jpg",
    "iphone-hero-end.webp": "https://www.apple.com/v/iphone-18-pro/d/images/overview/media-hero/hero_endframe__fbxsnz8txcia_large_2x.jpg",
    "iphone-colors-start.webp": "https://www.apple.com/v/iphone-18-pro/d/images/overview/highlights/colors_startframe__dswlwmy4piuu_large_2x.jpg",
    "iphone-colors-end.webp": "https://www.apple.com/v/iphone-18-pro/d/images/overview/highlights/colors_endframe__czfie0zmty4i_large_2x.jpg",
    "iphone-camera-start.webp": "https://www.apple.com/v/iphone-18-pro/d/images/overview/highlights/main_camera_startframe__dbtqkrydkxua_large_2x.jpg",
    "iphone-camera-end.webp": "https://www.apple.com/v/iphone-18-pro/d/images/overview/highlights/main_camera_endframe__fcjfhs06rdme_large_2x.jpg",
    "iphone-chip-end.webp": "https://www.apple.com/v/iphone-18-pro/d/images/overview/highlights/chip_endframe__lhkymtfv1uie_large_2x.jpg",
    "iphone-durability.webp": "https://www.apple.com/br/iphone-18-pro/images/overview/product-viewer/durability__gluy1en01nqm_large_2x.jpg",
    # Act 3: AirPods Max & AirPods Pro 3 acoustic assembly
    "airpods-max-midnight.webp": "https://www.apple.com/v/airpods-max/l/images/overview/bento/midnight/bento_1_airpod_max_midnight__4jy1tkqh9qay_large_2x.jpg",
    "airpods-max-detail.webp": "https://www.apple.com/v/airpods-max/l/images/overview/bento/midnight/bento_2_airpod_max_midnight__c4h88dvygxkm_large_2x.jpg",
    "airpods-max-driver.webp": "https://www.apple.com/v/airpods-max/l/images/overview/product-stories/hifi-sound/modal/audio_bc_driver__fsdo6q8fwk2u_large_2x.png",
    "airpods-pro-start.webp": "https://www.apple.com/v/airpods-pro/t/images/overview/audio-performance/design_startframe__cy9tz9to92oi_large_2x.png",
    "airpods-pro-end.webp": "https://www.apple.com/v/airpods-pro/t/images/overview/audio-performance/design_endframe__gc2e2e5qz7ue_large_2x.png",
    # Act 4: MacBook Air & Apple Watch before/after unfold + sensor reveal
    "macbook-hero-start.webp": "https://www.apple.com/v/macbook-air/z/images/overview/hero/hero_startframe__c0rhv2ultfau_large_2x.png",
    "macbook-hero-end.webp": "https://www.apple.com/v/macbook-air/z/images/overview/hero/hero_endframe__c67cz35iy9me_large_2x.png",
    "macbook-side-midnight.webp": "https://www.apple.com/v/macbook-air/z/images/overview/design/color/design_side_midnight__flnancj2vlme_large_2x.jpg",
    "macbook-magsafe-midnight.webp": "https://www.apple.com/v/macbook-air/z/images/overview/design/color/design_magsafe_midnight__d7pgfcooswmu_large_2x.jpg",
    "watch-hero-start.webp": "https://www.apple.com/br/apple-watch-series-12/images/overview/media-hero/hero_startframe__d5jtosupk3u6_large_2x.jpg",
    "watch-hero-end.webp": "https://www.apple.com/br/apple-watch-series-12/images/overview/media-hero/hero_endframe__e3wgo83nx5ci_large_2x.jpg",
    "watch-sensor-start.webp": "https://www.apple.com/v/apple-watch-series-12/b/images/overview/product-viewer/product_sensing_startframe__bskqnxebknki_large_2x.jpg",
    "watch-sensor-end.webp": "https://www.apple.com/v/apple-watch-series-12/b/images/overview/product-viewer/product_sensing_endframe__bcq0ii37b1n6_large_2x.jpg",
}


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def remove_white_studio_bg(img: Image.Image) -> Image.Image:
    """
    If an RGB product photo sits on a solid white studio backdrop, removes only the
    exterior flood-filled white background so it renders seamlessly on #0B0B0B cards.
    """
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.uint8)
    h, w, _ = arr.shape

    # Check if already substantially transparent
    if np.mean(arr[:, :, 3] < 20) > 0.12:
        return rgba

    rgb = arr[:, :, :3].astype(np.int16)
    top = rgb[0, :, :]
    bot = rgb[-1, :, :]
    left = rgb[:, 0, :]
    right = rgb[:, -1, :]
    border = np.concatenate([top, bot, left, right], axis=0)
    white_border_ratio = float(np.mean(np.all(border > 240, axis=1)))
    if white_border_ratio < 0.85:
        return rgba

    # Flood-fill exterior near-white pixels from image perimeter
    is_near_white = (
        (rgb[:, :, 0] > 236)
        & (rgb[:, :, 1] > 236)
        & (rgb[:, :, 2] > 236)
        & ((rgb.max(axis=2) - rgb.min(axis=2)) < 20)
    )

    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    for x in range(w):
        if is_near_white[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_near_white[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_near_white[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_near_white[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_near_white[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0, 255).astype(np.uint8)
    # Soft 1px feather at silhouette boundary + darken bright white fringe on edge pixels
    alpha_img = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=0.8))
    alpha_arr = np.array(alpha_img, dtype=np.uint8)
    alpha_arr[visited] = 0

    out = arr.copy()
    out[:, :, 3] = alpha_arr
    # Trim tightly with small margin so product fills dark card cleanly
    ys, xs = np.where(alpha_arr > 12)
    if len(xs) > 0:
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        pad = 12
        y0 = max(0, y0 - pad)
        x0 = max(0, x0 - pad)
        y1 = min(h, y1 + pad)
        x1 = min(w, x1 + pad)
        out = out[y0:y1, x0:x1]
    return Image.fromarray(out, mode="RGBA")


def save_apple_webp(raw: bytes, dest: Path, max_w: int = 1800) -> tuple[int, int, str]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(io.BytesIO(raw)) as im:
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        conv = im.convert("RGBA" if has_alpha else "RGB")
        if conv.width > max_w:
            ratio = max_w / conv.width
            conv = conv.resize((max_w, max(1, int(round(conv.height * ratio)))), Image.Resampling.LANCZOS)
        conv.save(dest, "WEBP", quality=90, alpha_quality=100, method=6)
        return conv.size[0], conv.size[1], conv.mode


def upgrade_vitrine_products() -> None:
    # Fetch live cutouts map from acantotech.com/api/catalog so cutouts replace flat shots where available
    req = urllib.request.Request("https://acantotech.com/api/catalog", headers={"User-Agent": "AcantoTechSync/2.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        cat_data = json.loads(r.read().decode("utf-8"))

    cutout_by_media: dict[str, str] = {}
    for prod in cat_data.get("products", []):
        for src_u, cut_u in (prod.get("cutouts") or {}).items():
            if src_u and cut_u:
                cutout_by_media[src_u] = cut_u

    # Re-process existing local product images (or swap in transparent cutouts where API has them)
    # First check every product in catalog API and overwrite its local color WebPs with clean transparent RGBA!
    for prod in cat_data.get("products", []):
        pid = prod["id"]
        seen: list[str] = []
        for c in prod.get("colors") or []:
            if len(c) >= 3 and c[2] and c[2] not in seen:
                seen.append(c[2])
        for g in prod.get("gallery") or []:
            if g and g not in seen:
                seen.append(g)

        for idx, m_url in enumerate(seen, start=1):
            dest = PRODUCTS_DIR / f"{pid}-{idx}.webp"
            target_url = cutout_by_media.get(m_url, m_url)
            full_url = target_url if target_url.startswith("http") else f"https://acantotech.com{target_url}"
            try:
                raw = fetch_bytes(full_url)
                with Image.open(io.BytesIO(raw)) as im:
                    cleaned = remove_white_studio_bg(im)
                    if cleaned.width > 1000:
                        ratio = 1000 / cleaned.width
                        cleaned = cleaned.resize((1000, max(1, int(round(cleaned.height * ratio)))), Image.Resampling.LANCZOS)
                    cleaned.save(dest, "WEBP", quality=90, alpha_quality=100, method=6)
            except Exception as exc:
                print(f"WARN {dest.name}: {exc}")

    print("Upgraded all 17 Vitrine product images for dark luxury mode.")


def main() -> None:
    APPLE_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in APPLE_ASSETS.items():
        dest = APPLE_DIR / fname
        try:
            raw = fetch_bytes(url)
            w, h, mode = save_apple_webp(raw, dest)
            print(f"OK {fname:28s} {w}x{h} {mode}")
        except Exception as exc:
            print(f"FAIL {fname}: {exc}")

    upgrade_vitrine_products()


if __name__ == "__main__":
    main()
