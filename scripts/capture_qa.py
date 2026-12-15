#!/usr/bin/env python3
"""
Captures real headless-Chrome (SwiftShader WebGL) screenshots of Acanto Tech
across Desktop (1440x900) and Mobile (390x844) at every 3D scroll act, Vitrine,
and Configurator Modal, checking console errors, broken images, overflow, and
WhatsApp URL generation.
"""

from __future__ import annotations

import urllib.parse
from pathlib import Path
from playwright.sync_api import sync_playwright

CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT_DIR = Path(
    r"C:\Users\hernando\.gemini\antigravity\brain\e90d038b-5b83-4e8a-87c5-8e38cc6a06ce\scratch\qa"
)
BASE_URL = "http://127.0.0.1:8124"


def run_qa() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    console_errors: list[str] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=CHROME_EXE,
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--no-sandbox",
            ],
        )

        # --- DESKTOP 1440x900 ---
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))

        for label, p_val in [
            ("desk_p00", "0.00"),
            ("desk_p16", "0.16"),
            ("desk_p34", "0.34"),
            ("desk_p55", "0.55"),
            ("desk_p78", "0.78"),
        ]:
            page.goto(f"{BASE_URL}/?p={p_val}&screenshot=1", wait_until="networkidle")
            page.wait_for_selector("body#screenshot-ready", timeout=15000)
            page.wait_for_timeout(450)
            page.screenshot(path=str(OUT_DIR / f"{label}.png"))
            print(f"CAPTURED {label}.png")

        # Interactive Vitrine + Modal test
        page.goto(f"{BASE_URL}/?p=1.00&screenshot=1", wait_until="networkidle")
        page.wait_for_selector("body#screenshot-ready", timeout=15000)
        page.locator("#vitrine").scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        page.screenshot(path=str(OUT_DIR / "desk_vitrine.png"))
        print("CAPTURED desk_vitrine.png")

        # Check all images loaded & no overflow
        broken = page.evaluate(
            """() => Array.from(document.querySelectorAll('img')).filter(i => i.complete && i.naturalWidth === 0).map(i => i.src)"""
        )
        overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
        print(f"DESK_BROKEN_IMGS={broken} DESK_OVERFLOW={overflow}")

        # Open iPhone 18 Pro max modal & verify WhatsApp URL
        page.locator("#card-iphone-18-pro-max .btn-secondary").click()
        page.wait_for_selector("#product-modal[open]", timeout=5000)
        page.wait_for_timeout(300)
        page.screenshot(path=str(OUT_DIR / "desk_modal.png"))
        wa_href = page.locator("#modal-wa-btn").get_attribute("href") or ""
        decoded_wa = urllib.parse.unquote(wa_href)
        assert wa_href.startswith("https://wa.me/5521991685763?text="), f"Bad WA href: {wa_href}"
        assert "iPhone 18 Pro max" in decoded_wa and "#produto-iphone-18-pro-max" in decoded_wa
        print("MODAL_WA_VERIFIED_OK")

        ctx.close()

        # --- MOBILE 390x844 ---
        mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
        mpage = mctx.new_page()
        mpage.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        for label, p_val in [("mob_p00", "0.00"), ("mob_p34", "0.34"), ("mob_p55", "0.55")]:
            mpage.goto(f"{BASE_URL}/?p={p_val}&screenshot=1", wait_until="networkidle")
            mpage.wait_for_selector("body#screenshot-ready", timeout=15000)
            mpage.wait_for_timeout(450)
            mpage.screenshot(path=str(OUT_DIR / f"{label}.png"))
            print(f"CAPTURED {label}.png")

        mpage.goto(f"{BASE_URL}/?p=1.00&screenshot=1", wait_until="networkidle")
        mpage.wait_for_selector("body#screenshot-ready", timeout=15000)
        mpage.locator("#vitrine").scroll_into_view_if_needed()
        mpage.wait_for_timeout(400)
        mpage.screenshot(path=str(OUT_DIR / "mob_vitrine.png"))
        print("CAPTURED mob_vitrine.png")

        mob_overflow = mpage.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
        print(f"MOB_OVERFLOW={mob_overflow} CONSOLE_ERRORS={console_errors}")
        mctx.close()
        browser.close()


if __name__ == "__main__":
    run_qa()
