#!/usr/bin/env python3
"""
Downloads official Apple intro videos for iPhone, MacBook (dual-codec alpha
.mov + .webm for full Safari/Chrome support), and iPad into assets/videos/,
and captures WebP poster frames via headless Chrome on dark #0B0B0B studio backdrop.
"""

from __future__ import annotations

import io
import urllib.request
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
VID_DIR = ROOT / "assets" / "videos"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

TARGETS = [
    {
        "file": "iphone-intro.mp4",
        "poster": "iphone-poster.webp",
        "url": "https://www.apple.com/105/media/us/iphone-18-pro/2026/591df885-5ee2-4173-86e6-401021249f7c/anim/hero/large.mp4",
        "seek_ratio": 0.55,
        "fit": "cover",
    },
    {
        "file": "macbook-intro.mov",
        "poster": None,
        "url": "https://www.apple.com/105/media/us/macbook-air/2026/ff11cb38-708e-4c28-9653-1b01a2f8fd2b/anim/hero/large_2x.mov",
        "seek_ratio": 0.65,
        "fit": "contain",
    },
    {
        "file": "macbook-intro.webm",
        "poster": "macbook-poster.webp",
        "url": "https://www.apple.com/105/media/us/macbook-air/2026/ff11cb38-708e-4c28-9653-1b01a2f8fd2b/anim/hero/large_2x.webm",
        "seek_ratio": 0.65,
        "fit": "contain",
    },
    {
        "file": "ipad-intro.mp4",
        "poster": "ipad-poster.webp",
        "url": "https://www.apple.com/105/media/us/ipad-pro/2025/adee90db-c01e-430d-b726-fe64c0063f08/anim/hero/large.mp4",
        "seek_ratio": 0.60,
        "fit": "cover",
    },
]


def download_videos() -> None:
    VID_DIR.mkdir(parents=True, exist_ok=True)
    old_mb = VID_DIR / "macbook-intro.mp4"
    if old_mb.exists():
        old_mb.unlink()
        print("REMOVED old light-background macbook-intro.mp4")

    for item in TARGETS:
        dest = VID_DIR / item["file"]
        req = urllib.request.Request(
            item["url"],
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "https://www.apple.com/",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        dest.write_bytes(data)
        print(f"SAVED {dest.name} ({len(data) / 1048576:.2f} MB)")


def extract_posters() -> None:
    tmp_html = ROOT / "_tmp_poster_extract.html"
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=CHROME_EXE,
                headless=True,
                args=["--no-sandbox"],
            )
            ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
            page = ctx.new_page()

            for item in TARGETS:
                if not item["poster"]:
                    continue
                vid_path = VID_DIR / item["file"]
                poster_path = VID_DIR / item["poster"]
                fit = item["fit"]
                tmp_html.write_text(
                    "<!doctype html><html><body style='margin:0;background:#0b0b0b;overflow:hidden'>"
                    f"<video id='v' src='{vid_path.as_uri()}' muted playsinline preload='auto' "
                    f"style='width:1280px;height:720px;object-fit:{fit};display:block;background:#0b0b0b'></video>"
                    "</body></html>",
                    encoding="utf-8",
                )
                page.goto(tmp_html.as_uri(), wait_until="domcontentloaded")
                meta = page.evaluate(
                    """async (ratio) => {
                        const v = document.getElementById('v');
                        await new Promise((res) => {
                            if (v.readyState >= 2) return res();
                            v.addEventListener('loadeddata', res, { once: true });
                            setTimeout(res, 8000);
                        });
                        const dur = v.duration || 2.5;
                        const t = Math.min(Math.max(0.4, dur * ratio), Math.max(0.4, dur - 0.15));
                        await new Promise((res) => {
                            v.addEventListener('seeked', res, { once: true });
                            v.currentTime = t;
                            setTimeout(res, 5000);
                        });
                        return { w: v.videoWidth, h: v.videoHeight, dur, t: v.currentTime };
                    }""",
                    item["seek_ratio"],
                )
                page.wait_for_timeout(450)
                png_bytes = page.screenshot(type="png")
                im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
                im.save(poster_path, format="WEBP", quality=86, method=5)
                print(
                    f"POSTER {poster_path.name} ({meta['w']}x{meta['h']}, dur={meta['dur']:.2f}s, "
                    f"at={meta['t']:.2f}s, {poster_path.stat().st_size // 1024} KB)"
                )

            ctx.close()
            browser.close()
    finally:
        if tmp_html.exists():
            tmp_html.unlink()


if __name__ == "__main__":
    download_videos()
    extract_posters()
