#!/usr/bin/env python3
"""
Multi-page headless-Chrome QA suite for Acanto Tech:
- Verifies Home (index.html) and all 5 dedicated category pages
  (iphones.html, ipads.html, macbooks.html, airpods.html, watch.html)
- Asserts Home highlights have #home-iphones (6 cards), zero redundant
  carousels under AirPods/Watch/MacBook/iPad, and all 5 highlight showcases decode video.
- Asserts ZERO #cat-grid duplicate grids on category pages, and split
  Modelos Novos (7) / Seminovos (3) rows on iphones.html.
- Asserts smart floating edge arrows auto-hide at start (prev hidden, next visible),
  appear/hide dynamically at end (prev visible, next hidden) on both desktop and mobile.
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
CAT_PAGES = ["iphones.html", "ipads.html", "macbooks.html", "airpods.html", "watch.html"]


def check_page_health(page, url: str) -> None:
    broken = page.evaluate(
        """() => Array.from(document.querySelectorAll('img')).filter(i => i.complete && i.naturalWidth === 0).map(i => i.src)"""
    )
    overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
    assert not broken, f"Broken images on {url}: {broken}"
    assert not overflow, f"Horizontal overflow on {url}"


def verify_smart_edge_arrows(page, track_id: str, label: str) -> None:
    """Tests start state (prev hidden, next visible) and scrolled-to-end state (prev visible, next hidden)."""
    track_loc = page.locator(f"#{track_id}")
    track_loc.scroll_into_view_if_needed()
    page.wait_for_timeout(350)

    start_state = page.evaluate(
        """(tid) => {
            const track = document.getElementById(tid);
            const frame = track.closest('.carousel-frame');
            const prev = frame.querySelector('.carousel-edge-btn--prev');
            const next = frame.querySelector('.carousel-edge-btn--next');
            const hasOverflow = track.scrollWidth > track.clientWidth + 4;
            return {
                hasOverflow,
                scrollLeft: track.scrollLeft,
                prevHidden: prev.classList.contains('is-hidden'),
                nextHidden: next.classList.contains('is-hidden'),
                nextVisibleStyle: getComputedStyle(next).visibility
            };
        }""",
        track_id,
    )
    print(f"EDGE_START [{label} #{track_id}]=", start_state)
    assert start_state["hasOverflow"], f"Expected overflow in #{track_id} ({label})"
    assert start_state["prevHidden"] is True, f"Prev should be hidden at start in #{track_id}"
    assert start_state["nextHidden"] is False, f"Next should be visible at start in #{track_id}"
    assert start_state["nextVisibleStyle"] == "visible"

    # Scroll all the way to the right end and verify swap
    page.evaluate(
        """(tid) => {
            const track = document.getElementById(tid);
            track.scrollLeft = track.scrollWidth;
            track.dispatchEvent(new Event('scroll'));
        }""",
        track_id,
    )
    page.wait_for_timeout(400)
    end_state = page.evaluate(
        """(tid) => {
            const track = document.getElementById(tid);
            const frame = track.closest('.carousel-frame');
            const prev = frame.querySelector('.carousel-edge-btn--prev');
            const next = frame.querySelector('.carousel-edge-btn--next');
            return {
                scrollLeft: Math.round(track.scrollLeft),
                prevHidden: prev.classList.contains('is-hidden'),
                nextHidden: next.classList.contains('is-hidden'),
                prevVisibleStyle: getComputedStyle(prev).visibility
            };
        }""",
        track_id,
    )
    print(f"EDGE_END   [{label} #{track_id}]=", end_state)
    assert end_state["prevHidden"] is False, f"Prev should be visible at end in #{track_id}"
    assert end_state["nextHidden"] is True, f"Next should be hidden at end in #{track_id}"
    assert end_state["prevVisibleStyle"] == "visible"


def wait_and_check_videos(page, label: str) -> None:
    vids = page.evaluate(
        """async () => {
            const list = Array.from(document.querySelectorAll('video'));
            for (const v of list) {
                v.scrollIntoView({ block: 'center' });
                if (v.preload !== 'auto') v.preload = 'auto';
                await v.play().catch(() => {});
            }
            return list.map(v => ({
                src: (v.currentSrc || v.querySelector('source')?.src || '').split('/').pop(),
                w: v.videoWidth,
                h: v.videoHeight,
                ready: v.readyState
            }));
        }"""
    )
    # Give videos a moment after scrollIntoView if just triggered
    if any(v["ready"] < 2 or v["w"] == 0 for v in vids):
        page.wait_for_timeout(1200)
        vids = page.evaluate(
            """() => Array.from(document.querySelectorAll('video')).map(v => ({
                src: (v.currentSrc || v.querySelector('source')?.src || '').split('/').pop(),
                w: v.videoWidth,
                h: v.videoHeight,
                ready: v.readyState
            }))"""
        )
    print(f"VIDEOS [{label}]=", vids)
    assert vids, f"Expected >= 1 video on {label}"
    assert all(v["w"] > 0 and v["ready"] >= 2 for v in vids), f"Unready video on {label}: {vids}"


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
                    navText,
                    homeIphoneCards: document.querySelectorAll('#home-iphones .product-card').length,
                    hasRedundantCarousels: Boolean(
                        document.getElementById('home-airpods') ||
                        document.getElementById('home-watch') ||
                        document.getElementById('home-mac-ipad')
                    ),
                    hasShowcases: ['showcase-iphone', 'showcase-airpods', 'showcase-watch', 'showcase-macbook', 'showcase-ipad']
                        .every(id => Boolean(document.getElementById(id)))
                };
            }"""
        )
        print("DESK_HOME_METRICS=", desk_metrics)
        assert "apple store" not in desk_metrics["h1Text"].lower()
        assert desk_metrics["copyBottom"] <= desk_metrics["stageTop"]
        assert desk_metrics["homeIphoneCards"] == 6
        assert desk_metrics["hasRedundantCarousels"] is False
        assert desk_metrics["hasShowcases"] is True
        page.screenshot(path=str(OUT_DIR / "desk_home_hero.png"))

        wait_and_check_videos(page, "desk:index.html")
        page.locator("#showcase-iphone").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        page.screenshot(path=str(OUT_DIR / "desk_home_highlights.png"))

        page.locator("#showcase-macbook").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        page.screenshot(path=str(OUT_DIR / "desk_home_mac_ipad.png"))

        verify_smart_edge_arrows(page, "home-iphones", "desk")
        check_page_health(page, "desk:index.html")

        # Category pages on Desktop
        for pg in CAT_PAGES:
            page.goto(f"{BASE_URL}/{pg}", wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(850)
            assert page.locator("#cat-grid").count() == 0, f"#cat-grid should not exist on {pg}"
            wait_and_check_videos(page, f"desk:{pg}")
            check_page_health(page, f"desk:{pg}")

            if pg == "iphones.html":
                counts = page.evaluate(
                    """() => ({
                        novos: document.querySelectorAll('#cat-carousel-novo .product-card').length,
                        seminovos: document.querySelectorAll('#cat-carousel-seminovo .product-card').length
                    })"""
                )
                print("DESK_IPHONES_COUNTS=", counts)
                assert counts["novos"] == 7 and counts["seminovos"] == 3
                verify_smart_edge_arrows(page, "cat-carousel-novo", "desk")
                # Reset to start for clean screenshot
                page.evaluate("document.getElementById('cat-carousel-novo').scrollLeft = 0")
                page.wait_for_timeout(300)
                page.locator("#cat-row-novo").scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                page.screenshot(path=str(OUT_DIR / "desk_iphones.png"))
            elif pg == "macbooks.html":
                page.screenshot(path=str(OUT_DIR / "desk_macbooks.png"))
            elif pg == "ipads.html":
                page.screenshot(path=str(OUT_DIR / "desk_ipads.png"))

        # Modal check on ipads.html
        page.goto(f"{BASE_URL}/ipads.html", wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(500)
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
        assert mob_metrics["copyBottom"] <= mob_metrics["stageTop"]
        assert mob_metrics["waBottom"] <= 844
        mpage.screenshot(path=str(OUT_DIR / "mob_home_hero.png"))

        verify_smart_edge_arrows(mpage, "home-iphones", "mob")
        mpage.evaluate("document.getElementById('home-iphones').scrollLeft = 0")
        mpage.wait_for_timeout(300)
        mpage.locator("#home-iphones").scroll_into_view_if_needed()
        mpage.wait_for_timeout(300)
        mpage.screenshot(path=str(OUT_DIR / "mob_home_carousel.png"))
        check_page_health(mpage, "mob:index.html")

        for pg in CAT_PAGES:
            mpage.goto(f"{BASE_URL}/{pg}", wait_until="networkidle", timeout=30000)
            mpage.wait_for_timeout(750)
            assert mpage.locator("#cat-grid").count() == 0, f"#cat-grid on mob:{pg}"
            check_page_health(mpage, f"mob:{pg}")
            if pg == "iphones.html":
                mpage.locator("#cat-row-novo").scroll_into_view_if_needed()
                mpage.wait_for_timeout(300)
                mpage.screenshot(path=str(OUT_DIR / "mob_iphones.png"))
                verify_smart_edge_arrows(mpage, "cat-carousel-novo", "mob")
                mpage.locator("#cat-row-novo").scroll_into_view_if_needed()
                mpage.wait_for_timeout(300)
                mpage.screenshot(path=str(OUT_DIR / "mob_iphones_scrolled.png"))

        print(f"ALL_QA_PASSED CONSOLE_ERRORS={console_errors}")
        assert not console_errors
        mctx.close()
        browser.close()


if __name__ == "__main__":
    run_qa()
