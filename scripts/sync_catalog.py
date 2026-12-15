#!/usr/bin/env python3
"""
Syncs the official Acanto Tech product catalog and brand assets from
https://acantotech.com/api/catalog into local WebP images and data/catalog.js.
"""

from __future__ import annotations

import io
import json
import os
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image

BASE_URL = "https://acantotech.com"
CATALOG_API = f"{BASE_URL}/api/catalog"

ROOT = Path(__file__).resolve().parent.parent
BRAND_DIR = ROOT / "assets" / "brand"
PRODUCTS_DIR = ROOT / "assets" / "products"
DATA_FILE = ROOT / "data" / "catalog.js"

PRIORITY_ORDER = [
    "iphone-18-pro-max",
    "iphone-18-pro",
    "iphone-17-pro-max",
    "airpods-max-2",
    "macbook-air-13",
    "apple-watch-series-11",
    "iphone-17-pro",
    "iphone-17",
    "iphone-17e",
    "iphone-16-4z4",
    "macbook-neo-13",
    "airpods-pro-3",
    "airpods-4",
    "apple-watch-se-3",
    "iphone-15-por",
    "iphone-15",
    "iphone-14-pro-max",
]

CATEGORY_LABELS = {
    "celulares": "Celulares",
    "airpods": "AirPods",
    "macbook": "MacBook",
    "watch": "Watch",
}

