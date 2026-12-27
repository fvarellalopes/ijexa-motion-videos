#!/usr/bin/env python3
"""Recorta elementos isolados (conta, pingente, firma) das fotos macro."""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recortes import mascara_peca, ORIG, DEST  # noqa: E402

# (arquivo, caixa, nome, ajustes)
ELEMENTOS = [
    ("oxum-macro.webp", (100, 150, 320, 340), "conta-filigrana", {}),
    ("oxum-macro.webp", (215, 375, 410, 600), "conta-ambar", {}),
    ("oxum-macro.webp", (318, 592, 556, 778), "pingente-rosa", {}),
        ("oxum-macro.webp", (425, 875, 590, 1170), "buzio", {}),
    ("iemanja-macro.webp", (20, 220, 190, 410), "conta-azul", {}),
    ("iemanja-macro.webp", (333, 352, 494, 484), "conta-listrada", {}),
    ("iemanja-macro.webp", (236, 146, 324, 284), "conta-cilindro", {}),
    ("iemanja-macro.webp", (360, 506, 614, 764), "pingente-rosa-branca", {}),
    ("navalha-detalhe.webp", (562, 704, 712, 962), "pingente-sereia", {}),
    ("navalha-detalhe.webp", (730, 300, 816, 476), "firma-dourada", {}),
    ("navalha-detalhe.webp", (372, 952, 568, 1104), "rosa-vermelha", {}),
    ("tranca-ruas.webp", (455, 1090, 570, 1240), "firma-tranca-ruas", {}),
    ("tranca-ruas.webp", (592, 1050, 668, 1190), "figura-exu", {}),
]


def recortar_elemento(arquivo, caixa, nome, **kw):
    img = Image.open(os.path.join(ORIG, arquivo)).convert("RGB")
    recorte = img.crop(caixa)
    alpha = mascara_peca(recorte, area_min=250, buraco_max=2500, **kw)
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
