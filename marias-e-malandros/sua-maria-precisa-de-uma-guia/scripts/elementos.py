#!/usr/bin/env python3
"""Recorta miçangas, firmas e pingentes das fotos de manequim das Marias."""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recortes import mascara_peca, ORIG, DEST  # noqa: E402

# (arquivo de uma guia de Maria no manequim, caixa, nome, ajustes)
# As caixas ficam sobre miçangas e pingentes visíveis no manequim. O limiar
# cromático remove o busto preto sem fabricar peças novas.
ELEMENTOS = [
    ("navalha-detalhe.webp", (300, 500, 410, 650), "maria-conta-vermelha", {"luma_min": 0.22, "chroma_min": 0.16, "area_min": 90, "buraco_max": 160, "single": True}),
    ("navalha-detalhe.webp", (480, 1090, 600, 1240), "maria-conta-branca", {"luma_min": 0.52, "chroma_min": 0.04, "area_min": 90, "buraco_max": 160, "single": True}),
    ("navalha-detalhe.webp", (760, 250, 930, 470), "maria-pingente-tesoura", {"luma_min": 0.26, "chroma_min": 0.09, "area_min": 90, "buraco_max": 180}),
    ("navalha-detalhe.webp", (30, 185, 165, 305), "maria-rosa-vermelha", {"luma_min": 0.18, "chroma_min": 0.22, "area_min": 90, "buraco_max": 180}),
    ("maria-mulambo-clean.png", (55, 80, 190, 190), "maria-conta-roxa", {"luma_min": 0.18, "chroma_min": 0.18, "area_min": 90, "buraco_max": 160, "single": True}),
    ("maria-mulambo-clean.png", (32, 146, 220, 328), "maria-rosa-roxa", {"luma_min": 0.14, "chroma_min": 0.22, "area_min": 90, "buraco_max": 180}),
    ("maria-mulambo-clean.png", (474, 930, 690, 1160), "maria-pingente-cruz", {"luma_min": 0.26, "chroma_min": 0.07, "area_min": 90, "buraco_max": 180}),
    ("maria-padilha-almas.jpg", (300, 20, 430, 220), "maria-conta-vermelha-almas", {"luma_min": 0.20, "chroma_min": 0.18, "area_min": 90, "buraco_max": 160, "single": True}),
    ("maria-padilha-almas.jpg", (386, 156, 490, 270), "maria-conta-branca-almas", {"luma_min": 0.52, "chroma_min": 0.04, "area_min": 90, "buraco_max": 160}),
    ("maria-padilha-almas.jpg", (430, 400, 590, 570), "maria-rosa-vermelha-almas", {"luma_min": 0.18, "chroma_min": 0.22, "area_min": 90, "buraco_max": 180}),
    ("maria-padilha-almas.jpg", (452, 510, 620, 740), "maria-pingente-tridente", {"luma_min": 0.24, "chroma_min": 0.07, "area_min": 90, "buraco_max": 180}),
    ("maria-padilha-almas.jpg", (430, 1250, 640, 1420), "maria-firma-vermelha", {"luma_min": 0.18, "chroma_min": 0.14, "area_min": 90, "buraco_max": 180}),
]


def recortar_elemento(arquivo, caixa, nome, **kw):
    img = Image.open(os.path.join(ORIG, arquivo)).convert("RGB")
    recorte = img.crop(caixa)
    kw.setdefault("area_min", 250)
    kw.setdefault("buraco_max", 2500)
    single = kw.pop("single", False)
    alpha = mascara_peca(recorte, **kw)
    if single:
        binary = np.asarray(alpha) > 36
        labels, n = ndimage.label(binary)
        if n:
            sizes = ndimage.sum(binary, labels, range(1, n + 1))
            keep = int(np.argmax(sizes)) + 1
            alpha = Image.fromarray(np.where(labels == keep, 255, 0).astype(np.uint8), "L")
    rgba = recorte.convert("RGBA")
    rgba.putalpha(alpha)
    a = np.asarray(rgba).astype(np.float32)
    al = a[..., 3:4] / 255.0
    a[..., :3] = np.clip(np.where(al > 0.03, a[..., :3] / np.clip(al, 0.03, 1), a[..., :3]), 0, 255)
    out = Image.fromarray(a.astype(np.uint8), "RGBA")
    bb = out.getbbox()
    if bb:
        out = out.crop((max(0, bb[0] - 3), max(0, bb[1] - 3),
                        min(out.width, bb[2] + 3), min(out.height, bb[3] + 3)))
    # 2x com leve nitidez: o navegador amplia menos e a borda fica limpa
    out = out.resize((out.width * 2, out.height * 2), Image.LANCZOS)
    out = out.filter(ImageFilter.UnsharpMask(radius=2.0, percent=55, threshold=2))
    os.makedirs(DEST, exist_ok=True)
    caminho = os.path.join(DEST, f"elemento-{nome}.png")
    out.save(caminho)
    return out


if __name__ == "__main__":
    for arquivo, caixa, nome, kw in ELEMENTOS:
        e = recortar_elemento(arquivo, caixa, nome, **kw)
        print(f"{nome:18s} {e.size}")
