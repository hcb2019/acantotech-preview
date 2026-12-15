#!/usr/bin/env python3
"""
Fetches 1000px official Apple Store CDN product images for all 17 Acanto Tech
products and all their registered color variants, ensures crisp transparent RGBA
isolation on dark #121312 surfaces, generates a visual QA contact sheet, and
writes enriched data/catalog.js with full PT-BR technical specifications.
"""

from __future__ import annotations

import io
import json
import urllib.request
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS_DIR = ROOT / "assets" / "products"
DATA_FILE = ROOT / "data" / "catalog.js"
CONTACT_SHEET = Path(
    r"C:\Users\hernando\.gemini\antigravity\brain\e90d038b-5b83-4e8a-87c5-8e38cc6a06ce\scratch\vitrine_contact_sheet.png"
)

PRIORITY_ORDER = [
    "iphone-18-pro-max",
    "iphone-18-pro",
    "iphone-17-pro-max",
    "iphone-17-pro",
    "iphone-17",
    "iphone-17e",
    "iphone-16-4z4",
    "iphone-15-por",
    "iphone-15",
    "iphone-14-pro-max",
    "airpods-max-2",
    "airpods-pro-3",
    "airpods-4",
    "macbook-air-13",
    "macbook-neo-13",
    "apple-watch-series-11",
    "apple-watch-se-3",
]

CATEGORY_LABELS = {
    "celulares": "Celulares",
    "airpods": "AirPods",
    "macbook": "MacBook",
    "watch": "Watch",
}

def cdn(asset_id: str) -> str:
    return f"https://store.storeimages.cdn-apple.com/1/as-images.apple.com/is/{asset_id}?wid=2000&fmt=png-alpha"

# Official Apple Store CDN URLs mapped by product_id -> color_name -> url
APPLE_COLOR_URLS: dict[str, dict[str, str]] = {
    "iphone-18-pro-max": {
        "Bordô": cdn("iphone-18-pro-max-finish-select-burgundy-202609"),
        "Glacial": cdn("iphone-18-pro-max-finish-select-glacier-202609"),
        "Branco": cdn("iphone-18-pro-max-finish-select-silver-202609"),
        "Preto": cdn("iphone-18-pro-max-finish-select-black-202609"),
    },
    "iphone-18-pro": {
        "Preto": cdn("iphone-18-pro-finish-select-black-202609"),
        "Vinho": cdn("iphone-18-pro-finish-select-burgundy-202609"),
    },
    "iphone-17-pro-max": {
        "Azul": cdn("iphone-17-pro-finish-select-202509-6-9inch-deepblue"),
        "Branco": cdn("iphone-17-pro-finish-select-202509-6-9inch-silver"),
        "Laranja": cdn("iphone-17-pro-finish-select-202509-6-9inch-cosmicorange"),
    },
    "iphone-17-pro": {
        "Prata": cdn("iphone-17-pro-finish-select-202509-6-3inch-silver"),
        "Azul": cdn("iphone-17-pro-finish-select-202509-6-3inch-deepblue"),
        "Laranja": cdn("iphone-compare-iphone-17-pro-202509"),
    },
    "iphone-17": {
        "Azul-névoa": cdn("iphone-17-finish-select-mistblue-202509"),
        "Branco": cdn("iphone-17-finish-select-white-202509"),
        "Preto": cdn("iphone-17-finish-select-black-202509"),
        "Sálvia": cdn("iphone-17-finish-select-sage-202509"),
        "Rosa": cdn("iphone-17-finish-select-lavender-202509"),
    },
    "iphone-17e": {
        "Branco": cdn("iphone-17e-finish-select-white-202603"),
        "Preto": cdn("iphone-17e-finish-select-black-202603"),
        "Rosa-pálido": cdn("iphone-17e-finish-select-softpink-202603"),
    },
    "iphone-16-4z4": {
        "Ultra-marino": cdn("iphone-16-ultramarine-select-202409"),
        "Preto": cdn("iphone-16-black-select-202409"),
        "Rosa": cdn("iphone-16-pink-select-202409"),
        "Verde": cdn("iphone-16-teal-select-202409"),
    },
    "iphone-15-por": {
        "_fallback": cdn("iphone-compare-iphone-15-pro-202309"),
    },
    "iphone-15": {
        "Preto": cdn("iphone-15-finish-select-202309-6-1inch-black"),
        "Verde": cdn("iphone-15-finish-select-202309-6-1inch-green"),
        "Rosa": cdn("iphone-15-finish-select-202309-6-1inch-pink"),
        "Amarelo": cdn("iphone-15-finish-select-202309-6-1inch-yellow"),
    },
    "iphone-14-pro-max": {
        "_fallback": cdn("iphone-card-40-iphone14pro-202209"),
    },
    "airpods-max-2": {
        "Azul": cdn("airpods-max-select-202409-blue"),
        "Estelar": cdn("airpods-max-select-202409-starlight"),
        "Laranja": cdn("airpods-max-select-202409-orange"),
        "Preto": cdn("airpods-max-select-202409-midnight"),
    },
    "airpods-pro-3": {
        "Branco": cdn("airpods-pro-3-hero-select-202509"),
    },
    "airpods-4": {
        "Branco": cdn("airpods-4-anc-select-202409"),
    },
    "macbook-air-13": {
        "Azul-claro": cdn("mba13-skyblue-select-202503"),
        "Meia-noite": cdn("mba13-midnight-select-202503"),
        "Prata": cdn("mba13-silver-select-202503"),
    },
    "macbook-neo-13": {
        "Amarelo-cítrico": cdn("macbook-neo-citrus-cto-hero-202603"),
        "índigo": cdn("macbook-neo-indigo-cto-hero-202603"),
        "Blush": cdn("macbook-neo-blush-cto-hero-202603"),
    },
    "apple-watch-series-11": {
        "_fallback": "https://www.apple.com/br/apple-watch-se-3/images/overview/contrast/contrast_s12__fvguezikmx26_large_2x.png",
    },
    "apple-watch-se-3": {
        "_fallback": "https://www.apple.com/br/apple-watch-se-3/images/overview/contrast/contrast_se3__b0hg2fh52ily_large_2x.png",
    },
}

