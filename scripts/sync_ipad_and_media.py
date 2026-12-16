#!/usr/bin/env python3
"""
Downloads the 4 official iPad Air 11'' M4 photos from acantotech.com/api/media/*,
converts them into clean transparent dark-mode WebP cutouts, downloads the extra
Apple Watch dark refraction motion reel from ianaldous.com with its WebP poster,
and appends ipad-air-11-m4 to data/catalog.js.
"""

from __future__ import annotations

import io
import json
import re
import urllib.request
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PROD_DIR = ROOT / "assets" / "products"
VID_DIR = ROOT / "assets" / "videos"
CATALOG_JS = ROOT / "data" / "catalog.js"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

IPAD_MEDIA = [
    ("ipad-air-11-m4-1.webp", "https://acantotech.com/api/media/74b1da70-d4f2-4db7-8f01-487d6ddd13c0"),
    ("ipad-air-11-m4-2.webp", "https://acantotech.com/api/media/fb9409c4-2ef9-4f5e-8e99-053f6fe64759"),
    ("ipad-air-11-m4-3.webp", "https://acantotech.com/api/media/fb5438cc-6215-4fba-81cb-eac9bc2bf3fe"),
    ("ipad-air-11-m4-4.webp", "https://acantotech.com/api/media/00ad3537-689f-4148-8406-a3c67f773030"),
]

WATCH_REFRACT_URL = "https://framerusercontent.com/assets/NUYXIdP4BbKOA1KTpVaAZpMjUDQ.mp4"


def clean_for_dark_mode(img: Image.Image) -> Image.Image:
    """Removes uniform exterior backdrop via corner flood-fill and tight-crops."""
    img = img.convert("RGBA")
    arr = np.array(img)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]

    # Sample top-left & bottom-right corners
    corners = [arr[0, 0], arr[0, w - 1], arr[h - 1, 0], arr[h - 1, w - 1]]
    avg_alpha = np.mean([c[3] for c in corners])
    if avg_alpha > 20:
        bg_rgb = np.mean([c[:3] for c in corners], axis=0)
        # Only flood-fill if corners look like uniform light/white studio box
        if np.min(bg_rgb) >= 220 or np.max(bg_rgb) - np.min(bg_rgb) < 12:
            dist = np.linalg.norm(arr[:, :, :3].astype(np.float32) - bg_rgb.astype(np.float32), axis=2)
            visited = np.zeros((h, w), dtype=bool)
            q: deque[tuple[int, int]] = deque([(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)])
            for sy, sx in list(q):
                visited[sy, sx] = True
            while q:
                y, x = q.popleft()
                if dist[y, x] < 13:
                    alpha[y, x] = 0
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
                elif dist[y, x] < 24:
                    fade = int(max(0, min(255, ((dist[y, x] - 13) / 11.0) * 255)))
                    alpha[y, x] = min(alpha[y, x], fade)
            arr[:, :, 3] = alpha
            img = Image.fromarray(arr, "RGBA")

    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    max_side = 900
    w2, h2 = img.size
    if max(w2, h2) > max_side:
        scale = max_side / max(w2, h2)
        img = img.resize((int(w2 * scale), int(h2 * scale)), Image.Resampling.LANCZOS)
    return img


def fetch_ipad_assets() -> None:
    PROD_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in IPAD_MEDIA:
        dest = PROD_DIR / fname
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
        im = Image.open(io.BytesIO(raw))
        cleaned = clean_for_dark_mode(im)
        cleaned.save(dest, format="WEBP", quality=88, method=6)
        print(f"SAVED {fname} ({cleaned.size[0]}x{cleaned.size[1]}, {dest.stat().st_size // 1024} KB)")


