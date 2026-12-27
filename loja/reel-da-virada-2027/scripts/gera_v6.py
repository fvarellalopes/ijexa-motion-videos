# -*- coding: utf-8 -*-
"""Reel 1 · Virada e Início de 2027 · Contas de Ijexá  (versão 6)
Baseada na v4 (áudio já revisado com blocos 1 e 3 regravados, -14,0 LUFS),
incluindo as fotos oficiais do Brajá Premium de Oxalá (BRA-OXA-PRM-001)
em escala grande e dominante, fundo branco puro, sem card vinho e com
detalhes milimétricos visíveis no celular.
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
QD = "quadros_v6"
os.makedirs(QD, exist_ok=True)

TL = json.load(open("assets/audio/timeline.json"))
BLOCO = TL["blocos"]
TOTAL = TL["total"]
N = int(round(TOTAL * FPS))

# ---------------- paleta ----------------
INK = (38, 20, 18)
INK_SUAVE = (66, 44, 38)
VINHO = (110, 27, 34)
HAIR = (203, 176, 128)
BRANCO = (255, 255, 255)

_fc = {}
def F(arq, tam):
    k = (arq, tam)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(MARCA, arq), tam)
    return _fc[k]

BOD, BODI, MAN = "BodoniModa.ttf", "BodoniModa-Italic.ttf", "manrope.ttf"
FUNDO = Image.new("RGB", (W, H), BRANCO)

# zona segura de Reels/TikTok: topo 240 px, base 1500 px
SEG_TOPO, SEG_BASE = 240, 1500

# ---------------- foto helpers ----------------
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

def mascara_suave(w, h, edge_x=14, edge_top=18, edge_bot=14):
    a = np.full((h, w), 255, np.uint8)
    for i in range(edge_top):
        v = int(255 * i / max(1, edge_top))
        a[i, :] = np.minimum(a[i, :], v)
    for i in range(edge_bot):
        v = int(255 * i / max(1, edge_bot))
        a[h - 1 - i, :] = np.minimum(a[h - 1 - i, :], v)
    for i in range(edge_x):
        v = int(255 * i / max(1, edge_x))
        a[:, i] = np.minimum(a[:, i], v)
        a[:, w - 1 - i] = np.minimum(a[:, w - 1 - i], v)
    return Image.fromarray(a, "L")

_fotos = {}
_mascaras = {}

def foto_preparada(nome, modo="branco", crop_box=None, alvo_w=1014, alvo_h=1280, y_align=0.5):
    chave = (nome, modo, crop_box, alvo_w, alvo_h, y_align)
    if chave in _fotos:
        return _fotos[chave], _mascaras[chave]
    im = Image.open(os.path.join(FOTOS, nome)).convert("RGB")
    if crop_box is not None:
        iw, ih = im.size
        x0, y0, x1, y1 = crop_box
        peca = im.crop((int(iw * x0), int(ih * y0), int(iw * x1), int(ih * y1)))
    elif modo == "branco":
        peca = bbox_peca(im)
    else:
        peca = im

    # realce discreto: preserva o branco real de Oxalá e nitidez milimétrica
    peca = ImageEnhance.Contrast(peca).enhance(1.04)
    peca = ImageEnhance.Sharpness(peca).enhance(1.22)
    peca = peca.filter(ImageFilter.UnsharpMask(radius=1.8, percent=55, threshold=3))

    if modo == "cover":
        # preenche toda a largura alvo_w e altura alvo_h (sem distorcer)
        e = max(alvo_w / peca.width, alvo_h / peca.height)
        nw, nh = int(round(peca.width * e)), int(round(peca.height * e))
        peca = peca.resize((nw, nh), Image.LANCZOS)
        cx = (nw - alvo_w) // 2
        cy = int(round((nh - alvo_h) * y_align))
        peca = peca.crop((cx, cy, cx + alvo_w, cy + alvo_h))
        mask = mascara_suave(peca.width, peca.height, edge_x=0, edge_top=64, edge_bot=6)
    else:
        e = min(alvo_w / peca.width, alvo_h / peca.height)
        peca = peca.resize((max(1, int(peca.width * e)), max(1, int(peca.height * e))), Image.LANCZOS)
        edge_x = 0 if peca.width >= W - 4 else 18
        mask = mascara_suave(peca.width, peca.height, edge_x=edge_x, edge_top=32, edge_bot=18)

    _fotos[chave] = peca
    _mascaras[chave] = mask
    return peca, mask

# ---------------- véus de texto ----------------
def faz_veu_topo(solido_ate=680, fade_ate=820, alpha_max=232):
    a = np.zeros(H, np.uint8)
    for y in range(H):
        if y <= solido_ate:
            v = alpha_max
        elif y < fade_ate:
            v = int(alpha_max * max(0.0, 1 - (y - solido_ate) / (fade_ate - solido_ate)) ** 1.25)
        else:
            v = 0
        a[y] = v
    al = Image.fromarray(np.repeat(a[:, None], W, axis=1), "L")
    img = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    img.putalpha(al)
    return img

VEU_PADRAO = faz_veu_topo(690, 835, 228)
VEU_COMPACTO = faz_veu_topo(615, 720, 244)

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

def bloco_titulo(d, linhas, topo=292, larg_max=980, alt_max=238):
    for tam in range(104, 56, -2):
        fnts = [F(BODI if it else BOD, tam) for _, it in linhas]
        largas = [d.textlength(t, font=f) for t, f in zip([l[0] for l in linhas], fnts)]
        alt = int(tam * 1.08) * len(linhas)
        if max(largas) <= larg_max and alt <= alt_max:
            break
    lh = int(tam * 1.08)
    y = topo + (alt_max - alt) / 2
    for (txt, _it), f in zip(linhas, fnts):
        d.text((W / 2, y + lh / 2), txt, font=f, fill=INK, anchor="mm")
        y += lh
    return tam, alt

def legenda_topo(d, linhas, y0=568, larg_max=980, tam_max=46):
    for tam in range(tam_max, 31, -2):
        f = F(MAN, tam)
        if max(d.textlength(s, font=f) for s in linhas) <= larg_max:
            break
    lh = int(tam * 1.30)
    y = y0
    for s in linhas:
        d.text((W / 2, y + lh / 2), s, font=f, fill=INK_SUAVE, anchor="mm")
        y += lh
    return tam, y

def rotulo_bloco(d, rotulo, y=254):
    escreve(d, W / 2, y, rotulo, F(MAN, 31), VINHO, ls=6)

# ---------------- conteúdo ----------------
CENAS = [
    dict(
        rotulo="VIRADA DE ANO · 2027",
        compacto=False,
        planos=[
            dict(foto="gpc-oxl-branco-002_capa.jpg", modo="branco", alvo_w=1014, alvo_h=1280, y_base=SEG_BASE),
        ],
        titulo=[("O branco da virada", 0), ("tem raízes de terreiro.", 1)],
        legenda=["Você sabia que, para muita gente,", "o branco do Réveillon também se conecta", "às tradições afro-brasileiras?"],
    ),
    dict(
        rotulo="OXALÁ",
        compacto=False,
        planos=[
            dict(foto="glx-oxl-001_capa.jpg", modo="branco", alvo_w=1014, alvo_h=1280, y_base=SEG_BASE),
        ],
        titulo=[("Respeito à tradição", 0), ("de cada casa.", 1)],
        legenda=["Em muitas casas, a cor se relaciona a Oxalá.", "E cada fundamento merece respeito."],
    ),
    dict(
        rotulo="BRAJÁ PREMIUM DE OXALÁ · SOB MEDIDA",
        compacto=True,
        planos=[
            # Plano 3A: peça inteira do Brajá Premium de Oxalá (do colo ao pingente inferior)
            dict(
                foto="braja-premium-oxala/bra-oxa-prm-001_foto-2.jpg",
                modo="fit",
                crop_box=(0.11, 0.03, 0.89, 0.89),
                alvo_w=1080,
                alvo_h=980,
                y_base=SEG_BASE + 20,
            ),
            # Plano 3B: close-up milimétrico em 100% da largura (cristais, porcelanas, búzios)
            dict(
                foto="braja-premium-oxala/bra-oxa-prm-001_foto-4.jpg",
                modo="cover",
                crop_box=(0.0, 0.0, 1.0, 1.0),
                alvo_w=1080,
                alvo_h=960,
                y_align=0.55,
                y_base=SEG_BASE + 16,
            ),
        ],
        titulo=[("Guia ou brajá sob medida", 0), ("para a sua casa.", 1)],
        legenda=["Na Contas de Ijexá, você conversa sobre uma guia ou um brajá", "sob medida, conforme as orientações da sua casa."],
    ),
    dict(
        rotulo="BRAJÁ PREMIUM DE OXALÁ · COMBINADO ANTES",
        compacto=True,
        planos=[
            # Plano 4: ângulo 3/4 ancorado na base (mostrando cristais, porcelanas, búzios e pingente de Oxalá em 100% da largura)
            dict(
                foto="braja-premium-oxala/bra-oxa-prm-001_foto-5.jpg",
                modo="cover",
                crop_box=(0.0, 0.0, 1.0, 1.0),
                alvo_w=1080,
                alvo_h=960,
                y_align=1.0,
                y_base=SEG_BASE + 16,
            ),
        ],
        titulo=[("Valor e prazo", 0), ("aprovados antes.", 1)],
        legenda=["Combinamos cores, materiais e medida.", "Você aprova valor e prazo antes."],
    ),
]

_ult = BLOCO[-1]
_dur_ult = max(0.001, _ult["fim"] - _ult["inicio"])
CTA_A = ((TL.get("cta_em") or (_ult["inicio"] + 0.56 * _dur_ult)) - _ult["inicio"]) / _dur_ult

def cola_plano(img, plano, p):
    peca, mask = foto_preparada(
        plano["foto"],
        modo=plano.get("modo", "branco"),
        crop_box=plano.get("crop_box"),
        alvo_w=plano.get("alvo_w", 1014),
        alvo_h=plano.get("alvo_h", 1280),
        y_align=plano.get("y_align", 0.5),
    )
    h = peca.height
    top = plano.get("y_base", SEG_BASE) - h
    dy = int(5 * math.sin(math.pi * p))
    x = (W - peca.width) // 2
    img.paste(peca, (x, top + dy), mask)
    return x, top + dy, peca.width, h

def desenha_texto_bloco(img, c):
    if c.get("compacto"):
        img.paste(VEU_COMPACTO, (0, 0), VEU_COMPACTO)
        d = ImageDraw.Draw(img, "RGBA")
        rotulo_bloco(d, c["rotulo"], y=248)
        bloco_titulo(d, c["titulo"], topo=274, larg_max=980, alt_max=190)
        d.line([W / 2 - 46, 476, W / 2 + 46, 476], fill=HAIR, width=2)
        legenda_topo(d, c["legenda"], y0=492, larg_max=990, tam_max=38)
    else:
        img.paste(VEU_PADRAO, (0, 0), VEU_PADRAO)
        d = ImageDraw.Draw(img, "RGBA")
        rotulo_bloco(d, c["rotulo"], y=254)
        bloco_titulo(d, c["titulo"], topo=292, larg_max=980, alt_max=238)
        d.line([W / 2 - 46, 548, W / 2 + 46, 548], fill=HAIR, width=2)
        legenda_topo(d, c["legenda"], y0=568, larg_max=980, tam_max=46)

def quadro_foto(idx, t, p):
    c = CENAS[idx]
    planos = c["planos"]
    if len(planos) == 1:
        img = FUNDO.copy()
        cola_plano(img, planos[0], p)
    else:
        # crossfade suave entre Plano A (peça inteira) e Plano B (close-up milimétrico)
        cut0, cut1 = 0.48, 0.56
        if p <= cut0:
            img = FUNDO.copy()
            cola_plano(img, planos[0], p / cut0)
        elif p >= cut1:
            img = FUNDO.copy()
            cola_plano(img, planos[1], (p - cut1) / (1.0 - cut1))
        else:
            alpha = (p - cut0) / (cut1 - cut0)
            a_img = FUNDO.copy()
            cola_plano(a_img, planos[0], 1.0)
            b_img = FUNDO.copy()
            cola_plano(b_img, planos[1], 0.0)
            img = Image.blend(a_img, b_img, alpha)
    desenha_texto_bloco(img, c)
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
    peca, mask = foto_preparada("gpc-oxl-branco-002_capa.jpg", modo="branco", alvo_w=860, alvo_h=900)
    img.paste(peca, ((W - peca.width) // 2, SEG_BASE - peca.height), mask)
    return img

def quadro_cta(p):
    img = FUNDO.copy()
    logo = Image.open(os.path.join(MARCA, "logo.png")).convert("RGB").resize((280, 280), Image.LANCZOS)
    img.paste(logo, ((W - 280) // 2, 250))
    d = ImageDraw.Draw(img, "RGBA")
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
        return quadro_foto(idx, t, p)
    if p < CTA_A:
        return quadro_aviso(p)
    return quadro_cta((p - CTA_A) / (1 - CTA_A))

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--preview":
        os.makedirs("revisao_v6", exist_ok=True)
        amostras = [2.0, 10.0, 17.0, 21.5, 26.5, 32.5, 37.5]
        tw, th = 360, 640
        sheet = Image.new("RGB", (tw * 4, th * 2), (245, 245, 245))
        ds = ImageDraw.Draw(sheet)
        for k, ts in enumerate(amostras):
            im = quadro(ts)
            im.save(f"revisao_v6/prev-{int(ts):02d}s.jpg", quality=92)
            thumb = im.resize((tw, th), Image.LANCZOS)
            cx = (k % 4) * tw
            cy = (k // 4) * th
            sheet.paste(thumb, (cx, cy))
            ds.rectangle([cx + 8, cy + 8, cx + 92, cy + 40], fill=(255, 255, 255))
            ds.text((cx + 16, cy + 14), f"{ts:.1f}s", fill=(110, 27, 34))
        sheet.save("revisao_v6/contato-preview-v6.jpg", quality=92)
        print("PREVIEW OK")
    else:
        ini = int(sys.argv[1]) if len(sys.argv) > 1 else 0
        fim = int(sys.argv[2]) if len(sys.argv) > 2 else N
        for i in range(ini, fim):
            quadro(i / FPS).save(f"{QD}/f-{i:05d}.jpg", quality=93)
            if i % 120 == 0:
                print("quadro", i, "/", N, flush=True)
        print("ok", ini, fim)
