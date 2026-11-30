#!/usr/bin/env python3
"""Genera los 4 sprites de 40x40 (mascota, helado, hamburguesa, pelota) y los
convierte a cabeceras .h en RGB565, con el mismo formato que image2cpp
("Horizontal - 2 bytes per pixel"). El blanco puro (0xFFFF) es transparente.

Uso:  python3 tools/make_sprites.py
Si prefieres tu propio arte, sustituye los PNG de docs/sprites y ejecuta con
--from-png para regenerar solo las cabeceras.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT_H = ROOT / "firmware" / "VirtualPet"
OUT_PNG = ROOT / "docs" / "sprites"
S = 40
WHITE = (255, 255, 255)
INK = (40, 30, 60)
NEAR_WHITE = (240, 240, 232)   # "blanco" que NO es transparente


def new():
    im = Image.new("RGB", (S, S), WHITE)
    return im, ImageDraw.Draw(im)


def pet():
    im, d = new()
    body, shade, cheek = (120, 220, 190), (80, 180, 155), (255, 150, 170)
    d.polygon([(8, 12), (10, 3), (16, 9)], fill=body, outline=INK)     # orejas
    d.polygon([(31, 12), (29, 3), (23, 9)], fill=body, outline=INK)
    d.ellipse([4, 7, 35, 35], fill=body, outline=INK)                   # cuerpo
    d.ellipse([11, 24, 28, 34], fill=(200, 245, 230))                   # barriga
    d.ellipse([8, 33, 16, 38], fill=shade, outline=INK)                 # pies
    d.ellipse([23, 33, 31, 38], fill=shade, outline=INK)
    for x in (12, 23):                                                  # ojos
        d.ellipse([x, 15, x + 5, 21], fill=INK)
        d.point([(x + 1, 16), (x + 2, 16), (x + 1, 17)], fill=NEAR_WHITE)
    d.ellipse([7, 21, 11, 24], fill=cheek)                              # mofletes
    d.ellipse([28, 21, 32, 24], fill=cheek)
    d.arc([17, 19, 20, 23], 0, 180, fill=INK)                           # boca
    d.arc([20, 19, 23, 23], 0, 180, fill=INK)
    return im


def icecream():
    im, d = new()
    d.polygon([(11, 20), (28, 20), (20, 38), (19, 38)], fill=(225, 170, 95), outline=INK)
    cone = Image.new("L", (S, S), 0)                                    # rayado solo dentro del cono
    ImageDraw.Draw(cone).polygon([(11, 20), (28, 20), (20, 38), (19, 38)], fill=255)
    hatch = im.copy()
    hd = ImageDraw.Draw(hatch)
    for i in range(-10, 30, 5):
        hd.line([(i, 20), (i + 18, 38)], fill=(180, 120, 60))
    im.paste(hatch, (0, 0), cone)
    d.polygon([(11, 20), (28, 20), (20, 38), (19, 38)], outline=INK)
    d.ellipse([9, 9, 30, 23], fill=(255, 170, 200), outline=INK)        # bola fresa
    d.ellipse([12, 2, 27, 15], fill=(250, 235, 190), outline=INK)       # bola vainilla
    d.ellipse([17, 0, 22, 5], fill=(220, 40, 60), outline=INK)          # cereza
    d.point([(15, 6), (16, 5), (13, 14), (14, 13)], fill=NEAR_WHITE)
    return im


def burger():
    im, d = new()
    d.pieslice([4, 6, 35, 34], 180, 360, fill=(235, 165, 80), outline=INK)   # pan arriba
    d.line([(4, 20), (35, 20)], fill=INK)
    for x, y in ((12, 11), (19, 9), (26, 12), (15, 15), (23, 15)):           # sesamo
        d.line([(x, y), (x + 1, y)], fill=NEAR_WHITE)
    d.polygon([(3, 21), (36, 21), (34, 24), (30, 22), (26, 25), (21, 22), (16, 25),
               (11, 22), (7, 25), (5, 23)], fill=(110, 200, 80), outline=INK)   # lechuga
    d.rectangle([5, 25, 34, 26], fill=(250, 210, 60))                          # queso
    d.rounded_rectangle([4, 26, 35, 30], 2, fill=(120, 65, 40), outline=INK)   # carne
    d.rounded_rectangle([5, 30, 34, 36], 3, fill=(235, 165, 80), outline=INK)  # pan abajo
    return im


def ball():
    im, d = new()
    d.ellipse([5, 5, 34, 34], fill=(235, 70, 70), outline=INK)
    d.pieslice([5, 5, 34, 34], 200, 290, fill=(70, 130, 235), outline=INK)
    d.pieslice([5, 5, 34, 34], 20, 110, fill=(250, 210, 60), outline=INK)
    d.ellipse([16, 16, 23, 23], fill=NEAR_WHITE, outline=INK)
    d.ellipse([5, 5, 34, 34], outline=INK)
    return im


def rgb565(c):
    r, g, b = c
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


def write_header(name, im):
    px = [rgb565(p) for p in im.convert("RGB").get_flattened_data()]
    lines = ["#pragma once", "#include <Arduino.h>", "",
             f"// '{name}', {S}x{S}px  (RGB565, 0xFFFF = transparente)",
             f"const uint16_t epd_bitmap_{name} [] PROGMEM = {{"]
    for i in range(0, len(px), 16):
        lines.append("\t" + ", ".join(f"0x{v:04x}" for v in px[i:i + 16]) + ",")
    lines[-1] = lines[-1].rstrip(",")
    lines.append("};")
    (OUT_H / f"{name}.h").write_text("\n".join(lines) + "\n")


def main():
    OUT_PNG.mkdir(parents=True, exist_ok=True)
    gens = {"pet": pet, "icecream": icecream, "burger": burger, "ball": ball}
    for name, fn in gens.items():
        png = OUT_PNG / f"{name}.png"
        if "--from-png" in sys.argv and png.exists():
            im = Image.new("RGB", (S, S), WHITE)
            src = Image.open(png).convert("RGBA").resize((S, S), Image.NEAREST)
            im.paste(src, (0, 0), src)
        else:
            im = fn()
            im.save(png)
        write_header(name, im)
    sheet = Image.new("RGB", (S * 4, S), WHITE)
    for i, name in enumerate(gens):
        sheet.paste(Image.open(OUT_PNG / f"{name}.png").convert("RGB"), (i * S, 0))
    sheet.resize((S * 16, S * 4), Image.NEAREST).save(OUT_PNG / "sheet.png")


if __name__ == "__main__":
    main()