CURATED_COPY: dict[str, dict[str, Any]] = {
    "iphone-18-pro-max": {
        "shortSummary": "Flagship Apple lacrado com tela ampla, conjunto Pro e nota fiscal.",
        "description": "Modelo topo de linha lacrado de fábrica, indicado para quem busca máxima tela, autonomia estendida e desempenho profissional em foto e vídeo. Acompanha nota fiscal, conferência completa e entrega em todo o Rio de Janeiro.",
    },
    "iphone-18-pro": {
        "shortSummary": "Estrutura Pro compacta, aparelho lacrado com nota fiscal e garantia.",
        "description": "Desempenho avançado em formato ergonômico para uso intenso no dia a dia, fotografia de alta precisão e fluxo de trabalho móvel. Produto lacrado com procedência verificada e atendimento direto.",
    },
    "iphone-17-pro-max": {
        "shortSummary": "Linha Pro Max lacrada com opções até 2TB, nota fiscal e entrega no Rio.",
        "description": "Aparelho lacrado de alta capacidade para gravações em alta resolução, multitarefa exigente e bateria para o dia inteiro. Disponível nas cores Azul, Branco e Laranja com envio rápido no Rio.",
    },
    "iphone-17-pro": {
        "shortSummary": "Performance Pro lacrada de 256GB a 2TB nas cores Prata, Azul e Laranja.",
        "description": "Equilíbrio preciso entre portabilidade e poder de processamento para fotografia, vídeo e rotina executiva. Produto novo lacrado com nota fiscal e confirmação ágil via WhatsApp.",
    },
    "iphone-17": {
        "shortSummary": "Geração atual lacrada em cinco cores, com opções de 256GB e 512GB.",
        "description": "Design leve e fluido para o uso diário com tela vibrante, câmeras versáteis e excelente autonomia. Entregue lacrado com nota fiscal e suporte dedicado da Acanto Tech.",
    },
    "iphone-17e": {
        "shortSummary": "Entrada da linha 17 lacrada com 256GB ou 512GB e ótimo custo-benefício.",
        "description": "Porta de entrada moderna para o ecossistema Apple com fluidez de nova geração e armazenamento generoso desde a versão base. Aparelho lacrado com garantia e nota fiscal.",
    },
    "iphone-16-4z4": {
        "shortSummary": "iPhone 16 lacrado de 128GB a 512GB com cores vibrantes e nota fiscal.",
        "description": "Construção refinada com chip rápido, ótima captura de imagem e opções de armazenamento para diferentes perfis de uso. Produto lacrado, conferido e pronto para entrega.",
    },
    "iphone-15-por": {
        "shortSummary": "Seminovo em titânio revisado, com nota fiscal e opções de 128GB ou 256GB.",
        "description": "Acabamento leve em titânio com conjunto óptico Pro, selecionado e conferido em múltiplos pontos pela equipe Acanto Tech. Condição seminova com procedência e nota fiscal.",
    },
    "iphone-15": {
        "shortSummary": "Seminovo conferido com USB-C, 128GB ou 256GB e garantia de procedência.",
        "description": "Experiência fluida com porta USB-C, câmera principal de alta nitidez e visual moderno em cores clássicas e suaves. Aparelho seminovo revisado e entregue com nota fiscal.",
    },
    "iphone-14-pro-max": {
        "shortSummary": "Seminovo tela grande da linha Pro Max, conferido e com nota fiscal.",
        "description": "Tela ampla e construção em aço inoxidável para quem busca o porte Pro Max com excelente relação entre valor e desempenho. Seminovo selecionado com conferência técnica completa.",
    },
    "airpods-max-2": {
        "shortSummary": "Headphone circum-auricular Apple lacrado com cancelamento ativo e áudio espacial.",
        "description": "Arco em malha respirável, conchas em alumínio anodizado e cancelamento ativo de ruído para imersão em trabalho ou música. Produto lacrado com nota fiscal e quatro acabamentos.",
    },
    "airpods-pro-3": {
        "shortSummary": "Fones intra-auriculares lacrados com cancelamento ativo de última geração.",
        "description": "Isolamento acústico preciso, áudio adaptativo e ajuste confortável para deslocamentos, chamadas e treinos. Caixa lacrada de fábrica com nota fiscal.",
    },
    "airpods-4": {
        "shortSummary": "Fones abertos Apple lacrados, leves e prontos para o ecossistema iOS.",
        "description": "Design anatômico sem ponteiras de silicone, pareamento instantâneo e estojo compacto para o uso contínuo. Produto lacrado com procedência e nota fiscal.",
    },
    "macbook-air-13": {
        "shortSummary": "Notebook ultrafino com chip M5, até 24GB de RAM e SSD de 512GB ou 1TB.",
        "description": "Silencioso, portátil e preparado para fluxos criativos, programação e rotina corporativa com o novo chip M5 e até 24GB de memória unificada. Lacrado com nota fiscal.",
    },
    "macbook-neo-13": {
        "shortSummary": "MacBook compacto com chip A18 Pro, 8GB de RAM e cores exclusivas.",
        "description": "Leveza máxima para estudos, viagens e produtividade cotidiana com inicialização instantânea e acabamento diferenciado em três tons. Novo lacrado com nota fiscal.",
    },
    "apple-watch-series-11": {
        "shortSummary": "Smartwatch lacrado em caixas de 42 mm ou 46 mm com sensores avançados.",
        "description": "Monitoramento contínuo de saúde, treinos e notificações em caixa fina de alumínio disponível em dois tamanhos. Produto lacrado com garantia e entrega no Rio.",
    },
    "apple-watch-se-3": {
        "shortSummary": "Relógio inteligente Apple lacrado, leve e completo para o dia a dia.",
        "description": "Recursos essenciais de atividade física, segurança e integração perfeita com o iPhone em uma proposta equilibrada. Lacrado com nota fiscal e atendimento humano.",
    },
}


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "AcantoTechSync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def save_webp(raw: bytes, dest: Path, max_width: int = 1000) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(io.BytesIO(raw)) as img:
        has_alpha = img.mode in ("RGBA", "LA") or (
            img.mode == "P" and "transparency" in img.info
        )
        converted = img.convert("RGBA" if has_alpha else "RGB")
        if converted.width > max_width:
            ratio = max_width / converted.width
            new_size = (max_width, max(1, int(round(converted.height * ratio))))
            converted = converted.resize(new_size, Image.Resampling.LANCZOS)
        converted.save(dest, "WEBP", quality=88, alpha_quality=100, method=6)


def normalize_media_url(path_or_url: str) -> str:
    if path_or_url.startswith("http://") or path_or_url.startswith("https://"):
        return path_or_url
    if not path_or_url.startswith("/"):
        return f"{BASE_URL}/{path_or_url}"
    return f"{BASE_URL}{path_or_url}"


def build_highlights(raw_prod: dict[str, Any]) -> list[str]:
    highlights: list[str] = [f"Condição: {raw_prod.get('cond', 'Lacrado')}"]
    for opt in raw_prod.get("options") or []:
        label = opt.get("label", "").strip()
        sold_out = set(opt.get("soldOut") or [])
        avail_vals = [
            v[0]
            for idx, v in enumerate(opt.get("values") or [])
            if idx not in sold_out and v and v[0]
        ]
        if label and avail_vals:
            highlights.append(f"{label}: {', '.join(avail_vals)}")
    colors = [c[0] for c in (raw_prod.get("colors") or []) if c and c[0]]
    if colors:
        highlights.append(f"Cores: {', '.join(colors)}")
    highlights.append("Nota fiscal e conferência")
    return highlights[:4]