ENRICHED_SPECS: dict[str, dict[str, Any]] = {
    "iphone-18-pro-max": {
        "shortSummary": "Topo de linha Apple lacrado com tela ProMotion 6,9\", chip A20 Pro e câmera tripla de 48 MP.",
        "description": "O flagship definitivo da geração, em estrutura de titânio escovado, tela Super Retina XDR de 6,9 polegadas com ProMotion 120 Hz, chip A20 Pro e sistema de câmera tripla com teleobjetiva periscópica. Aparelho novo lacrado de fábrica com nota fiscal.",
        "cardHighlights": ["Chip Apple A20 Pro", "Tela 6,9\" ProMotion 120 Hz", "Câmera tripla 48 MP + LiDAR"],
        "specs": [
            {"label": "Tela", "value": "6,9\" Super Retina XDR OLED 120 Hz"},
            {"label": "Processador", "value": "Apple A20 Pro com Neural Engine"},
            {"label": "Câmeras", "value": "Tripla 48 MP Fusion + Teleobjetiva 5x"},
            {"label": "Conexão", "value": "USB-C, 5G, Wi-Fi 7 e MagSafe"},
            {"label": "Procedência", "value": "Lacrado de fábrica com nota fiscal"},
        ],
    },
    "iphone-18-pro": {
        "shortSummary": "Potência Pro em formato ergonômico de 6,3\", titânio e sistema óptico avançado.",
        "description": "Toda a arquitetura Pro de alto desempenho em corpo compacto de 6,3 polegadas, ideal para fotografia avançada, vídeo em Log e produtividade móvel intensa. Aparelho lacrado com garantia e nota fiscal.",
        "cardHighlights": ["Chip Apple A20 Pro", "Tela 6,3\" ProMotion 120 Hz", "256 GB até 2 TB"],
        "specs": [
            {"label": "Tela", "value": "6,3\" Super Retina XDR OLED 120 Hz"},
            {"label": "Processador", "value": "Apple A20 Pro"},
            {"label": "Câmeras", "value": "Sistema Pro 48 MP com controle tátil"},
            {"label": "Conexão", "value": "USB-C, 5G e MagSafe"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "iphone-17-pro-max": {
        "shortSummary": "Tela 6,9\" em titânio, chip A19 Pro e opções até 2 TB lacradas.",
        "description": "Autonomia prolongada, tela ampla de 6,9 polegadas e gravação cinematográfica em 4K Dolby Vision para quem exige fôlego o dia todo. Produto novo lacrado com entrega em todo o Rio de Janeiro.",
        "cardHighlights": ["Chip A19 Pro", "Tela 6,9\" 120 Hz", "Até 2 TB de espaço"],
        "specs": [
            {"label": "Tela", "value": "6,9\" Super Retina XDR ProMotion"},
            {"label": "Processador", "value": "Apple A19 Pro"},
            {"label": "Câmeras", "value": "Tripla 48 MP com zoom óptico"},
            {"label": "Bateria", "value": "Autonomia estendida + recarga rápida USB-C"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "iphone-17-pro": {
        "shortSummary": "Formato Pro de 6,3\", chip A19 Pro, acabamento em alumínio/titânio e nota fiscal.",
        "description": "Equilíbrio preciso entre portabilidade e performance para trabalho, captura de fotos em RAW e vídeos em alta taxa de quadros. Aparelho lacrado com procedência verificada.",
        "cardHighlights": ["Chip A19 Pro", "Tela 6,3\" 120 Hz", "Cores Prata, Azul e Laranja"],
        "specs": [
            {"label": "Tela", "value": "6,3\" Super Retina XDR OLED"},
            {"label": "Processador", "value": "Apple A19 Pro"},
            {"label": "Câmeras", "value": "Tripla 48 MP Pro"},
            {"label": "Armazenamento", "value": "256 GB, 512 GB, 1 TB ou 2 TB"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "iphone-17": {
        "shortSummary": "Geração atual lacrada com tela 6,3\" 120 Hz, câmera dupla 48 MP e 5 cores.",
        "description": "Visual leve com tela fluida de 120 Hz, câmera frontal Center Stage e sistema Dual Fusion de 48 MP para o uso cotidiano. Disponível lacrado em cinco acabamentos exclusivos.",
        "cardHighlights": ["Tela 6,3\" ProMotion", "Chip Apple A19", "256 GB ou 512 GB"],
        "specs": [
            {"label": "Tela", "value": "6,3\" OLED Super Retina XDR"},
            {"label": "Processador", "value": "Apple A19"},
            {"label": "Câmeras", "value": "Dual Fusion 48 MP + Frontal 18 MP"},
            {"label": "Armazenamento", "value": "256 GB ou 512 GB"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "iphone-17e": {
        "shortSummary": "Entrada da linha 17 lacrada com chip atual, Apple Intelligence e 256 GB iniciais.",
        "description": "Combina desempenho veloz de nova geração, tela OLED nítida de 6,1 polegadas e armazenamento generoso desde a configuração inicial. Novo lacrado de fábrica com nota fiscal.",
        "cardHighlights": ["Tela 6,1\" OLED", "256 GB ou 512 GB", "Excelente custo-benefício"],
        "specs": [
            {"label": "Tela", "value": "6,1\" Super Retina XDR"},
            {"label": "Câmera", "value": "48 MP Fusion com modo Retrato"},
            {"label": "Conexão", "value": "USB-C, 5G e Face ID"},
            {"label": "Armazenamento", "value": "256 GB ou 512 GB"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "iphone-16-4z4": {
        "shortSummary": "Chip A18, Controle da Câmera dedicado e opções de 128 GB a 512 GB.",
        "description": "Design refinado em alumínio aeroespacial, Controle da Câmera lateral para ajustes imediatos de foco e exposição, e suporte completo ao ecossistema atual do iOS. Produto lacrado com nota fiscal.",
        "cardHighlights": ["Chip Apple A18", "Controle da Câmera", "128 GB a 512 GB"],
        "specs": [
            {"label": "Tela", "value": "6,1\" Super Retina XDR"},
            {"label": "Processador", "value": "Apple A18"},
            {"label": "Câmeras", "value": "48 MP Fusion + Ultra-angular"},
            {"label": "Recursos", "value": "Botão de Ação e Controle da Câmera"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "iphone-15-por": {
        "shortSummary": "Seminovo em titânio aeroespacial, chip A17 Pro e porta USB-C 10 Gb/s.",
        "description": "Construção leve em titânio grau 5, Botão de Ação personalizável e câmera principal de 48 MP. Aparelho seminovo inspecionado em múltiplos pontos técnicos pela Acanto Tech.",
        "cardHighlights": ["Seminovo conferido", "Estrutura em titânio", "Chip A17 Pro + USB-C"],
        "specs": [
            {"label": "Tela", "value": "6,1\" Super Retina XDR 120 Hz"},
            {"label": "Processador", "value": "Apple A17 Pro"},
            {"label": "Câmeras", "value": "Sistema Pro 48 MP"},
            {"label": "Armazenamento", "value": "128 GB ou 256 GB"},
            {"label": "Condição", "value": "Seminovo conferido com nota fiscal"},
        ],
    },
    "iphone-15": {
        "shortSummary": "Seminovo com Dynamic Island, porta USB-C e câmera de 48 MP.",
        "description": "Tela vibrante com Dynamic Island, vidro traseiro colorido por infusão e câmera principal de 48 MP para fotos nítidas em qualquer luz. Seminovo selecionado com garantia e nota fiscal.",
        "cardHighlights": ["Seminovo conferido", "Dynamic Island + USB-C", "Câmera 48 MP"],
        "specs": [
            {"label": "Tela", "value": "6,1\" Super Retina XDR"},
            {"label": "Processador", "value": "Apple A16 Bionic"},
            {"label": "Câmeras", "value": "48 MP principal + Teleobjetiva 2x"},
            {"label": "Armazenamento", "value": "128 GB ou 256 GB"},
            {"label": "Condição", "value": "Seminovo conferido com nota fiscal"},
        ],
    },
    "iphone-14-pro-max": {
        "shortSummary": "Seminovo tela ampla 6,7\" ProMotion, aço inoxidável e câmera tripla 48 MP.",
        "description": "Tela ampla de 6,7 polegadas com taxa adaptativa de 120 Hz, Dynamic Island e acabamento em aço inoxidável cirúrgico. Unidade seminova revisada e entregue com nota fiscal.",
        "cardHighlights": ["Seminovo conferido", "Tela 6,7\" 120 Hz", "128 GB ou 256 GB"],
        "specs": [
            {"label": "Tela", "value": "6,7\" Super Retina XDR ProMotion"},
            {"label": "Processador", "value": "Apple A16 Bionic"},
            {"label": "Câmeras", "value": "Tripla 48 MP + Scanner LiDAR"},
            {"label": "Armazenamento", "value": "128 GB ou 256 GB"},
            {"label": "Condição", "value": "Seminovo conferido com nota fiscal"},
        ],
    },
    "airpods-max-2": {
        "shortSummary": "Headphone em alumínio anodizado, Cancelamento Ativo de Ruído e porta USB-C.",
        "description": "Driver dinâmico projetado pela Apple para fidelidade de estúdio, arco em malha respirável, almofadas viscoelásticas e áudio sem perdas via USB-C. Novo lacrado em quatro cores.",
        "cardHighlights": ["Áudio sem perdas USB-C", "Cancelamento Ativo Pro", "4 cores em alumínio"],
        "specs": [
            {"label": "Acústica", "value": "Driver dinâmico Apple de alta fidelidade"},
            {"label": "Cancelamento", "value": "Cancelamento Ativo de Ruído + Modo Ambiente"},
            {"label": "Áudio", "value": "Áudio Espacial Personalizado com rastreamento"},
            {"label": "Bateria", "value": "Até 20 horas + conexão USB-C"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "airpods-pro-3": {
        "shortSummary": "Intra-auriculares lacrados com Cancelamento Ativo avançado e Áudio Adaptativo.",
        "description": "Ajuste intra-auricular confortável com isolamento acústico de referência, Áudio Adaptativo inteligente e estojo MagSafe USB-C com alto-falante integrado para busca precisa.",
        "cardHighlights": ["Cancelamento Ativo Pro", "Estojo MagSafe USB-C", "Resistência a suor e poeira"],
        "specs": [
            {"label": "Recursos", "value": "Cancelamento Ativo + Detecção de Conversa"},
            {"label": "Áudio", "value": "Áudio Espacial Personalizado"},
            {"label": "Estojo", "value": "MagSafe USB-C com Busca Precisa"},
            {"label": "Procedência", "value": "Lacrado de fábrica com nota fiscal"},
        ],
    },
    "airpods-4": {
        "shortSummary": "Design aberto anatômico, chip H2 e estojo compacto USB-C.",
        "description": "Conforto o dia inteiro sem ponteiras de silicone, pareamento imediato com todo o ecossistema Apple e clareza vocal aprimorada em chamadas. Produto novo lacrado com nota fiscal.",
        "cardHighlights": ["Design aberto anatômico", "Chip H2 Apple", "Estojo compacto USB-C"],
        "specs": [
            {"label": "Arquitetura", "value": "Fones abertos com contorno acústico"},
            {"label": "Chip", "value": "Apple H2 com Isolamento de Voz"},
            {"label": "Autonomia", "value": "Até 30 horas com o estojo USB-C"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "macbook-air-13": {
        "shortSummary": "Chip M5 de 10 núcleos, até 24 GB de RAM, SSD até 1 TB e chassi sem ventoinha.",
        "description": "Ultrafino em alumínio reciclado, totalmente silencioso e equipado com chip Apple M5, tela Liquid Retina de 13,6 polegadas e portas MagSafe 3 + Thunderbolt. Lacrado com nota fiscal.",
        "cardHighlights": ["Chip Apple M5", "16 GB ou 24 GB RAM", "SSD de 512 GB ou 1 TB"],
        "specs": [
            {"label": "Tela", "value": "13,6\" Liquid Retina 500 nits"},
            {"label": "Chip", "value": "Apple M5 CPU 10 núcleos (GPU 8 ou 10 núcleos)"},
            {"label": "Memória", "value": "16 GB ou 24 GB unificada"},
            {"label": "Armazenamento", "value": "512 GB ou 1 TB SSD"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "macbook-neo-13": {
        "shortSummary": "Notebook ágil com chip A18 Pro, 8 GB de RAM, 256/512 GB e cores exclusivas.",
        "description": "Proposta ultraportátil com inicialização instantânea, eficiência energética impressionante e acabamento em cores vibrantes para estudos, viagens e rotina profissional. Lacrado com nota fiscal.",
        "cardHighlights": ["Chip Apple A18 Pro", "8 GB de memória", "256 GB ou 512 GB SSD"],
        "specs": [
            {"label": "Tela", "value": "13\" Liquid Retina de alta nitidez"},
            {"label": "Chip", "value": "Apple A18 Pro (CPU 6 núcleos / GPU 5 núcleos)"},
            {"label": "Memória", "value": "8 GB unificada"},
            {"label": "Armazenamento", "value": "256 GB ou 512 GB SSD"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "apple-watch-series-11": {
        "shortSummary": "Caixas de 42 mm ou 46 mm, tela OLED sempre ativa e sensores completos de saúde.",
        "description": "Monitoramento contínuo cardíaco, oxigenação, sono e treinos em caixa fina e resistente à água até 50 metros com carregamento rápido. Novo lacrado em 42 mm ou 46 mm.",
        "cardHighlights": ["Tamanhos 42 mm e 46 mm", "Tela OLED sempre ativa", "Preto, Rosa ou Prata"],
        "specs": [
            {"label": "Caixas", "value": "42 mm ou 46 mm em alumínio"},
            {"label": "Saúde", "value": "ECG, Batimentos, Sono e Temperatura"},
            {"label": "Resistência", "value": "50 m à prova d'água + Poeira IP6X"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
    "apple-watch-se-3": {
        "shortSummary": "Monitoramento diário de treinos, notificações e segurança com ótimo equilíbrio.",
        "description": "A porta de entrada ideal para o Apple Watch, reunindo detecção de queda e acidente, acompanhamento de anéis de atividade e integração fluida com o iPhone. Lacrado com nota fiscal.",
        "cardHighlights": ["Monitoramento de treinos", "Detecção de queda", "Estelar ou Meia-noite"],
        "specs": [
            {"label": "Saúde e Treino", "value": "Batimentos, Sono e Anéis de Atividade"},
            {"label": "Segurança", "value": "Detecção de Acidente e SOS"},
            {"label": "Resistência", "value": "50 m para natação"},
            {"label": "Procedência", "value": "Lacrado com nota fiscal"},
        ],
    },
}


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "image/avif,image/webp,image/png,image/*,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()


def clean_for_dark_mode(raw: bytes) -> Image.Image:
    """
    If image has native transparent background, tight-trim around alpha > 10 with 4% pad.
    If image has a solid light studio background, remove only exterior flood-filled background.
    """
    with Image.open(io.BytesIO(raw)) as im:
        rgba = im.convert("RGBA")

    arr = np.array(rgba, dtype=np.uint8)
    h, w, _ = arr.shape
    has_real_alpha = np.mean(arr[:, :, 3] < 24) > 0.08

    if not has_real_alpha:
        rgb = arr[:, :, :3].astype(np.int16)
        border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]], axis=0)
        light_ratio = float(np.mean((border.min(axis=1) > 238) & ((border.max(axis=1) - border.min(axis=1)) < 12)))
        if light_ratio > 0.78:
            is_bg = (
                (rgb[:, :, 0] > 241)
                & (rgb[:, :, 1] > 241)
                & (rgb[:, :, 2] > 241)
                & ((rgb.max(axis=2) - rgb.min(axis=2)) < 9)
            )
            vis = np.zeros((h, w), dtype=bool)
            q: deque[tuple[int, int]] = deque()
            for x in range(w):
                if is_bg[0, x]: vis[0, x] = True; q.append((0, x))
                if is_bg[h - 1, x] and not vis[h - 1, x]: vis[h - 1, x] = True; q.append((h - 1, x))
            for y in range(h):
                if is_bg[y, 0] and not vis[y, 0]: vis[y, 0] = True; q.append((y, 0))
                if is_bg[y, w - 1] and not vis[y, w - 1]: vis[y, w - 1] = True; q.append((y, w - 1))
            while q:
                cy, cx = q.popleft()
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx] and is_bg[ny, nx]:
                        vis[ny, nx] = True
                        q.append((ny, nx))
            alpha = np.where(vis, 0, 255).astype(np.uint8)
            alpha_img = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=0.8))
            alpha_arr = np.array(alpha_img, dtype=np.uint8)
            alpha_arr[vis] = 0
            arr[:, :, 3] = alpha_arr

    # Tight trim around visible foreground + uniform 4% breathing room
    ys, xs = np.where(arr[:, :, 3] > 12)
    if len(xs) > 0:
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        arr = arr[y0:y1, x0:x1]

    out_im = Image.fromarray(arr, mode="RGBA")
    if out_im.width > 960 or out_im.height > 960:
        out_im.thumbnail((960, 960), Image.Resampling.LANCZOS)
    return out_im


def build_contact_sheet(products: list[dict[str, Any]]) -> None:
    CONTACT_SHEET.parent.mkdir(parents=True, exist_ok=True)
    cols = 5
    rows = (len(products) + cols - 1) // cols
    cell_w, cell_h = 260, 240
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (18, 19, 18))
    draw = ImageDraw.Draw(sheet)

    for idx, prod in enumerate(products):
        r, c = divmod(idx, cols)
        cx = c * cell_w
        cy = r * cell_h
        draw.rectangle([cx + 8, cy + 8, cx + cell_w - 8, cy + cell_h - 8], outline=(48, 48, 44), width=1)
        img_path = ROOT / prod["image"]
        if img_path.exists():
            with Image.open(img_path) as im:
                rgba = im.convert("RGBA")
                rgba.thumbnail((cell_w - 44, cell_h - 66), Image.Resampling.LANCZOS)
                px = cx + (cell_w - rgba.width) // 2
                py = cy + 18 + ((cell_h - 60) - rgba.height) // 2
                sheet.paste(rgba, (px, py), rgba)
        draw.text((cx + 16, cy + cell_h - 32), prod["name"][:24], fill=(242, 242, 242))

    sheet.save(CONTACT_SHEET, "PNG")
    print(f"Contact sheet saved -> {CONTACT_SHEET}")


def main() -> None:
    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)

    # Clear old product files so unused ones don't linger
    for old_f in PRODUCTS_DIR.glob("*.webp"):
        old_f.unlink()

    raw_catalog = json.loads(fetch_bytes("https://acantotech.com/api/catalog").decode("utf-8"))
    raw_products: list[dict[str, Any]] = raw_catalog.get("products", [])
    order_map = {pid: idx for idx, pid in enumerate(PRIORITY_ORDER)}
    raw_products.sort(key=lambda p: (order_map.get(p["id"], 999), p["name"]))

    normalized: list[dict[str, Any]] = []

    for prod in raw_products:
        pid = prod["id"]
        cat = prod.get("cat", "celulares")
        cat_label = CATEGORY_LABELS.get(cat, cat.capitalize())
        cond = prod.get("cond", "Lacrado")

        cutout_map = prod.get("cutouts") or {}
        apple_map = APPLE_COLOR_URLS.get(pid, {})

        colors_norm = []
        downloaded_by_url: dict[str, str] = {}
        img_idx = 1

        for c_idx, c in enumerate(prod.get("colors") or []):
            c_name = c[0] if len(c) > 0 else "Padrão"
            c_hex = c[1] if len(c) > 1 else "#2A2A2F"
            orig_rel = c[2] if len(c) > 2 else ""
            orig_cutout = cutout_map.get(orig_rel, orig_rel)

            # Priority: exact Apple Store color URL -> Apple fallback -> Acanto cutout -> Acanto image
            candidate_urls: list[str] = []
            if c_name in apple_map:
                candidate_urls.append(apple_map[c_name])
            if orig_cutout:
                candidate_urls.append(
                    orig_cutout if orig_cutout.startswith("http") else f"https://acantotech.com{orig_cutout}"
                )
            if "_fallback" in apple_map:
                candidate_urls.append(apple_map["_fallback"])

            local_rel = ""
            for cand in candidate_urls:
                if cand in downloaded_by_url:
                    local_rel = downloaded_by_url[cand]
                    break
                try:
                    raw_img = fetch_bytes(cand)
                    cleaned = clean_for_dark_mode(raw_img)
                    dest_name = f"{pid}-{img_idx}.webp"
                    cleaned.save(PRODUCTS_DIR / dest_name, "WEBP", quality=92, alpha_quality=100, method=6)
                    local_rel = f"assets/products/{dest_name}"
                    downloaded_by_url[cand] = local_rel
                    img_idx += 1
                    print(f"OK {pid:22s} [{c_name:14s}] -> {dest_name} ({cleaned.size[0]}x{cleaned.size[1]})")
                    break
                except Exception as exc:
                    print(f"RETRY {pid} [{c_name}] {cand}: {exc}")

            colors_out = set(prod.get("colorsOut") or [])
            colors_norm.append(
                {
                    "name": c_name,
                    "hex": c_hex,
                    "image": local_rel,
                    "soldOut": c_idx in colors_out,
                }
            )

        primary_image = next((c["image"] for c in colors_norm if c["image"]), "")
        if not primary_image and "_fallback" in apple_map:
            raw_img = fetch_bytes(apple_map["_fallback"])
            cleaned = clean_for_dark_mode(raw_img)
            dest_name = f"{pid}-1.webp"
            cleaned.save(PRODUCTS_DIR / dest_name, "WEBP", quality=92, alpha_quality=100, method=6)
            primary_image = f"assets/products/{dest_name}"

        options_norm = []
        for opt in prod.get("options") or []:
            sold_out = set(opt.get("soldOut") or [])
            vals = []
            for v_idx, v in enumerate(opt.get("values") or []):
                if v:
                    vals.append({"label": str(v[0]), "soldOut": v_idx in sold_out})
            options_norm.append({"label": opt.get("label", "Opção"), "values": vals})

        spec_data = ENRICHED_SPECS.get(pid, {})
        normalized.append(
            {
                "id": pid,
                "name": prod["name"],
                "brand": prod.get("brand", "Apple"),
                "category": cat,
                "categoryLabel": cat_label,
                "condition": cond,
                "image": primary_image,
                "colors": colors_norm,
                "options": options_norm,
                "cardHighlights": spec_data.get("cardHighlights", [f"Condição: {cond}", "Nota fiscal inclusa", "Garantia Acanto Tech"]),
                "specs": spec_data.get("specs", [{"label": "Condição", "value": cond}]),
                "shortSummary": spec_data.get("shortSummary", f"{prod['name']} ({cond}) com nota fiscal."),
                "description": spec_data.get("description", f"{prod['name']} selecionado pela Acanto Tech com nota fiscal."),
                "prototypeUrl": f"https://acantotech.com/produtos/{pid}",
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
        "paymentMethods": ["A definir", "Pix", "Cartão de crédito"],
        "legalNotice": (
            "Loja independente e multimarcas. As marcas citadas pertencem aos "
            "respectivos fabricantes e aparecem apenas para identificar os produtos "
            "vendidos. Valores, condições e estoque são confirmados no atendimento via WhatsApp."
        ),
    }

    js_output = f"""// Auto-generated from https://acantotech.com/api/catalog + official Apple Store CDN
(function () {{
  const STORE_CONFIG = {json.dumps(store_config, ensure_ascii=False, indent=2)};

  const PRODUCTS = {json.dumps(normalized, ensure_ascii=False, indent=2)};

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
      if (firstAvail) selectedOptions[opt.label] = firstAvail.label;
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
      'Olá, Acanto Tech! Gostaria de negociar este aparelho:',
      '',
      '*' + product.name + '* (' + product.condition + ')'
    ];
    if (sel.color) lines.push('Cor: ' + sel.color);
    if (sel.options) {{
      Object.keys(sel.options).forEach(function (label) {{
        if (sel.options[label]) lines.push(label + ': ' + sel.options[label]);
      }});
    }}
    if (product.shortSummary) lines.push('Resumo: ' + product.shortSummary);
    if (sel.payment) lines.push('Preferência: ' + sel.payment);
    lines.push('Link do aparelho: ' + getProductDeepLink(product));

    return 'https://wa.me/' + STORE_CONFIG.whatsappNumber + '?text=' + encodeURIComponent(lines.join('\\n'));
  }}

  function buildGeneralWhatsAppUrl(topic) {{
    const text = topic
      ? 'Olá! Vim pelo site da Acanto Tech e gostaria de saber mais sobre: ' + topic
      : 'Olá! Vim pelo site da Acanto Tech e gostaria de negociar um aparelho.';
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
    build_contact_sheet(normalized)
    print(f"Synced {len(normalized)} products -> {DATA_FILE}")


if __name__ == "__main__":
    main()
