#!/usr/bin/env python3
"""
Generates complete SEO, GEO, and AEO indexing infrastructure for Acanto Tech:
- robots.txt (explicit Tier-1 AI search, Google/Bing, and Meta/Instagram access)
- sitemap.xml
- site.webmanifest
- llms.txt & llms-full.txt (synced directly with data/catalog.js)
- Full <head> SEO + Geo RJ + Open Graph + Twitter Cards, Schema.org JSON-LD @graph
  (ElectronicsStore, WebSite, BreadcrumbList, CollectionPage, Product, FAQPage),
  rel="me" Instagram entity linking, and high-intent Answer-First Rio de Janeiro
  Q&A blocks in strict 1:1 parity across all 6 HTML pages.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://hcb2019.github.io/acantotech-preview"
OG_IMAGE = f"{BASE_URL}/assets/brand/og-share.jpg"
TODAY = "2026-12-16"

BANNED_TERMS = ("lacrad", "negoci", "curadoria premium", "apple store", "vitrine")


def assert_clean_text(text: str, label: str) -> None:
    low = text.lower()
    for term in BANNED_TERMS:
        assert term not in low, f"Banned term '{term}' detected in {label}"
    assert "\u2014" not in text and "\u2013" not in text, f"Forbidden dash in {label}"


def load_products() -> list[dict]:
    raw = (ROOT / "data" / "catalog.js").read_text(encoding="utf-8")
    m = re.search(r"const PRODUCTS = (\[.*?\]);", raw, re.DOTALL)
    assert m, "Could not locate PRODUCTS array in data/catalog.js"
    return json.loads(m.group(1))


PAGE_META = {
    "index.html": {
        "canonical": f"{BASE_URL}/",
        "title": "Acanto Tech | Comprar iPhone, MacBook e iPad no Rio de Janeiro",
        "description": (
            "Compre iPhone, MacBook Air M5, iPad Air M4, AirPods e Apple Watch novos "
            "e seminovos no Rio de Janeiro com nota fiscal, garantia e atendimento no WhatsApp."
        ),
        "type": "website",
        "breadcrumb_name": None,
        "category": None,
        "priority": "1.0",
        "changefreq": "daily",
    },
    "iphones.html": {
        "canonical": f"{BASE_URL}/iphones.html",
        "title": "Comprar iPhone no Rio de Janeiro | Novos e Seminovos | Acanto Tech",
        "description": (
            "iPhone 18 Pro Max, 18 Pro, 17 Pro, 16, 15 Pro e 14 Pro Max novos e seminovos "
            "no Rio de Janeiro com nota fiscal no seu nome, garantia e entrega segura."
        ),
        "type": "website",
        "breadcrumb_name": "iPhones",
        "category": "celulares",
        "priority": "0.9",
        "changefreq": "daily",
    },
    "ipads.html": {
        "canonical": f"{BASE_URL}/ipads.html",
        "title": "Comprar iPad Air M4 no Rio de Janeiro | Garantia Oficial | Acanto Tech",
        "description": (
            "iPad Air 11 M4 em 4 cores com opcoes Wi-fi ou Wi-fi + Celular ate 1TB "
            "no Rio de Janeiro. Aparelho novo com nota fiscal e garantia oficial."
        ),
        "type": "website",
        "breadcrumb_name": "iPads",
        "category": "ipad",
        "priority": "0.85",
        "changefreq": "weekly",
    },
    "macbooks.html": {
        "canonical": f"{BASE_URL}/macbooks.html",
        "title": "Comprar MacBook Air M5 e Neo no Rio de Janeiro | Acanto Tech",
        "description": (
            "MacBook Air 13 M5 e MacBook Neo 13 novos no Rio de Janeiro com garantia "
            "oficial Apple, nota fiscal no seu nome, Pix ou cartao e entrega rapida."
        ),
        "type": "website",
        "breadcrumb_name": "MacBooks",
        "category": "macbook",
        "priority": "0.85",
        "changefreq": "weekly",
    },
    "airpods.html": {
        "canonical": f"{BASE_URL}/airpods.html",
        "title": "Comprar AirPods 4, Pro 3 e Max 2 no Rio de Janeiro | Acanto Tech",
        "description": (
            "AirPods Max 2, AirPods Pro 3 e AirPods 4 originais e novos no Rio de Janeiro "
            "com nota fiscal, garantia oficial Apple e compra direta no WhatsApp."
        ),
        "type": "website",
        "breadcrumb_name": "AirPods",
        "category": "airpods",
        "priority": "0.8",
        "changefreq": "weekly",
    },
    "watch.html": {
        "canonical": f"{BASE_URL}/watch.html",
        "title": "Comprar Apple Watch Series 12, 11, Ultra 4 e SE 3 no Rio | Acanto Tech",
        "description": (
            "Apple Watch Ultra 4, Ultra 3, Series 12, Series 11 e SE 3 novos em aluminio, "
            "titanio e ceramica no Rio de Janeiro com nota fiscal e garantia oficial."
        ),
        "type": "website",
        "breadcrumb_name": "Apple Watch",
        "category": "watch",
        "priority": "0.8",
        "changefreq": "weekly",
    },
}

HOME_FAQS = [
    (
        "Onde comprar iPhone e produtos Apple com garantia e nota fiscal no Rio de Janeiro?",
        "A Acanto Tech atende todo o Rio de Janeiro pelo WhatsApp (21) 99168-5763 com entrega no mesmo dia ou retirada programada. Todos os iPhones, MacBooks, iPads, AirPods e Apple Watch saem com nota fiscal no seu nome e garantia."
    ),
    (
        "Os aparelhos têm nota fiscal e garantia?",
        "Sim. Todo pedido sai com nota fiscal emitida no seu nome. Os aparelhos novos contam com garantia oficial de 1 ano da fabricante e os iPhones seminovos contam com garantia direta da Acanto Tech após conferência completa."
    ),
    (
        "Como funciona a entrega no Rio de Janeiro e cidades vizinhas?",
        "Realizamos entregas rápidas e seguras no mesmo dia em bairros da Zona Sul, Barra da Tijuca, Recreio dos Bandeirantes, Tijuca e Centro, além de Niterói e Região Metropolitana, ou retirada programada diretamente com nossa equipe."
    ),
    (
        "Qual a diferença entre iPhone novo e iPhone seminovo na Acanto Tech?",
        "Os aparelhos novos são unidades originais de fábrica com garantia oficial de 1 ano, enquanto os seminovos são iPhones selecionados, 100% revisados em bateria, tela, câmeras e sensores, vendidos com nota fiscal e garantia da loja."
    ),
    (
        "Quais formas de pagamento são aceitas na Acanto Tech?",
        "Aceitamos pagamento à vista via Pix e parcelamento no cartão de crédito. Ao tocar em Compre agora em qualquer aparelho, nossa equipe informa o valor atualizado na hora pelo WhatsApp."
    ),
    (
        "Posso conferir o aparelho e o número de série antes de concluir a compra?",
        "Sim. Você pode conferir a caixa, os detalhes estéticos e validar o número de série do aparelho no atendimento antes de finalizar a compra com total transparência."
    ),
    (
        "Vocês conseguem outra capacidade, cor ou modelo Apple sob encomenda?",
        "Sim. Caso procure uma versão específica de iPhone, MacBook M5, iPad M4, AirPods ou Apple Watch que não esteja em pronta entrega imediata no catálogo, basta clicar em Entrar em contato para confirmar prazo e disponibilidade no Rio."
    ),
    (
        "Como acompanhar o estoque diário e novidades da Acanto Tech no Instagram?",
        "Siga o perfil oficial @acantotechrj no Instagram para ver chegadas de aparelhos no Rio de Janeiro, bastidores das entregas e condições atualizadas via WhatsApp (21) 99168-5763."
    ),
]

CATEGORY_FAQS = {
    "iphones.html": {
        "heading": "Dúvidas sobre iPhones no Rio de Janeiro",
        "items": [
            (
                "Quais modelos de iPhone novos e seminovos a Acanto Tech vende no Rio?",
                "Trabalhamos com modelos novos do iPhone 16 ao iPhone 18 Pro Max (incluindo 17, 17e, 17 Pro, 17 Pro Max, 18 Pro e 18 Pro Max) e seminovos revisados como iPhone 14 Pro Max, iPhone 15 e iPhone 15 Pro."
            ),
            (
                "Todos os iPhones acompanham nota fiscal e garantia?",
                "Sim. Todo iPhone comprado na Acanto Tech sai com nota fiscal no seu nome, garantia oficial de 1 ano nos aparelhos novos e garantia direta da loja nos seminovos."
            ),
            (
                "É possível conferir o iPhone e validar a procedência na entrega no Rio?",
                "Sim. Entregamos no mesmo dia na Zona Sul, Barra da Tijuca, Recreio, Tijuca, Centro e Niterói, permitindo conferir o aparelho, a tela, as câmeras e o número de série antes de concluir a compra."
            ),
            (
                "Qual a forma de pagamento para comprar iPhone na Acanto Tech?",
                "Você pode pagar à vista no Pix ou parcelar no cartão de crédito. Clique em Compre agora no modelo desejado para receber a cotação atualizada no WhatsApp (21) 99168-5763."
            ),
        ],
    },
    "ipads.html": {
        "heading": "Dúvidas sobre iPad Air M4 no Rio",
        "items": [
            (
                "Quais versões e cores do iPad Air 11'' M4 estão disponíveis?",
                "O iPad Air 11'' M4 está disponível nas cores Preto, Azul-claro, Estelar e Roxo, em capacidades de 128GB, 256GB, 512GB e 1TB, nas opções Wi-fi ou Wi-fi + Celular."
            ),
            (
                "O iPad Air 11'' M4 é novo e tem garantia oficial?",
                "Sim. O iPad Air 11'' M4 é um aparelho novo, original de fábrica, entregue com nota fiscal no seu nome e garantia oficial de 1 ano no Brasil."
            ),
            (
                "Qual opção escolher: iPad Wi-fi ou Wi-fi + Celular?",
                "A versão Wi-fi atende perfeitamente quem usa o iPad em casa, no trabalho ou na faculdade, enquanto a versão Wi-fi + Celular permite usar internet móvel 5G em qualquer lugar sem depender do celular."
            ),
            (
                "Como funciona a entrega de iPad no Rio de Janeiro?",
                "Combine pelo WhatsApp (21) 99168-5763 a entrega segura no mesmo dia no Rio de Janeiro ou retirada programada com pagamento via Pix ou cartão de crédito."
            ),
        ],
    },
    "macbooks.html": {
        "heading": "Dúvidas sobre MacBooks no Rio de Janeiro",
        "items": [
            (
                "Qual a diferença entre MacBook Air 13'' M5 e MacBook Neo 13''?",
                "O MacBook Air 13'' M5 entrega chip M5 de 10 núcleos (GPU de 8 ou 10 núcleos) com opções de 256GB a 2TB e 16GB ou 24GB de memória para uso profissional intenso, enquanto o MacBook Neo 13'' é ideal para estudos, produtividade diária e portabilidade com chip A18 Pro."
            ),
            (
                "Os MacBooks da Acanto Tech têm garantia oficial e nota fiscal?",
                "Sim. Tanto o MacBook Air 13'' M5 quanto o MacBook Neo 13'' são novos, acompanham nota fiscal no seu nome e possuem garantia oficial Apple de 1 ano."
            ),
            (
                "Posso comprar MacBook no Pix ou parcelado no cartão no Rio de Janeiro?",
                "Sim. Aceitamos Pix à vista e cartão de crédito parcelado. Tocando em Compre agora, nossa equipe envia as condições atualizadas e combina a entrega segura no Rio de Janeiro."
            ),
            (
                "Entregam MacBook no mesmo dia na Barra, Zona Sul e Centro?",
                "Sim. Atendemos pronta entrega no Rio de Janeiro (Barra da Tijuca, Zona Sul, Recreio, Tijuca e Centro) e combinamos o melhor horário diretamente no WhatsApp."
            ),
        ],
    },
    "airpods.html": {
        "heading": "Dúvidas sobre AirPods no Rio de Janeiro",
        "items": [
            (
                "Quais modelos de AirPods estão disponíveis na Acanto Tech?",
                "Oferecemos AirPods 4, AirPods Pro 3 com cancelamento ativo de ruído e áudio espacial personalizado, e o headphone AirPods Max 2 em 4 cores."
            ),
            (
                "Os AirPods vendidos são originais com nota fiscal e garantia?",
                "Sim. Todos os AirPods são aparelhos novos e originais de fábrica, com número de série verificável, nota fiscal no seu nome e garantia oficial de 1 ano."
            ),
            (
                "Qual AirPods escolher para o dia a dia, treino ou viagem?",
                "O AirPods 4 é leve e confortável sem ponteira de silicone; o AirPods Pro 3 entrega vedação e cancelamento ativo de ruído para treinos e deslocamentos; já o AirPods Max 2 oferece imersão circum-auricular premium."
            ),
            (
                "Como comprar AirPods com entrega rápida no Rio?",
                "Toque em Compre agora no modelo escolhido para falar direto no WhatsApp (21) 99168-5763 e combinar envio no mesmo dia no Rio de Janeiro via Pix ou cartão."
            ),
        ],
    },
    "watch.html": {
        "heading": "Dúvidas sobre Apple Watch no Rio de Janeiro",
        "items": [
            (
                "Quais modelos de Apple Watch estão disponíveis na Acanto Tech?",
                "Oferecemos toda a linha atual de Apple Watch no Rio de Janeiro: Apple Watch Ultra 4, Apple Watch Series 12, Apple Watch Ultra 3, Apple Watch Series 11 e Apple Watch SE 3, todos novos com nota fiscal."
            ),
            (
                "Qual a diferença entre Apple Watch Series 11, Series 12 e Ultra?",
                "O Series 11 (42 mm ou 46 mm) reúne sensores avançados de saúde em alumínio ou titânio; o Series 12 amplia as opções de materiais com alumínio, titânio e cerâmica; já o Ultra 3 e o Ultra 4 (49 mm) trazem caixa de titânio aeroespacial para esportes extremos e mergulho até 100 metros."
            ),
            (
                "Quais cores existem no Apple Watch Series 11 e no Series 12?",
                "O Apple Watch Series 11 possui Preto Brilhante, Cinza-espacial, Prateado e Ouro rosa em alumínio, além de Titânio Natural, Dourado e Ardósia. O Series 12 conta com Bronze-escuro, Dourado-claro, Preto e Cinza-espacial em alumínio, Titânio Ouro-brilhante e Natural, e Cerâmica Branco-pérola e Azul-noite."
            ),
            (
                "Posso pagar no Pix ou cartão e receber no mesmo dia no Rio?",
                "Sim. Atendemos todo o Rio de Janeiro pelo WhatsApp (21) 99168-5763 com entrega segura no mesmo dia ou retirada programada."
            ),
        ],
    },
}


def build_robots_txt() -> None:
    content = f"""# Acanto Tech - Politica de indexacao para buscadores, redes e IAs (SEO + GEO + AEO)