def main() -> None:
    BRAND_DIR.mkdir(parents=True, exist_ok=True)
    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    # 1. Download official brand logo & icon
    logo_bytes = fetch_bytes(f"{BASE_URL}/img/acanto-logo.png")
    (BRAND_DIR / "acanto-logo.png").write_bytes(logo_bytes)
    favicon_bytes = fetch_bytes(f"{BASE_URL}/icons/icon-192.png")
    (BRAND_DIR / "favicon.png").write_bytes(favicon_bytes)
    print("Downloaded brand logo and favicon.")

    # 2. Fetch catalog JSON
    catalog_raw = json.loads(fetch_bytes(CATALOG_API).decode("utf-8"))
    raw_products: list[dict[str, Any]] = catalog_raw.get("products", [])
    print(f"Fetched {len(raw_products)} products from {CATALOG_API}.")

    order_map = {pid: idx for idx, pid in enumerate(PRIORITY_ORDER)}
    raw_products.sort(key=lambda p: (order_map.get(p["id"], 999), p["name"]))

    normalized_products: list[dict[str, Any]] = []
    downloaded_count = 0

    for prod in raw_products:
        pid = prod["id"]
        cat = prod.get("cat", "celulares")
        cat_label = CATEGORY_LABELS.get(cat, cat.capitalize())

        url_to_local: dict[str, str] = {}
        media_urls: list[str] = []

        for color in prod.get("colors") or []:
            if len(color) >= 3 and color[2]:
                media_urls.append(color[2])
        for gal_url in prod.get("gallery") or []:
            if gal_url:
                media_urls.append(gal_url)

        img_idx = 1
        for m_url in media_urls:
            if m_url in url_to_local:
                continue
            dest_name = f"{pid}-{img_idx}.webp"
            dest_path = PRODUCTS_DIR / dest_name
            if not dest_path.exists():
                raw_img = fetch_bytes(normalize_media_url(m_url))
                save_webp(raw_img, dest_path)
                downloaded_count += 1
            url_to_local[m_url] = f"assets/products/{dest_name}"
            img_idx += 1

        colors_out = set(prod.get("colorsOut") or [])
        colors_norm = []
        for c_idx, c in enumerate(prod.get("colors") or []):
            c_name = c[0] if len(c) > 0 else "Padrão"
            c_hex = c[1] if len(c) > 1 else "#2A2A2F"
            c_url = c[2] if len(c) > 2 else ""
            colors_norm.append(
                {
                    "name": c_name,
                    "hex": c_hex,
                    "image": url_to_local.get(c_url, ""),
                    "soldOut": c_idx in colors_out,
                }
            )

        gallery_norm = [
            url_to_local[g] for g in (prod.get("gallery") or []) if g in url_to_local
        ]
        primary_image = (
            next((c["image"] for c in colors_norm if c["image"]), "")
            or (gallery_norm[0] if gallery_norm else "")
        )

        options_norm = []
        for opt in prod.get("options") or []:
            sold_out = set(opt.get("soldOut") or [])
            vals = []
            for v_idx, v in enumerate(opt.get("values") or []):
                if not v:
                    continue
                vals.append(
                    {
                        "label": str(v[0]),
                        "soldOut": v_idx in sold_out,
                    }
                )
            options_norm.append(
                {
                    "label": opt.get("label", "Opção"),
                    "values": vals,
                }
            )

        curated = CURATED_COPY.get(pid, {})
        cond = prod.get("cond", "Lacrado")
        short_summary = curated.get(
            "shortSummary",
            f"{prod.get('brand', 'Apple')} {prod['name']} ({cond}) com nota fiscal e atendimento no Rio.",
        )
        description = curated.get(
            "description",
            f"{prod['name']} em condição {cond.lower()}, selecionado com procedência verificada e nota fiscal. Confirme disponibilidade e valores no atendimento.",
        )

        normalized_products.append(
            {
                "id": pid,
                "name": prod["name"],
                "brand": prod.get("brand", "Apple"),
                "category": cat,
                "categoryLabel": cat_label,
                "condition": cond,
                "image": primary_image,
                "gallery": gallery_norm,
                "colors": colors_norm,
                "options": options_norm,
                "highlights": build_highlights(prod),
                "shortSummary": short_summary,
                "description": description,
                "warranty": "Nota fiscal e garantia de procedência",
                "delivery": "Entrega em todo o Rio de Janeiro",
                "prototypeUrl": f"{BASE_URL}/produtos/{pid}",
            }
        )

    store_config = {
        "name": "Acanto Tech",
        "whatsappNumber": "5521991685763",
        "whatsappDisplay": "(21) 99168-5763",
        "instagramUrl": "https://www.instagram.com/acantotechrj/",
        "instagramHandle": "@acantotechrj",
        "city": "Rio de Janeiro - RJ",
        "deliveryNote": "Entrega em todo o Rio",
        "cnpj": "68.599.536/0001-09",
        "paymentMethods": ["Pix", "Cartão de crédito", "A definir"],
        "legalNotice": (
            "Loja independente e multimarcas. As marcas citadas pertencem aos "
            "respectivos fabricantes e aparecem apenas para identificar os produtos "
            "vendidos. Preços, ofertas e estoque são confirmados no atendimento."
        ),
    }

    js_output = f"""// Auto-generated from https://acantotech.com/api/catalog via scripts/sync_catalog.py
(function () {{
  const STORE_CONFIG = {json.dumps(store_config, ensure_ascii=False, indent=2)};

  const PRODUCTS = {json.dumps(normalized_products, ensure_ascii=False, indent=2)};

  function getProductDeepLink(product) {{
    if (!product) return 'https://acantotech.com/';
    if (typeof window !== 'undefined' && window.location && /^https?:/.test(window.location.protocol)) {{
      return window.location.origin + window.location.pathname + '#produto-' + product.id;
    }}
    return product.prototypeUrl || ('https://acantotech.com/produtos/' + product.id);
  }}

  function getDefaultSelection(product) {{
    const firstColor = (product.colors || []).find(function (c) {{ return !c.soldOut; }}) || (product.colors || [])[0];
    const selectedOptions = {{}};
    (product.options || []).forEach(function (opt) {{
      const firstAvail = (opt.values || []).find(function (v) {{ return !v.soldOut; }}) || (opt.values || [])[0];
      if (firstAvail) {{
        selectedOptions[opt.label] = firstAvail.label;
      }}
    }});
    return {{
      color: firstColor ? firstColor.name : '',
      options: selectedOptions,
      payment: 'A definir'
    }};
  }}

  function buildWhatsAppUrl(product, selection) {{
    const sel = selection || getDefaultSelection(product);
    const lines = [
      'Olá, Acanto Tech! Tenho interesse neste produto:',
      '',
      '*' + product.name + '* (' + product.condition + ')'
    ];
    if (sel.color) {{
      lines.push('Cor: ' + sel.color);
    }}
    if (sel.options) {{
      Object.keys(sel.options).forEach(function (label) {{
        if (sel.options[label]) {{
          lines.push(label + ': ' + sel.options[label]);
        }}
      }});
    }}
    if (product.shortSummary) {{
      lines.push('Resumo: ' + product.shortSummary);
    }}
    if (sel.payment) {{
      lines.push('Pagamento preferido: ' + sel.payment);
    }}
    lines.push('Link do produto: ' + getProductDeepLink(product));

    return 'https://wa.me/' + STORE_CONFIG.whatsappNumber + '?text=' + encodeURIComponent(lines.join('\\n'));
  }}

  function buildGeneralWhatsAppUrl(topic) {{
    const text = topic
      ? 'Olá! Vim pelo site da Acanto Tech e gostaria de saber mais sobre: ' + topic
      : 'Olá! Vim pelo site da Acanto Tech e gostaria de atendimento.';
    return 'https://wa.me/' + STORE_CONFIG.whatsappNumber + '?text=' + encodeURIComponent(text);
  }}

  window.ACANTO_CATALOG = {{
    STORE_CONFIG: STORE_CONFIG,
    PRODUCTS: PRODUCTS,
    getProductDeepLink: getProductDeepLink,
    getDefaultSelection: getDefaultSelection,
    buildWhatsAppUrl: buildWhatsAppUrl,
    buildGeneralWhatsAppUrl: buildGeneralWhatsAppUrl
  }};
}})();
"""

    DATA_FILE.write_text(js_output, encoding="utf-8")
    print(f"Wrote {len(normalized_products)} products to {DATA_FILE} ({downloaded_count} new WebP images saved).")


if __name__ == "__main__":
    main()
