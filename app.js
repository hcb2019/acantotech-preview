(function () {
  'use strict';

  const catalog = window.ACANTO_CATALOG;
  if (!catalog) return;

  const params = new URLSearchParams(window.location.search);
  const mediaReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const reducedMotion = params.get('reducedMotion') === '1' || mediaReduce.matches;

  const pageType = document.body.getAttribute('data-page') || 'home';
  const pageCategory = document.body.getAttribute('data-category') || '';

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  // ---------------------------------------------------------------------------
  // 1. Wire WhatsApp CTAs & Anchor Smooth Scroll
  // ---------------------------------------------------------------------------
  const headerWaEl = document.getElementById('header-wa-link');
  const heroWaEl = document.getElementById('hero-wa-btn');
  const footerWaEl = document.getElementById('footer-wa-link');
  const bentoVipEl = document.getElementById('bento-vip-link');
  const mobileWaNavEl = document.getElementById('mobile-wa-nav');

  if (headerWaEl) headerWaEl.href = catalog.buildGeneralWhatsAppUrl();
  if (heroWaEl) heroWaEl.href = catalog.buildGeneralWhatsAppUrl('iPhone 18 Pro max');
  if (footerWaEl) footerWaEl.href = catalog.buildGeneralWhatsAppUrl('Atendimento Acanto Tech');
  if (bentoVipEl) bentoVipEl.href = catalog.buildGeneralWhatsAppUrl('Atendimento personalizado');
  if (mobileWaNavEl) mobileWaNavEl.href = catalog.buildGeneralWhatsAppUrl();

  document.querySelectorAll('[data-wa-product]').forEach(function (el) {
    const pid = el.getAttribute('data-wa-product');
    const prod = catalog.PRODUCTS.find(function (item) { return item.id === pid; });
    if (prod) el.href = catalog.buildWhatsAppUrl(prod);
  });

  function normalizePagePath(pathname) {
    return (pathname || '/').replace(/\/index\.html$/i, '/');
  }

  function scrollToSectionTop(targetEl, instant) {
    if (!targetEl) return;
    const headerEl = document.getElementById('site-header');
    const headerH = headerEl ? Math.round(headerEl.getBoundingClientRect().height) : 64;
    const contentEl = targetEl.querySelector('.section-header-split, .display-title, .section-container') || targetEl;
    const targetTop = Math.max(0, Math.round(window.scrollY + contentEl.getBoundingClientRect().top - headerH - 14));
    window.scrollTo({
      top: targetTop,
      behavior: (instant || reducedMotion) ? 'auto' : 'smooth'
    });
  }

  document.querySelectorAll('a[href*="#"]').forEach(function (anchor) {
    anchor.addEventListener('click', function (ev) {
      const rawHref = anchor.getAttribute('href');
      if (!rawHref || rawHref === '#' || rawHref.indexOf('#produto-') !== -1) return;
      let linkUrl;
      try {
        linkUrl = new URL(anchor.href, window.location.href);
      } catch (e) {
        return;
      }
      if (!linkUrl.hash || linkUrl.origin !== window.location.origin) return;
      if (normalizePagePath(linkUrl.pathname) !== normalizePagePath(window.location.pathname)) return;
      const targetEl = document.querySelector(linkUrl.hash);
      if (targetEl) {
        ev.preventDefault();
        scrollToSectionTop(targetEl, false);
        if (window.history && window.history.replaceState) {
          window.history.replaceState(null, '', linkUrl.hash);
        }
      }
    });
  });

  // ---------------------------------------------------------------------------
  // 2. Hero Interactive Color Switcher & Multi-Plane Depth Parallax
  // ---------------------------------------------------------------------------
  const heroPhoneImg = document.getElementById('hero-phone-img');
  const heroColorName = document.getElementById('hero-color-name');
  const heroSwatches = document.getElementById('hero-swatches');

  if (heroSwatches && heroPhoneImg) {
    heroSwatches.addEventListener('click', function (ev) {
      const btn = ev.target.closest('.swatch-btn[data-color]');
      if (!btn) return;
      const colorName = btn.getAttribute('data-color');
      const imgPath = btn.getAttribute('data-img');
      heroSwatches.querySelectorAll('.swatch-btn').forEach(function (b) {
        b.classList.toggle('is-active', b === btn);
      });
      if (heroColorName) heroColorName.textContent = colorName;
      if (imgPath) heroPhoneImg.src = imgPath;

      const flagship = catalog.PRODUCTS.find(function (p) { return p.id === 'iphone-18-pro-max'; });
      if (flagship && heroWaEl) {
        const sel = catalog.getDefaultSelection(flagship);
        sel.color = colorName;
        heroWaEl.href = catalog.buildWhatsAppUrl(flagship, sel);
      }
    });
  }

  const heroStageEl = document.getElementById('hero-ecosystem-stage');
  const heroTapHintEl = document.getElementById('hero-tap-hint');
  const heroPlanes = Array.prototype.slice.call(document.querySelectorAll('.hero-plane[data-depth]'));
  const zoomEls = Array.prototype.slice.call(document.querySelectorAll('.js-scroll-zoom'));

  let clearTouchTimer = null;
  function setActiveHeroPlane(planeEl) {
    heroPlanes.forEach(function (p) {
      p.classList.toggle('is-touch-active', Boolean(planeEl && p === planeEl));
    });
    if (planeEl && heroTapHintEl) {
      heroTapHintEl.classList.add('is-dismissed');
    }
  }

  if (heroStageEl && heroPlanes.length) {
    heroStageEl.addEventListener('touchstart', function (ev) {
      if (clearTouchTimer) {
        clearTimeout(clearTouchTimer);
        clearTouchTimer = null;
      }
      const plane = ev.target && ev.target.closest ? ev.target.closest('.hero-plane') : null;
      setActiveHeroPlane(plane);
    }, { passive: true });

    heroStageEl.addEventListener('touchmove', function (ev) {
      if (!ev.touches || !ev.touches.length) return;
      const touch = ev.touches[0];
      const hitEl = document.elementFromPoint(touch.clientX, touch.clientY);
      const plane = hitEl && hitEl.closest ? hitEl.closest('.hero-plane') : null;
      setActiveHeroPlane(plane);
    }, { passive: true });

    function releaseTouchHighlight() {
      if (clearTouchTimer) clearTimeout(clearTouchTimer);
      clearTouchTimer = setTimeout(function () {
        setActiveHeroPlane(null);
      }, 220);
    }

    heroStageEl.addEventListener('touchend', releaseTouchHighlight, { passive: true });
    heroStageEl.addEventListener('touchcancel', releaseTouchHighlight, { passive: true });

    heroPlanes.forEach(function (plane) {
      plane.addEventListener('pointerenter', function () {
        if (heroTapHintEl) heroTapHintEl.classList.add('is-dismissed');
      });
    });
  }

  let pointerX = 0;
  let pointerY = 0;
  if (!reducedMotion && heroPlanes.length && window.matchMedia('(pointer: fine)').matches) {
    window.addEventListener('pointermove', function (ev) {
      pointerX = (ev.clientX / (window.innerWidth || 1440) - 0.5) * 2;
      pointerY = (ev.clientY / (window.innerHeight || 900) - 0.5) * 2;
      requestScrollFrame();
    }, { passive: true });
  }

  function updateScrollChoreography() {
    if (heroTapHintEl && window.scrollY > 120) {
      heroTapHintEl.classList.add('is-dismissed');
    }
    if (reducedMotion) return;
    const vh = window.innerHeight || 900;

    if (heroPlanes.length) {
      const heroProgress = clamp(window.scrollY / vh, 0, 1);
      heroPlanes.forEach(function (plane) {
        const depth = parseFloat(plane.getAttribute('data-depth')) || 0.8;
        const yScroll = heroProgress * -36 * depth;
        const xPtr = pointerX * 12 * depth;
        const yPtr = pointerY * 7 * depth;
        const sc = lerp(1, 1 - 0.03 * depth, heroProgress);
        plane.style.transform =
          'translate3d(' + xPtr.toFixed(1) + 'px, ' + (yScroll + yPtr).toFixed(1) + 'px, 0) scale(' + sc.toFixed(3) + ')';
      });
    }

    zoomEls.forEach(function (el) {
      const rect = el.getBoundingClientRect();
      const progress = clamp(1 - Math.abs(rect.top + rect.height * 0.5 - vh * 0.5) / (vh * 0.85), 0, 1);
      const sc = lerp(0.95, 1.0, progress);
      el.style.transform = 'scale(' + sc.toFixed(4) + ')';
    });
  }

  let rafPending = false;
  function requestScrollFrame() {
    if (rafPending) return;
    rafPending = true;
    requestAnimationFrame(function () {
      rafPending = false;
      updateScrollChoreography();
    });
  }

  if (heroPlanes.length || zoomEls.length) {
    window.addEventListener('scroll', requestScrollFrame, { passive: true });
    window.addEventListener('resize', requestScrollFrame);
  }

  // ---------------------------------------------------------------------------
  // 3. Smart Video Preload & Vivid Frame Manager
  // ---------------------------------------------------------------------------
  const videos = document.querySelectorAll('.cinema-video');
  videos.forEach(function (v) {
    v.muted = true;
    v.playsInline = true;
    v.loop = true;
    const poster = v.getAttribute('poster') || '';
    if (
      poster.indexOf('watch-titanium') !== -1 ||
      poster.indexOf('airpods') !== -1 ||
      poster.indexOf('watch-refraction') !== -1 ||
      poster.indexOf('iphone-poster') !== -1 ||
      poster.indexOf('ipad-poster') !== -1
    ) {
      v.addEventListener('loadedmetadata', function () {
        const targetSec =
          poster.indexOf('watch-titanium') !== -1
            ? 2.0
            : poster.indexOf('watch-refraction') !== -1
              ? 0.9
              : poster.indexOf('iphone-poster') !== -1
                ? 1.0
                : poster.indexOf('ipad-poster') !== -1
                  ? 1.2
                  : 1.8;
        if (v.currentTime < 0.6 && v.duration > targetSec + 0.5) {
          v.currentTime = targetSec;
        }
      }, { once: true });
    }
  });

  if (typeof IntersectionObserver !== 'undefined') {
    const vidObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        const vid = entry.target;
        if (entry.isIntersecting) {
          if (vid.preload !== 'auto') vid.preload = 'auto';
          vid.play().catch(function () {});
        } else {
          vid.pause();
        }
      });
    }, { threshold: 0.01, rootMargin: '260px 0px' });
    videos.forEach(function (v) { vidObs.observe(v); });
  } else {
    videos.forEach(function (v) {
      v.preload = 'auto';
      v.play().catch(function () {});
    });
  }

  // ---------------------------------------------------------------------------
  // 4. Mobile Category Bottom Sheet (#category-sheet)
  // ---------------------------------------------------------------------------
  const catSheetEl = document.getElementById('category-sheet');
  const openCatSheetBtn = document.getElementById('open-cat-sheet-btn');
  const closeCatSheetBtn = document.getElementById('cat-sheet-close');

  if (openCatSheetBtn && catSheetEl) {
    openCatSheetBtn.addEventListener('click', function () {
      if (!catSheetEl.open) catSheetEl.showModal();
    });
  }
  if (closeCatSheetBtn && catSheetEl) {
    closeCatSheetBtn.addEventListener('click', function () {
      catSheetEl.close();
    });
    catSheetEl.addEventListener('click', function (ev) {
      if (ev.target === catSheetEl) catSheetEl.close();
    });
  }

  // ---------------------------------------------------------------------------
  // 5. Shared Card Factory & Lateral Model Carousels
  // ---------------------------------------------------------------------------
  const cardSelections = {};
  catalog.PRODUCTS.forEach(function (prod) {
    cardSelections[prod.id] = catalog.getDefaultSelection(prod);
  });

  function createWhatsAppIcon() {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('width', '15');
    svg.setAttribute('height', '15');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('fill', 'currentColor');
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute(
      'd',
      'M12.04 2C6.51 2 2 6.51 2 12.04c0 1.98.58 3.91 1.68 5.56L2.5 22l4.56-1.16c1.58.86 3.35 1.31 5.16 1.31h.01c5.53 0 10.04-4.51 10.04-10.04C22.27 6.51 17.57 2 12.04 2zm5.84 14.23c-.25.7-1.45 1.33-2 1.41-.51.08-1.16.11-1.87-.11-.43-.14-.98-.32-1.69-.63-2.97-1.28-4.91-4.27-5.06-4.47-.15-.2-1.21-1.61-1.21-3.07 0-1.46.76-2.18 1.03-2.48.27-.3.59-.37.79-.37.2 0 .39 0 .56.01.18.01.42-.07.66.5.25.6.84 2.06.91 2.21.08.15.13.33.02.53-.1.2-.15.33-.3.5-.15.17-.31.38-.45.51-.15.15-.3.31-.13.61.18.3.78 1.29 1.67 2.09 1.15 1.03 2.12 1.35 2.42 1.5.3.15.48.13.66-.08.18-.2.76-.89.96-1.19.2-.3.4-.25.68-.15.28.1 1.77.83 2.07.98.3.15.5.23.58.35.08.13.08.73-.17 1.43z'
    );
    svg.appendChild(path);
    return svg;
  }

  function createProductCard(product, idPrefix) {
    const sel = cardSelections[product.id];
    const activeColorObj =
      (product.colors || []).find(function (c) { return c.name === sel.color; }) ||
      (product.colors && product.colors[0]);

    const card = document.createElement('article');
    card.className = 'product-card';
    card.id = (idPrefix || 'card-') + product.id;

    const topRow = document.createElement('div');
    topRow.className = 'product-card-top';
    const meta = document.createElement('p');
    meta.className = 'product-meta';
    meta.textContent = product.categoryLabel;
    const condTag = document.createElement('span');
    condTag.className = 'product-cond-tag';
    condTag.textContent = product.condition;
    topRow.appendChild(meta);
    topRow.appendChild(condTag);
    card.appendChild(topRow);

    const mediaBtn = document.createElement('div');
    mediaBtn.className = 'product-media';
    mediaBtn.setAttribute('role', 'button');
    mediaBtn.setAttribute('tabindex', '0');
    mediaBtn.setAttribute('aria-label', 'Ver detalhes de ' + product.name);

    const img = document.createElement('img');
    img.src = activeColorObj ? activeColorObj.image : product.image;
    img.alt = product.name;
    img.loading = 'lazy';
    img.width = 480;
    img.height = 360;
    mediaBtn.appendChild(img);

    mediaBtn.addEventListener('click', function () {
      openProductModal(product.id);
    });
    mediaBtn.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter' || ev.key === ' ') {
        ev.preventDefault();
        openProductModal(product.id);
      }
    });
    card.appendChild(mediaBtn);

    const colorRow = document.createElement('div');
    colorRow.className = 'product-color-row';
    const swatchesWrap = document.createElement('div');
    swatchesWrap.className = 'product-swatches';
    const colorLabel = document.createElement('span');
    colorLabel.className = 'product-active-color';
    colorLabel.textContent = activeColorObj ? activeColorObj.name : '';

    const waLink = document.createElement('a');
    waLink.className = 'btn-whatsapp';
    waLink.target = '_blank';
    waLink.rel = 'noopener noreferrer';
    waLink.href = catalog.buildWhatsAppUrl(product, sel);
    waLink.appendChild(createWhatsAppIcon());
    waLink.appendChild(document.createTextNode('Compre agora'));

    (product.colors || []).forEach(function (c) {
      const sw = document.createElement('button');
      sw.type = 'button';
      sw.className = 'swatch-btn' + (sel.color === c.name ? ' is-active' : '');
      sw.style.backgroundColor = c.hex;
      sw.setAttribute('aria-label', 'Cor ' + c.name + ' para ' + product.name);
      sw.setAttribute('title', c.name);
      sw.addEventListener('click', function () {
        sel.color = c.name;
        img.src = c.image;
        colorLabel.textContent = c.name;
        swatchesWrap.querySelectorAll('.swatch-btn').forEach(function (b) {
          b.classList.remove('is-active');
        });
        sw.classList.add('is-active');
        waLink.href = catalog.buildWhatsAppUrl(product, sel);
      });
      swatchesWrap.appendChild(sw);
    });

    colorRow.appendChild(swatchesWrap);
    colorRow.appendChild(colorLabel);
    card.appendChild(colorRow);

    const title = document.createElement('h3');
    title.className = 'product-title';
    title.textContent = product.name;
    card.appendChild(title);

    const subParts = [];
    if (product.options && product.options.length) {
      const optLast = product.options[product.options.length - 1];
      if (optLast.values && optLast.values.length) {
        const vals = optLast.values.map(function (v) { return v.label; });
        subParts.push(vals.length > 1 ? vals[0] + ' a ' + vals[vals.length - 1] : vals[0]);
      }
    }
    if (product.colors && product.colors.length) {
      subParts.push(product.colors.length === 1 ? product.colors[0].name : product.colors.length + ' cores');
    }
    subParts.push('Pronta entrega');

    const subMeta = document.createElement('p');
    subMeta.className = 'product-submeta';
    subMeta.textContent = subParts.join(' · ');
    card.appendChild(subMeta);

    const actions = document.createElement('div');
    actions.className = 'product-actions';

    const detailsBtn = document.createElement('button');
    detailsBtn.type = 'button';
    detailsBtn.className = 'btn-secondary';
    detailsBtn.setAttribute('aria-label', 'Ver detalhes de ' + product.name);
    detailsBtn.textContent = 'Detalhes';
    detailsBtn.addEventListener('click', function () {
      openProductModal(product.id);
    });

    actions.appendChild(waLink);
    actions.appendChild(detailsBtn);
    card.appendChild(actions);

    return card;
  }

  // Populate Home Page Lateral Carousels ([data-carousel-cat])
  document.querySelectorAll('.model-carousel[data-carousel-cat]').forEach(function (track) {
    const cats = track.getAttribute('data-carousel-cat').split(',').map(function (s) { return s.trim(); });
    const limit = parseInt(track.getAttribute('data-carousel-limit') || '0', 10);
    let items = catalog.PRODUCTS.filter(function (p) { return cats.indexOf(p.category) !== -1; });
    if (limit > 0) items = items.slice(0, limit);
    items.forEach(function (prod) {
      track.appendChild(createProductCard(prod, 'carousel-'));
    });
  });

  // Smart Floating Edge Carousel Arrows (auto-hide at start/end or when no overflow)
  const carouselFrames = [];

  function syncCarouselEdges(frame) {
    const track = frame.querySelector('.model-carousel');
    const prevBtn = frame.querySelector('.carousel-edge-btn--prev');
    const nextBtn = frame.querySelector('.carousel-edge-btn--next');
    if (!track || !prevBtn || !nextBtn) return;

    const maxScroll = Math.max(0, track.scrollWidth - track.clientWidth);
    const hasOverflow = maxScroll > 4;
    const atStart = !hasOverflow || track.scrollLeft <= 4;
    const atEnd = !hasOverflow || track.scrollLeft >= maxScroll - 4;

    prevBtn.classList.toggle('is-hidden', atStart);
    prevBtn.disabled = atStart;
    prevBtn.setAttribute('aria-hidden', atStart ? 'true' : 'false');

    nextBtn.classList.toggle('is-hidden', atEnd);
    nextBtn.disabled = atEnd;
    nextBtn.setAttribute('aria-hidden', atEnd ? 'true' : 'false');
  }

  function syncAllCarousels() {
    carouselFrames.forEach(syncCarouselEdges);
  }

  function bindCarouselFrame(frame) {
    const track = frame.querySelector('.model-carousel');
    const prevBtn = frame.querySelector('.carousel-edge-btn--prev');
    const nextBtn = frame.querySelector('.carousel-edge-btn--next');
    if (!track || !prevBtn || !nextBtn) return;

    carouselFrames.push(frame);

    prevBtn.addEventListener('click', function () {
      const step = Math.max(280, Math.round(track.clientWidth * 0.78));
      track.scrollBy({ left: -step, behavior: reducedMotion ? 'auto' : 'smooth' });
    });

    nextBtn.addEventListener('click', function () {
      const step = Math.max(280, Math.round(track.clientWidth * 0.78));
      track.scrollBy({ left: step, behavior: reducedMotion ? 'auto' : 'smooth' });
    });

    let scrollTicking = false;
    track.addEventListener('scroll', function () {
      if (scrollTicking) return;
      scrollTicking = true;
      requestAnimationFrame(function () {
        scrollTicking = false;
        syncCarouselEdges(frame);
      });
    }, { passive: true });

    requestAnimationFrame(function () {
      syncCarouselEdges(frame);
    });
  }

  document.querySelectorAll('.carousel-frame').forEach(bindCarouselFrame);
  window.addEventListener('resize', syncAllCarousels, { passive: true });
  window.addEventListener('load', syncAllCarousels);

  // ---------------------------------------------------------------------------
  // 6. Dedicated Category Page Controller (data-page="category")
  // ---------------------------------------------------------------------------
  if (pageType === 'category' && pageCategory) {
    const catCarouselEl = document.getElementById('cat-carousel');
    const catRowNovoEl = document.getElementById('cat-row-novo');
    const catCarouselNovoEl = document.getElementById('cat-carousel-novo');
    const catCountNovoEl = document.getElementById('cat-count-novo');
    const catRowSeminovoEl = document.getElementById('cat-row-seminovo');
    const catCarouselSeminovoEl = document.getElementById('cat-carousel-seminovo');
    const catCountSeminovoEl = document.getElementById('cat-count-seminovo');
    const catEmptyStateEl = document.getElementById('cat-empty-state');
    const catCountEl = document.getElementById('cat-count');
    const catCondTabs = document.getElementById('cat-condition-tabs');
    const catSearchEl = document.getElementById('cat-search');

    let activeCond = 'all';
    let queryText = '';

    function renderTrackItems(trackEl, list) {
      if (!trackEl) return;
      trackEl.innerHTML = '';
      list.forEach(function (prod) {
        trackEl.appendChild(createProductCard(prod, 'card-'));
      });
      trackEl.scrollLeft = 0;
    }

    function renderCategoryPage() {
      const q = queryText.trim().toLowerCase();
      const filtered = catalog.PRODUCTS.filter(function (p) {
        const catOk = p.category === pageCategory;
        const condOk = activeCond === 'all' || p.condition === activeCond;
        const textOk = !q || p.name.toLowerCase().includes(q) || (p.description || '').toLowerCase().includes(q);
        return catOk && condOk && textOk;
      });

      if (catCountEl) {
        catCountEl.textContent = filtered.length === 1 ? '1 modelo' : filtered.length + ' modelos';
      }

      if (catCarouselNovoEl || catCarouselSeminovoEl) {
        const novos = filtered.filter(function (p) { return p.condition === 'Novo'; });
        const seminovos = filtered.filter(function (p) { return p.condition === 'Seminovo'; });

        if (catRowNovoEl && catCarouselNovoEl) {
          catRowNovoEl.classList.toggle('is-hidden', novos.length === 0);
          renderTrackItems(catCarouselNovoEl, novos);
          if (catCountNovoEl) {
            catCountNovoEl.textContent = novos.length === 1 ? '1 modelo' : novos.length + ' modelos';
          }
        }

        if (catRowSeminovoEl && catCarouselSeminovoEl) {
          catRowSeminovoEl.classList.toggle('is-hidden', seminovos.length === 0);
          renderTrackItems(catCarouselSeminovoEl, seminovos);
          if (catCountSeminovoEl) {
            catCountSeminovoEl.textContent = seminovos.length === 1 ? '1 modelo' : seminovos.length + ' modelos';
          }
        }
      } else if (catCarouselEl) {
        renderTrackItems(catCarouselEl, filtered);
      }

      if (catEmptyStateEl) {
        catEmptyStateEl.classList.toggle('is-hidden', filtered.length > 0);
      }

      requestAnimationFrame(syncAllCarousels);
    }

    if (catCondTabs) {
      catCondTabs.addEventListener('click', function (ev) {
        const btn = ev.target.closest('.filter-chip[data-condition]');
        if (!btn) return;
        activeCond = btn.getAttribute('data-condition');
        catCondTabs.querySelectorAll('.filter-chip').forEach(function (b) {
          const active = b === btn;
          b.classList.toggle('is-active', active);
          b.setAttribute('aria-checked', active ? 'true' : 'false');
        });
        renderCategoryPage();
      });
    }

    if (catSearchEl) {
      catSearchEl.addEventListener('input', function () {
        queryText = catSearchEl.value;
        renderCategoryPage();
      });
    }

    renderCategoryPage();
  }

  // ---------------------------------------------------------------------------
  // 7. Product Modal & Configurator + Deep Linking
  // ---------------------------------------------------------------------------
  const modalEl = document.getElementById('product-modal');
  const modalSpecsAccEl = document.getElementById('modal-specs-accordion');
  const modalCloseBtn = document.getElementById('modal-close-btn');
  const modalImgEl = document.getElementById('modal-image');
  const modalSpecsListEl = document.getElementById('modal-specs-list');
  const modalMetaEl = document.getElementById('modal-meta');
  const modalTitleEl = document.getElementById('modal-title');
  const modalDescEl = document.getElementById('modal-description');
  const modalSelectorsEl = document.getElementById('modal-selectors');
  const modalPaymentGroupEl = document.getElementById('modal-payment-group');
  const modalWaPreviewEl = document.getElementById('modal-wa-preview');
  const modalWaBtn = document.getElementById('modal-wa-btn');
  const modalCopyBtn = document.getElementById('modal-copy-link');

  let activeModalProduct = null;

  function refreshModalOutputs() {
    if (!activeModalProduct) return;
    const sel = cardSelections[activeModalProduct.id];
    const colorObj = (activeModalProduct.colors || []).find(function (c) { return c.name === sel.color; });
    if (colorObj) {
      modalImgEl.src = colorObj.image;
      modalImgEl.alt = activeModalProduct.name + ' - ' + colorObj.name;
    } else {
      modalImgEl.src = activeModalProduct.image;
      modalImgEl.alt = activeModalProduct.name;
    }
    const waUrl = catalog.buildWhatsAppUrl(activeModalProduct, sel);
    const qIdx = waUrl.indexOf('?text=');
    modalWaPreviewEl.textContent = qIdx !== -1 ? decodeURIComponent(waUrl.slice(qIdx + 6)) : '';
    modalWaBtn.href = waUrl;
  }

  function openProductModal(productId) {
    const product = catalog.PRODUCTS.find(function (p) { return p.id === productId; });
    if (!product || !modalEl) return;
    activeModalProduct = product;
    const sel = cardSelections[product.id];

    modalMetaEl.textContent = product.brand + ' · ' + product.categoryLabel + ' · ' + product.condition;
    modalTitleEl.textContent = product.name;
    modalDescEl.textContent = product.description || '';

    if (modalSpecsAccEl) {
      if (window.innerWidth <= 768) {
        modalSpecsAccEl.removeAttribute('open');
      } else {
        modalSpecsAccEl.setAttribute('open', '');
      }
    }

    if (modalSpecsListEl) {
      modalSpecsListEl.innerHTML = '';
      (product.specs || []).forEach(function (sp) {
        const dt = document.createElement('dt');
        dt.textContent = sp.label;
        const dd = document.createElement('dd');
        dd.textContent = sp.value;
        modalSpecsListEl.appendChild(dt);
        modalSpecsListEl.appendChild(dd);
      });
    }

    modalSelectorsEl.innerHTML = '';

    if (product.colors && product.colors.length) {
      const colorGroup = document.createElement('div');
      colorGroup.className = 'selector-group';
      const lbl = document.createElement('span');
      lbl.className = 'selector-label';
      lbl.textContent = 'Cor';
      colorGroup.appendChild(lbl);

      const seg = document.createElement('div');
      seg.className = 'segmented-control';
      seg.setAttribute('role', 'radiogroup');
      seg.setAttribute('aria-label', 'Selecionar cor');

      product.colors.forEach(function (c) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'seg-btn' + (sel.color === c.name ? ' is-active' : '');
        btn.textContent = c.soldOut ? c.name + ' (Esgotado)' : c.name;
        btn.disabled = Boolean(c.soldOut);
        btn.addEventListener('click', function () {
          sel.color = c.name;
          seg.querySelectorAll('.seg-btn').forEach(function (b) { b.classList.remove('is-active'); });
          btn.classList.add('is-active');
          refreshModalOutputs();
        });
        seg.appendChild(btn);
      });
      colorGroup.appendChild(seg);
      modalSelectorsEl.appendChild(colorGroup);
    }

    (product.options || []).forEach(function (opt) {
      const optGroup = document.createElement('div');
      optGroup.className = 'selector-group';
      const lbl = document.createElement('span');
      lbl.className = 'selector-label';
      lbl.textContent = opt.label;
      optGroup.appendChild(lbl);

      const seg = document.createElement('div');
      seg.className = 'segmented-control';
      seg.setAttribute('role', 'radiogroup');
      seg.setAttribute('aria-label', 'Selecionar ' + opt.label);

      opt.values.forEach(function (val) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'seg-btn' + (sel.options[opt.label] === val.label ? ' is-active' : '');
        btn.textContent = val.soldOut ? val.label + ' (Esgotado)' : val.label;
        btn.disabled = Boolean(val.soldOut);
        btn.addEventListener('click', function () {
          sel.options[opt.label] = val.label;
          seg.querySelectorAll('.seg-btn').forEach(function (b) { b.classList.remove('is-active'); });
          btn.classList.add('is-active');
          refreshModalOutputs();
        });
        seg.appendChild(btn);
      });
      optGroup.appendChild(seg);
      modalSelectorsEl.appendChild(optGroup);
    });

    modalPaymentGroupEl.innerHTML = '';
    catalog.STORE_CONFIG.paymentMethods.forEach(function (method) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'seg-btn' + (sel.payment === method ? ' is-active' : '');
      btn.textContent = method;
      btn.addEventListener('click', function () {
        sel.payment = method;
        modalPaymentGroupEl.querySelectorAll('.seg-btn').forEach(function (b) { b.classList.remove('is-active'); });
        btn.classList.add('is-active');
        refreshModalOutputs();
      });
      modalPaymentGroupEl.appendChild(btn);
    });

    modalCopyBtn.textContent = 'Copiar link';
    refreshModalOutputs();

    if (!modalEl.open) {
      modalEl.showModal();
    }
  }

  if (modalCloseBtn && modalEl) {
    modalCloseBtn.addEventListener('click', function () {
      modalEl.close();
    });
    modalEl.addEventListener('click', function (ev) {
      if (ev.target === modalEl) modalEl.close();
    });
  }

  if (modalCopyBtn) {
    modalCopyBtn.addEventListener('click', function () {
      if (!activeModalProduct) return;
      const link = catalog.getProductDeepLink(activeModalProduct);
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(link).then(function () {
          modalCopyBtn.textContent = 'Link copiado!';
          setTimeout(function () {
            modalCopyBtn.textContent = 'Copiar link';
          }, 2200);
        });
      }
    });
  }

  function checkDeepLinkHash() {
    const hash = window.location.hash || '';
    if (!hash || hash === '#') return;
    if (hash.indexOf('#produto-') === 0) {
      const pid = hash.replace('#produto-', '').trim();
      const found = catalog.PRODUCTS.find(function (p) { return p.id === pid; });
      if (found) openProductModal(found.id);
      return;
    }
    const sectionEl = document.querySelector(hash);
    if (sectionEl) {
      requestAnimationFrame(function () {
        scrollToSectionTop(sectionEl, true);
      });
    }
  }

  window.addEventListener('hashchange', checkDeepLinkHash);
  window.addEventListener('load', function () {
    const hash = window.location.hash || '';
    if (hash && hash.indexOf('#produto-') !== 0) {
      const sectionEl = document.querySelector(hash);
      if (sectionEl) {
        setTimeout(function () {
          scrollToSectionTop(sectionEl, true);
        }, 120);
      }
    }
  });

  updateScrollChoreography();
  checkDeepLinkHash();
})();