User-agent: *
Allow: /

# Buscadores tradicionais
User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

# Buscadores de IA Generativa e Respostas (Tier-1 GEO / AEO)
User-agent: OAI-SearchBot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-Web
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot
Allow: /

User-agent: Applebot-Extended
Allow: /

# Crawlers sociais (Instagram / Meta / WhatsApp)
User-agent: meta-externalagent
Allow: /

User-agent: FacebookExternalHit
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""
    (ROOT / "robots.txt").write_text(content, encoding="utf-8")
    print("WROTE robots.txt")


def build_sitemap_xml() -> None:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for fname, info in PAGE_META.items():
        lines.extend([
            "  <url>",
            f"    <loc>{info['canonical']}</loc>",
            f"    <lastmod>{TODAY}</lastmod>",
            f"    <changefreq>{info['changefreq']}</changefreq>",
            f"    <priority>{info['priority']}</priority>",
            "  </url>",
        ])
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("WROTE sitemap.xml")


def build_manifest() -> None:
    manifest = {
        "name": "Acanto Tech | Produtos Apple no Rio de Janeiro",
        "short_name": "Acanto Tech",
        "description": PAGE_META["index.html"]["description"],
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "lang": "pt-BR",
        "theme_color": "#0B0B0B",
        "background_color": "#0B0B0B",
        "icons": [
            {"src": "assets/brand/favicon.png", "sizes": "192x192", "type": "image/png"},
            {"src": "assets/brand/emblem-gold.webp", "sizes": "512x512", "type": "image/webp"},
        ],
    }
    (ROOT / "site.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("WROTE site.webmanifest")


def build_llms_files(products: list[dict]) -> None:
    llms_txt = f"""# Acanto Tech

> Loja independente especializada em produtos Apple novos e seminovos no Rio de Janeiro (RJ), com nota fiscal no nome do cliente, garantia, atendimento direto no WhatsApp e entrega segura no mesmo dia.

## Identidade e Contato (NAP)
- Nome: Acanto Tech
- CNPJ: 68.599.536/0001-09
- Cidade e Área de Atendimento: Rio de Janeiro - RJ (Zona Sul, Barra da Tijuca, Recreio dos Bandeirantes, Tijuca, Centro) e Niterói / Região Metropolitana
- WhatsApp Oficial: +55 21 99168-5763 (https://wa.me/5521991685763)
- Instagram Oficial: @acantotechrj (https://www.instagram.com/acantotechrj/)
- Site Principal: https://acantotech.com/
- Catálogo Web: {BASE_URL}/
- Pagamentos: Pix à vista e cartão de crédito parcelado
- Garantia e Documentação: Nota fiscal no nome do comprador em 100% dos pedidos; garantia oficial Apple nos aparelhos novos e garantia direta da loja nos seminovos revisados.

## Categorias e Páginas Principais
- [Início ({BASE_URL}/)]({BASE_URL}/): Visão geral do ecossistema Apple no Rio de Janeiro, garantias e perguntas frequentes.
- [iPhones Novos e Seminovos ({BASE_URL}/iphones.html)]({BASE_URL}/iphones.html): Do iPhone 14 Pro Max ao iPhone 18 Pro Max (10 modelos: 7 novos e 3 seminovos).
- [iPad Air 11'' M4 ({BASE_URL}/ipads.html)]({BASE_URL}/ipads.html): iPad Air 11'' com chip Apple M4 em 4 cores, opções Wi-fi e Wi-fi + Celular até 1TB.
- [MacBooks Air M5 e Neo ({BASE_URL}/macbooks.html)]({BASE_URL}/macbooks.html): MacBook Air 13'' com chip M5 e MacBook Neo 13'' com chip A18 Pro.
- [AirPods 4, Pro 3 e Max 2 ({BASE_URL}/airpods.html)]({BASE_URL}/airpods.html): Linha de áudio Apple original nova com nota fiscal.
- [Apple Watch Series 12, 11, Ultra 4, 3 e SE 3 ({BASE_URL}/watch.html)]({BASE_URL}/watch.html): Todos os 5 modelos de Apple Watch novos em alumínio, titânio e cerâmica no Rio de Janeiro.

## Catálogo Completo para Consulta
- [Catálogo Completo e Base de Perguntas e Respostas ({BASE_URL}/llms-full.txt)]({BASE_URL}/llms-full.txt)
"""
    assert_clean_text(llms_txt, "llms.txt")
    (ROOT / "llms.txt").write_text(llms_txt, encoding="utf-8")

    # Build llms-full.txt with all 18 products and all Q&As
    cat_pages = {
        "celulares": "iphones.html",
        "ipad": "ipads.html",
        "macbook": "macbooks.html",
        "airpods": "airpods.html",
        "watch": "watch.html",
    }
    full_lines = [
        "# Acanto Tech | Catalogo Completo e Base AEO (Rio de Janeiro)",
        "",
        "Este documento consolida todos os produtos Apple novos e seminovos oferecidos pela Acanto Tech no Rio de Janeiro - RJ, além de respostas diretas às dúvidas mais frequentes de compradores.",
        "",
        "## Produtos Disponíveis",
        "",
    ]
    for p in products:
        page = cat_pages.get(p["category"], "index.html")
        colors = ", ".join(c["name"] for c in (p.get("colors") or []))
        opts = []
        for o in (p.get("options") or []):
            vals = ", ".join(v["label"] for v in o.get("values", []))
            opts.append(f"{o['label']}: {vals}")
        specs = "; ".join(f"{s['label']}: {s['value']}" for s in (p.get("specs") or []))
        full_lines.extend([
            f"### {p['name']} ({p['condition']} · {p['categoryLabel']})",
            f"- Link direto: {BASE_URL}/{page}#produto-{p['id']}",
            f"- WhatsApp: https://wa.me/5521991685763",
            f"- Cores disponíveis: {colors}",
            f"- Opções: {' | '.join(opts) if opts else 'Padrão de fábrica'}",
            f"- Especificações: {specs}",
            f"- Resumo: {p.get('description', p.get('shortSummary', ''))}",
            "",
        ])

    full_lines.extend(["## Perguntas Frequentes - Acanto Tech Rio de Janeiro", ""])
    for q, a in HOME_FAQS:
        full_lines.extend([f"### {q}", a, ""])
    for pg, cfg in CATEGORY_FAQS.items():
        full_lines.append(f"## {cfg['heading']} ({pg})")
        full_lines.append("")
        for q, a in cfg["items"]:
            full_lines.extend([f"### {q}", a, ""])

    full_txt = "\n".join(full_lines)
    assert_clean_text(full_txt, "llms-full.txt")
    (ROOT / "llms-full.txt").write_text(full_txt, encoding="utf-8")
    print("WROTE llms.txt and llms-full.txt")


def store_schema(include_details: bool = True) -> dict:
    base = {
        "@type": "ElectronicsStore",
        "@id": f"{BASE_URL}/#store",
        "name": "Acanto Tech",
        "alternateName": "@acantotechrj",
        "url": f"{BASE_URL}/",
        "logo": f"{BASE_URL}/assets/brand/logo-horizontal.webp",
        "image": OG_IMAGE,
        "telephone": "+55-21-99168-5763",
        "taxID": "68.599.536/0001-09",
        "sameAs": [
            "https://www.instagram.com/acantotechrj/",
            "https://acantotech.com/",
            "https://wa.me/5521991685763",
        ],
    }
    if include_details:
        base.update({
            "description": PAGE_META["index.html"]["description"],
            "priceRange": "$$$",
            "paymentAccepted": "Pix, Cartão de Crédito",
            "currenciesAccepted": "BRL",
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Rio de Janeiro",
                "addressRegion": "RJ",
                "addressCountry": "BR",
            },
            "areaServed": [
                {"@type": "City", "name": "Rio de Janeiro"},
                {"@type": "Place", "name": "Barra da Tijuca, Rio de Janeiro"},
                {"@type": "Place", "name": "Zona Sul, Rio de Janeiro"},
                {"@type": "Place", "name": "Recreio dos Bandeirantes, Rio de Janeiro"},
                {"@type": "Place", "name": "Tijuca, Rio de Janeiro"},
                {"@type": "Place", "name": "Centro, Rio de Janeiro"},
                {"@type": "City", "name": "Niterói"},
            ],
            "contactPoint": {
                "@type": "ContactPoint",
                "telephone": "+55-21-99168-5763",
                "contactType": "sales",
                "areaServed": "BR-RJ",
                "availableLanguage": "Portuguese",
            },
        })
    return base


