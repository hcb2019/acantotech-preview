(function () {
  'use strict';

  const catalog = window.ACANTO_CATALOG;
  if (!catalog) return;

  const params = new URLSearchParams(window.location.search);
  const isScreenshot = params.get('screenshot') === '1';
  const mediaReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const reducedMotion = params.get('reducedMotion') === '1' || mediaReduce.matches;

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  // ---------------------------------------------------------------------------
  // 1. Wire WhatsApp CTAs & Navigation Links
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

  // Smooth anchor scrolling for header pill links & top lockup
  document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
    anchor.addEventListener('click', function (ev) {
      const targetId = anchor.getAttribute('href');
      if (!targetId || targetId === '#' || targetId.indexOf('#produto-') === 0) return;
      const targetEl = document.querySelector(targetId);
      if (targetEl) {
        ev.preventDefault();
        targetEl.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
      }
    });
  });

  // ---------------------------------------------------------------------------
  // 2. Hero Interactive Color Switcher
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

  // ---------------------------------------------------------------------------
  // 3. Multi-Angle Finish Fan-Out (Behance Inspired Scroll Spread)
  // ---------------------------------------------------------------------------
  const fanStageEl = document.getElementById('fan-stage');
  const fanSolidEl = document.getElementById('fan-title-solid');
  const fanOutlineEl = document.getElementById('fan-title-outline');
  const fanSpecsEl = document.getElementById('fan-specs-pills');
  const fanWaBtn = document.getElementById('fan-wa-btn');
  const fanModalBtn = document.getElementById('fan-open-modal-btn');
  let activeFanModelId = 'iphone-18-pro-max';

  function renderFanModel(modelId) {
    activeFanModelId = modelId;
    const prod = catalog.PRODUCTS.find(function (p) { return p.id === modelId; }) || catalog.PRODUCTS[0];
    if (!prod || !fanStageEl) return;

    if (fanSolidEl) fanSolidEl.textContent = prod.name.toUpperCase();
    if (fanOutlineEl) fanOutlineEl.textContent = prod.colors.length + ' CORES DISPONÍVEIS';
    if (fanWaBtn) fanWaBtn.href = catalog.buildWhatsAppUrl(prod);

    document.querySelectorAll('.fan-tab[data-fan-model]').forEach(function (tab) {
      const match = tab.getAttribute('data-fan-model') === prod.id;
      tab.classList.toggle('is-active', match);
      tab.setAttribute('aria-selected', match ? 'true' : 'false');
    });

    fanStageEl.innerHTML = '';
    prod.colors.forEach(function (col) {
      const card = document.createElement('div');
      card.className = 'fan-item';

      const img = document.createElement('img');
      img.src = col.image;
      img.alt = prod.name + ' - ' + col.name;
      img.width = 420;
      img.height = 420;

      const tag = document.createElement('span');
      tag.className = 'fan-color-tag';
      const dot = document.createElement('span');
      dot.className = 'fan-color-dot';
      dot.style.backgroundColor = col.hex;
      const txt = document.createTextNode(col.name);
      tag.appendChild(dot);
      tag.appendChild(txt);

      card.appendChild(img);
      card.appendChild(tag);
      fanStageEl.appendChild(card);
    });

    if (fanSpecsEl) {
      fanSpecsEl.innerHTML = '';
      ['Nota fiscal no seu nome', 'Pronta entrega no Rio', 'Pix ou cartão'].forEach(function (labelText) {
        const pill = document.createElement('span');
        pill.className = 'fan-spec-pill';
        pill.textContent = labelText;
        fanSpecsEl.appendChild(pill);
      });
    }

    updateScrollChoreography();
  }

  document.querySelectorAll('.fan-tab[data-fan-model]').forEach(function (tab) {
    tab.addEventListener('click', function () {
      renderFanModel(tab.getAttribute('data-fan-model'));
    });
  });

  if (fanModalBtn) {
    fanModalBtn.addEventListener('click', function () {
      openProductModal(activeFanModelId);
    });
  }

  // ---------------------------------------------------------------------------
  // 4. 60fps Scroll Choreography & Video Viewport Playback Manager
  // ---------------------------------------------------------------------------
  const heroWord1 = document.getElementById('hero-word-1');
  const heroWord2 = document.getElementById('hero-word-2');
  const heroPlanes = Array.prototype.slice.call(document.querySelectorAll('.hero-plane[data-depth]'));
  const zoomEls = Array.prototype.slice.call(document.querySelectorAll('.js-scroll-zoom'));
  const fanSectionEl = document.getElementById('showcase-fan');
  const headerLinks = Array.prototype.slice.call(document.querySelectorAll('.header-pill .pill-link'));
  const mobNavLinks = Array.prototype.slice.call(document.querySelectorAll('#mobile-bottom-nav .mob-nav-link[href^="#"]'));
  const sectionIds = ['#inicio', '#destaques', '#categorias', '#vitrine'];

  let pointerX = 0;
  let pointerY = 0;
  if (!reducedMotion && window.matchMedia('(pointer: fine)').matches) {
    window.addEventListener('pointermove', function (ev) {
      pointerX = (ev.clientX / (window.innerWidth || 1440) - 0.5) * 2;
      pointerY = (ev.clientY / (window.innerHeight || 900) - 0.5) * 2;
      requestScrollFrame();
    }, { passive: true });
  }

  function updateScrollChoreography() {
    const vh = window.innerHeight || 900;
    const isNarrow = window.innerWidth < 960;

    // A. Multi-Plane Hero Depth Parallax (scroll + gentle mouse tilt across independent Z planes)
    if (!reducedMotion && heroWord1 && heroWord2) {
      const heroProgress = clamp(window.scrollY / vh, 0, 1);
      heroWord1.style.transform = 'translate3d(' + lerp(0, -32, heroProgress).toFixed(1) + 'px, 0, 0)';
      heroWord2.style.transform = 'translate3d(' + lerp(0, 32, heroProgress).toFixed(1) + 'px, 0, 0)';
      heroPlanes.forEach(function (plane) {
        const depth = parseFloat(plane.getAttribute('data-depth')) || 0.8;
        const yScroll = heroProgress * -64 * depth;
        const xPtr = pointerX * 14 * depth;
        const yPtr = pointerY * 9 * depth;
        const sc = lerp(1, 1 - 0.04 * depth, heroProgress);
        plane.style.transform =
          'translate3d(' + xPtr.toFixed(1) + 'px, ' + (yScroll + yPtr).toFixed(1) + 'px, 0) scale(' + sc.toFixed(3) + ')';
      });
    }

    // B. Cinema Video Cards Scroll Zoom (0.93 -> 1.0 as card enters center)
    if (!reducedMotion) {
      zoomEls.forEach(function (el) {
        const rect = el.getBoundingClientRect();
        const progress = clamp(1 - Math.abs(rect.top + rect.height * 0.5 - vh * 0.5) / (vh * 0.85), 0, 1);
        const sc = lerp(0.94, 1.0, progress);
        el.style.transform = 'scale(' + sc.toFixed(4) + ')';
      });
    }

    // C. Multi-Angle Finish Fan-Out Spread on Scroll
    if (fanStageEl && fanSectionEl) {
      const items = fanStageEl.querySelectorAll('.fan-item');
      const count = items.length;
      if (reducedMotion || isNarrow) {
        items.forEach(function (item) {
          item.style.transform = 'none';
        });
      } else {
        const rect = fanSectionEl.getBoundingClientRect();
        const fanProgress = clamp((vh * 0.88 - rect.top) / (vh * 0.65), 0, 1);
        const mid = (count - 1) / 2;
        items.forEach(function (item, idx) {
          const offset = idx - mid;
          const xPull = lerp(offset * -56, 0, fanProgress);
          const yPull = lerp(Math.abs(offset) * 18, 0, fanProgress);
          const rotY = lerp(offset * -10, 0, fanProgress);
          const sc = lerp(0.92 - Math.abs(offset) * 0.04, 1, fanProgress);
          item.style.transform =
            'translate3d(' + xPull.toFixed(1) + 'px, ' + yPull.toFixed(1) + 'px, 0) rotateY(' +
            rotY.toFixed(2) + 'deg) scale(' + sc.toFixed(3) + ')';
        });
      }
    }

    // D. Active Pill Highlight in Floating Header & Mobile Bottom Nav
    let activeHref = '#inicio';
    sectionIds.forEach(function (id) {
      const sec = document.querySelector(id);
      if (sec && sec.getBoundingClientRect().top <= vh * 0.42) {
        activeHref = id;
      }
    });
    headerLinks.forEach(function (lnk) {
      lnk.classList.toggle('is-active', lnk.getAttribute('href') === activeHref);
    });
    mobNavLinks.forEach(function (lnk) {
      const targetHref = lnk.getAttribute('href');
      const match = targetHref === activeHref || (activeHref === '#destaques' && targetHref === '#inicio');
      lnk.classList.toggle('is-active', match);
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

  window.addEventListener('scroll', requestScrollFrame, { passive: true });
  window.addEventListener('resize', requestScrollFrame);

  // Reveal Observer
  const revealEls = document.querySelectorAll('.js-reveal');
  if (isScreenshot || reducedMotion || typeof IntersectionObserver === 'undefined') {
    revealEls.forEach(function (el) { el.classList.add('is-inview'); });
  } else {
    const revObs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-inview');
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -30px 0px' });
    revealEls.forEach(function (el) { revObs.observe(el); });
  }

  // Smart Video Preload, Vivid Frame Seek & Visibility Playback Manager
  const videos = document.querySelectorAll('.cinema-video');
  videos.forEach(function (v) {
    v.muted = true;
    v.playsInline = true;
    v.loop = true;
    const poster = v.getAttribute('poster') || '';
    if (poster.indexOf('watch-titanium') !== -1 || poster.indexOf('airpods') !== -1) {
      v.addEventListener('loadedmetadata', function () {
        const targetSec = poster.indexOf('watch-titanium') !== -1 ? 2.0 : 1.8;
        if (v.currentTime < 1.0 && v.duration > targetSec + 0.5) {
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
  // 5. Vitrine Catalog State, Sidebar Filters & Rendering
  // ---------------------------------------------------------------------------
  const gridEl = document.getElementById('product-grid');
  const countEl = document.getElementById('vitrine-count');
  const searchInput = document.getElementById('vitrine-search');
  const catTabsEl = document.getElementById('category-tabs');
  const condTabsEl = document.getElementById('condition-tabs');
  const clearFiltersBtn = document.getElementById('clear-filters-btn');
  const vitrineEl = document.getElementById('vitrine');

  let activeCategory = 'all';
  let activeCondition = 'all';
  let searchQuery = '';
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

  function syncSidebarRadios() {
    if (catTabsEl) {
      catTabsEl.querySelectorAll('.radio-row[data-category]').forEach(function (btn) {
        const active = btn.getAttribute('data-category') === activeCategory;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-checked', active ? 'true' : 'false');
      });
    }
    if (condTabsEl) {
      condTabsEl.querySelectorAll('.radio-row[data-condition]').forEach(function (btn) {
        const active = btn.getAttribute('data-condition') === activeCondition;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-checked', active ? 'true' : 'false');
      });
    }
  }

  function renderVitrine() {
    if (!gridEl) return;
    const q = searchQuery.trim().toLowerCase();
    const filtered = catalog.PRODUCTS.filter(function (p) {
      const catOk = activeCategory === 'all' || p.category === activeCategory;
      const condOk = activeCondition === 'all' || p.condition === activeCondition;
      const textOk =
        !q ||
        p.name.toLowerCase().includes(q) ||
        p.categoryLabel.toLowerCase().includes(q) ||
        (p.description || '').toLowerCase().includes(q);
      return catOk && condOk && textOk;
    });

    if (countEl) {
      countEl.textContent =
        filtered.length === 1
          ? '1 aparelho disponível'
          : filtered.length + ' aparelhos disponíveis';
    }

    gridEl.innerHTML = '';

    if (filtered.length === 0) {
      const empty = document.createElement('div');
      empty.className = 'empty-state';
      empty.textContent = 'Nenhum aparelho encontrado com esses filtros. Limpe os filtros ou fale conosco no WhatsApp.';
      gridEl.appendChild(empty);
      return;
    }

    filtered.forEach(function (product) {
      const sel = cardSelections[product.id];
      const activeColorObj =
        (product.colors || []).find(function (c) { return c.name === sel.color; }) ||
        (product.colors && product.colors[0]);

      const card = document.createElement('article');
      card.className = 'product-card';
      card.id = 'card-' + product.id;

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
      mediaBtn.setAttribute('aria-label', 'Ver ficha técnica de ' + product.name);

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
      if (product.options && product.options.length && product.options[0].values.length) {
        const vals = product.options[0].values.map(function (v) { return v.label; });
        subParts.push(vals.length > 1 ? vals[0] + ' a ' + vals[vals.length - 1] : vals[0]);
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

      gridEl.appendChild(card);
    });
  }

  if (catTabsEl) {
    catTabsEl.addEventListener('click', function (ev) {
      const btn = ev.target.closest('.radio-row[data-category]');
      if (!btn) return;
      activeCategory = btn.getAttribute('data-category');
      syncSidebarRadios();
      renderVitrine();
    });
  }

  if (condTabsEl) {
    condTabsEl.addEventListener('click', function (ev) {
      const btn = ev.target.closest('.radio-row[data-condition]');
      if (!btn) return;
      activeCondition = btn.getAttribute('data-condition');
      syncSidebarRadios();
      renderVitrine();
    });
  }

  if (searchInput) {
    searchInput.addEventListener('input', function () {
      searchQuery = searchInput.value;
      renderVitrine();
    });
  }

  if (clearFiltersBtn) {
    clearFiltersBtn.addEventListener('click', function () {
      activeCategory = 'all';
      activeCondition = 'all';
      searchQuery = '';
      if (searchInput) searchInput.value = '';
      syncSidebarRadios();
      renderVitrine();
    });
  }

  // Bento & Footer Category Jumps
  document.querySelectorAll('[data-jump-category], [data-footer-cat]').forEach(function (el) {
    el.addEventListener('click', function (ev) {
      ev.preventDefault();
      const cat = el.getAttribute('data-jump-category') || el.getAttribute('data-footer-cat');
      if (cat) {
        activeCategory = cat;
        activeCondition = 'all';
        syncSidebarRadios();
        renderVitrine();
        const activeCatPill = catTabsEl && catTabsEl.querySelector('.radio-row[data-category="' + cat + '"]');
        if (activeCatPill && window.innerWidth <= 1080) {
          activeCatPill.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'auto' });
        }
      }
      if (vitrineEl) {
        vitrineEl.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
      }
    });
  });

  // ---------------------------------------------------------------------------
  // 6. Product Modal & Configurator + Deep Linking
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
    if (hash.indexOf('#produto-') === 0) {
      const pid = hash.replace('#produto-', '').trim();
      const found = catalog.PRODUCTS.find(function (p) { return p.id === pid; });
      if (found && vitrineEl) {
        vitrineEl.scrollIntoView({ behavior: 'auto' });
        openProductModal(found.id);
      }
    }
  }

  window.addEventListener('hashchange', checkDeepLinkHash);

  // Boot
  renderFanModel('iphone-18-pro-max');
  renderVitrine();
  updateScrollChoreography();
  checkDeepLinkHash();
})();
