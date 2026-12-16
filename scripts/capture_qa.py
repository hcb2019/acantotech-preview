#!/usr/bin/env python3
"""
Captures real-scroll headless-Chrome screenshots of Acanto Tech across Desktop
(1440x900) and Mobile (390x844), verifying real HTML5 video decoding, real
scroll-driven CSS transforms, zero broken images, zero horizontal overflow,
zero console errors, and WhatsApp configurator modal output.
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


def run_qa() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    console_errors: list[str] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=["--no-sandbox"],
        )

        # --- DESKTOP 1440x900 (REAL SCROLLING) ---
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))

        page.goto(f"{BASE_URL}/", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1200)
        page.screenshot(path=str(OUT_DIR / "desk_hero.png"))
        print("CAPTURED desk_hero.png")

        # Interactive hero color switch check
        page.locator('#hero-swatches button[data-color="Glacial"]').click()
        page.wait_for_timeout(350)
        hero_src = page.locator("#hero-phone-img").get_attribute("src") or ""
        assert "iphone-18-pro-max-2.webp" in hero_src, f"Hero swatch failed: {hero_src}"
        page.locator('#hero-swatches button[data-color="Bordô"]').click()
        page.wait_for_timeout(250)

        # Scroll to AirPods theater
        page.locator("#showcase-airpods").scroll_into_view_if_needed()
        page.wait_for_timeout(1200)
        page.screenshot(path=str(OUT_DIR / "desk_airpods.png"))
        print("CAPTURED desk_airpods.png")

        # Scroll to Watch duo theater
        page.locator("#showcase-watch").scroll_into_view_if_needed()
        page.wait_for_timeout(1200)
        page.screenshot(path=str(OUT_DIR / "desk_watch.png"))
        print("CAPTURED desk_watch.png")

        # Scroll to Multi-Angle Fan-Out & verify scroll animation transform is active
        fan_transform_before = page.evaluate("() => document.querySelector('#fan-stage .fan-item')?.style.transform || ''")
        page.locator("#showcase-fan").scroll_into_view_if_needed()
        page.wait_for_timeout(900)
        fan_transform_after = page.evaluate("() => document.querySelector('#fan-stage .fan-item')?.style.transform || ''")
        assert fan_transform_before != fan_transform_after, "Fan-out scroll transform did not update!"
        page.screenshot(path=str(OUT_DIR / "desk_fan.png"))
        print("CAPTURED desk_fan.png (scroll delta verified)")

        # Scroll to Bento Category Grid
        page.locator("#categorias").scroll_into_view_if_needed()
        page.wait_for_timeout(700)
        page.screenshot(path=str(OUT_DIR / "desk_bento.png"))
        print("CAPTURED desk_bento.png")

        # Scroll to Vitrine + verify all images & videos & zero overflow
        page.locator("#vitrine").scroll_into_view_if_needed()
        page.wait_for_timeout(800)
        page.screenshot(path=str(OUT_DIR / "desk_vitrine.png"))
        print("CAPTURED desk_vitrine.png")

        vid_stats = page.evaluate(
            """() => Array.from(document.querySelectorAll('video')).map(v => ({
                src: v.currentSrc || v.querySelector('source')?.src || '',
                w: v.videoWidth,
                h: v.videoHeight,
                ready: v.readyState
            }))"""
        )
        print("VIDEO_STATS=", vid_stats)
        assert all(v["w"] > 0 and v["ready"] >= 2 for v in vid_stats), f"Video decode issue: {vid_stats}"

        broken = page.evaluate(
            """() => Array.from(document.querySelectorAll('img')).filter(i => i.complete && i.naturalWidth === 0).map(i => i.src)"""
        )
        overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
        print(f"DESK_BROKEN_IMGS={broken} DESK_OVERFLOW={overflow}")
        assert not broken and not overflow

        # Open Modal on iPhone 18 Pro max
        btn_specs = page.locator("#card-iphone-18-pro-max .btn-secondary")
        btn_specs.scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        btn_specs.click()
        page.wait_for_selector("#product-modal[open]", timeout=5000)
        page.wait_for_timeout(350)
        page.screenshot(path=str(OUT_DIR / "desk_modal.png"))
        wa_href = page.locator("#modal-wa-btn").get_attribute("href") or ""
        decoded_wa = urllib.parse.unquote(wa_href)
        assert wa_href.startswith("https://wa.me/5521991685763?text="), f"Bad WA href: {wa_href}"
        assert "Quero comprar" in decoded_wa and "iPhone 18 Pro max" in decoded_wa and "#produto-iphone-18-pro-max" in decoded_wa
        print("MODAL_WA_VERIFIED_OK")

        ctx.close()

        # --- MOBILE 390x844 (REAL SCROLLING) ---
        mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
        mpage = mctx.new_page()
        mpage.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        mpage.goto(f"{BASE_URL}/", wait_until="networkidle", timeout=30000)
        mpage.wait_for_timeout(1200)
        hero_btn_bottom = mpage.evaluate("() => Math.round(document.getElementById('hero-wa-btn').getBoundingClientRect().bottom)")
        print(f"MOB_HERO_WA_BOTTOM={hero_btn_bottom}px (<= 844 above fold required)")
        assert hero_btn_bottom <= 844, f"Hero CTA below fold on mobile: {hero_btn_bottom}"
        mpage.screenshot(path=str(OUT_DIR / "mob_hero.png"))
        print("CAPTURED mob_hero.png")

        mpage.locator("#showcase-airpods").scroll_into_view_if_needed()
        mpage.wait_for_timeout(1000)
        mpage.screenshot(path=str(OUT_DIR / "mob_airpods.png"))
        print("CAPTURED mob_airpods.png")

        mpage.locator("#showcase-fan").scroll_into_view_if_needed()
        mpage.wait_for_timeout(700)
        mpage.screenshot(path=str(OUT_DIR / "mob_fan.png"))
        print("CAPTURED mob_fan.png")

        mpage.locator("#categorias").scroll_into_view_if_needed()
        mpage.wait_for_timeout(700)
        mpage.screenshot(path=str(OUT_DIR / "mob_bento.png"))
        print("CAPTURED mob_bento.png")

        mpage.locator("#vitrine").scroll_into_view_if_needed()
        mpage.wait_for_timeout(800)
        mpage.screenshot(path=str(OUT_DIR / "mob_vitrine.png"))
        print("CAPTURED mob_vitrine.png")

        mpage.locator("#card-iphone-18-pro-max .btn-secondary").scroll_into_view_if_needed()
        mpage.wait_for_timeout(250)
        mpage.locator("#card-iphone-18-pro-max .btn-secondary").click()
        mpage.wait_for_selector("#product-modal[open]", timeout=5000)
        mpage.wait_for_timeout(350)
        mpage.screenshot(path=str(OUT_DIR / "mob_modal.png"))
        print("CAPTURED mob_modal.png")
        mpage.locator("#modal-close-btn").click()
        mpage.wait_for_timeout(200)

        mpage.locator("#duvidas").scroll_into_view_if_needed()
        mpage.wait_for_timeout(500)
        mpage.locator("#duvidas .faq-item summary").first.click()
        mpage.wait_for_timeout(300)
        mpage.screenshot(path=str(OUT_DIR / "mob_faq.png"))
        print("CAPTURED mob_faq.png")

        mob_overflow = mpage.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
        print(f"MOB_OVERFLOW={mob_overflow} CONSOLE_ERRORS={console_errors}")
        assert not mob_overflow and not console_errors

        mctx.close()
        browser.close()


if __name__ == "__main__":
    run_qa()
