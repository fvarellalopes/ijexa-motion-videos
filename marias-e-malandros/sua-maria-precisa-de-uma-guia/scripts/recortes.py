#!/usr/bin/env python3
"""Recorta as pecas das fotos do catalogo (fundo branco + busto preto) e salva
PNG com transparencia para compor sobre o fundo escuro da marca."""
import os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(RAIZ, "assets/imported/ijexa")
DEST = os.path.join(RAIZ, "assets/generated/recortes")


def mascara_peca(img, luma_min=0.38, chroma_min=0.085, area_min=900, buraco_max=6000):
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    chroma = a.max(axis=2) - a.min(axis=2)

    # fundo branco: componente clara que toca a borda
    claro = a.min(axis=2) > 0.86
    rot, n = ndimage.label(claro)
    borda = np.unique(np.concatenate([rot[0, :], rot[-1, :], rot[:, 0], rot[:, -1]]))
    borda = borda[borda > 0]
    fundo = np.isin(rot, borda)

    peca = ((luma > luma_min) | (chroma > chroma_min)) & (~fundo)
    peca = ndimage.binary_closing(peca, np.ones((3, 3)), iterations=2)
    peca = ndimage.binary_opening(peca, np.ones((3, 3)), iterations=1)

    # tira sujeirinhas
    rot, n = ndimage.label(peca)
    areas = ndimage.sum(peca, rot, range(1, n + 1))
    manter = np.zeros(n + 1, bool)
    manter[1:] = areas >= area_min
    peca = manter[rot]

    # fecha apenas buracos pequenos (a alca da guia continua vazada)
    ocos, n = ndimage.label(~peca)
    areas = ndimage.sum(~peca, ocos, range(1, n + 1))
    fechar = np.zeros(n + 1, bool)
    fechar[1:] = areas <= buraco_max
    peca = peca | fechar[ocos]

    alpha = Image.fromarray((peca.astype(np.uint8) * 255), "L")
    alpha = alpha.filter(ImageFilter.MinFilter(3))       # come 1px da franja
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.8))
    return alpha


def salvar(img, alpha, nome, destino=DEST):
    os.makedirs(destino, exist_ok=True)
    rgba = img.convert("RGBA")
    rgba.putalpha(alpha)
    arr = np.asarray(rgba).astype(np.float32)
    a = arr[..., 3:4] / 255.0
    rgb = arr[..., :3]
    rgb = np.where(a > 0.03, rgb / np.clip(a, 0.03, 1.0), rgb)   # desfaz halo
    arr[..., :3] = np.clip(rgb, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), "RGBA")
    caminho = os.path.join(destino, nome)
    out.save(caminho)
    return out


def recortar(arquivo, nome, **kw):
    img = Image.open(os.path.join(ORIG, arquivo))
    base = os.path.splitext(nome)[0]
    if base in {"padilha-inteira", "padilha-almas-inteira"}:
        # Fotos de peça solta têm vazios grandes entre as voltas; não os preenche.
        kw.setdefault("buraco_max", 300)
    if base == "mulambo-inteira":
        # O busto preto faz parte do enquadramento limpo da guia; remove só o branco.
        a = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
        fundo_branco = (a.min(axis=2) > 0.90) & ((a.max(axis=2) - a.min(axis=2)) < 0.08)
        luminancia = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
        croma = a.max(axis=2) - a.min(axis=2)
        yy = np.indices(fundo_branco.shape)[0]
        base_branca = (yy > int(a.shape[0] * 0.86)) & (luminancia > 0.55) & (croma < 0.18)
        alpha = Image.fromarray(np.where(fundo_branco | base_branca, 0, 255).astype(np.uint8), "L")
    else:
        alpha = mascara_peca(img, **kw)
    out = salvar(img, alpha, nome)
    if base in {"padilha-inteira", "padilha-almas-inteira"}:
        # A foto é flat-lay: elimina também o branco que ficou dentro das voltas abertas.
        arr = np.asarray(out).copy()
        rgb = arr[..., :3].astype(np.float32) / 255.0
        branco = (rgb.min(axis=2) > 0.90) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 0.08)
        arr[..., 3] = np.where(branco, 0, arr[..., 3]).astype(np.uint8)
        out = Image.fromarray(arr, "RGBA")
        out.save(os.path.join(DEST, f"{nome}.png"))
        alpha = out.getchannel("A")
    return out, alpha


PECAS = {
    "navalha-inteira": "navalha-inteira.webp",
    "mulambo-inteira": "maria-mulambo-clean.png",
    "padilha-almas-inteira": "maria-padilha-almas.jpg",
}

CORTE_TOPO = 105  # tira a cabeca de madeira do busto nas pecas inteiras

if __name__ == "__main__":
    for nome, arquivo in PECAS.items():
        out, alpha = recortar(arquivo, f"{nome}.png")
        if nome.endswith("-inteira"):
            caixa = out.getbbox()
            out = out.crop((caixa[0], caixa[1] + CORTE_TOPO, caixa[2], caixa[3]))
            out.save(os.path.join(DEST, f"{nome}.png"))
            alpha = out.getchannel("A")
        a = np.asarray(alpha)
        print(f"{nome:18s} {out.size} cobertura {(a > 128).mean() * 100:5.1f}%")