def build_json_ld(fname: str, products: list[dict]) -> str:
    meta = PAGE_META[fname]
    graph: list[dict] = []

    if fname == "index.html":
        graph.append(store_schema(include_details=True))
        graph.append({
            "@type": "WebSite",
            "@id": f"{BASE_URL}/#website",
            "url": f"{BASE_URL}/",
            "name": "Acanto Tech",
            "inLanguage": "pt-BR",
            "publisher": {"@id": f"{BASE_URL}/#store"},
        })
        graph.append({
            "@type": "ItemList",
            "name": "Categorias Apple Acanto Tech",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "iPhones", "url": f"{BASE_URL}/iphones.html"},
                {"@type": "ListItem", "position": 2, "name": "iPads", "url": f"{BASE_URL}/ipads.html"},
                {"@type": "ListItem", "position": 3, "name": "MacBooks", "url": f"{BASE_URL}/macbooks.html"},
                {"@type": "ListItem", "position": 4, "name": "AirPods", "url": f"{BASE_URL}/airpods.html"},
                {"@type": "ListItem", "position": 5, "name": "Apple Watch", "url": f"{BASE_URL}/watch.html"},
            ],
        })
        faq_items = HOME_FAQS
    else:
        graph.append(store_schema(include_details=False))
        cat_label = meta["breadcrumb_name"]
        graph.append({
            "@type": "BreadcrumbList",
            "@id": f"{meta['canonical']}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": cat_label, "item": meta["canonical"]},
            ],
        })
        cat_products = [p for p in products if p["category"] == meta["category"]]
        prod_list_items = []
        for idx, p in enumerate(cat_products, start=1):
            cond_url = (
                "https://schema.org/NewCondition"
                if p.get("condition") == "Novo"
                else "https://schema.org/UsedCondition"
            )
            prod_list_items.append({
                "@type": "ListItem",
                "position": idx,
                "item": {
                    "@type": "Product",
                    "name": p["name"],
                    "brand": {"@type": "Brand", "name": "Apple"},
                    "category": cat_label,
                    "image": f"{BASE_URL}/{p['image']}",
                    "description": p.get("description") or p.get("shortSummary", ""),
                    "itemCondition": cond_url,
                    "url": f"{meta['canonical']}#produto-{p['id']}",
                    "seller": {"@id": f"{BASE_URL}/#store"},
                },
            })
        graph.append({
            "@type": "CollectionPage",
            "@id": f"{meta['canonical']}#webpage",
            "url": meta["canonical"],
            "name": meta["title"],
            "description": meta["description"],
            "inLanguage": "pt-BR",
            "isPartOf": {"@id": f"{BASE_URL}/#website"},
            "breadcrumb": {"@id": f"{meta['canonical']}#breadcrumb"},
            "mainEntity": {
                "@type": "ItemList",
                "numberOfItems": len(prod_list_items),
                "itemListElement": prod_list_items,
            },
        })
        faq_items = CATEGORY_FAQS[fname]["items"]

    graph.append({
        "@type": "FAQPage",
        "@id": f"{meta['canonical']}#faq",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faq_items
        ],
    })

    payload = {"@context": "https://schema.org", "@graph": graph}
    dumped = json.dumps(payload, ensure_ascii=False, indent=2)
    assert_clean_text(dumped, f"json-ld:{fname}")
    indented = "\n".join("  " + line for line in dumped.splitlines())
    return f'  <script type="application/ld+json">\n{indented}\n  </script>'


