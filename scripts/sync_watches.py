#!/usr/bin/env python3
"""
Downloads all 21 authentic 2x official Apple Brazil compare renders for:
- Apple Watch Series 12 (8 finishes)
- Apple Watch Series 11 (7 finishes)
- Apple Watch Ultra 4 (2 finishes)
- Apple Watch Ultra 3 (2 finishes)
- Apple Watch SE 3 (2 finishes)
Performs precision dark-mode transparent cutout (exterior + inner strap oval +
strap pin holes + 2px feathered alpha + white-matte color decontamination), saves
clean WebP cutouts into assets/products/, updates data/catalog.js, and writes a
dark-surface contact sheet to scratch/watch_cutout_check.png for visual QA.
"""

from __future__ import annotations

import io
import json
import re
import urllib.request
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PROD_DIR = ROOT / "assets" / "products"
CATALOG_JS = ROOT / "data" / "catalog.js"
CHECK_SHEET = Path(
    r"C:\Users\hernando\.gemini\antigravity\brain\e90d038b-5b83-4e8a-87c5-8e38cc6a06ce\scratch\watch_cutout_check.png"
)

WATCH_SPECS = [
    # --- Apple Watch Ultra 4 ---
    {
        "id": "apple-watch-ultra-4",
        "name": "Apple Watch Ultra 4",
        "condition": "Novo",
        "colors": [
            ("Titânio Natural", "#ccc4bc", "apple-watch-ultra-4-1.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_ultra_4_titanium_natural__b82idzgac5aq_large_2x.jpg"),
            ("Titânio Preto", "#1c1c1e", "apple-watch-ultra-4-2.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_ultra_4_titanium_black__emsqs9pgi5g2_large_2x.jpg"),
        ],
        "options": [
            {"label": "Tamanho", "values": [{"label": "49 mm", "soldOut": False}]},
            {"label": "Conectividade", "values": [{"label": "GPS + Cellular", "soldOut": False}]},
        ],
        "cardHighlights": ["Caixa 49 mm Titânio", "GPS + Cellular", "Titânio Natural ou Preto"],
        "specs": [
            {"label": "Caixa", "value": "49 mm em titânio aeroespacial"},
            {"label": "Conectividade", "value": "GPS dupla frequência + Cellular"},
            {"label": "Resistência", "value": "100 m para mergulho recreativo e esportes"},
            {"label": "Procedência", "value": "Novo com garantia oficial e nota fiscal"},
        ],
        "shortSummary": "Caixa de 49 mm em titânio aeroespacial com GPS de precisão e resistência extrema.",
        "description": "O Apple Watch mais robusto e avançado para esportes, aventura e uso diário intenso. Caixa de 49 mm em titânio nas cores Natural ou Preto, com nota fiscal e garantia oficial.",
        "prototypeUrl": "https://acantotech.com/produtos/apple-watch-ultra-4",
    },
    # --- Apple Watch Series 12 ---
    {
        "id": "apple-watch-series-12",
        "name": "Apple Watch Series 12",
        "condition": "Novo",
        "colors": [
            ("Alumínio Bronze-escuro", "#4b372a", "apple-watch-series-12-1.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_12_aluminum_dark_bronze__cqx7nbas5n9e_large_2x.jpg"),
            ("Alumínio Dourado-claro", "#e3d2ba", "apple-watch-series-12-2.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_12_aluminum_light_gold__dmowcelo88eq_large_2x.jpg"),
            ("Alumínio Preto", "#24211f", "apple-watch-series-12-3.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_12_aluminum_black__cs7x4nfsym82_large_2x.jpg"),
            ("Alumínio Cinza-espacial", "#b6b3b2", "apple-watch-series-12-4.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_12_aluminum_space_gray__bjndutv91nv6_large_2x.jpg"),
            ("Titânio Ouro-brilhante", "#f2e1b6", "apple-watch-series-12-5.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_12_titanium_radiant_gold__dgw923z4yuaa_large_2x.jpg"),
            ("Titânio Natural", "#ded8d1", "apple-watch-series-12-6.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_12_titanium_natural__eci8n918x0mu_large_2x.jpg"),
            ("Cerâmica Branco-pérola", "#f0eae4", "apple-watch-series-12-7.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_12_ceramic_pearl_white__ekzr97oigy6a_large_2x.jpg"),
            ("Cerâmica Azul-noite", "#2a3040", "apple-watch-series-12-8.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_12_ceramic_night_blue__hesnde1z82qa_large_2x.jpg"),
        ],
        "options": [
            {"label": "Tamanho", "values": [{"label": "42 mm", "soldOut": False}, {"label": "46 mm", "soldOut": False}]},
        ],
        "cardHighlights": ["42 mm ou 46 mm", "Alumínio, Titânio e Cerâmica", "8 acabamentos oficiais"],
        "specs": [
            {"label": "Caixas", "value": "42 mm ou 46 mm (Alumínio, Titânio ou Cerâmica)"},
            {"label": "Tela", "value": "OLED sempre ativa de borda a borda"},
            {"label": "Saúde", "value": "ECG, Batimentos, Sono e Temperatura"},
            {"label": "Procedência", "value": "Novo com garantia oficial e nota fiscal"},
        ],
        "shortSummary": "Nova geração em alumínio, titânio e cerâmica com 8 cores e caixas de 42 ou 46 mm.",
        "description": "Design refinado em alumínio, titânio polido ou cerâmica com recursos avançados de saúde, treino e notificações o dia todo. Aparelho novo com nota fiscal e garantia oficial.",
        "prototypeUrl": "https://acantotech.com/produtos/apple-watch-series-12",
    },
    # --- Apple Watch Ultra 3 ---
    {
        "id": "apple-watch-ultra-3",
        "name": "Apple Watch Ultra 3",
        "condition": "Novo",
        "colors": [
            ("Titânio Natural", "#ccc4bc", "apple-watch-ultra-3-1.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_ultra_3_titanium_natural__f4e1mwataoa6_large_2x.jpg"),
            ("Titânio Preto", "#1c1c1e", "apple-watch-ultra-3-2.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_ultra_3_titanium_black__et3o71qjhxg2_large_2x.jpg"),
        ],
        "options": [
            {"label": "Tamanho", "values": [{"label": "49 mm", "soldOut": False}]},
            {"label": "Conectividade", "values": [{"label": "GPS + Cellular", "soldOut": False}]},
        ],
        "cardHighlights": ["Caixa 49 mm Titânio", "GPS + Cellular", "Titânio Natural ou Preto"],
        "specs": [
            {"label": "Caixa", "value": "49 mm em titânio grau 5"},
            {"label": "Conectividade", "value": "GPS + Cellular integrado"},
            {"label": "Resistência", "value": "100 m para esportes aquáticos e trilha"},
            {"label": "Procedência", "value": "Novo com garantia oficial e nota fiscal"},
        ],
        "shortSummary": "Caixa de 49 mm em titânio com bateria de longa duração para treinos e trilhas.",
        "description": "Apple Watch Ultra 3 com caixa robusta de 49 mm em titânio Natural ou Preto, botão de Ação personalizável e sensores completos de aventura. Novo com nota fiscal.",
        "prototypeUrl": "https://acantotech.com/produtos/apple-watch-ultra-3",
    },
    # --- Apple Watch Series 11 ---
    {
        "id": "apple-watch-series-11",
        "name": "Apple Watch Series 11",
        "condition": "Novo",
        "colors": [
            ("Alumínio Preto Brilhante", "#1c1d20", "apple-watch-series-11-1.webp", "https://www.apple.com/v/watch/compare/ai/images/overview/compare_watch_series_11_aluminum_jet_black__e6e4ueftosgi_large_2x.jpg"),
            ("Alumínio Cinza-espacial", "#727272", "apple-watch-series-11-2.webp", "https://www.apple.com/v/watch/compare/ai/images/overview/compare_watch_series_11_aluminum_space_gray__e9a6tq118vue_large_2x.jpg"),
            ("Alumínio Prateado", "#dcdce1", "apple-watch-series-11-3.webp", "https://www.apple.com/v/watch/compare/ai/images/overview/compare_watch_series_11_aluminum_silver__cg9kl6knvy2q_large_2x.jpg"),
            ("Alumínio Ouro rosa", "#f6d9cd", "apple-watch-series-11-4.webp", "https://www.apple.com/v/watch/compare/ai/images/overview/compare_watch_series_11_aluminum_rose_gold__teqtd20c3f2q_large_2x.jpg"),
            ("Titânio Natural", "#e3ddd7", "apple-watch-series-11-5.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_11_titanium_natural__bz7e5yloh9qq_large_2x.jpg"),
            ("Titânio Dourado", "#f4dec8", "apple-watch-series-11-6.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_11_titanium_gold__eytpefpwnfsm_large_2x.jpg"),
            ("Titânio Ardósia", "#47423d", "apple-watch-series-11-7.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_series_11_titanium_slate__f2836i54v8yi_large_2x.jpg"),
        ],
        "options": [
            {"label": "Tamanho", "values": [{"label": "42 mm", "soldOut": False}, {"label": "46 mm", "soldOut": False}]},
        ],
        "cardHighlights": ["42 mm ou 46 mm", "Tela OLED sempre ativa", "Alumínio ou Titânio"],
        "specs": [
            {"label": "Caixas", "value": "42 mm ou 46 mm (Alumínio ou Titânio)"},
            {"label": "Saúde", "value": "ECG, Batimentos, Sono e Temperatura"},
            {"label": "Resistência", "value": "50 m à prova d'água + Poeira IP6X"},
            {"label": "Procedência", "value": "Novo com garantia oficial e nota fiscal"},
        ],
        "shortSummary": "Caixas de 42 mm ou 46 mm em alumínio ou titânio com 7 cores oficiais.",
        "description": "Monitoramento contínuo cardíaco, sono e treinos em caixa fina e resistente à água até 50 metros com carregamento rápido. Aparelho novo com nota fiscal e garantia oficial.",
        "prototypeUrl": "https://acantotech.com/produtos/apple-watch-series-11",
    },
    # --- Apple Watch SE 3 ---
    {
        "id": "apple-watch-se-3",
        "name": "Apple Watch SE 3",
        "condition": "Novo",
        "colors": [
            ("Alumínio Estelar", "#ded6d1", "apple-watch-se-3-1.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_se_3_aluminum_starlight__berhf6s2b1bm_large_2x.jpg"),
            ("Alumínio Meia-noite", "#2a3542", "apple-watch-se-3-2.webp", "https://www.apple.com/br/watch/compare/images/overview/compare_watch_se_3_aluminum_midnight__cmsklrr1ariq_large_2x.jpg"),
        ],
        "options": [
            {"label": "Tamanho", "values": [{"label": "40 mm", "soldOut": False}, {"label": "44 mm", "soldOut": False}]},
        ],
        "cardHighlights": ["40 mm ou 44 mm", "Detecção de queda", "Estelar ou Meia-noite"],
        "specs": [
            {"label": "Caixas", "value": "40 mm ou 44 mm em alumínio"},
            {"label": "Saúde e Treino", "value": "Batimentos, Sono e Anéis de Atividade"},
            {"label": "Segurança", "value": "Detecção de Acidente e SOS"},
            {"label": "Procedência", "value": "Novo com garantia oficial e nota fiscal"},
        ],
        "shortSummary": "Monitoramento diário de treinos, notificações e segurança em 40 mm ou 44 mm.",
        "description": "A porta de entrada ideal para o Apple Watch, reunindo detecção de queda e acidente, acompanhamento de treinos e integração fluida com o iPhone. Novo com nota fiscal.",
        "prototypeUrl": "https://acantotech.com/produtos/apple-watch-se-3",
    },
]


