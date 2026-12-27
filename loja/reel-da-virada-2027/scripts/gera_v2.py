# -*- coding: utf-8 -*-
"""Reel 1 · Virada e Início de 2027 · Contas de Ijexá  (versão 2 — fundo claro)
Fundo creme (branco de Oxalá), tipografia escura de alto contraste, foto grande
em cartão com sombra suave, legenda queimada e cronograma lido de
assets/audio/timeline.json (o vídeo acompanha a narração real).

Regras mantidas: foto oficial do item certo, guia inteira (do ombro à base),
sem preço, sem prazo, sem promessa espiritual, aviso de envio na íntegra.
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
QD = "quadros"
os.makedirs(QD, exist_ok=True)

TL = json.load(open("assets/audio/timeline.json"))
BLOCO = TL["blocos"]
TOTAL = TL["total"]
N = int(round(TOTAL * FPS))

# ---------------- paleta ----------------
INK = (38, 20, 18)          # quase preto quente
INK_SUAVE = (74, 52, 46)
VINHO = (110, 27, 34)
BRONZE = (140, 106, 62)
HAIR = (203, 176, 128)
CREME_TOPO = (254, 251, 245)
CREME_BASE = (241, 231, 216)

_fc = {}
def F(arq, tam):
    k = (arq, tam)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(MARCA, arq), tam)
    return _fc[k]

BOD, BODI, MAN = "BodoniModa.ttf", "BodoniModa-Italic.ttf", "manrope.ttf"

# ---------------- fundo ----------------
def faz_fundo():
    y = np.linspace(0, 1, H)[:, None]
    a = np.array(CREME_TOPO, float)[None, :]
    b = np.array(CREME_BASE, float)[None, :]
    grad = a * (1 - y) + b * y
    campo = np.repeat(grad[:, None, :], W, axis=1)
    # brilho quente atrás do cartão
    xx, yy = np.meshgrid(np.arange(W), np.arange(H))
    d = np.sqrt(((xx - W * 0.5) / (W * 0.78)) ** 2 + ((yy - H * 0.50) / (H * 0.55)) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 1.6
    campo = campo + glow[..., None] * np.array([10.0, 8.0, 4.0])
    return Image.fromarray(np.clip(campo, 0, 255).astype(np.uint8), "RGB")

FUNDO = faz_fundo()

def faz_grao():
    g = Image.open(os.path.join(MARCA, "grao.png")).convert("L")
    lad = Image.new("L", (W, H))
    for j in range(0, H, g.height):
        for i in range(0, W, g.width):
            lad.paste(g, (i, j))
    lad = lad.point(lambda v: int((v - 110) * 0.10 + 8))
    return lad

GRAO = faz_grao()
CAMADA_GRAO = Image.new("RGB", (W, H), (30, 18, 12))

# ---------------- foto: recorte da peça ----------------
def bbox_peca(im, pad=0.03):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    bg = np.median(np.concatenate([a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)]), axis=0)
    dist = np.abs(a - bg).sum(2)
    m = dist > 100
    rows, cols = m.sum(1), m.sum(0)
    nz = np.where(rows > max(3, w * 0.03))[0]
    nzc = np.where(cols > max(3, h * 0.03))[0]
    if len(nz) < 10 or len(nzc) < 10:
        return im
    y0 = max(0, int(nz.min() - pad * h)); y1 = min(h, int(nz.max() + pad * h) + 1)
    x0 = max(0, int(nzc.min() - pad * w)); x1 = min(w, int(nzc.max() + pad * w) + 1)
    return im.crop((x0, y0, x1, y1))

CARD_H = 730
CARD_W = 860          # largura única em todos os blocos: grade estável
ESCALA = 1.09          # sobra para o movimento lento
ENTRE = (247, 242, 232)   # areia do passe-partout
_cards = {}

def cartao(nome):
    """Montagem única e clara em todos os blocos (orientação do Design Critic):
    areia suave, fio fino dourado, sombra leve. Sem moldura escura e sem esticar
    contraste, para o branco de Oxalá continuar branco."""
    if nome in _cards:
        return _cards[nome]
    im = Image.open(os.path.join(FOTOS, nome)).convert("RGB")
    peca = bbox_peca(im)

    aw, ah = int(CARD_W * ESCALA), int(CARD_H * ESCALA)
    alvo_h = int(CARD_H * 0.90)
    alvo_w = int(CARD_W * 0.92)
    e = min(alvo_w / peca.width, alvo_h / peca.height)
    pedaco = peca.resize((max(1, int(peca.width * e)), max(1, int(peca.height * e))), Image.LANCZOS)

    tpl = Image.new("RGB", (CARD_W, CARD_H), ENTRE)
    veu = im.copy()
    sc = max(CARD_W / veu.width, CARD_H / veu.height)
    veu = veu.resize((int(veu.width * sc) + 1, int(veu.height * sc) + 1), Image.LANCZOS)
    veu = veu.crop(((veu.width - CARD_W) // 2, (veu.height - CARD_H) // 2,
                    (veu.width - CARD_W) // 2 + CARD_W, (veu.height - CARD_H) // 2 + CARD_H))
    veu = veu.filter(ImageFilter.GaussianBlur(52)).convert("L").convert("RGB")
    veu = Image.blend(tpl, veu, 0.13)
    tpl.paste(veu, (0, 0))
    amp = Image.new("RGB", (aw, ah), ENTRE)
    amp.paste(veu.resize((aw, ah), Image.LANCZOS), (0, 0))
    cor_fio = (198, 172, 126, 150)
    cor_sombra = (54, 38, 26)

    amp.paste(pedaco, ((aw - pedaco.width) // 2, (ah - pedaco.height) // 2))

    sh = Image.new("L", (CARD_W + 120, CARD_H + 120), 0)
    ImageDraw.Draw(sh).rounded_rectangle([60, 60, 60 + CARD_W, 60 + CARD_H], radius=8, fill=78)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    sh_img = Image.new("RGB", sh.size, cor_sombra)

    borda = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(borda).rectangle([0, 0, CARD_W - 1, CARD_H - 1], outline=cor_fio, width=2)

    _cards[nome] = (CARD_W, tpl, amp, (sh_img, sh), borda)
    return _cards[nome]

def cola_cartao(base, nome, cx, cy, p):
    CARD_W, tpl, amp, (sh_img, sh), borda = cartao(nome)
    base.paste(sh_img, (int(cx - CARD_W / 2 - 60), int(cy - CARD_H / 2 - 54)), sh)
    aw, ah = amp.size
    dx = int((aw - CARD_W) * (0.30 + 0.40 * math.sin(math.pi * p)))
    dy = int((ah - CARD_H) * (0.65 - 0.30 * p))
    q = amp.crop((dx, dy, dx + CARD_W, dy + CARD_H))
    base.paste(q, (int(cx - CARD_W / 2), int(cy - CARD_H / 2)))
    base.paste(borda, (int(cx - CARD_W / 2), int(cy - CARD_H / 2)), borda)
    return base

def cola_cartao_suave(base, nome, cx, cy, alpha):
    pass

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

def bloco_titulo(d, linhas, topo, base_y, larg_max=890, alt_max=200):
    """escolhe o corpo que cabe e desenha as linhas centralizadas (máx. 84 px, 2 linhas)"""
    for tam in range(84, 57, -2):
        fnts = [F(BODI if it else BOD, tam) for _, it in linhas]
        largas = [d.textlength(t, font=f) for t, f in zip([l[0] for l in linhas], fnts)]
        alt = int(tam * 1.13) * len(linhas)
        if max(largas) <= larg_max and alt <= alt_max:
            break
    lh = int(tam * 1.13)
    y = topo + (alt_max - alt) / 2
    for (txt, _it), f in zip(linhas, fnts):
        d.text((W / 2, y + lh / 2), txt, font=f, fill=INK, anchor="mm")
        y += lh

def legenda(d, linhas, y0, larg_max=950):
    for tam in range(46, 31, -2):
        f = F(MAN, tam)
        if max(d.textlength(s, font=f) for s in linhas) <= larg_max:
            break
    lh = int(tam * 1.32)
    y = y0
    for s in linhas:
        d.text((W / 2, y + lh / 2), s, font=f, fill=INK_SUAVE, anchor="mm")
        y += lh
    return y

# zona segura de Reels/TikTok: topo 240 px, base 1500 px, direita 140 px
SEG_TOPO, SEG_BASE, SEG_DIR = 240, 1500, 140

def rotulo_bloco(d, rotulo):
    escreve(d, W / 2, 262, rotulo, F(MAN, 33), VINHO, ls=5)

# ---------------- conteúdo por bloco ----------------
CENAS = [
    dict(tipo="foto", rotulo="VIRADA DE ANO · 2027", foto="gpc-oxl-branco-002_capa.jpg",
         titulo=[("O branco da virada", 0), ("tem raízes de terreiro.", 1)],
         legenda=["O branco do Réveillon tem raízes", "nas tradições afro-brasileiras."]),
    dict(tipo="foto", rotulo="OXALÁ", foto="glx-oxl-001_capa.jpg",
         titulo=[("Respeito à tradição", 0), ("de cada casa.", 1)],
         legenda=["Em muitas casas, a cor remete a Oxalá.", "E cada fundamento merece respeito."]),
    dict(tipo="foto", rotulo="SOB MEDIDA", foto="glx-oxl-001_foto-2.jpg",
         titulo=[("Guia ou brajá", 0), ("feita para a sua casa.", 1)],
         legenda=["Na Contas de Ijexá, você conversa", "sobre uma guia ou brajá sob medida."]),
    dict(tipo="foto", rotulo="COMBINADO ANTES", foto="braja_4.jpg",
         titulo=[("Valor e prazo", 0), ("aprovados antes.", 1)],
         legenda=["Combinamos cores, materiais e medida.", "Você aprova valor e prazo antes."]),
]
# fração do último bloco em que o cartão de CTA entra (medida no áudio real)
_ult = BLOCO[-1]
_dur_ult = max(0.001, _ult["fim"] - _ult["inicio"])
CTA_A = ((TL.get("cta_em") or (_ult["inicio"] + 0.56 * _dur_ult)) - _ult["inicio"]) / _dur_ult

def quadro_foto(idx, t, p):
    img = FUNDO.copy()
    c = CENAS[idx]
    d = ImageDraw.Draw(img, "RGBA")
    rotulo_bloco(d, c["rotulo"])
    bloco_titulo(d, c["titulo"], 300, 0, larg_max=860, alt_max=200)
    cola_cartao(img, c["foto"], W / 2, 900, p)     # cartão 535..1265, 35 px livres sob o título
    d = ImageDraw.Draw(img, "RGBA")
    y = 1315
    d.line([W / 2 - 46, y, W / 2 + 46, y], fill=HAIR, width=2)
    legenda(d, c["legenda"], y + 18, larg_max=820)  # termina em ~1451, acima da UI
    return img

def quadro_aviso(alpha):
    img = FUNDO.copy()
    d = ImageDraw.Draw(img, "RGBA")
    rotulo_bloco(d, "SOB ENCOMENDA")
    linhas = ["Enviada sem cruzamento,", "lavagem ritual", "ou consagração."]
    for tam in range(78, 45, -2):
        f = F(BOD, tam)
        if max(d.textlength(s, font=f) for s in linhas) <= 800:
            break
    lh = int(tam * 1.20)
    y = 860 - lh * len(linhas) / 2 - 40        # centro visual em ~860
    for s in linhas:
        d.text((W / 2, y + lh / 2), s, font=f, fill=INK, anchor="mm")
        y += lh
    d.line([W / 2 - 60, y + 54, W / 2 + 60, y + 54], fill=HAIR, width=2)
    escreve(d, W / 2, y + 140, "peça feita à mão, conforme a sua casa", F(BODI, 44), INK_SUAVE)
    return img

def quadro_cta(p):
    img = FUNDO.copy()
    d = ImageDraw.Draw(img, "RGBA")

    # selo: logo virado em tinta escura, para contraste real no creme
    logo = Image.open(os.path.join(MARCA, "logo.png")).convert("L").resize((300, 300), Image.LANCZOS)
    g = np.asarray(logo).astype(np.float32) / 255.0
    tinta = np.clip((1.0 - g - 0.03) / 0.50, 0, 1) ** 0.75      # quanto de tinta em cada pixel
    fundo_selo = np.array((252, 248, 240), np.float32)
    arr = fundo_selo[None, None, :] * (1 - tinta[..., None]) + np.array(INK, np.float32) * tinta[..., None]
    rgb = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    r = 140
    mask = Image.new("L", (300, 300), 0)
    ImageDraw.Draw(mask).ellipse([150 - r, 150 - r, 150 + r, 150 + r], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    selo = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
    selo.paste(rgb, (0, 0), mask)
    img.paste(selo, (int(W / 2 - 150), 330), selo)

    d = ImageDraw.Draw(img, "RGBA")
    escreve(d, W / 2, 722, "Encomende para 2027", F(BOD, 78), INK)
    escreve(d, W / 2, 812, "Chame no WhatsApp", F(BODI, 66), VINHO)

    txt = "(46) 92000-2084"
    f = F(MAN, 50)
    lw = d.textlength(txt, font=f)
    d.rounded_rectangle([W / 2 - lw / 2 - 56, 880, W / 2 + lw / 2 + 56, 982],
                        radius=51, fill=(110, 27, 34))
    d.text((W / 2, 931), txt, font=f, fill=(250, 246, 238), anchor="mm")
    escreve(d, W / 2, 1030, "Link na bio ou salve o número", F(MAN, 34), INK_SUAVE)
    escreve(d, W / 2, 1092, "contasdeijexa.com.br", F(MAN, 34), (94, 67, 34), ls=2)

    d.line([W / 2 - 130, 1152, W / 2 + 130, 1152], fill=HAIR, width=2)
    escreve(d, W / 2, 1206, "Enviada sem cruzamento, lavagem ritual", F(MAN, 37), INK)
    escreve(d, W / 2, 1258, "ou consagração", F(MAN, 37), INK)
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
    # grão de papel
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
    print("ok", ini, fim)