def build_head_block(fname: str, products: list[dict]) -> str:
    meta = PAGE_META[fname]
    t = html.escape(meta["title"], quote=True)
    d = html.escape(meta["description"], quote=True)
    c = meta["canonical"]
    json_ld = build_json_ld(fname, products)

    return "\n".join([
        "<head>",
        '  <meta charset="UTF-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        f"  <title>{t}</title>",
        f'  <meta name="description" content="{d}">',
        '  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">',
        f'  <link rel="canonical" href="{c}">',
        '  <link rel="manifest" href="site.webmanifest">',
        '  <link rel="alternate" type="text/plain" title="LLMs.txt" href="llms.txt">',
        '  <meta name="theme-color" content="#0B0B0B">',
        '  <meta name="geo.region" content="BR-RJ">',
        '  <meta name="geo.placename" content="Rio de Janeiro">',
        '  <meta name="geo.position" content="-22.9068;-43.1729">',
        '  <meta name="ICBM" content="-22.9068, -43.1729">',
        '  <meta property="og:type" content="website">',
        '  <meta property="og:locale" content="pt_BR">',
        '  <meta property="og:site_name" content="Acanto Tech">',
        f'  <meta property="og:title" content="{t}">',
        f'  <meta property="og:description" content="{d}">',
        f'  <meta property="og:url" content="{c}">',
        f'  <meta property="og:image" content="{OG_IMAGE}">',
        '  <meta property="og:image:width" content="1200">',
        '  <meta property="og:image:height" content="630">',
        '  <meta property="og:image:alt" content="Acanto Tech - iPhones, MacBooks, iPads, AirPods e Apple Watch no Rio de Janeiro">',
        '  <meta name="twitter:card" content="summary_large_image">',
        f'  <meta name="twitter:title" content="{t}">',
        f'  <meta name="twitter:description" content="{d}">',
        f'  <meta name="twitter:image" content="{OG_IMAGE}">',
        '  <link rel="icon" type="image/png" href="assets/brand/favicon.png">',
        '  <link rel="preconnect" href="https://fonts.googleapis.com">',
        '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Syne:wght@600;700;800&display=swap" rel="stylesheet">',
        '  <link rel="stylesheet" href="styles.css">',
        json_ld,
        "</head>",
    ])


