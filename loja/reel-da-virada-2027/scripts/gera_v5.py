# -*- coding: utf-8 -*-
"""Reel 1 · Virada e Início de 2027 · Contas de Ijexá  (v5 — foto grande, fundo branco)

Pedido do cliente (aplicado): foto do produto ocupando o máximo da tela, fundo
branco, SEM card/molda (nem vinho, nem areia), e texto por cima da foto quando
isso não esconder detalhes.

Como resolve:
- prancha branca (#FFFFFF) de ponta a ponta, sem retângulo em volta da foto;
- foto em sangria: altura 1268 px (66% da altura do quadro) e 94% da largura
  nos arquivos 0,8 (antes: card de 860×730, peça ~30% da área);
- bordas da foto dissolvidas em branco (sem moldura, sem sombra, sem fio);
- texto sobre a foto com véu branco em degradê só no topo e no rodapé, para o
  miolo da peça (contas, fios, pingentes) ficar 100% limpo.

Regras mantidas: foto oficial do item certo, peça inteira (sem corte), sem
preço, sem promessa espiritual, aviso de envio literal, zona segura de Reels.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, math, os
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

W, H = 1080, 1920
FPS = 30
FOTOS = "assets/fotos"
MARCA = "assets/marca"
QD = os.environ.get("QD", "quadros_v5")
os.makedirs(QD, exist_ok=True)

TL = json.load(open("assets/audio/timeline.json"))
BLOCO = TL["blocos"]
TOTAL = TL["total"]
N = int(round(TOTAL * FPS))

# ---------------- paleta ----------------
INK = (30, 25, 22)
INK_SUAVE = (72, 62, 54)
VINHO = (110, 27, 34)
BRONZE = (128, 96, 54)
HAIR = (206, 184, 146)
BRANCO = (255, 255, 255)
CREME = (253, 251, 247)

_fc = {}
def F(arq, tam):
    k = (arq, tam)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(MARCA, arq), tam)
    return _fc[k]

BOD, BODI, MAN = "BodoniModa.ttf", "BodoniModa-Italic.ttf", "manrope.ttf"

# ---------------- fundo: branco puro com brilho mínimo ----------------
def faz_fundo():
    y = np.linspace(0, 1, H)[:, None]
    a = np.array((255, 255, 255), float)[None, :]
    b = np.array(CREME, float)[None, :]
    grad = a * (1 - y) + b * y
    return Image.fromarray(np.repeat(grad[:, None, :], W, axis=1).astype(np.uint8), "RGB")

FUNDO = faz_fundo()

def faz_grao():
    g = Image.open(os.path.join(MARCA, "grao.png")).convert("L")
    lad = Image.new("L", (W, H))
    for j in range(0, H, g.height):
        for i in range(0, W, g.width):
            lad.paste(g, (i, j))
    return lad.point(lambda v: int((v - 110) * 0.05 + 3))

GRAO = faz_grao()
CAMADA_GRAO = Image.new("RGB", (W, H), (28, 20, 14))

# ---------------- geometria da foto ----------------
FOTO_TOP, FOTO_BOT = 232, 1500          # prancha da foto (zona segura respeitada)
FOTO_H = FOTO_BOT - FOTO_TOP            # 1268 px

def borda_suave(w, h, raio=44):
    """máscara que dissolve a borda da foto no branco (sem moldura)"""
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rectangle([raio, raio, w - raio - 1, h - raio - 1], fill=255)
    return m.filter(ImageFilter.GaussianBlur(raio * 0.55))

def prancha_foto(nome):
    im = Image.open(os.path.join(FOTOS, nome)).convert("RGB")
    # altura define o tamanho: a foto inteira, sem recorte da peça
    e = FOTO_H / im.height
    pw, ph = max(1, int(im.width * e)), FOTO_H
    if pw > W:
        e = W / im.width
        pw, ph = W, max(1, int(im.height * e))
    foto = im.resize((pw, ph), Image.LANCZOS)
    arr = np.asarray(foto).astype(np.float32)
    lado = np.median(np.concatenate([arr[:, :10].reshape(-1, 3), arr[:, -10:].reshape(-1, 3)]), axis=0)
    fundo_branco = float(lado.mean()) > 238
    # branco puro da foto = branco da página: fio de 16 px basta para não
    # aparecer retângulo e preserva 100% das contas brancas (nada é "apagado")
    m = np.asarray(borda_suave(pw, ph, raio=16 if fundo_branco else 38)).astype(np.float32) / 255.0
    mask = Image.fromarray((m * 255).astype(np.uint8), "L")
    return foto, mask, pw, ph

_P = {}
def prancha(nome):
    if nome not in _P:
        _P[nome] = prancha_foto(nome)
    return _P[nome]

def cola_foto(base, nome, p):
    foto, mask, pw, ph = prancha(nome)
    # deriva vertical mínima (10 px) para o movimento lento
    dy = int(10 * (0.5 - p))
    x = (W - pw) // 2
    y = FOTO_TOP - 5 + dy
    base.paste(foto, (x, y), mask)
    return x, y, pw, ph

# ---------------- véus brancos para o texto sobre a foto ----------------
def veu_topo(altura=660):
    a = np.zeros((H, W), np.float32)
    ys = np.arange(altura)
    # véu só na faixa do texto: forte acima do título, cai rápido depois dele
    rampa = 0.95 * np.clip(1 - (ys - 210) / 450, 0, 1) ** 0.9
    rampa[ys < 210] = 0.95
    a[:altura, :] = rampa[:, None]
    return a

def veu_base(y0=1300, y1=1505):
    a = np.zeros((H, W), np.float32)
    ys = np.arange(y0, y1)
    rampa = np.clip((ys - y0) / 160.0, 0, 1) ** 1.2 * 0.94
    a[y0:y1, :] = rampa[:, None]
    return a

VEU_TOPO = veu_topo()
VEU_BASE = veu_base()
BRANCO_ARR = np.array(BRANCO, np.float32)

def aplica_veu(img, campo):
    arr = np.asarray(img).astype(np.float32)
    arr = arr * (1 - campo[..., None]) + BRANCO_ARR[None, None, :] * campo[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")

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

def bloco_titulo(d, linhas, topo, alt_max=200, larg_max=980):
    for tam in range(88, 59, -2):
        fnts = [F(BODI if it else BOD, tam) for _, it in linhas]
        largas = [d.textlength(t, font=f) for t, f in zip([l[0] for l in linhas], fnts)]
        alt = int(tam * 1.12) * len(linhas)
        if max(largas) <= larg_max and alt <= alt_max:
            break
    lh = int(tam * 1.12)
    y = topo + (alt_max - alt) / 2
    for (txt, _it), f in zip(linhas, fnts):
        d.text((W / 2, y + lh / 2), txt, font=f, fill=INK, anchor="mm")
        y += lh
    return tam

def legenda(d, linhas, y0, larg_max=960):
    for tam in range(48, 33, -2):
        f = F(MAN, tam)
        if max(d.textlength(s, font=f) for s in linhas) <= larg_max:
            break
    lh = int(tam * 1.30)
    y = y0
    for s in linhas:
        d.text((W / 2, y + lh / 2), s, font=f, fill=INK_SUAVE, anchor="mm")
        y += lh
    return tam, y

def rotulo(d, txt):
    escreve(d, W / 2, 268, txt, F(MAN, 34), VINHO, ls=6)

# ---------------- conteúdo ----------------
CENAS = [
    dict(rotulo="VIRADA DE ANO · 2027", foto="gpc-oxl-branco-002_capa.jpg",
         titulo=[("O branco da virada", 0), ("tem raízes de terreiro.", 1)],
         legenda=["O branco do Réveillon tem raízes", "nas tradições afro-brasileiras."]),
    dict(rotulo="OXALÁ", foto="glx-oxl-001_capa.jpg",
         titulo=[("Respeito à tradição", 0), ("de cada casa.", 1)],
         legenda=["Em muitas casas, a cor remete a Oxalá.", "E cada fundamento merece respeito."]),
    dict(rotulo="SOB MEDIDA", foto="glx-oxl-001_foto-2.jpg",
         titulo=[("Guia ou brajá", 0), ("sob medida.", 1)],
         legenda=["Na Contas de Ijexá, você conversa", "sobre uma guia ou brajá sob medida."]),
    dict(rotulo="COMBINADO ANTES", foto="braja_4.jpg",
         titulo=[("Valor e prazo", 0), ("aprovados antes.", 1)],
         legenda=["Combinamos cores, materiais e medida.", "Você aprova valor e prazo antes."]),
]

_ult = BLOCO[-1]
_dur_ult = max(0.001, _ult["fim"] - _ult["inicio"])
CTA_A = ((TL.get("cta_em") or (_ult["inicio"] + 0.56 * _dur_ult)) - _ult["inicio"]) / _dur_ult

def quadro_foto(idx, t, p):
    img = FUNDO.copy()
    c = CENAS[idx]
    cola_foto(img, c["foto"], p)
    img = aplica_veu(img, VEU_TOPO)
    img = aplica_veu(img, VEU_BASE)
    d = ImageDraw.Draw(img, "RGBA")
    rotulo(d, c["rotulo"])
    bloco_titulo(d, c["titulo"], 318, alt_max=196, larg_max=980)
    d.line([W / 2 - 52, 1350, W / 2 + 52, 1350], fill=HAIR, width=2)
    legenda(d, c["legenda"], 1372, larg_max=960)
    return img

def quadro_aviso(p):
    img = FUNDO.copy()
    d = ImageDraw.Draw(img, "RGBA")
    rotulo(d, "SOB ENCOMENDA")
    linhas = ["Enviada sem cruzamento,", "lavagem ritual", "ou consagração."]
    for tam in range(80, 45, -2):
        f = F(BOD, tam)
        if max(d.textlength(s, font=f) for s in linhas) <= 880:
            break
    lh = int(tam * 1.18)
    y = 800 - lh * len(linhas) / 2
    for s in linhas:
        d.text((W / 2, y + lh / 2), s, font=f, fill=INK, anchor="mm")
        y += lh
    d.line([W / 2 - 70, y + 62, W / 2 + 70, y + 62], fill=HAIR, width=2)
    escreve(d, W / 2, y + 150, "peça feita à mão, conforme a sua casa", F(BODI, 46), INK_SUAVE)
    return img

def quadro_cta(p):
    img = FUNDO.copy()
    d = ImageDraw.Draw(img, "RGBA")

    logo = Image.open(os.path.join(MARCA, "logo.png")).convert("L").resize((320, 320), Image.LANCZOS)
    g = np.asarray(logo).astype(np.float32) / 255.0
    tinta = np.clip((1.0 - g - 0.03) / 0.50, 0, 1) ** 0.75
    arr = np.array((255, 255, 255), np.float32)[None, None, :] * (1 - tinta[..., None]) \
        + np.array(INK, np.float32) * tinta[..., None]
    rgb = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    r = 150
    mask = Image.new("L", (320, 320), 0)
    ImageDraw.Draw(mask).ellipse([160 - r, 160 - r, 160 + r, 160 + r], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    selo = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
    selo.paste(rgb, (0, 0), mask)
    img.paste(selo, (int(W / 2 - 160), 300), selo)

    d = ImageDraw.Draw(img, "RGBA")
    escreve(d, W / 2, 742, "Encomende para 2027", F(BOD, 80), INK)
    escreve(d, W / 2, 838, "Chame no WhatsApp", F(BODI, 68), VINHO)

    txt = "(46) 92000-2084"
    f = F(MAN, 52)
    lw = d.textlength(txt, font=f)
    d.rounded_rectangle([W / 2 - lw / 2 - 58, 906, W / 2 + lw / 2 + 58, 1014],
                        radius=54, fill=(110, 27, 34))
    d.text((W / 2, 960), txt, font=f, fill=(250, 246, 238), anchor="mm")

    escreve(d, W / 2, 1064, "Link na bio ou salve o número", F(MAN, 36), INK_SUAVE)
    escreve(d, W / 2, 1128, "contasdeijexa.com.br", F(MAN, 38), (86, 60, 28), ls=2)

    d.line([W / 2 - 150, 1192, W / 2 + 150, 1192], fill=HAIR, width=2)
    escreve(d, W / 2, 1250, "Enviada sem cruzamento, lavagem ritual", F(MAN, 38), INK)
    escreve(d, W / 2, 1306, "ou consagração.", F(MAN, 38), INK)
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
        img = quadro_aviso(p) if p < CTA_A else quadro_cta((p - CTA_A) / (1 - CTA_A))
    img.paste(CAMADA_GRAO, (0, 0), GRAO)
    return img

if __name__ == "__main__":
    import sys
    ini = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    fim = int(sys.argv[2]) if len(sys.argv) > 2 else N
    for i in range(ini, fim):
        quadro(i / FPS).save(f"{QD}/f-{i:05d}.jpg", quality=93)
        if i % 120 == 0:
            print("quadro", i, "/", N, flush=True)
    print("ok", ini, fim, N)