def fetch_watch_video() -> None:
    VID_DIR.mkdir(parents=True, exist_ok=True)
    mp4_path = VID_DIR / "watch-refraction.mp4"
    poster_path = VID_DIR / "watch-refraction-poster.webp"

    if not mp4_path.exists() or mp4_path.stat().st_size < 100_000:
        req = urllib.request.Request(WATCH_REFRACT_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            mp4_path.write_bytes(resp.read())
    print(f"SAVED {mp4_path.name} ({mp4_path.stat().st_size / 1024 / 1024:.2f} MB)")

    tmp_html = ROOT / "_tmp_refract_poster.html"
    try:
        tmp_html.write_text(
            "<!doctype html><html><body style='margin:0;background:#0b0b0b;overflow:hidden'>"
            f"<video id='v' src='{mp4_path.as_uri()}' muted playsinline preload='auto' "
            "style='width:1280px;height:720px;object-fit:cover;display:block'></video>"
            "</body></html>",
            encoding="utf-8",
        )
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=CHROME_EXE, headless=True, args=["--no-sandbox"])
            c = b.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
            p = c.new_page()
            p.goto(tmp_html.as_uri(), wait_until="domcontentloaded")
            meta = p.evaluate(
                """async () => {
                    const v = document.getElementById('v');
                    await new Promise((res) => {
                        if (v.readyState >= 2) return res();
                        v.addEventListener('loadeddata', res, { once: true });
                        setTimeout(res, 8000);
                    });
                    const t = Math.min(1.0, Math.max(0.3, (v.duration || 2.1) * 0.48));
                    await new Promise((res) => {
                        v.addEventListener('seeked', res, { once: true });
                        v.currentTime = t;
                        setTimeout(res, 5000);
                    });
                    return { w: v.videoWidth, h: v.videoHeight, t: v.currentTime };
                }"""
            )
            p.wait_for_timeout(400)
            png_bytes = p.screenshot(type="png")
            img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
            img.save(poster_path, format="WEBP", quality=86, method=5)
            print(f"POSTER {poster_path.name} ({meta['w']}x{meta['h']}@{meta['t']:.2f}s, {poster_path.stat().st_size // 1024} KB)")
            c.close()
            b.close()
    finally:
        if tmp_html.exists():
            tmp_html.unlink()


def update_catalog() -> None:
    text = CATALOG_JS.read_text(encoding="utf-8")
    if '"id": "ipad-air-11-m4"' in text:
        print("ipad-air-11-m4 already present in catalog.js")
        return

    ipad_obj = {
        "id": "ipad-air-11-m4",
        "name": "iPad Air 11'' M4",
        "brand": "Apple",
        "category": "ipad",
        "categoryLabel": "iPads",
        "condition": "Novo",
        "image": "assets/products/ipad-air-11-m4-1.webp",
        "colors": [
            {"name": "Preto", "hex": "#2a2a2f", "image": "assets/products/ipad-air-11-m4-1.webp", "soldOut": False},
            {"name": "Azul-claro", "hex": "#a9c1e4", "image": "assets/products/ipad-air-11-m4-2.webp", "soldOut": False},
            {"name": "Estelar", "hex": "#e6cf9e", "image": "assets/products/ipad-air-11-m4-3.webp", "soldOut": False},
            {"name": "Roxo", "hex": "#9b8bc4", "image": "assets/products/ipad-air-11-m4-4.webp", "soldOut": False},
        ],
        "options": [
            {
                "label": "Conectividade",
                "values": [
                    {"label": "Wi-fi", "soldOut": False},
                    {"label": "Wi-fi + Celular", "soldOut": False},
                ],
            },
            {
                "label": "Armazenamento",
                "values": [
                    {"label": "128GB", "soldOut": False},
                    {"label": "256GB", "soldOut": False},
                    {"label": "512GB", "soldOut": False},
                    {"label": "1TB", "soldOut": False},
                ],
            },
        ],
        "cardHighlights": [
            "Chip Apple M4",
            "Tela Liquid Retina 11\"",
            "Wi-fi ou Wi-fi + Celular",
        ],
        "specs": [
            {"label": "Tela", "value": "11\" Liquid Retina"},
            {"label": "Processador", "value": "Chip Apple M4"},
            {"label": "Conectividade", "value": "Wi-fi 6E / 5G opcional"},
            {"label": "Procedência", "value": "Novo com garantia oficial e nota fiscal"},
        ],
        "shortSummary": "iPad Air 11\" com chip M4, leve para criar e trabalhar em qualquer lugar.",
        "description": "Leve, rápido e pronto para criar, estudar ou trabalhar com desempenho Apple M4. Aparelho novo com garantia oficial Apple e nota fiscal.",
        "prototypeUrl": "https://acantotech.com/produtos/ipad-air-11-m4",
    }

    ipad_json = json.dumps(ipad_obj, ensure_ascii=False, indent=2)
    # Indent slightly to fit array cleanly
    ipad_block = "  " + ipad_json.replace("\n", "\n  ")

    marker = "  function getProductDeepLink"
    idx = text.find(marker)
    assert idx != -1, "Could not locate insertion point in catalog.js"
    # Replace the closing `];` right before getProductDeepLink
    closing_idx = text.rfind("];", 0, idx)
    assert closing_idx != -1, "Could not locate PRODUCTS array end"

    updated = text[:closing_idx].rstrip() + ",\n" + ipad_block + "\n];\n\n" + text[idx:]
    assert "lacrad" not in updated.lower() and "negoci" not in updated.lower()
    CATALOG_JS.write_text(updated, encoding="utf-8")
    ids = re.findall(r'"id":\s*"([^"]+)"', updated)
    print(f"CATALOG_UPDATED count={len(ids)} includes_ipad={'ipad-air-11-m4' in ids}")


if __name__ == "__main__":
    fetch_ipad_assets()
    fetch_watch_video()
    update_catalog()