def cutout_watch_for_dark_mode(raw_bytes: bytes) -> Image.Image:
    """
    Removes exterior white studio backdrop, inner strap oval, and strap pin holes,
    while applying 2px feathered alpha and white-matte decontamination for clean edges on #0B0B0B.
    """
    im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    rgb = np.array(im, dtype=np.float32)
    h, w, _ = rgb.shape

    white_dist = np.linalg.norm(255.0 - rgb, axis=2)
    is_pure_white = white_dist < 10.5

    # Connected components across pure white pixels using fast numpy/deque BFS
    visited = np.zeros((h, w), dtype=bool)
    bg_mask = np.zeros((h, w), dtype=bool)
    right_cutoff = int(w * 0.44)

    # First flood all border-connected white pixels
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_pure_white[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_pure_white[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        bg_mask[cy, cx] = True
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_pure_white[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    # Next scan interior pure-white regions strictly to the right of the watch face
    # (band inner oval + band pin holes) so clock display digits on left stay 100% untouched.
    for sy in range(h):
        for sx in range(right_cutoff, w):
            if is_pure_white[sy, sx] and not visited[sy, sx]:
                comp: list[tuple[int, int]] = []
                min_x = sx
                q2: deque[tuple[int, int]] = deque([(sy, sx)])
                visited[sy, sx] = True
                while q2:
                    cy, cx = q2.popleft()
                    comp.append((cy, cx))
                    if cx < min_x:
                        min_x = cx
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_pure_white[ny, nx]:
                            visited[ny, nx] = True
                            q2.append((ny, nx))
                if min_x >= right_cutoff and len(comp) >= 25:
                    for py, px in comp:
                        bg_mask[py, px] = True

    # Build alpha channel + 2px edge feathering + white-matte color decontamination
    alpha = np.where(bg_mask, 0.0, 1.0).astype(np.float32)

    # Identify pixels within 2px Manhattan/Chebyshev distance of bg_mask
    dilated1 = np.zeros_like(bg_mask)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            shifted = np.roll(np.roll(bg_mask, dy, axis=0), dx, axis=1)
            dilated1 |= shifted
    dilated2 = np.zeros_like(bg_mask)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            shifted = np.roll(np.roll(dilated1, dy, axis=0), dx, axis=1)
            dilated2 |= shifted

    edge_band = dilated2 & (~bg_mask) & (white_dist < 72.0)
    alpha[edge_band] = np.clip((white_dist[edge_band] - 10.5) / 36.0, 0.0, 1.0)

    # White-matte color decontamination on partially transparent boundary pixels
    rgb_clean = rgb.copy()
    decontam = edge_band & (alpha < 0.99)
    a_safe = np.maximum(alpha[decontam], 0.18)[:, None]
    a_col = alpha[decontam][:, None]
    rgb_clean[decontam] = np.clip((rgb[decontam] - (1.0 - a_col) * 255.0) / a_safe, 0.0, 255.0)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = rgb_clean.astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)

    out_im = Image.fromarray(rgba, "RGBA")
    bbox = out_im.getbbox()
    if bbox:
        x0, y0, x1, y1 = bbox
        x0 = max(0, x0 - 6)
        y0 = max(0, y0 - 6)
        x1 = min(w, x1 + 6)
        y1 = min(h, y1 + 6)
        out_im = out_im.crop((x0, y0, x1, y1))
    return out_im


def build_assets_and_contact_sheet() -> None:
    PROD_DIR.mkdir(parents=True, exist_ok=True)
    preview_tiles: list[tuple[str, Path]] = []

    for model in WATCH_SPECS:
        for idx, (cname, hex_code, fname, url) in enumerate(model["colors"]):
            dest = PROD_DIR / fname
            if dest.exists() and dest.stat().st_size > 10_000:
                continue
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Referer": "https://www.apple.com/",
                },
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                assert resp.status == 200, f"HTTP {resp.status} for {url}"
                raw = resp.read()
            cutout = cutout_watch_for_dark_mode(raw)
            dest = PROD_DIR / fname
            cutout.save(dest, format="WEBP", quality=90, method=6)
            print(f"SAVED {fname} ({cutout.size[0]}x{cutout.size[1]}, {dest.stat().st_size // 1024} KB)")
            # Collect representative dark & light finishes for contact sheet verification
            if idx == 0 or any(k in cname.lower() for k in ("prateado", "pérola", "ouro", "preto", "natural")):
                if len(preview_tiles) < 10:
                    preview_tiles.append((f"{model['name']} - {cname}", dest))

    # Build 5x2 dark contact sheet on #111312
    CHECK_SHEET.parent.mkdir(parents=True, exist_ok=True)
    cols, rows = 5, 2
    cw, ch = 260, 300
    sheet = Image.new("RGBA", (cols * cw, rows * ch), (17, 19, 18, 255))
    draw = ImageDraw.Draw(sheet)
    for i, (lbl, path) in enumerate(preview_tiles[: cols * rows]):
        r, c = divmod(i, cols)
        x0, y0 = c * cw, r * ch
        draw.rounded_rectangle([x0 + 8, y0 + 8, x0 + cw - 8, y0 + ch - 8], radius=14, outline=(50, 52, 50, 255))
        im = Image.open(path).convert("RGBA")
        im.thumbnail((200, 230), Image.Resampling.LANCZOS)
        sheet.paste(im, (x0 + (cw - im.width) // 2, y0 + 24), im)
        draw.text((x0 + 16, y0 + ch - 30), lbl[:28], fill=(216, 208, 191, 255))
    sheet.convert("RGB").save(CHECK_SHEET, format="PNG")
    print(f"SAVED contact sheet: {CHECK_SHEET}")


def update_catalog_js() -> None:
    raw = CATALOG_JS.read_text(encoding="utf-8")
    m = re.search(r"const PRODUCTS = (\[.*?\]);", raw, re.DOTALL)
    assert m, "Could not locate PRODUCTS array in data/catalog.js"
    products: list[dict] = json.loads(m.group(1))

    # Keep all non-watch products unchanged, preserve order by placing updated Watches right where Watch stood
    non_watch = [p for p in products if p.get("category") != "watch"]
    # Find index before first watch or before ipad
    insert_idx = next((i for i, p in enumerate(products) if p.get("category") == "watch"), len(non_watch))
    # Build new watch objects
    new_watches = []
    for w in WATCH_SPECS:
        new_watches.append({
            "id": w["id"],
            "name": w["name"],
            "brand": "Apple",
            "category": "watch",
            "categoryLabel": "Watch",
            "condition": w["condition"],
            "image": f"assets/products/{w['colors'][0][2]}",
            "colors": [
                {
                    "name": cname,
                    "hex": hex_code,
                    "image": f"assets/products/{fname}",
                    "soldOut": False,
                }
                for cname, hex_code, fname, _ in w["colors"]
            ],
            "options": w["options"],
            "cardHighlights": w["cardHighlights"],
            "specs": w["specs"],
            "shortSummary": w["shortSummary"],
            "description": w["description"],
            "prototypeUrl": w["prototypeUrl"],
        })

    # Reassemble preserving position of non_watch relative to first watch
    first_watch_orig_idx = next((i for i, p in enumerate(products) if p.get("category") == "watch"), len(products))
    before = [p for p in products[:first_watch_orig_idx] if p.get("category") != "watch"]
    after = [p for p in products[first_watch_orig_idx:] if p.get("category") != "watch"]
    updated_products = before + new_watches + after

    dumped = json.dumps(updated_products, ensure_ascii=False, indent=2)
    new_text = raw[: m.start(1)] + dumped + raw[m.end(1) :]
    new_text = re.sub(r"\bNovo novo\b", "Novo", new_text)
    new_text = re.sub(r"\bnovo novo\b", "novo", new_text)

    # Verify zero banned words on line 2+
    body = "\n".join(new_text.splitlines()[1:]).lower()
    for term in ("lacrad", "negoci", "curadoria premium", "vitrine", "novo novo"):
        assert term not in body, f"Forbidden term '{term}' in catalog.js"

    CATALOG_JS.write_text(new_text, encoding="utf-8")
    watch_ids = [p["id"] for p in updated_products if p["category"] == "watch"]
    print(f"UPDATED data/catalog.js total={len(updated_products)} watches={watch_ids}")


if __name__ == "__main__":
    build_assets_and_contact_sheet()
    update_catalog_js()
