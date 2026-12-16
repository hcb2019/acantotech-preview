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

import json
import urllib.parse
import urllib.request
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


def verify_seo_geo_aeo(page, fname: str, expected_products: int = 0) -> None:
    seo = page.evaluate(
        """() => {
            const can = document.querySelector('link[rel="canonical"]')?.href || '';
            const ogImg = document.querySelector('meta[property="og:image"]')?.content || '';
            const geo = document.querySelector('meta[name="geo.region"]')?.content || '';
            const ldRaw = document.querySelector('script[type="application/ld+json"]')?.textContent || '';
            const visibleFaqs = document.querySelectorAll('.faq-item').length;
            const relMe = document.querySelector('a[href*="instagram.com/acantotechrj"]')?.getAttribute('rel') || '';
            return { can, ogImg, geo, ldRaw, visibleFaqs, relMe };
        }"""
    )
    assert seo["can"].startswith("https://hcb2019.github.io/acantotech-preview/"), f"Bad canonical on {fname}"
    assert seo["ogImg"].endswith("/assets/brand/og-share.jpg"), f"Bad og:image on {fname}"
    assert seo["geo"] == "BR-RJ", f"Missing geo.region BR-RJ on {fname}"
    assert "me" in seo["relMe"].split(), f"Missing rel=me Instagram entity link on {fname}"

    data = json.loads(seo["ldRaw"])
    assert data.get("@context") == "https://schema.org" and isinstance(data.get("@graph"), list)
    faq_nodes = [n for n in data["@graph"] if n.get("@type") == "FAQPage"]
    assert len(faq_nodes) == 1, f"Missing FAQPage in JSON-LD on {fname}"
    schema_faqs = len(faq_nodes[0].get("mainEntity") or [])
    assert schema_faqs == seo["visibleFaqs"] and schema_faqs >= 4, (
        f"FAQPage parity mismatch on {fname}: schema={schema_faqs} visible={seo['visibleFaqs']}"
    )
    if expected_products > 0:
        coll = [n for n in data["@graph"] if n.get("@type") == "CollectionPage"]
        assert len(coll) == 1
        prod_count = len((coll[0].get("mainEntity") or {}).get("itemListElement") or [])
        assert prod_count == expected_products, f"Product schema count mismatch on {fname}: {prod_count} != {expected_products}"
    print(f"SEO_GEO_AEO_OK [{fname}] faqs={schema_faqs} products={expected_products}")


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


def verify_hero_links(page, label: str) -> None:
    links = page.evaluate(
        """() => Array.from(document.querySelectorAll('#hero-ecosystem-stage .hero-plane')).map(el => {
            const r = el.getBoundingClientRect();
            return {
                tag: el.tagName,
                href: el.getAttribute('href'),
                pe: getComputedStyle(el).pointerEvents,
                w: Math.round(r.width),
                h: Math.round(r.height)
            };
        })"""
    )
    print(f"HERO_LINKS [{label}]=", links)
    expected = ["macbooks.html", "ipads.html", "watch.html", "iphones.html", "airpods.html"]
    assert [l["href"] for l in links] == expected
    assert all(l["tag"] == "A" and l["pe"] == "auto" and l["w"] > 40 and l["h"] > 40 for l in links)


