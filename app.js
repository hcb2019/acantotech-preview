(function () {
  'use strict';

  const catalog = window.ACANTO_CATALOG;
  if (!catalog) return;

  const params = new URLSearchParams(window.location.search);
  const isScreenshot = params.get('screenshot') === '1';
  const paramP = params.has('p') ? parseFloat(params.get('p')) : null;
  const mediaReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const isCoarsePointer = window.matchMedia('(pointer: coarse)').matches;
  const reducedMotion = params.get('reducedMotion') === '1' || mediaReduce.matches;

  const loaderEl = document.getElementById('stage-loader');
  const headerEl = document.getElementById('site-header');
  const spacerEl = document.getElementById('cinema-spacer');
  const stageEl = document.getElementById('cinema-stage');
  const emeraldGlowEl = document.getElementById('stage-emerald-glow');
  const trustEl = document.getElementById('diferenciais');
  const vitrineEl = document.getElementById('vitrine');
  const headerWaEl = document.getElementById('header-wa-link');
  const footerWaEl = document.getElementById('footer-wa-link');

  const acts = {};
  document.querySelectorAll('.act[data-act]').forEach(function (sec) {
    acts[Number(sec.getAttribute('data-act'))] = sec;
  });

  const act1Brand = document.getElementById('act1-brand');
  const act2WaBtn = document.getElementById('act2-wa-btn');
  const liveColorNameEl = document.getElementById('live-3d-color-name');
  const liveSwatchesEl = document.getElementById('live-3d-swatches');

  // Wire WhatsApp CTAs
  if (headerWaEl) headerWaEl.href = catalog.buildGeneralWhatsAppUrl();
  if (footerWaEl) footerWaEl.href = catalog.buildGeneralWhatsAppUrl('Atendimento Acanto Tech');

  document.querySelectorAll('.act-cta[data-featured-product]').forEach(function (btn) {
    const pid = btn.getAttribute('data-featured-product');
    const prod = catalog.PRODUCTS.find(function (item) { return item.id === pid; });
    if (prod) btn.href = catalog.buildWhatsAppUrl(prod);
  });

  // Live 3D iPhone finish switching in Act 2
  if (liveSwatchesEl) {
    liveSwatchesEl.addEventListener('click', function (ev) {
      const btn = ev.target.closest('.swatch-btn[data-color]');
      if (!btn) return;
      const colorName = btn.getAttribute('data-color');
      const hex = btn.getAttribute('data-hex');
      liveSwatchesEl.querySelectorAll('.swatch-btn').forEach(function (b) {
        b.classList.toggle('is-active', b === btn);
      });
      if (liveColorNameEl) liveColorNameEl.textContent = colorName;
      if (window.ACANTO_3D && typeof window.ACANTO_3D.setIphoneColor === 'function') {
        window.ACANTO_3D.setIphoneColor(hex);
      }
      const iphoneProd = catalog.PRODUCTS.find(function (p) { return p.id === 'iphone-18-pro-max'; });
      if (iphoneProd && act2WaBtn) {
        const sel = catalog.getDefaultSelection(iphoneProd);
        sel.color = colorName;
        act2WaBtn.href = catalog.buildWhatsAppUrl(iphoneProd, sel);
      }
    });
  }

  document.querySelectorAll('a[href="#vitrine"]').forEach(function (link) {
    link.addEventListener('click', function (ev) {
      ev.preventDefault();
      vitrineEl.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  });

  document.querySelectorAll('a[href="#diferenciais"]').forEach(function (link) {
    link.addEventListener('click', function (ev) {
      ev.preventDefault();
      trustEl.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  });

  document.querySelectorAll('a[href="#top"]').forEach(function (link) {
    link.addEventListener('click', function (ev) {
      ev.preventDefault();
      window.scrollTo({ top: 0, behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  });

  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function smoothstep(e0, e1, x) {
    const t = clamp((x - e0) / (e1 - e0), 0, 1);
    return t * t * (3 - 2 * t);
  }

  let targetP = paramP !== null && Number.isFinite(paramP) ? clamp(paramP, 0, 1) : 0;
  let currentP = targetP;
  let pointerX = 0;
  let pointerY = 0;
  let smoothPX = 0;
  let smoothPY = 0;

  function getMaxCinemaScroll() {
    const spacerH = spacerEl ? spacerEl.offsetHeight : window.innerHeight * 5.4;
    return Math.max(1, spacerH - window.innerHeight);
  }

  function updateScrollTarget() {
    targetP = clamp(window.scrollY / getMaxCinemaScroll(), 0, 1);
  }

  function setActVisible(id, visible, opacity) {
    const el = acts[id];
    if (!el) return;
    if (visible && opacity > 0.005) {
      el.classList.add('is-active');
      el.style.opacity = opacity.toFixed(3);
    } else {
      el.classList.remove('is-active');
      el.style.opacity = '0';
    }
  }

  function render(p) {
    const trustTop = trustEl ? trustEl.getBoundingClientRect().top : window.innerHeight;
    const stageCulled = trustTop <= 0;

    if (stageEl) {
      stageEl.classList.toggle('is-culled', stageCulled);
    }

    if (headerEl) {
      const showHeader = p >= 0.035 || trustTop < window.innerHeight * 0.92;
      if (showHeader) {
        headerEl.classList.add('is-visible');
        headerEl.removeAttribute('inert');
      } else {
        headerEl.classList.remove('is-visible');
        headerEl.setAttribute('inert', '');
      }
    }

    if (window.ACANTO_3D && typeof window.ACANTO_3D.renderAt === 'function') {
      window.ACANTO_3D.renderAt(p, reducedMotion ? 0 : smoothPX, reducedMotion ? 0 : smoothPY, stageCulled);
    }

    if (stageCulled) return;

    const glow3 = smoothstep(0.40, 0.48, p) * (1 - smoothstep(0.62, 0.68, p));
    const glow5 = smoothstep(0.86, 0.93, p);
    if (emeraldGlowEl) {
      emeraldGlowEl.style.opacity = Math.max(glow3, glow5).toFixed(3);
    }

    // ACT 1: Cover Brand Lockup (fades smoothly as 3D iPhone spins into center)
    const a1Op = 1 - smoothstep(0.03, 0.13, p);
    setActVisible(1, p <= 0.16, a1Op);
    if (act1Brand && p <= 0.16) {
      const t1 = clamp(p / 0.13, 0, 1);
      act1Brand.style.transform = 'translate3d(0, ' + lerp(0, -18, t1).toFixed(2) + '%, 0)';
    }

    // ACT 2: iPhone 18 Pro Max specs panel (appears as 3D phone docks right)
    const a2Op = smoothstep(0.24, 0.30, p) * (1 - smoothstep(0.39, 0.44, p));
    setActVisible(2, p >= 0.23 && p <= 0.45, a2Op);

    // ACT 3: AirPods Pro orbital specs panel (appears opposite left-docked orbiting AirPods)
    const a3Op = smoothstep(0.45, 0.51, p) * (1 - smoothstep(0.61, 0.66, p));
    setActVisible(3, p >= 0.44 && p <= 0.67, a3Op);

    // ACT 4: MacBook Air M5 + Watch specs panel (appears opposite opening MacBook on right)
    const a4Op = smoothstep(0.68, 0.74, p) * (1 - smoothstep(0.84, 0.89, p));
    setActVisible(4, p >= 0.67 && p <= 0.90, a4Op);

    // ACT 5: Finale curated emblem + CTA to Vitrine
    const a5Op = smoothstep(0.87, 0.92, p);
    setActVisible(5, p >= 0.86, a5Op);
  }

  window.addEventListener('scroll', updateScrollTarget, { passive: true });
  window.addEventListener('resize', function () {
    updateScrollTarget();
    render(currentP);
  });

  if (!isCoarsePointer && !reducedMotion) {
    window.addEventListener('pointermove', function (ev) {
      pointerX = (ev.clientX / window.innerWidth - 0.5) * 2;
      pointerY = (ev.clientY / window.innerHeight - 0.5) * 2;
    }, { passive: true });
  }

  function tick() {
    if (isScreenshot || reducedMotion) {
      currentP = targetP;
      smoothPX = 0;
      smoothPY = 0;
    } else {
      currentP += (targetP - currentP) * 0.12;
      if (Math.abs(targetP - currentP) < 0.0001) currentP = targetP;
      smoothPX += (pointerX - smoothPX) * 0.08;
      smoothPY += (pointerY - smoothPY) * 0.08;
    }
    render(currentP);
    requestAnimationFrame(tick);
  }

  // --- Dark Luxury Vitrine Catalog & WhatsApp Configurator ---
  const gridEl = document.getElementById('product-grid');
  const countEl = document.getElementById('vitrine-count');
  const catTabsEl = document.getElementById('category-tabs');
  const condTabsEl = document.getElementById('condition-tabs');

  let activeCategory = 'all';
  let activeCondition = 'all';
  const cardSelections = {};

  catalog.PRODUCTS.forEach(function (prod) {
    cardSelections[prod.id] = catalog.getDefaultSelection(prod);
  });

  function createWhatsAppIcon() {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('width', '16');
    svg.setAttribute('height', '16');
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

  function renderVitrine() {
    if (!gridEl) return;
    const filtered = catalog.PRODUCTS.filter(function (p) {
      const catOk = activeCategory === 'all' || p.category === activeCategory;
      const condOk = activeCondition === 'all' || p.condition === activeCondition;
      return catOk && condOk;
    });

    if (countEl) {
      countEl.textContent =
        filtered.length === 1
          ? '1 aparelho disponível'
          : filtered.length + ' aparelhos disponíveis';
    }

    gridEl.innerHTML = '';

    filtered.forEach(function (prod) {
      const sel = cardSelections[prod.id];
      const activeColorObj =
        (prod.colors || []).find(function (c) { return c.name === sel.color; }) ||
        (prod.colors || [])[0];
      const activeImage = (activeColorObj && activeColorObj.image) || prod.image;

      const card = document.createElement('article');
      card.className = 'product-card';
      card.id = 'card-' + prod.id;

      const mediaBtn = document.createElement('button');
      mediaBtn.type = 'button';
      mediaBtn.className = 'product-media';
      mediaBtn.setAttribute('aria-label', 'Ver ficha técnica de ' + prod.name);
      const img = document.createElement('img');
      img.src = activeImage;
      img.alt = prod.name + (sel.color ? ' na cor ' + sel.color : '');
      img.loading = 'lazy';
      mediaBtn.appendChild(img);
      mediaBtn.addEventListener('click', function () {
        openProductModal(prod.id);
      });
      card.appendChild(mediaBtn);

      const colorRow = document.createElement('div');
      colorRow.className = 'product-color-row';
      const swatches = document.createElement('div');
      swatches.className = 'product-swatches';
      const colorNameLabel = document.createElement('span');
      colorNameLabel.className = 'product-active-color';
      colorNameLabel.textContent = sel.color || '';

      (prod.colors || []).forEach(function (c) {
        if (c.soldOut) return;
        const sw = document.createElement('button');
        sw.type = 'button';
        sw.className = 'swatch-btn' + (c.name === sel.color ? ' is-active' : '');
        sw.style.backgroundColor = c.hex;
        sw.title = c.name;
        sw.setAttribute('aria-label', 'Cor ' + c.name);
        sw.addEventListener('click', function () {
          sel.color = c.name;
          if (c.image) img.src = c.image;
          img.alt = prod.name + ' na cor ' + c.name;
          colorNameLabel.textContent = c.name;
          swatches.querySelectorAll('.swatch-btn').forEach(function (b) {
            b.classList.remove('is-active');
          });
          sw.classList.add('is-active');
          waBtn.href = catalog.buildWhatsAppUrl(prod, sel);
        });
        swatches.appendChild(sw);
      });
      colorRow.appendChild(swatches);
      colorRow.appendChild(colorNameLabel);
      card.appendChild(colorRow);

      const meta = document.createElement('p');
      meta.className = 'product-meta';
      meta.textContent = prod.categoryLabel + ' · ' + prod.condition;
      card.appendChild(meta);

      const title = document.createElement('h3');
      title.className = 'product-title';
      const titleBtn = document.createElement('button');
      titleBtn.type = 'button';
      titleBtn.textContent = prod.name;
      titleBtn.addEventListener('click', function () {
        openProductModal(prod.id);
      });
      title.appendChild(titleBtn);
      card.appendChild(title);

      const ul = document.createElement('ul');
      ul.className = 'product-highlights';
      (prod.cardHighlights || []).forEach(function (hl) {
        const li = document.createElement('li');
        li.textContent = hl;
        ul.appendChild(li);
      });
      card.appendChild(ul);

      const priceNote = document.createElement('p');
      priceNote.className = 'product-price-note';
      priceNote.textContent = 'Negociação direta via WhatsApp';
      card.appendChild(priceNote);

      const actions = document.createElement('div');
      actions.className = 'product-actions';

      const waBtn = document.createElement('a');
      waBtn.className = 'btn-whatsapp';
      waBtn.href = catalog.buildWhatsAppUrl(prod, sel);
      waBtn.target = '_blank';
      waBtn.rel = 'noopener noreferrer';
      waBtn.appendChild(createWhatsAppIcon());
      waBtn.appendChild(document.createTextNode('Negociar'));

      const configBtn = document.createElement('button');
      configBtn.type = 'button';
      configBtn.className = 'btn-secondary';
      configBtn.textContent = 'Ficha técnica';
      configBtn.addEventListener('click', function () {
        openProductModal(prod.id);
      });

      actions.appendChild(waBtn);
      actions.appendChild(configBtn);
      card.appendChild(actions);

      gridEl.appendChild(card);
    });
  }

  function setCategoryFilter(cat) {
    activeCategory = cat;
    if (catTabsEl) {
      catTabsEl.querySelectorAll('.seg-btn').forEach(function (btn) {
        const match = btn.getAttribute('data-cat') === cat;
        btn.classList.toggle('is-active', match);
        btn.setAttribute('aria-selected', match ? 'true' : 'false');
      });
    }
    renderVitrine();
  }

  if (catTabsEl) {
    catTabsEl.addEventListener('click', function (ev) {
      const btn = ev.target.closest('.seg-btn[data-cat]');
      if (!btn) return;
      setCategoryFilter(btn.getAttribute('data-cat'));
    });
  }

  if (condTabsEl) {
    condTabsEl.addEventListener('click', function (ev) {
      const btn = ev.target.closest('.seg-btn[data-cond]');
      if (!btn) return;
      activeCondition = btn.getAttribute('data-cond');
      condTabsEl.querySelectorAll('.seg-btn').forEach(function (b) {
        const match = b === btn;
        b.classList.toggle('is-active', match);
        b.setAttribute('aria-pressed', match ? 'true' : 'false');
      });
      renderVitrine();
    });
  }

  document.querySelectorAll('a[data-footer-cat]').forEach(function (link) {
    link.addEventListener('click', function (ev) {
      ev.preventDefault();
      setCategoryFilter(link.getAttribute('data-footer-cat'));
      vitrineEl.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  });

  // --- Modal Configurator & Ficha Técnica ---
  const modalEl = document.getElementById('product-modal');
  const modalCloseBtn = document.getElementById('modal-close-btn');
  const modalImgEl = document.getElementById('modal-image');
  const modalSpecsListEl = document.getElementById('modal-specs-list');
  const modalMetaEl = document.getElementById('modal-meta');
  const modalTitleEl = document.getElementById('modal-title');
  const modalDescEl = document.getElementById('modal-description');
  const modalSelectorsEl = document.getElementById('modal-selectors');
  const modalPaymentGroupEl = document.getElementById('modal-payment-group');
  const modalPreviewEl = document.getElementById('modal-wa-preview');
  const modalWaBtn = document.getElementById('modal-wa-btn');
  const modalCopyBtn = document.getElementById('modal-copy-link');

  let activeModalProduct = null;

  function refreshModalOutputs() {
    if (!activeModalProduct) return;
    const sel = cardSelections[activeModalProduct.id];
    modalWaBtn.href = catalog.buildWhatsAppUrl(activeModalProduct, sel);

    const previewLines = [
      activeModalProduct.name + ' (' + activeModalProduct.condition + ')',
      sel.color ? 'Cor: ' + sel.color : ''
    ];
    Object.keys(sel.options || {}).forEach(function (k) {
      if (sel.options[k]) previewLines.push(k + ': ' + sel.options[k]);
    });
    previewLines.push('Resumo: ' + activeModalProduct.shortSummary);
    previewLines.push('Preferência: ' + sel.payment);
    previewLines.push('Link: ' + catalog.getProductDeepLink(activeModalProduct));
    modalPreviewEl.textContent = previewLines.filter(Boolean).join('\n');
  }

  function openProductModal(productId) {
    const prod = catalog.PRODUCTS.find(function (p) { return p.id === productId; });
    if (!prod || !modalEl) return;

    activeModalProduct = prod;
    const sel = cardSelections[prod.id];

    const colorObj =
      (prod.colors || []).find(function (c) { return c.name === sel.color; }) ||
      (prod.colors || [])[0];
    modalImgEl.src = (colorObj && colorObj.image) || prod.image;
    modalImgEl.alt = prod.name;
    modalMetaEl.textContent = prod.brand + ' · ' + prod.categoryLabel + ' · ' + prod.condition;
    modalTitleEl.textContent = prod.name;
    modalDescEl.textContent = prod.description;

    if (modalSpecsListEl) {
      modalSpecsListEl.innerHTML = '';
      (prod.specs || []).forEach(function (sp) {
        const dt = document.createElement('dt');
        dt.textContent = sp.label;
        const dd = document.createElement('dd');
        dd.textContent = sp.value;
        modalSpecsListEl.appendChild(dt);
        modalSpecsListEl.appendChild(dd);
      });
    }

    modalSelectorsEl.innerHTML = '';

    if ((prod.colors || []).length > 0) {
      const colorGroup = document.createElement('div');
      colorGroup.className = 'selector-group';
      const lbl = document.createElement('span');
      lbl.className = 'selector-label';
      lbl.textContent = 'Cor';
      colorGroup.appendChild(lbl);

      const seg = document.createElement('div');
      seg.className = 'segmented-control segmented-control--compact';
      prod.colors.forEach(function (c) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'seg-btn' + (c.name === sel.color ? ' is-active' : '');
        btn.textContent = c.soldOut ? c.name + ' (Esgotado)' : c.name;
        btn.disabled = Boolean(c.soldOut);
        btn.addEventListener('click', function () {
          sel.color = c.name;
          if (c.image) modalImgEl.src = c.image;
          seg.querySelectorAll('.seg-btn').forEach(function (b) { b.classList.remove('is-active'); });
          btn.classList.add('is-active');
          refreshModalOutputs();
          renderVitrine();
        });
        seg.appendChild(btn);
      });
      colorGroup.appendChild(seg);
      modalSelectorsEl.appendChild(colorGroup);
    }

    (prod.options || []).forEach(function (opt) {
      const optGroup = document.createElement('div');
      optGroup.className = 'selector-group';
      const lbl = document.createElement('span');
      lbl.className = 'selector-label';
      lbl.textContent = opt.label;
      optGroup.appendChild(lbl);

      const seg = document.createElement('div');
      seg.className = 'segmented-control segmented-control--compact';
      (opt.values || []).forEach(function (val) {
        const btn = document.createElement('button');
        btn.type = 'button';
        const isSelected = sel.options[opt.label] === val.label;
        btn.className = 'seg-btn' + (isSelected ? ' is-active' : '');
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
      if (found) {
        vitrineEl.scrollIntoView({ behavior: 'auto' });
        openProductModal(found.id);
      }
    }
  }

  window.addEventListener('hashchange', checkDeepLinkHash);

  // --- Boot & Deterministic QA Ready Gate ---
  renderVitrine();

  if (paramP !== null && Number.isFinite(paramP)) {
    document.documentElement.style.scrollBehavior = 'auto';
    const targetY = clamp(paramP, 0, 1) * getMaxCinemaScroll();
    window.scrollTo(0, targetY);
    targetP = clamp(paramP, 0, 1);
    currentP = targetP;
  } else {
    updateScrollTarget();
    currentP = targetP;
  }

  render(currentP);
  requestAnimationFrame(tick);

  function waitForVisibleImages() {
    const bootImgs = Array.prototype.slice.call(
      document.querySelectorAll('.hero-official-logo, .finale-emblem')
    );
    return Promise.all(
      bootImgs.map(function (img) {
        if (img.complete && img.naturalWidth > 0) return Promise.resolve();
        return new Promise(function (resolve) {
          img.addEventListener('load', resolve, { once: true });
          img.addEventListener('error', resolve, { once: true });
          setTimeout(resolve, 4000);
        });
      })
    );
  }

  Promise.all([
    waitForVisibleImages(),
    document.fonts ? document.fonts.ready : Promise.resolve()
  ]).then(function () {
    if (loaderEl) {
      if (isScreenshot) {
        loaderEl.style.display = 'none';
      } else {
        loaderEl.classList.add('is-hidden');
      }
    }
    checkDeepLinkHash();
    if (isScreenshot) {
      render(currentP);
      requestAnimationFrame(function () {
        requestAnimationFrame(function () {
          document.body.id = 'screenshot-ready';
        });
      });
    }
  });
})();
