#!/usr/bin/env python3
"""
Multi-page headless-Chrome QA suite for Acanto Tech:
- Verifies Home (index.html) and all 5 dedicated category pages
  (iphones.html, ipads.html, macbooks.html, airpods.html, watch.html)
- Mathematically asserts zero title/product overlap on desktop and mobile hero
- Checks zero "Apple Store" in hero h1, zero "Vitrine" in navigation
- Verifies HTML5 video decoding, zero broken images, zero horizontal overflow,
  mobile category bottom-sheet picker, and WhatsApp product modal.
"""

from __future__ import annotations

import urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright

CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT_DIR = Path(
    r"C:\Users\hernando\.gemini\antigravity\brain\e90d038b-5b83-4e8a-87c5-8e38cc6a06ce\scratch\qa"
)
BASE_URL = "http://127.0.0.1:8125"
PAGES = ["index.html", "iphones.html", "ipads.html", "macbooks.html", "airpods.html", "watch.html"]


def check_page_health(page, url: str) -> None:
    broken = page.evaluate(
        """() => Array.from(document.querySelectorAll('img')).filter(i => i.complete && i.naturalWidth === 0).map(i => i.src)"""
    )
    overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
    assert not broken, f"Broken images on {url}: {broken}"
    assert not overflow, f"Horizontal overflow on {url}"


def run_qa() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    console_errors: list[str] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--no-sandbox"],
        )

        # --- DESKTOP 1440x900 ---
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))

        page.goto(f"{BASE_URL}/index.html", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(900)

        desk_metrics = page.evaluate(
            """() => {
                const h1 = document.getElementById('hero-main-title');
                const copy = document.getElementById('hero-copy-block');
                const stage = document.getElementById('hero-ecosystem-stage');
                const navText = Array.from(document.querySelectorAll('.header-pill a')).map(a => a.textContent.trim());
                return {
                    h1Text: h1.textContent.trim(),
                    copyBottom: Math.round(copy.getBoundingClientRect().bottom),
                    stageTop: Math.round(stage.getBoundingClientRect().top),
                    navText
                };
            }"""
        )
        print("DESK_HERO_METRICS=", desk_metrics)
        assert "apple store" not in desk_metrics["h1Text"].lower()
        assert all("vitrine" not in t.lower() for t in desk_metrics["navText"])
        assert desk_metrics["copyBottom"] <= desk_metrics["stageTop"], "Desktop hero copy overlaps product stage!"
        page.screenshot(path=str(OUT_DIR / "desk_home_hero.png"))

        page.locator("#destaques").scroll_into_view_if_needed()
        page.wait_for_timeout(1200)
        page.screenshot(path=str(OUT_DIR / "desk_home_highlights.png"))
        check_page_health(page, "desk:index.html")

        # Category pages on Desktop
        for pg in ["iphones.html", "ipads.html", "macbooks.html", "airpods.html", "watch.html"]:
            page.goto(f"{BASE_URL}/{pg}", wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(900)
            check_page_health(page, f"desk:{pg}")
            if pg == "iphones.html":
                page.screenshot(path=str(OUT_DIR / "desk_iphones.png"))
            elif pg == "airpods.html":
                page.screenshot(path=str(OUT_DIR / "desk_airpods_page.png"))
            elif pg == "watch.html":
                page.screenshot(path=str(OUT_DIR / "desk_watch_page.png"))

        # Check all video readiness across airpods/watch pages
        vid_stats = page.evaluate(
            """() => Array.from(document.querySelectorAll('video')).map(v => ({
                src: v.currentSrc || v.querySelector('source')?.src || '',
                w: v.videoWidth, h: v.videoHeight, ready: v.readyState
            }))"""
        )
        print("WATCH_PAGE_VIDEO_STATS=", vid_stats)
        assert all(v["w"] > 0 and v["ready"] >= 2 for v in vid_stats)

        # Modal check on ipads.html (testing newly added iPad Air 11'' M4!)
        page.goto(f"{BASE_URL}/ipads.html", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(600)
        btn = page.locator("#card-ipad-air-11-m4 .btn-secondary")
        btn.scroll_into_view_if_needed()
        btn.click()
        page.wait_for_selector("#product-modal[open]", timeout=5000)
        wa_href = page.locator("#modal-wa-btn").get_attribute("href") or ""
        decoded_wa = urllib.parse.unquote(wa_href)
        assert wa_href.startswith("https://wa.me/5521991685763?text=")
        assert "Quero comprar" in decoded_wa and "iPad Air 11'' M4" in decoded_wa and "#produto-ipad-air-11-m4" in decoded_wa
        print("DESK_ALL_PAGES_&_IPAD_MODAL_OK")
        ctx.close()

        # --- MOBILE 390x844 ---
        mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
        mpage = mctx.new_page()
        mpage.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        mpage.goto(f"{BASE_URL}/index.html", wait_until="networkidle", timeout=30000)
        mpage.wait_for_timeout(900)
        mob_metrics = mpage.evaluate(
            """() => {
                const copy = document.getElementById('hero-copy-block');
                const stage = document.getElementById('hero-ecosystem-stage');
                const btn = document.getElementById('hero-wa-btn');
                return {
                    copyBottom: Math.round(copy.getBoundingClientRect().bottom),
                    stageTop: Math.round(stage.getBoundingClientRect().top),
                    waBottom: Math.round(btn.getBoundingClientRect().bottom)
                };
            }"""
        )
        print("MOB_HERO_METRICS=", mob_metrics)
        assert mob_metrics["copyBottom"] <= mob_metrics["stageTop"], "Mobile hero copy overlaps products!"
        assert mob_metrics["waBottom"] <= 844
        mpage.screenshot(path=str(OUT_DIR / "mob_home_hero.png"))

        mpage.locator("#confianca").scroll_into_view_if_needed()
        mpage.wait_for_timeout(450)
        mpage.screenshot(path=str(OUT_DIR / "mob_home_trust.png"))

        mpage.locator("#home-iphones").scroll_into_view_if_needed()
        mpage.wait_for_timeout(600)
        mpage.screenshot(path=str(OUT_DIR / "mob_home_carousel.png"))
        check_page_health(mpage, "mob:index.html")

        # Open Category Sheet on Mobile bottom nav
        mpage.locator("#open-cat-sheet-btn").click()
        mpage.wait_for_selector("#category-sheet[open]", timeout=4000)
        mpage.wait_for_timeout(300)
        mpage.screenshot(path=str(OUT_DIR / "mob_cat_sheet.png"))
        mpage.locator("#cat-sheet-close").click()

        # Check all 5 category pages on Mobile
        for pg in ["iphones.html", "ipads.html", "macbooks.html", "airpods.html", "watch.html"]:
            mpage.goto(f"{BASE_URL}/{pg}", wait_until="networkidle", timeout=30000)
            mpage.wait_for_timeout(750)
            check_page_health(mpage, f"mob:{pg}")
            if pg == "iphones.html":
                mpage.screenshot(path=str(OUT_DIR / "mob_iphones.png"))
            elif pg == "ipads.html":
                mpage.screenshot(path=str(OUT_DIR / "mob_ipads.png"))

        print(f"ALL_MOBILE_PAGES_OK CONSOLE_ERRORS={console_errors}")
        assert not console_errors
        mctx.close()
        browser.close()


if __name__ == "__main__":
    run_qa()