def verify_anchor_alignment(page, click_selector: str, target_section: str, label: str, shot_name: str | None = None) -> None:
    page.locator(click_selector).click()
    page.wait_for_timeout(1650)
    metrics = page.evaluate(
        """(secSel) => {
            const header = document.getElementById('site-header');
            const heading = document.querySelector(secSel + ' .display-title');
            const headerBottom = Math.round(header.getBoundingClientRect().bottom);
            const headingTop = Math.round(heading.getBoundingClientRect().top);
            const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
            return {
                headerBottom,
                headingTop,
                gap: headingTop - headerBottom,
                scrollY: Math.round(window.scrollY),
                atBottomClamp: Math.round(window.scrollY) >= Math.round(maxScroll) - 4
            };
        }""",
        target_section,
    )
    print(f"ANCHOR_ALIGN [{label} {click_selector}]=", metrics)
    if not metrics["atBottomClamp"]:
        assert metrics["headerBottom"] <= metrics["headingTop"] <= metrics["headerBottom"] + 40, (
            f"Misaligned anchor {target_section} ({label}): {metrics}"
        )
    if shot_name:
        page.screenshot(path=str(OUT_DIR / shot_name))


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

        verify_hero_links(page, "desk")
        verify_anchor_alignment(page, 'a[href="#categorias"]', "#categorias", "desk", "desk_after_explore_cat.png")
        page.evaluate("window.scrollTo({ top: 0, behavior: 'auto' })")
        page.wait_for_timeout(300)

        wait_and_check_videos(page, "desk:index.html")
        page.locator("#showcase-iphone").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        page.screenshot(path=str(OUT_DIR / "desk_home_highlights.png"))

        page.locator("#showcase-macbook").scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        page.screenshot(path=str(OUT_DIR / "desk_home_mac_ipad.png"))

        verify_smart_edge_arrows(page, "home-iphones", "desk")
        verify_seo_geo_aeo(page, "index.html")
        check_page_health(page, "desk:index.html")

        # Verify static discovery files served locally
        for static_f in ("robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt", "site.webmanifest", "assets/brand/og-share.jpg"):
            with urllib.request.urlopen(f"{BASE_URL}/{static_f}", timeout=10) as r:
                assert r.status == 200, f"Bad status for {static_f}"
        print("ROOT_DISCOVERY_FILES_200_OK")

        expected_cat_counts = {
            "iphones.html": 10,
            "ipads.html": 1,
            "macbooks.html": 2,
            "airpods.html": 3,
            "watch.html": 5,
        }

        # Category pages on Desktop
        for pg in CAT_PAGES:
            page.goto(f"{BASE_URL}/{pg}", wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(850)
            assert page.locator("#cat-grid").count() == 0, f"#cat-grid should not exist on {pg}"
            verify_seo_geo_aeo(page, pg, expected_cat_counts[pg])
            wait_and_check_videos(page, f"desk:{pg}")
            check_page_health(page, f"desk:{pg}")

            if pg == "iphones.html":
                assert page.locator("#cat-condition-tabs").count() == 0, "#cat-condition-tabs should be removed"
                page.screenshot(path=str(OUT_DIR / "desk_iphones_top.png"))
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
                page.locator("#duvidas-categoria").scroll_into_view_if_needed()
                page.wait_for_timeout(300)
                page.screenshot(path=str(OUT_DIR / "desk_iphones_faq.png"))
            elif pg == "macbooks.html":
                page.screenshot(path=str(OUT_DIR / "desk_macbooks.png"))
            elif pg == "ipads.html":
                page.screenshot(path=str(OUT_DIR / "desk_ipads.png"))
            elif pg == "watch.html":
                assert page.locator("#cat-carousel .product-card").count() == 5
                # Click every swatch on Series 12 and Series 11 to verify all 21 watch cutouts load cleanly
                for cid in ("card-apple-watch-series-12", "card-apple-watch-series-11"):
                    sw_count = page.locator(f"#{cid} .swatch-btn").count()
                    for idx in range(sw_count):
                        page.locator(f"#{cid} .swatch-btn").nth(idx).click()
                        page.wait_for_timeout(120)
                        nat_w = page.evaluate(f"document.querySelector('#{cid} .product-media img').naturalWidth")
                        assert nat_w > 100, f"Broken swatch {idx} on {cid}"
                    page.locator(f"#{cid} .swatch-btn").first.click()
                page.wait_for_timeout(200)
                page.screenshot(path=str(OUT_DIR / "desk_watch_page.png"))
                verify_smart_edge_arrows(page, "cat-carousel", "desk")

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
        verify_hero_links(mpage, "mob")
        hint_state = mpage.evaluate(
            """() => {
                const h = document.getElementById('hero-tap-hint');
                return {
                    exists: Boolean(h),
                    dismissed: h ? h.classList.contains('is-dismissed') : true,
                    pe: h ? getComputedStyle(h).pointerEvents : ''
                };
            }"""
        )
        print("MOB_TAP_HINT_INITIAL=", hint_state)
        assert hint_state["exists"] and not hint_state["dismissed"] and hint_state["pe"] == "none"
        mpage.screenshot(path=str(OUT_DIR / "mob_home_hero_hint.png"))

        # Simulate touchstart / slide onto MacBook hero icon
        touch_state = mpage.evaluate(
            """() => {
                const mac = document.querySelector('#hero-ecosystem-stage .hero-plane--mac');
                const stage = document.getElementById('hero-ecosystem-stage');
                const rect = mac.getBoundingClientRect();
                const cx = rect.left + rect.width * 0.5;
                const cy = rect.top + rect.height * 0.5;
                const t = new Touch({ identifier: 1, target: mac, clientX: cx, clientY: cy });
                stage.dispatchEvent(new TouchEvent('touchmove', { touches: [t], targetTouches: [t], changedTouches: [t], bubbles: true }));
                return {
                    macActive: mac.classList.contains('is-touch-active'),
                    hintDismissed: document.getElementById('hero-tap-hint').classList.contains('is-dismissed')
                };
            }"""
        )
        print("MOB_HERO_TOUCH_GOLD=", touch_state)
        assert touch_state["macActive"] is True and touch_state["hintDismissed"] is True
        mpage.wait_for_timeout(240)
        mpage.screenshot(path=str(OUT_DIR / "mob_hero_touch_gold.png"))
        mpage.evaluate("document.getElementById('hero-ecosystem-stage').dispatchEvent(new TouchEvent('touchend', { bubbles: true }))")
        mpage.wait_for_timeout(300)

        verify_anchor_alignment(mpage, 'a[href="#categorias"]', "#categorias", "mob", "mob_after_explore_cat.png")
        verify_anchor_alignment(mpage, '#mobile-bottom-nav a[href="index.html#duvidas"]', "#duvidas", "mob")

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

            top_fold = mpage.evaluate(
                """() => {
                    const card = document.querySelector('.model-carousel .product-card');
                    return {
                        firstCardTop: card ? Math.round(card.getBoundingClientRect().top) : -1,
                        scrollY: Math.round(window.scrollY)
                    };
                }"""
            )
            print(f"MOB_ABOVE_FOLD [mob:{pg}]=", top_fold)
            assert 0 < top_fold["firstCardTop"] < 420, f"First card too low on mob:{pg}: {top_fold}"

            shot_map = {
                "iphones.html": "mob_iphones_top.png",
                "ipads.html": "mob_ipads_top.png",
                "macbooks.html": "mob_macbooks_top.png",
                "airpods.html": "mob_airpods_top.png",
                "watch.html": "mob_watch_top.png",
            }
            mpage.screenshot(path=str(OUT_DIR / shot_map[pg]))

            if pg == "iphones.html":
                assert mpage.locator("#cat-condition-tabs").count() == 0
                inline_metrics = mpage.evaluate(
                    """() => {
                        const h1 = document.querySelector('.cat-hero-title').getBoundingClientRect();
                        const sr = document.getElementById('cat-search').getBoundingClientRect();
                        const h1Mid = h1.top + h1.height * 0.5;
                        const srMid = sr.top + sr.height * 0.5;
                        return {
                            h1Mid: Math.round(h1Mid),
                            srMid: Math.round(srMid),
                            dy: Math.round(Math.abs(srMid - h1Mid)),
                            srRight: Math.round(sr.right)
                        };
                    }"""
                )
                print("MOB_INLINE_SEARCH=", inline_metrics)
                assert inline_metrics["dy"] < 28, f"Inline search wrapped onto another row: {inline_metrics}"
                assert inline_metrics["srRight"] <= 390

                # Test live inline search filtering & restore
                mpage.fill("#cat-search", "15")
                mpage.wait_for_timeout(200)
                search_counts = mpage.evaluate(
                    """() => ({
                        novosHidden: document.getElementById('cat-row-novo').classList.contains('is-hidden'),
                        semiCount: document.querySelectorAll('#cat-carousel-seminovo .product-card').length
                    })"""
                )
                print("MOB_SEARCH_15=", search_counts)
                assert search_counts["novosHidden"] is True and search_counts["semiCount"] >= 2
                mpage.fill("#cat-search", "")
                mpage.wait_for_timeout(200)
                assert mpage.locator("#cat-carousel-novo .product-card").count() == 7
                assert mpage.locator("#cat-carousel-seminovo .product-card").count() == 3

                verify_smart_edge_arrows(mpage, "cat-carousel-novo", "mob")
                mpage.locator("#cat-row-novo").scroll_into_view_if_needed()
                mpage.wait_for_timeout(300)
                mpage.screenshot(path=str(OUT_DIR / "mob_iphones_scrolled.png"))

        # Test clicking the iPhone product in the hero navigates cleanly to iphones.html
        mpage.goto(f"{BASE_URL}/index.html", wait_until="networkidle", timeout=30000)
        mpage.wait_for_timeout(500)
        mpage.locator('#hero-ecosystem-stage .hero-plane--iphone').click()
        mpage.wait_for_url("**/iphones.html", timeout=8000)
        print("HERO_IPHONE_TAP_NAVIGATION_OK url=", mpage.url)

        print(f"ALL_QA_PASSED CONSOLE_ERRORS={console_errors}")
        assert not console_errors
        mctx.close()
        browser.close()


if __name__ == "__main__":
    run_qa()
