# -*- coding: utf-8 -*-
"""Reel 1 · Virada e Início de 2027 · Contas de Ijexá  (versão 3)
Fundo branco, foto do produto no maior tamanho possível (sem cartão e sem
moldura vinho), texto no topo sobre um véu branco suave e detalhe macro ao
lado quando a peça é estreita. O cronograma vem da narração real.

Regras mantidas: foto oficial do item certo, guia inteira (ombro à base),
sem preço, sem prazo, sem promessa espiritual, aviso de envio na íntegra.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import json, math, os
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

W, H = 1080, 1920
FPS = 30
FOTOS = "assets/fotos"
MARCA = "assets/marca"
QD = "quadros_v3"
os.makedirs(QD, exist_ok=True)

TL = json.load(open("assets/audio/timeline.json"))
BLOCO = TL["blocos"]
TOTAL = TL["total"]
N = int(round(TOTAL * FPS))

# ---------------- paleta ----------------
INK = (38, 20, 18)
INK_SUAVE = (66, 44, 38)
VINHO = (110, 27, 34)
BRONZE = (120, 82, 40)
HAIR = (203, 176, 128)
BRANCO = (255, 255, 255)

_fc = {}
def F(arq, tam):
    k = (arq, tam)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(MARCA, arq), tam)
    return _fc[k]

BOD, BODI, MAN = "BodoniModa.ttf", "BodoniModa-Italic.ttf", "manrope.ttf"

# ---------------- fundo branco ----------------
def faz_fundo():
    # branco puro: a foto tem fundo branco e não pode parecer um retângulo colado
    return Image.new("RGB", (W, H), (255, 255, 255))

FUNDO = faz_fundo()

def faz_grao():
    g = Image.open(os.path.join(MARCA, "grao.png")).convert("L")
    lad = Image.new("L", (W, H))
    for j in range(0, H, g.height):
        for i in range(0, W, g.width):
            lad.paste(g, (i, j))
    lad = lad.point(lambda v: int((v - 110) * 0.06 + 6))
    return lad

GRAO = faz_grao()
CAMADA_GRAO = Image.new("RGB", (W, H), (34, 22, 16))

# ---------------- foto ----------------
def bbox_peca(im, pad=0.018):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    bg = np.median(np.concatenate([a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)]), axis=0)
    dist = np.abs(a - bg).sum(2)
    m = dist > 92
    rows, cols = m.sum(1), m.sum(0)
    nz = np.where(rows > max(3, w * 0.028))[0]
    nzc = np.where(cols > max(3, h * 0.028))[0]
    if len(nz) < 10 or len(nzc) < 10:
        return im
    y0 = max(0, int(nz.min() - pad * h)); y1 = min(h, int(nz.max() + pad * h) + 1)
    x0 = max(0, int(nzc.min() - pad * w)); x1 = min(w, int(nzc.max() + pad * w) + 1)
    return im.crop((x0, y0, x1, y1))

ALVO_H = 1280
ALVO_W = 1014
_fotos = {}
_mascaras = {}

def mascara_suave(w, h, edge=14):
    a = np.full((h, w), 255, np.uint8)
    for i in range(edge):
        v = int(255 * i / edge)
        a[i, :] = np.minimum(a[i, :], v)
        a[h - 1 - i, :] = np.minimum(a[h - 1 - i, :], v)
        a[:, i] = np.minimum(a[:, i], v)
        a[:, w - 1 - i] = np.minimum(a[:, w - 1 - i], v)
    return Image.fromarray(a, "L")

def foto_preparada(nome):
    if nome in _fotos:
        return _fotos[nome]
    im = Image.open(os.path.join(FOTOS, nome)).convert("RGB")
    peca = bbox_peca(im)
    # realce discreto: define o branco de Oxalá sem acinzentar as contas
    peca = ImageEnhance.Contrast(peca).enhance(1.05)
    peca = ImageEnhance.Sharpness(peca).enhance(1.22)
    peca = peca.filter(ImageFilter.UnsharpMask(radius=2, percent=55, threshold=3))
    e = min(ALVO_W / peca.width, ALVO_H / peca.height)
    peca = peca.resize((max(1, int(peca.width * e)), max(1, int(peca.height * e))), Image.LANCZOS)
    _fotos[nome] = peca
    _mascaras[nome] = mascara_suave(peca.width, peca.height)
    return peca

# ---------------- véus de texto ----------------
def faz_veu_topo():
    a = np.zeros(H, np.uint8)
    for y in range(H):
        if y <= 700:
            v = 225
        elif y < 850:
            v = int(225 * max(0.0, 1 - (y - 700) / 150) ** 1.20)
        else:
            v = 0
        a[y] = v
    al = Image.fromarray(np.repeat(a[:, None], W, axis=1), "L")
    img = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    img.putalpha(al)
    return img

VEU_TOPO = faz_veu_topo()

# ---------------- texto ----------------
def escreve(d, cx, y, s, fonte, cor, ls=0, ancora="mm"):
    if ls:
        larguras = [d.textlength(c, font=fonte) for c in s]
        total = sum(larguras) + ls * max(0, len(s) - 1)
        x = cx - total / 2
        for c, w in zip(s, larguras):
            d.text((x, y), c, font=fonte, fill=cor, anchor="lm")
            x += w + ls
    else:
        d.text((cx, y), s, font=fonte, fill=cor, anchor=ancora)

def bloco_titulo(d, linhas, topo=300, larg_max=980, alt_max=240):
    for tam in range(104, 58, -2):
        fnts = [F(BODI if it else BOD, tam) for _, it in linhas]
        largas = [d.textlength(t, font=f) for t, f in zip([l[0] for l in linhas], fnts)]
        alt = int(tam * 1.10) * len(linhas)
        if max(largas) <= larg_max and alt <= alt_max:
            break
    lh = int(tam * 1.10)
    y = topo + (alt_max - alt) / 2
    for (txt, _it), f in zip(linhas, fnts):
        d.text((W / 2, y + lh / 2), txt, font=f, fill=INK, anchor="mm")
        y += lh
    return tam, alt

def legenda_topo(d, linhas, y0=570, larg_max=980):
    for tam in range(46, 31, -2):
        f = F(MAN, tam)
        if max(d.textlength(s, font=f) for s in linhas) <= larg_max:
            break
    lh = int(tam * 1.34)
    y = y0
    for s in linhas:
        d.text((W / 2, y + lh / 2), s, font=f, fill=INK_SUAVE, anchor="mm")
        y += lh
    return tam, y

# zona segura de Reels/TikTok: topo 240 px, base 1500 px
SEG_TOPO, SEG_BASE = 240, 1500

def rotulo_bloco(d, rotulo):
    escreve(d, W / 2, 254, rotulo, F(MAN, 31), VINHO, ls=6)

# ---------------- conteúdo ----------------
CENAS = [
    dict(tipo="foto", rotulo="VIRADA DE ANO · 2027", foto="gpc-oxl-branco-002_capa.jpg",
         titulo=[("O branco da virada", 0), ("tem raízes de terreiro.", 1)],
         legenda=["Você sabia que, para muita gente,", "o branco do Réveillon também se conecta", "às tradições afro-brasileiras?"]),
    dict(tipo="foto", rotulo="OXALÁ", foto="glx-oxl-001_capa.jpg",
         titulo=[("Respeito à tradição", 0), ("de cada casa.", 1)],
         legenda=["Em muitas casas, a cor se relaciona a Oxalá.", "E cada fundamento merece respeito."]),
    dict(tipo="foto", rotulo="SOB MEDIDA", foto="glx-oxl-001_foto-2.jpg",
         titulo=[("Guia ou brajá sob medida", 0), ("para a sua casa.", 1)],
         legenda=["Na Contas de Ijexá, você conversa sobre", "uma guia ou um brajá sob medida,", "conforme as orientações da sua casa."]),
    dict(tipo="foto", rotulo="COMBINADO ANTES", foto="braja_2.jpg",
         titulo=[("Valor e prazo", 0), ("aprovados antes.", 1)],
         legenda=["Combinamos cores, materiais e medida.", "Você aprova valor e prazo antes."]),
]

_ult = BLOCO[-1]
_dur_ult = max(0.001, _ult["fim"] - _ult["inicio"])
CTA_A = ((TL.get("cta_em") or (_ult["inicio"] + 0.56 * _dur_ult)) - _ult["inicio"]) / _dur_ult

def cola_foto(img, nome, p):
    peca = foto_preparada(nome)
    h = peca.height
    top = SEG_BASE - h
    dy = int(5 * math.sin(math.pi * p))
    x = (W - peca.width) // 2
    img.paste(peca, (x, top + dy), _mascaras[nome])
    return x, top + dy, peca.width, h

def detalhe_macro(img, nome, x, y, lado=250):
    peca = foto_preparada(nome)
    # recorte do terço inferior: pingentes, fios e contas de acabamento
    y0 = int(peca.height * 0.66)
    faixa = peca.crop((0, y0, peca.width, peca.height))
    # quadrado, preservando a largura da peça e cortando o excesso de altura
    lado_src = max(faixa.width, int(faixa.height * 0.80))
    cx = faixa.width // 2
    cy = faixa.height // 2
    x0 = max(0, cx - lado_src // 2); y0b = max(0, cy - lado_src // 2)
    q = faixa.crop((x0, y0b, min(faixa.width, x0 + lado_src), min(faixa.height, y0b + lado_src)))
    q = q.resize((lado, lado), Image.LANCZOS)
    # janela de detalhe: fundo branco, fio fino, sem cartão escuro
    moldura = Image.new("RGB", (lado + 16, lado + 16), (255, 255, 255))
    moldura.paste(q, (8, 8))
    d = ImageDraw.Draw(moldura)
    d.rectangle([0, 0, lado + 15, lado + 15], outline=(203, 176, 128), width=2)
    sombra = Image.new("RGBA", (lado + 36, lado + 36), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle([14, 18, 14 + lado + 16, 18 + lado + 16], fill=(40, 28, 20, 45))
    sombra = sombra.filter(ImageFilter.GaussianBlur(12))
    img.paste(sombra, (x - 10, y - 8), sombra)
    img.paste(moldura, (x, y))
    dd = ImageDraw.Draw(img, "RGBA")
    dd.text((x + 4, y - 28), "DETALHE", font=F(MAN, 24), fill=VINHO)
    return lado

def quadro_foto(idx, t, p):
    img = FUNDO.copy()
    c = CENAS[idx]
    x, y, pw, ph = cola_foto(img, c["foto"], p)
    img.paste(VEU_TOPO, (0, 0), VEU_TOPO)
    d = ImageDraw.Draw(img, "RGBA")
    rotulo_bloco(d, c["rotulo"])
    bloco_titulo(d, c["titulo"], topo=292, larg_max=980, alt_max=238)
    d.line([W / 2 - 46, 548, W / 2 + 46, 548], fill=HAIR, width=2)
    legenda_topo(d, c["legenda"], y0=568, larg_max=980)
    # detalhe macro só quando a peça é estreita e sobra margem limpa
    if pw <= 520 and x >= 300:
        detalhe_macro(img, c["foto"], 20, 840, 280)
    return img

def quadro_aviso(alpha):
    img = FUNDO.copy()
    d = ImageDraw.Draw(img, "RGBA")
    rotulo_bloco(d, "SOB ENCOMENDA")
    linhas = ["Enviada sem cruzamento,", "lavagem ritual", "ou consagração."]
    for tam in range(74, 45, -2):
        f = F(BOD, tam)
        if max(d.textlength(s, font=f) for s in linhas) <= 820:
            break
    lh = int(tam * 1.18)
    y = 330
    for s in linhas:
        d.text((W / 2, y + lh / 2), s, font=f, fill=INK, anchor="mm")
        y += lh
    # foto grande e inteira embaixo, sem texto por cima
    peca = foto_preparada("gpc-oxl-branco-002_capa.jpg")
    e = min(860 / peca.width, 900 / peca.height)
    q = peca.resize((int(peca.width * e), int(peca.height * e)), Image.LANCZOS)
    img.paste(q, ((W - q.width) // 2, SEG_BASE - q.height), mascara_suave(q.width, q.height))
    return img

def quadro_cta(p):
    img = FUNDO.copy()
    d = ImageDraw.Draw(img, "RGBA")
    # selo oficial sem quadrado escuro: o PNG já tem fundo branco
    logo = Image.open(os.path.join(MARCA, "logo.png")).convert("RGB").resize((280, 280), Image.LANCZOS)
    img.paste(logo, ((W - 280) // 2, 250))
    d = ImageDraw.Draw(img, "RGBA")
    # o 7 do Bodoni lê como 1 em tela pequena; o ano entra em Manrope nítido
    f1, f2 = F(BOD, 90), F(MAN, 100)
    s1, s2 = "Encomende para ", "2027"
    w1, w2 = d.textlength(s1, font=f1), d.textlength(s2, font=f2)
    xx = (W - (w1 + 18 + w2)) / 2
    d.text((xx, 640), s1, font=f1, fill=INK, anchor="ls")
    d.text((xx + w1 + 18, 640), s2, font=f2, fill=VINHO, anchor="ls")
    escreve(d, W / 2, 730, "Chame no WhatsApp", F(BODI, 56), VINHO)

    txt = "(46) 92000-2084"
    f = F(MAN, 56)
    lw = d.textlength(txt, font=f)
    d.rounded_rectangle([W / 2 - lw / 2 - 56, 814, W / 2 + lw / 2 + 56, 944],
                        radius=65, fill=(110, 27, 34))
    d.text((W / 2, 879), txt, font=f, fill=(250, 246, 238), anchor="mm")
    escreve(d, W / 2, 994, "Link na bio ou salve o número", F(MAN, 34), INK_SUAVE)
    escreve(d, W / 2, 1052, "contasdeijexa.com.br", F(MAN, 36), (78, 52, 24), ls=2)

    d.line([W / 2 - 110, 1118, W / 2 + 110, 1118], fill=HAIR, width=2)
    escreve(d, W / 2, 1174, "Enviada sem cruzamento, lavagem ritual", F(MAN, 38), INK)
    escreve(d, W / 2, 1228, "ou consagração.", F(MAN, 38), INK)
    escreve(d, W / 2, 1334, "GUIA E BRAJÁ SOB MEDIDA", F(MAN, 29), VINHO, ls=5)
    return img

def quadro(t):
    idx = len(BLOCO) - 1
    for k, b in enumerate(BLOCO):
        if t < b["fim"]:
            idx = k
            break
    b = BLOCO[idx]
    dur = max(0.001, b["fim"] - b["inicio"])
    p = min(1.0, max(0.0, (t - b["inicio"]) / dur))
    if idx < 4:
        img = quadro_foto(idx, t, p)
    else:
        if p < CTA_A:
            img = quadro_aviso(p)
        else:
            img = quadro_cta((p - CTA_A) / (1 - CTA_A))
    return img

if __name__ == "__main__":
    import sys
    ini = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    fim = int(sys.argv[2]) if len(sys.argv) > 2 else N
    for i in range(ini, fim):
        quadro(i / FPS).save(f"{QD}/f-{i:05d}.jpg", quality=93)
        if i % 120 == 0:
            print("quadro", i, "/", N, flush=True)
    print("ok", ini, fim)
