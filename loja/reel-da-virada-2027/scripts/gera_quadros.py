# -*- coding: utf-8 -*-
"""Reel 1 · Virada e Início de 2027 · Contas de Ijexá
Gera os 930 quadros (31 s, 30 fps, 1080x1920) localmente com PIL.
Cronograma: 0–12 abertura (GPC), 12–18.5 GLX, 18.5–26.5 Brajá, 26.5–31 encerramento.
Regras: só fotos reais do item certo; guia inteira nunca cortada na base;
fala em legenda queimada; sem preço/prazo; sem promessa espiritual.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, os

W, H = 1080, 1920
FPS = 30
ABERTURA = 12.0
TOTAL = 31.0
N = int(TOTAL * FPS)
FOTOS = "assets/fotos"
QD = "quadros"
os.makedirs(QD, exist_ok=True)

BOD = "assets/marca/BodoniModa.ttf"
BODI = "assets/marca/BodoniModa-Italic.ttf"
MAN = "assets/marca/manrope.ttf"
def F(path, size):
    return ImageFont.truetype(path, size)

CREME = (247, 238, 224)
OURO = (215, 185, 112)
OURO_C = (240, 215, 155)
VINHO = (110, 27, 34)
TEXTO = (248, 239, 226)

# ---------------- fundos pré-computados ----------------
def grad(c_top, c_bot, cx=0.5, cy=0.28, raio=1.05):
    im = Image.new("RGB", (W, H))
    px = im.load()
    X, Y, R = cx*W, cy*H, raio*math.hypot(W, H)
    for j in range(H):
        dj = (j-Y)*(j-Y)
        for i in range(W):
            d = math.sqrt((i-X)*(i-X)+dj)/R
            d = min(1.0, d)
            px[i, j] = tuple(int(c_top[k]*(1-d)+c_bot[k]*d) for k in range(3))
    return im

FUNDO_VINHO = grad((44, 26, 32), (13, 8, 9))
FUNDO_VINHO.save("/tmp/reel-fundo-vinho.png")
FUNDO_CLARO = grad((253, 247, 236), (233, 220, 198), cx=0.34, cy=0.22)
FUNDO_CLARO.save("/tmp/reel-fundo-claro.png")

def bbox_peca(im, pad=0.04):
    """recorta a caixa da peça (fundo = mediana das bordas laterais) com folga"""
    import numpy as np
    a = np.asarray(im).astype(np.float32)
    H, W, _ = a.shape
    bg = np.median(np.concatenate([a[:, :12].reshape(-1,3), a[:, -12:].reshape(-1,3)]), axis=0)
    dist = np.abs(a-bg).sum(2)
    mask = dist > 100
    cols = mask.sum(0); rows = mask.sum(1)
    nz = np.where(rows > max(3, W*0.03))[0]; nzc = np.where(cols > max(3, H*0.03))[0]
    if len(nz) < 10 or len(nzc) < 10:
        return im
    y0, y1 = max(0, int(nz.min()-pad*H)), min(H, int(nz.max()+pad*H)+1)
    x0, x1 = max(0, int(nzc.min()-pad*W)), min(W, int(nzc.max()+pad*W)+1)
    return im.crop((x0, y0, x1, y1))

def foto_contain(nome, max_w, max_h, moldura=False):
    im = Image.open(os.path.join(FOTOS, nome)).convert("RGB")
    im = bbox_peca(im)
    s = min(max_w/im.width, max_h/im.height)
    im = im.resize((int(im.width*s), int(im.height*s)), Image.LANCZOS)
    if moldura:
        card = Image.new("RGB", (im.width+48, im.height+48), (251, 247, 239))
        card.paste(im, (24, 24))
        d = ImageDraw.Draw(card)
        d.rectangle([8, 8, card.width-9, card.height-9], outline=(215, 185, 112), width=2)
        return card
    return im

def paste_center(base, im, cx, cy, alpha=1.0):
    if alpha < 1:
        im = im.copy()
        enb = Image.new("L", im.size, int(255*alpha))
        base.paste(im, (int(cx-im.width/2), int(cy-im.height/2)), enb)
    else:
        base.paste(im, (int(cx-im.width/2), int(cy-im.height/2)))
    return base

def texto(draw, cx, y, s, font, fill, ls=0, ancora="mm"):
    if ls:
        widths = [draw.textlength(ch, font=font) for ch in s]
        total = sum(widths)+ls*(len(s)-1)
        x = cx-total/2
        for ch, w in zip(s, widths):
            draw.text((x, y), ch, font=font, fill=fill, anchor="lm")
            x += w+ls
    else:
        draw.text((cx, y), s, font=font, fill=fill, anchor=ancora)

def legenda_multi(draw, linhas, y_top, tam=46):
    f = F(MAN, tam)
    lh = int(tam*1.24)
    # medir maior linha para a caixa
    ws = [draw.textlength(s, font=f) for s in linhas]
    bw = max(ws)+72
    bh = lh*len(linhas)+56
    x0 = (W-bw)/2
    caixa = Image.new("RGBA", (int(bw), int(bh)), (14, 8, 9, 232))
    m = ImageDraw.Draw(caixa)
    m.rounded_rectangle([0, 0, bw-1, bh-1], radius=16, outline=(215, 185, 112, 150), width=2)
    for i, s in enumerate(linhas):
        m.text((bw/2, 28+lh*i+lh/2), s, font=f, fill=(253, 244, 230), anchor="mm")
    return caixa, x0, y_top

# ---------------- blocos de legenda (fala exata do roteiro) ----------------
LEG = [
    (0.6, 4.0, ["Você sabia que o branco", "do Réveillon tem raízes", "nas tradições afro-brasileiras?"]),
    (4.4, 10.0, ["Em muitas casas, a cor", "se relaciona a Oxalá. E cada", "fundamento merece respeito."]),
    (10.4, 17.0, ["Na Contas de Ijexá, você", "conversa sobre uma guia ou", "brajá sob medida, conforme as", "orientações da sua casa."]),
    (17.4, 23.0, ["Combinamos cores, materiais", "e medida. Você aprova valor", "e prazo antes da produção."]),
    (23.4, 26.2, ["A peça é enviada sem", "cruzamento, lavagem ritual", "ou consagração."]),
]
TELA = {  # frases de tela por faixa de tempo (aparecem junto)
    (4.4, 10.0): ("Oxalá • respeito à tradição de cada casa", MAN, 34, OURO_C, 0),
    (10.4, 17.0): ("Sob medida, conforme a orientação da sua casa", MAN, 34, OURO_C, 0),
    (17.4, 23.0): ("Valor e prazo aprovados antes de produzir", MAN, 40, OURO_C, 0),
    (23.4, 30.4): ("Enviada sem cruzamento, lavagem ritual ou consagração", MAN, 32, (247, 238, 224), 0),
}

def legenda_ativa(t):
    for a, b, linhas in LEG:
        if a <= t < b:
            # fade rápido de entrada/saída (0.18 s)
            fade = min(1.0, (t-a)/0.18, (b-t)/0.18)
            return linhas, max(0.0, min(1.0, fade))
    return None, 0

def tela_ativa(t):
    for (a, b), v in TELA.items():
        if a <= t < b:
            return v, min(1.0, (t-a)/0.3)
    return None, 0

# ---------------- foto com movimento por cena ----------------
def foto_cena(t):
    """retorna (imagem colada em base, fase) para o tempo t"""
    return None

def quadro(t):
    img = None
    if t < ABERTURA:
        img = FUNDO_VINHO.copy()
        d = ImageDraw.Draw(img, "RGBA")
        # --- GPC em 3 fotos: crossfade 0-4-8-12 ---
        seq = ["gpc-oxl-branco-002_capa.jpg", "gpc-oxl-branco-002_foto-2.jpg", "gpc-oxl-branco-002_foto-3.jpg"]
        # posições: capa inteira grande; depois dois detalhes com folga
        # A: capa 0-4, B: foto-2 4-8, C: foto-3 8-12, crossfade 0.5s
        trocas = [(0.0, seq[0]), (4.0, seq[1]), (8.0, seq[2])]
        atual = seq[0]; anterior = None; alpha_n = 1.0
        for i, (ts, nome) in enumerate(trocas):
            if t >= ts:
                atual = nome
                anterior = trocas[i-1][1] if i > 0 else None
                dt = t-ts
                alpha_n = min(1.0, dt/0.5) if i > 0 else 1.0
        if anterior and alpha_n < 1:
            im_a = foto_contain(anterior, 720, 900)
            paste_center(img, im_a, W/2, 950)
        im_n = foto_contain(atual, 720, 900)
        # deriva leve
        k = min(1.0, (t % 4)/4)
        dy = int(10*math.sin(math.pi*k))
        paste_center(img, im_n, W/2+int(8*math.sin(t*0.7)), 950+dy)
        # texto de topo
        texto(d, W/2, 340, "O branco na virada", F(BOD, 88), TEXTO, ls=2)
        texto(d, W/2, 434, "também carrega histórias de terreiro.", F(BODI, 46), OURO_C)
        # detalhe: brilho no topo
    elif t < 18.5:
        img = FUNDO_CLARO.copy()
        d = ImageDraw.Draw(img, "RGBA")
        # GLX inteira: capa (12-15.2) -> foto-2 (15.2-18.5) crossfade
        nome = "glx-oxl-001_capa.jpg" if t < 15.2 else "glx-oxl-001_foto-2.jpg"
        alpha = 1.0 if t < 15.2 else min(1.0, (t-15.2)/0.5)
        if alpha < 1:
            paste_center(img, foto_contain("glx-oxl-001_capa.jpg", 780, 1060), W/2, 980)
        im = foto_contain(nome, 780, 1060)
        paste_center(img, im, W/2+int(6*math.sin(t*0.8)), 980)
        texto(d, W/2, 300, "Peça inteira, do ombro", F(BOD, 76), (51, 25, 27))
        texto(d, W/2, 388, "à base. Sem cortes.", F(BOD, 76), (51, 25, 27))
    elif t < 26.5:
        img = FUNDO_VINHO.copy()
        d = ImageDraw.Draw(img, "RGBA")
        # brajá premium: 18.5-22.5 braja_1 (inteira); 22.5-26.5 braja_2 (inteira)
        # braja_4/5/6/8/9 descartadas: corte na borda ou fundo escuro não verificável
        tramo = 0 if t < 22.5 else 1
        nomes = ["braja_1.jpg", "braja_2.jpg"]
        trocas = [18.5, 22.5]
        nome = nomes[tramo]
        prev = nomes[tramo-1] if tramo > 0 else None
        alpha = min(1.0, (t-trocas[tramo])/0.5) if tramo > 0 else 1.0
        if prev and alpha < 1:
            paste_center(img, foto_contain(prev, 760, 1000), W/2, 950)
        im = foto_contain(nome, 760, 1000)
        paste_center(img, im, W/2+int(7*math.sin(t*0.75)), 950)
        texto(d, W/2, 320, "Feita sob medida,", F(BOD, 80), TEXTO)
        texto(d, W/2, 408, "fio por fio.", F(BODI, 64), OURO_C)
    else:
        img = FUNDO_VINHO.copy()
        d = ImageDraw.Draw(img, "RGBA")
        # encerramento: logo escura em disco + CTA
        logo = Image.open("assets/marca/logo-escura.png").convert("RGBA").resize((300, 300), Image.LANCZOS)
        anel = ImageDraw.Draw(img)
        cx, cy, r = W/2, 640, 170+10*math.sin((t-26.5)*2)
        anel.ellipse([cx-r, cy-r, cx+r, cy+r], outline=OURO, width=3)
        img.paste(logo, (int(cx-150), int(cy-150)), logo)
        texto(d, W/2, 980, "Encomende para 2027", F(BOD, 92), TEXTO)
        texto(d, W/2, 1080, "Chame no WhatsApp", F(BOD, 92), OURO_C)
        # pílula
        f = F(MAN, 34)
        s = "(46) 92000-2084   •   contasdeijexa.com.br"
        wl = d.textlength(s, font=f)
        d.rounded_rectangle([W/2-wl/2-40, 1180, W/2+wl/2+40, 1268], radius=44, fill=(93, 22, 28), outline=OURO_C, width=2)
        d.text((W/2, 1224), s, font=f, fill=(255, 244, 226), anchor="mm")
        texto(d, W/2, 1330, "Contas de Ijexá", F(MAN, 30), (247, 238, 224), ls=6)
    # ---------------- frases de tela ----------------
    tv, ta = tela_ativa(t)
    if tv and t < 26.5:
        d = ImageDraw.Draw(img, "RGBA")
        fnt = F(tv[1], tv[2])
        cor = tuple(list(tv[3])+[int(255*ta)])
        texto(d, W/2, 1560, tv[0], fnt, cor)
        # filete
        d.line([W/2-260*ta, 1600, W/2+260*ta, 1600], fill=tuple(list(OURO)+[int(120*ta)]), width=1)
    # ---------------- legenda queimada (fala) ----------------
    lv, lf = legenda_ativa(t)
    if lv and lf > 0.03:
        caixa, x0, y0 = legenda_multi(ImageDraw.Draw(img), lv, 1640)
        if lf < 1:
            caixa.putalpha(caixa.split()[3].point(lambda v: int(v*lf)))
        img.paste(caixa, (int(x0), y0), caixa)
    # vinheta
    vin = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(vin)
    dv.ellipse([-W*0.35, -H*0.18, W*1.35, H*1.18], fill=255)
    vin = vin.filter(ImageFilter.GaussianBlur(180))
    escuro = Image.new("RGB", (W, H), (6, 3, 4))
    img = Image.composite(img, escuro, vin.point(lambda v: 200+v*55//255))
    return img

if __name__ == "__main__":
    import sys
    ini = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    fim = int(sys.argv[2]) if len(sys.argv) > 2 else N
    for i in range(ini, fim):
        t = i/FPS
        im = quadro(t)
        im.save(f"{QD}/f-{i:05d}.jpg", quality=92)
        if i % 120 == 0:
            print("quadro", i, "/", N)
    print("ok", ini, fim)
