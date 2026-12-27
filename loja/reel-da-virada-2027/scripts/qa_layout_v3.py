# -*- coding: utf-8 -*-
"""Conferência numérica do layout (o que não depende de olho):
contraste, encaixe do título, da foto e da legenda, e integridade da peça.
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, "scripts")
import gera_v2 as g

W, H = g.W, g.H

def lum(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, gg, b = c[:3]
    return 0.2126 * f(r) + 0.7152 * f(gg) + 0.0722 * f(b)

def contraste(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

print("== contraste sobre o fundo creme ==")
for nome, cor in [("tinta", g.INK), ("tinta suave", g.INK_SUAVE), ("vinho", g.VINHO), ("bronze", g.BRONZE)]:
    print(f"  {nome:12s} {contraste(cor, (250,244,234)):5.1f}:1")

print("\n== título (banda 250–560) ==")
d = ImageDraw.Draw(Image.new("RGB", (W, H)))
for i, c in enumerate(g.CENAS):
    for tam in range(102, 57, -2):
        fnts = [g.F(g.BODI if it else g.BOD, tam) for _, it in c["titulo"]]
        largas = [d.textlength(t, font=f) for t, f in zip([l[0] for l in c["titulo"]], fnts)]
        alt = int(tam * 1.13) * len(c["titulo"])
        if max(largas) <= 890 and alt <= 300:
            break
    topo = 250 + (300 - alt) / 2
    print(f"  bloco {i+1}: corpo {tam}px  altura {alt}px  larg {max(largas):.0f}px  "
          f"faixa {topo:.0f}–{topo+alt:.0f}  {'OK' if topo+alt <= 580 else 'COLIDE'}")

print("\n== legenda (início 1532) ==")
for i, c in enumerate(g.CENAS):
    for tam in range(46, 31, -2):
        f = g.F(g.MAN, tam)
        if max(d.textlength(s, font=f) for s in c["legenda"]) <= 950:
            break
    alt = int(tam * 1.32) * len(c["legenda"])
    print(f"  bloco {i+1}: {tam}px x{len(c['legenda'])} linhas = {alt}px  "
          f"faixa 1532–{1532+alt}  {'OK' if 1532+alt <= 1800 else 'COLIDE'}")

print("\n== foto dentro do cartão ==")
for i, c in enumerate(g.CENAS):
    cw, tpl, amp, sh, borda = g.cartao(c["foto"])
    im = Image.open(os.path.join(g.FOTOS, c["foto"])).convert("RGB")
    peca = g.bbox_peca(im)
    alvo_h = int(g.CARD_H * 0.90); alvo_w = int(cw * 0.86)
    e = min(alvo_w / peca.width, alvo_h / peca.height)
    ph, pw = int(peca.height * e), int(peca.width * e)
    # base: a peça inteira está no recorte? (borda inferior sem corte)
    a = np.asarray(peca.convert("L")).astype(float)
    borda_baixo = a[-4:, :].mean()
    print(f"  bloco {i+1}: cartao {cw}px  peca {peca.size} -> {pw}x{ph}px  "
          f"ocupa {ph/g.CARD_H*100:.0f}% da altura  lum. da base {borda_baixo:.0f}")

print("\n== cartão na tela ==")
print(f"  y {1035-g.CARD_H/2:.0f}–{1035+g.CARD_H/2:.0f}")

print("\n== render de amostra ==")
for t in [1.0, 8.5, 14.5, 21.5, 27.5, 33.5]:
    im = g.quadro(t)
    a = np.asarray(im.convert("L")).astype(float)
    print(f"  t={t:5.1f}s  luminância média {a.mean():5.1f}  "
          f"faixa {a.min():.0f}–{a.max():.0f}")
