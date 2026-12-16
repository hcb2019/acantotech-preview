#!/usr/bin/env python3
"""
Generates a 1200x630 dark-luxury Open Graph social share card (assets/brand/og-share.jpg)
for Google Rich Snippets, WhatsApp link previews, and Instagram/social sharing.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "assets" / "brand" / "og-share.jpg"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
        ]
    )
    for fp in candidates:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size=size)
    return ImageFont.load_default()


def paste_fit(canvas: Image.Image, img_path: Path, box_center: tuple[int, int], max_w: int, max_h: int) -> None:
    im = Image.open(img_path).convert("RGBA")
    im.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    x = box_center[0] - im.width // 2
    y = box_center[1] - im.height // 2
    canvas.paste(im, (x, y), im)


def build_og() -> None:
    w, h = 1200, 630
    bg = Image.new("RGBA", (w, h), (11, 11, 11, 255))

    # Ambient emerald & gold radial glows matching Acanto Tech brand palette
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([540, -140, 1260, 560], fill=(18, 59, 52, 130))
    gd.ellipse([-120, 260, 520, 760], fill=(18, 59, 52, 85))
    gd.ellipse([690, 90, 1120, 520], fill=(201, 167, 94, 34))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    bg = Image.alpha_composite(bg, glow)

    # Subtle framing border
    draw = ImageDraw.Draw(bg)
    draw.rounded_rectangle([24, 24, w - 24, h - 24], radius=24, outline=(201, 167, 94, 70), width=2)

    # Official Acanto Tech Logo top-left
    logo = Image.open(ROOT / "assets" / "brand" / "logo-horizontal.webp").convert("RGBA")
    logo.thumbnail((250, 84), Image.Resampling.LANCZOS)
    bg.paste(logo, (68, 66), logo)

    # Multi-product showcase right half
    paste_fit(bg, ROOT / "assets" / "products" / "macbook-air-13-1.webp", (825, 310), 340, 250)
    paste_fit(bg, ROOT / "assets" / "products" / "ipad-air-11-m4-2.webp", (1045, 245), 220, 260)
    paste_fit(bg, ROOT / "assets" / "products" / "apple-watch-series-12-1.webp", (705, 425), 185, 190)
    paste_fit(bg, ROOT / "assets" / "products" / "iphone-18-pro-max-1.webp", (910, 355), 240, 330)
    paste_fit(bg, ROOT / "assets" / "products" / "airpods-pro-3-1.webp", (1055, 445), 170, 175)

    # Typography on left
    f_tag = load_font(20, bold=True)
    f_h1 = load_font(52, bold=True)
    f_sub = load_font(25, bold=False)
    f_meta = load_font(21, bold=True)

    draw = ImageDraw.Draw(bg)
    draw.text((68, 192), "RIO DE JANEIRO · @ACANTOTECHRJ", fill=(201, 167, 94, 255), font=f_tag)
    draw.text((68, 232), "iPhones, MacBooks,", fill=(242, 242, 242, 255), font=f_h1)
    draw.text((68, 292), "iPads e Apple Watch", fill=(242, 242, 242, 255), font=f_h1)
    draw.text((68, 376), "Modelos novos e seminovos com nota fiscal,", fill=(216, 208, 191, 255), font=f_sub)
    draw.text((68, 412), "garantia e entrega segura em todo o Rio.", fill=(216, 208, 191, 255), font=f_sub)

    # Emerald pill CTA badge bottom-left
    draw.rounded_rectangle([68, 488, 444, 544], radius=28, fill=(18, 59, 52, 255), outline=(201, 167, 94, 150), width=2)
    draw.text((96, 503), "Compre agora  ·  (21) 99168-5763", fill=(242, 242, 242, 255), font=f_meta)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(OUT_PATH, format="JPEG", quality=91, optimize=True)
    print(f"SAVED {OUT_PATH.name} ({w}x{h}, {OUT_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_og()