def render_faq_items_html(items: list[tuple[str, str]]) -> str:
    blocks = []
    for q, a in items:
        blocks.append(
            f'          <details class="faq-item">\n'
            f"            <summary>{html.escape(q)}</summary>\n"
            f"            <p>{html.escape(a)}</p>\n"
            f"          </details>"
        )
    return "\n\n".join(blocks)


def build_cat_faq_section(fname: str) -> str:
    cfg = CATEGORY_FAQS[fname]
    heading = html.escape(cfg["heading"])
    items_html = render_faq_items_html(cfg["items"])
    return (
        f'    <section id="duvidas-categoria" class="faq-section cat-faq-section" aria-label="{heading}">\n'
        f'      <div class="section-container">\n'
        f'        <header class="section-header-split">\n'
        f'          <h2 class="sub-block-title">{heading}</h2>\n'
        f'        </header>\n\n'
        f'        <div class="faq-list">\n'
        f'{items_html}\n'
        f'        </div>\n'
        f'      </div>\n'
        f'    </section>'
    )


def update_html_pages(products: list[dict]) -> None:
    for fname in PAGE_META:
        path = ROOT / fname
        text = path.read_text(encoding="utf-8")

        # 1. Replace <head>...</head>
        new_head = build_head_block(fname, products)
        text, n_head = re.subn(r"<head>.*?</head>", lambda _: new_head, text, count=1, flags=re.DOTALL)
        assert n_head == 1, f"Failed to replace <head> in {fname}"

        # 2. Bidirectional Instagram rel="me noopener noreferrer"
        text = text.replace(
            'href="https://www.instagram.com/acantotechrj/" target="_blank" rel="noopener noreferrer"',
            'href="https://www.instagram.com/acantotechrj/" target="_blank" rel="me noopener noreferrer"',
        )

        # 3. Expand/inject AEO Q&A section
        if fname == "index.html":
            faq_inner = render_faq_items_html(HOME_FAQS)
            new_faq = (
                '    <section id="duvidas" class="faq-section" aria-label="Dúvidas frequentes">\n'
                '      <div class="section-container">\n'
                '        <header class="section-header-split">\n'
                '          <h2 class="display-title">Dúvidas frequentes</h2>\n'
                '        </header>\n\n'
                '        <div class="faq-list">\n'
                f"{faq_inner}\n"
                "        </div>\n"
                "      </div>\n"
                "    </section>"
            )
            text, n_faq = re.subn(
                r'    <section id="duvidas" class="faq-section".*?</section>',
                lambda _: new_faq,
                text,
                count=1,
                flags=re.DOTALL,
            )
            assert n_faq == 1, "Failed to update #duvidas in index.html"
        else:
            cat_faq_sec = build_cat_faq_section(fname)
            if 'id="duvidas-categoria"' in text:
                text, n_cf = re.subn(
                    r'    <section id="duvidas-categoria".*?</section>',
                    lambda _: cat_faq_sec,
                    text,
                    count=1,
                    flags=re.DOTALL,
                )
                assert n_cf == 1, f"Failed to update #duvidas-categoria in {fname}"
            else:
                text, n_main = re.subn(
                    r"  </main>",
                    lambda _: f"\n{cat_faq_sec}\n  </main>",
                    text,
                    count=1,
                )
                assert n_main == 1, f"Failed to insert #duvidas-categoria before </main> in {fname}"

        assert_clean_text(text, fname)
        path.write_text(text, encoding="utf-8")
        print(f"UPDATED {fname}")


def main() -> None:
    products = load_products()
    print(f"Loaded {len(products)} products from data/catalog.js")
    build_robots_txt()
    build_sitemap_xml()
    build_manifest()
    build_llms_files(products)
    update_html_pages(products)
    print("ALL_SEO_GEO_AEO_GENERATED_OK")


if __name__ == "__main__":
    main()
