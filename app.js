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
  const vitrineEl = document.getElementById('vitrine');
  const headerWaEl = document.getElementById('header-wa-link');
  const footerWaEl = document.getElementById('footer-wa-link');

  // Act elements
  const acts = {};
  document.querySelectorAll('.act[data-act]').forEach(function (sec) {
    acts[Number(sec.getAttribute('data-act'))] = sec;
  });

  const act1Brand = document.getElementById('act1-brand');
  const act1Device = document.getElementById('act1-device');
  const act1Start = document.getElementById('act1-start');
  const act1End = document.getElementById('act1-end');

  const act2Morph = document.getElementById('act2-morph');
  const act2ColorsStart = document.getElementById('act2-colors-start');
  const act2ColorsEnd = document.getElementById('act2-colors-end');
  const act2Assembly = document.getElementById('act2-assembly');
  const asmLeft = document.getElementById('asm-left');
  const asmCenter = document.getElementById('asm-center');
  const asmRight = document.getElementById('asm-right');
  const act2Copy = document.getElementById('act2-copy');

  const acousticRings = document.getElementById('acoustic-rings');
  const act3Max = document.getElementById('act3-max');
  const act3Driver = document.getElementById('act3-driver');
  const act3Pro = document.getElementById('act3-pro');
  const act3Copy = document.getElementById('act3-copy');

  const act4Macbook = document.getElementById('act4-macbook');
  const act4MacStart = document.getElementById('act4-mac-start');
  const act4MacEnd = document.getElementById('act4-mac-end');
  const act4Watch = document.getElementById('act4-watch');
  const act4WatchStart = document.getElementById('act4-watch-start');
  const act4WatchEnd = document.getElementById('act4-watch-end');
  const act4Copy = document.getElementById('act4-copy');

  const act5Backdrop = document.getElementById('act5-backdrop');
  const act5Watch = document.getElementById('act5-watch');
  const act5Copy = document.getElementById('act5-copy');

  // Wire WhatsApp CTAs
  if (headerWaEl) headerWaEl.href = catalog.buildGeneralWhatsAppUrl();
  if (footerWaEl) footerWaEl.href = catalog.buildGeneralWhatsAppUrl('Atendimento Acanto Tech');

  document.querySelectorAll('.act-cta[data-featured-product]').forEach(function (btn) {
    const pid = btn.getAttribute('data-featured-product');
    const prod = catalog.PRODUCTS.find(function (item) { return item.id === pid; });
    if (prod) btn.href = catalog.buildWhatsAppUrl(prod);
  });

  document.querySelectorAll('a[href="#vitrine"]').forEach(function (link) {
    link.addEventListener('click', function (ev) {
      ev.preventDefault();
      vitrineEl.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  });

  document.querySelectorAll('a[href="#top"]').forEach(function (link) {
    link.addEventListener('click', function (ev) {
      ev.preventDefault();
      window.scrollTo({ top: 0, behavior: reducedMotion ? 'auto' : 'smooth' });
    });
  });

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  function smoothstep(edge0, edge1, x) {
    const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
    return t * t * (3 - 2 * t);
  }

  let targetP = paramP !== null && Number.isFinite(paramP) ? clamp(paramP, 0, 1) : 0;
  let currentP = targetP;
  let pointerX = 0;
  let pointerY = 0;
  let smoothPX = 0;
  let smoothPY = 0;

  function getMaxCinemaScroll() {
    const spacerH = spacerEl ? spacerEl.offsetHeight : window.innerHeight * 5.8;
    return Math.max(1, spacerH - window.innerHeight);
  }

  function updateScrollTarget() {
    targetP = clamp(window.scrollY / getMaxCinemaScroll(), 0, 1);
  }

  function setActVisible(id, visible, opacity) {
    const el = acts[id];
    if (!el) return;
    if (visible && opacity > 0.002) {
      el.classList.add('is-active');
      el.style.opacity = opacity.toFixed(3);
    } else {
      el.classList.remove('is-active');
      el.style.opacity = '0';
    }
  }

  function render(p) {
    const vitrineTop = vitrineEl ? vitrineEl.getBoundingClientRect().top : window.innerHeight;
    const vitrineCovers = vitrineTop <= 0;

    if (stageEl) {
      stageEl.classList.toggle('is-culled', vitrineCovers);
    }

    if (headerEl) {
      const showHeader = p >= 0.035 || vitrineTop < window.innerHeight * 0.92;
      if (showHeader) {
        headerEl.classList.add('is-visible');
        headerEl.removeAttribute('inert');
      } else {
        headerEl.classList.remove('is-visible');
        headerEl.setAttribute('inert', '');
      }
    }

    if (vitrineCovers) return;

    const ptr = reducedMotion ? 0 : 1;
    const px = smoothPX * ptr;
    const py = smoothPY * ptr;

    // Verde Nobre emerald radiance peaks in Act 3 (AirPods) and Act 5 (Finale)
    const glow3 = smoothstep(0.40, 0.48, p) * (1 - smoothstep(0.62, 0.68, p));
    const glow5 = smoothstep(0.84, 0.91, p);
    if (emeraldGlowEl) {
      emeraldGlowEl.style.opacity = Math.max(glow3, glow5).toFixed(3);
    }

    // ACT 1: 0.00 -> 0.21
    const a1Op = 1 - smoothstep(0.16, 0.215, p);
    setActVisible(1, p <= 0.22, a1Op);
    if (p <= 0.22) {
      const t1 = clamp(p / 0.18, 0, 1);
      if (act1Brand) {
        const bOp = 1 - smoothstep(0.05, 0.15, p);
        act1Brand.style.opacity = bOp.toFixed(3);
        act1Brand.style.transform = 'translate3d(' + (-px * 8).toFixed(1) + 'px, ' + lerp(0, -18, t1).toFixed(2) + '%, 0)';
      }
      if (act1Device) {
        const dScale = lerp(0.92, 1.09, t1);
        const dTy = lerp(8, -14, t1);
        const dRotX = reducedMotion ? 0 : lerp(8, 0, t1);
        act1Device.style.transform =
          'translate3d(calc(-50% + ' + (px * 14).toFixed(1) + 'px), ' + dTy.toFixed(2) + '%, 0) scale(' + dScale.toFixed(4) + ') rotateX(' + dRotX.toFixed(2) + 'deg)';
      }
      const reveal = smoothstep(0.01, 0.11, p);
      if (act1Start) act1Start.style.opacity = (1 - reveal * 0.65).toFixed(3);
      if (act1End) act1End.style.opacity = lerp(0.28, 1.0, reveal).toFixed(3);
    }

    // ACT 2: 0.18 -> 0.44 (2A: Colors Before/After, 2B: 3-Panel Assembly)
    const a2Op = smoothstep(0.18, 0.225, p) * (1 - smoothstep(0.40, 0.445, p));
    setActVisible(2, p >= 0.175 && p <= 0.45, a2Op);
    if (p >= 0.175 && p <= 0.45) {
      // Phase 2A colors morph
      const morphShow = 1 - smoothstep(0.29, 0.33, p);
      const colorReveal = smoothstep(0.21, 0.28, p);
      if (act2Morph) {
        act2Morph.style.opacity = morphShow.toFixed(3);
        act2Morph.style.transform =
          'translate3d(calc(-50% + ' + (px * 10).toFixed(1) + 'px), 0, 0) scale(' + lerp(0.94, 1.04, clamp((p - 0.18) / 0.14, 0, 1)).toFixed(4) + ')';
      }
      if (act2ColorsStart) act2ColorsStart.style.opacity = (1 - colorReveal).toFixed(3);
      if (act2ColorsEnd) act2ColorsEnd.style.opacity = colorReveal.toFixed(3);

      // Phase 2B 3-panel assembly locking into place
      const asmProgress = smoothstep(0.30, 0.37, p);
      if (act2Assembly) {
        act2Assembly.style.opacity = asmProgress.toFixed(3);
      }
      if (asmLeft) {
        const lx = lerp(-24, 0, asmProgress) + px * 8;
        const ly = lerp(8, 0, asmProgress);
        const lrot = reducedMotion ? 0 : lerp(10, 0, asmProgress);
        asmLeft.style.transform = 'translate3d(' + lx.toFixed(2) + '%, ' + ly.toFixed(2) + '%, 0) rotateY(' + lrot.toFixed(2) + 'deg)';
      }
      if (asmCenter) {
        const cy = lerp(22, 0, asmProgress);
        const cs = lerp(0.90, 1.0, asmProgress);
        asmCenter.style.transform = 'translate3d(0, ' + cy.toFixed(2) + '%, 0) scale(' + cs.toFixed(4) + ')';
      }
      if (asmRight) {
        const rx = lerp(24, 0, asmProgress) - px * 8;
        const ry = lerp(8, 0, asmProgress);
        const rrot = reducedMotion ? 0 : lerp(-10, 0, asmProgress);
        asmRight.style.transform = 'translate3d(' + rx.toFixed(2) + '%, ' + ry.toFixed(2) + '%, 0) rotateY(' + rrot.toFixed(2) + 'deg)';
      }
      if (act2Copy) {
        act2Copy.style.transform = 'translate3d(' + (-px * 5).toFixed(1) + 'px, 0, 0)';
      }
    }

    // ACT 3: 0.415 -> 0.665 (Exploded Acoustic Assembly)
    const a3Op = smoothstep(0.415, 0.46, p) * (1 - smoothstep(0.62, 0.665, p));
    setActVisible(3, p >= 0.41 && p <= 0.67, a3Op);
    if (p >= 0.41 && p <= 0.67) {
      const t3 = clamp((p - 0.42) / 0.22, 0, 1);
      if (acousticRings) {
        acousticRings.style.transform = 'translate3d(-50%, -50%, 0) scale(' + lerp(0.80, 1.12, t3).toFixed(4) + ')';
      }
      if (act3Max) {
        act3Max.style.transform =
          'translate3d(' + (lerp(-8, 0, t3) + px * 10).toFixed(2) + '%, ' + (py * 8).toFixed(2) + '%, 0) scale(' + lerp(0.94, 1.02, t3).toFixed(4) + ')';
      }
      if (act3Driver) {
        const drvVis = smoothstep(0.46, 0.54, p);
        act3Driver.style.opacity = drvVis.toFixed(3);
        act3Driver.style.transform =
          'translate3d(' + (lerp(-14, 4, t3) - px * 14).toFixed(2) + '%, ' + (lerp(10, -2, t3) + py * 10).toFixed(2) + '%, 0) scale(' + lerp(0.88, 1.04, t3).toFixed(4) + ')';
      }
      if (act3Pro) {
        act3Pro.style.transform =
          'translate3d(' + (px * 18).toFixed(1) + 'px, ' + (lerp(14, -4, t3) - py * 10).toFixed(2) + '%, 0) scale(' + lerp(0.90, 1.06, t3).toFixed(4) + ')';
      }
      if (act3Copy) {
        act3Copy.style.transform = 'translate3d(' + (-px * 6).toFixed(1) + 'px, 0, 0)';
      }
    }

    // ACT 4: 0.635 -> 0.87 (MacBook Lid Unfold + Watch Optical Sensor)
    const a4Op = smoothstep(0.635, 0.68, p) * (1 - smoothstep(0.83, 0.87, p));
    setActVisible(4, p >= 0.63 && p <= 0.875, a4Op);
    if (p >= 0.63 && p <= 0.875) {
      const t4 = clamp((p - 0.64) / 0.21, 0, 1);
      const unfold = smoothstep(0.67, 0.76, p);
      if (act4Macbook) {
        const macRotX = reducedMotion ? 0 : lerp(10, 0, unfold);
        act4Macbook.style.transform =
          'translate3d(' + (px * 10).toFixed(1) + 'px, ' + (py * 8).toFixed(1) + 'px, 0) scale(' + lerp(0.92, 1.03, t4).toFixed(4) + ') rotateX(' + macRotX.toFixed(2) + 'deg)';
      }
      if (act4MacStart) act4MacStart.style.opacity = (1 - unfold).toFixed(3);
      if (act4MacEnd) act4MacEnd.style.opacity = unfold.toFixed(3);

      const sensorGlow = smoothstep(0.70, 0.78, p);
      if (act4Watch) {
        act4Watch.style.transform = 'translate3d(' + lerp(12, 0, smoothstep(0.64, 0.72, p)).toFixed(2) + '%, 0, 0)';
      }
      if (act4WatchStart) act4WatchStart.style.opacity = (1 - sensorGlow).toFixed(3);
      if (act4WatchEnd) act4WatchEnd.style.opacity = sensorGlow.toFixed(3);
      if (act4Copy) {
        act4Copy.style.transform = 'translate3d(' + (-px * 5).toFixed(1) + 'px, 0, 0)';
      }
    }

    // ACT 5: 0.84 -> 1.00 (Finale)
    const a5Op = smoothstep(0.84, 0.89, p);
    setActVisible(5, p >= 0.835, a5Op);
    if (p >= 0.835) {
      const t5 = clamp((p - 0.84) / 0.16, 0, 1);
      if (act5Watch) {
        act5Watch.style.transform = 'scale(' + lerp(0.92, 1.06, t5).toFixed(4) + ')';
      }
      if (act5Copy) {
        act5Copy.style.transform = 'translate3d(' + (-px * 6).toFixed(1) + 'px, ' + lerp(6, 0, t5).toFixed(2) + '%, 0)';
      }
    }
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
      mediaBtn.setAttribute('aria-label', 'Configurar ' + prod.name);
      const img = document.createElement('img');
      img.src = activeImage;
      img.alt = prod.name + (sel.color ? ' na cor ' + sel.color : '');
      img.loading = 'lazy';
      mediaBtn.appendChild(img);
      mediaBtn.addEventListener('click', function () {
        openProductModal(prod.id);
      });
      card.appendChild(mediaBtn);

      const swatches = document.createElement('div');
      swatches.className = 'product-swatches';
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
          swatches.querySelectorAll('.swatch-btn').forEach(function (b) {
            b.classList.remove('is-active');
          });
          sw.classList.add('is-active');
          waBtn.href = catalog.buildWhatsAppUrl(prod, sel);
        });
        swatches.appendChild(sw);
      });
      card.appendChild(swatches);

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

      const summary = document.createElement('p');
      summary.className = 'product-summary';
      summary.textContent = prod.shortSummary;
      card.appendChild(summary);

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
      waBtn.appendChild(document.createTextNode('Negociar no WhatsApp'));

      const configBtn = document.createElement('button');
      configBtn.type = 'button';
      configBtn.className = 'btn-secondary';
      configBtn.textContent = 'Configurar';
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

  // --- Modal Configurator ---
  const modalEl = document.getElementById('product-modal');
  const modalCloseBtn = document.getElementById('modal-close-btn');
  const modalImgEl = document.getElementById('modal-image');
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
    previewLines.push('Pagamento: ' + sel.payment);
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

  // --- Boot & Ready Gate ---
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
      document.querySelectorAll('.act.is-active img, .hero-official-logo')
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
