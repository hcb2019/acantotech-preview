#!/usr/bin/env python3
"""
Downloads the dark-studio Apple hardware MP4 motion clips curated from ianaldous.com
and extracts crisp WebP poster frames using local headless Chrome via Playwright.
"""

from __future__ import annotations

import functools
import http.server
import io
import socketserver
import threading
import urllib.request
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
VID_DIR = ROOT / "assets" / "videos"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

VIDEOS = [
    {
        "mp4": "airpods-spatial.mp4",
        "poster": "airpods-poster.webp",
        "url": "https://framerusercontent.com/assets/IwlKI0zZC1bC83mSOUfwFNWlWVc.mp4",
        "seek": 2.4,
    },
    {
        "mp4": "watch-titanium.mp4",
        "poster": "watch-titanium-poster.webp",
        "url": "https://framerusercontent.com/assets/ayCJ0zQivNxYeTfJsL9xiiqX24.mp4",
        "seek": 6.2,
    },
    {
        "mp4": "watch-water.mp4",
        "poster": "watch-water-poster.webp",
        "url": "https://framerusercontent.com/assets/L8vECfjqwhgZL11wbzkKYZuAKU.mp4",
        "seek": 0.85,
    },
]


def download_file(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 100_000:
        print(f"CACHED {dest.name} ({dest.stat().st_size / 1024 / 1024:.2f} MB)")
        return
    print(f"DOWNLOADING {url} -> {dest.name}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    dest.write_bytes(data)
    print(f"SAVED {dest.name} ({len(data) / 1024 / 1024:.2f} MB)")


def extract_posters() -> None:
    tmp_html = ROOT / "_tmp_poster.html"
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=CHROME_EXE,
                headless=True,
                args=["--no-sandbox"],
            )
            ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
            page = ctx.new_page()

            for item in VIDEOS:
                mp4_path = VID_DIR / item["mp4"]
                poster_path = VID_DIR / item["poster"]
                tmp_html.write_text(
                    "<!doctype html><html><body style='margin:0;background:#0b0b0b;overflow:hidden'>"
                    f"<video id='v' src='{mp4_path.as_uri()}' muted playsinline preload='auto' "
                    "style='width:1280px;height:720px;object-fit:cover;display:block'></video>"
                    "</body></html>",
                    encoding="utf-8",
                )
                page.goto(tmp_html.as_uri(), wait_until="domcontentloaded")
                meta = page.evaluate(
                    """async (targetSec) => {
                        const v = document.getElementById('v');
                        await new Promise((res) => {
                            if (v.readyState >= 2) return res();
                            v.addEventListener('loadeddata', res, { once: true });
                            setTimeout(res, 8000);
                        });
                        const t = Math.min(targetSec, Math.max(0.4, (v.duration || 5) * 0.45));
                        await new Promise((res) => {
                            v.addEventListener('seeked', res, { once: true });
                            v.currentTime = t;
                            setTimeout(res, 5000);
                        });
                        return { w: v.videoWidth, h: v.videoHeight, t: v.currentTime };
                    }""",
                    item["seek"],
                )
                page.wait_for_timeout(450)
                png_bytes = page.screenshot(type="png")
                img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
                img.save(poster_path, format="WEBP", quality=86, method=5)
                print(
                    f"POSTER {poster_path.name} ({img.size[0]}x{img.size[1]}, "
                    f"video={meta['w']}x{meta['h']}@{meta['t']:.2f}s, {poster_path.stat().st_size // 1024} KB)"
                )

            ctx.close()
            browser.close()
    finally:
        if tmp_html.exists():
            tmp_html.unlink()


def main() -> None:
    VID_DIR.mkdir(parents=True, exist_ok=True)
    for item in VIDEOS:
        dest = VID_DIR / item["mp4"]
        download_file(item["url"], dest)
        assert dest.exists() and dest.stat().st_size > 100_000, f"Missing or tiny video: {dest}"
        assert dest.stat().st_size < 50 * 1024 * 1024, f"Video too large for GitHub: {dest}"
    extract_posters()
    print("MOTION_ASSETS_READY")


if __name__ == "__main__":
    main()
