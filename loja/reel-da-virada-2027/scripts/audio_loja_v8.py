# -*- coding: utf-8 -*-
"""Reel 1 · Virada 2027 · Contas de Ijexá
Monta o áudio final: narração (voz pt-BR) + trilha original sintetizada.
Saídas: assets/audio/voz.wav (só voz), assets/audio/trilha_v2.wav, assets/audio/final.wav,
        assets/audio/timeline.json (tempos reais de cada bloco, usados pelo gera_quadros).
Nada de biblioteca comercial: a trilha é sintetizada aqui com numpy.
"""
import json, os, subprocess
import numpy as np

SR = 48000
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(BASE, "assets", "audio")
VOZ = os.path.join(AUD, "voz")
os.makedirs(VOZ, exist_ok=True)

CHUMB = ["c1.wav", "c2.wav", "c3.wav", "c4.wav", "c5.wav"]
LEAD = 0.20     # silêncio antes da 1a fala
GAP = 0.22      # respiro entre blocos
TAIL = 0.65     # cauda depois da última fala


def dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    return float(out)


def decodifica(p):
    """mp3 -> mono float32 48k"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    return a


def env(a, ms=8):
    """fade in/out curto para evitar clique"""
    n = int(SR * ms / 1000)
    if len(a) > 2 * n:
        r = np.linspace(0, 1, n)
        a[:n] *= r
        a[-n:] *= r[::-1]
    return a


# ---------------- voz ----------------
CORTE = 8.02   # s de c5.wav: tira so "Chame no WhatsApp"
tams = [dur(os.path.join(VOZ, f)) for f in CHUMB]
tams[-1] = CORTE
TAIL = 39.4 - (LEAD + sum(tams) + GAP * (len(tams) - 1))
t_total = LEAD + sum(tams) + GAP * (len(tams) - 1) + TAIL
N = int(t_total * SR)
voz = np.zeros(N)

blocos = []
cursor = LEAD
for i, (f, d) in enumerate(zip(CHUMB, tams)):
    a = decodifica(os.path.join(VOZ, f))
    a = env(a[:int(d * SR)])
    pico = np.max(np.abs(a)) or 1.0
    a = a / pico * 0.72                      # mesmo nível em todos os blocos
    s = int(cursor * SR)
    voz[s:s + len(a)] += a[:max(0, N - s)]
    blocos.append({"i": i + 1, "inicio": round(cursor, 3),
                   "fim_fala": round(cursor + d, 3)})
    cursor += d + GAP
for b, nb in zip(blocos, blocos[1:] + [{"inicio": t_total}]):
    b["fim"] = round(nb["inicio"], 3)

# ---------------- trilha original ----------------
rng = np.random.default_rng(2027)
t = np.arange(N) / SR


def nota(f, dur_s, amp=0.25, dec=2.4, harm=(1.0, 0.42, 0.20, 0.09, 0.04)):
    n = int(dur_s * SR)
    tt = np.arange(n) / SR
    w = np.zeros(n)
    for k, g in enumerate(harm, start=1):
        w += g * np.sin(2 * np.pi * f * k * tt + rng.uniform(0, 6.28))
    e = np.exp(-tt * dec)
    a = np.minimum(1.0, tt / 0.012)
    return w * e * a * amp


def pad(f, dur_s, amp=0.16):
    n = int(dur_s * SR)
    tt = np.arange(n) / SR
    w = np.zeros(n)
    for det in (-0.0025, 0.0, 0.0028):
        w += np.sin(2 * np.pi * f * (1 + det) * tt + rng.uniform(0, 6.28))
    w /= 3
    att = np.minimum(1.0, tt / 1.6)
    rel = np.minimum(1.0, (dur_s - tt) / 1.4)
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * tt + rng.uniform(0, 6.28))
    return w * att * rel * lfo * amp


# progressão em Ré maior, clima sereno (não é candomblé: harmonia neutra/contemplativa)
ACORDES = [
    [146.83, 220.00, 277.18, 329.63, 369.99],   # Dmaj9
    [123.47, 185.00, 220.00, 293.66, 369.99],   # Bm9
    [98.00, 146.83, 185.00, 246.94, 293.66],    # Gmaj7
    [110.00, 164.81, 196.00, 246.94, 329.63],   # A7sus
]
trilha = np.zeros(N)
comp = 6.2                                   # duração de cada acorde
n_comp = int(np.ceil(t_total / comp)) + 1
for k in range(n_comp):
    ini = k * comp
    ac = ACORDES[k % len(ACORDES)]
    for j, f in enumerate(ac):
        n = int(min(comp * 1.35, t_total - ini + comp) * SR)
        if n <= 0:
            continue
        seg = np.zeros(n, dtype=np.float64)
        p = pad(f, n / SR, amp=0.11 if j else 0.13)
        seg[:len(p)] += p
        # arpejo suave: notas soltas com decaimento (harpa/kalimba discreta)
        passo = comp / 4
        for m in range(4):
            tin = ini + m * passo + (0.0 if m % 2 == 0 else 0.09)
            f2 = ac[(j + m) % len(ac)] * (2 if m == 2 else 1)
            nn = int(min(2.6, t_total - tin) * SR)
            if nn <= 0:
                continue
            a = nota(f2, nn / SR, amp=0.085 * (0.75 + 0.25 * rng.random()), dec=2.2)
            s = int(tin * SR)
            trilha[s:s + len(a)] += a[:max(0, N - s)]
        s = int(ini * SR)
        if s >= N:
            continue
        e = min(N, s + len(seg))
        trilha[s:e] += seg[:e - s]

# colchão de ar (ruído filtrado, bem baixo)
ar = rng.normal(0, 1, N)
b, a = 0.999, -0.999
from scipy.signal import lfilter, fftconvolve
ar = lfilter([1 - b], [1, -b], ar) * 0.02
trilha += ar

# reverb curto e leve (IR sintética)
ir_n = int(1.1 * SR)
ir = rng.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / (0.30 * SR))
ir[: int(0.012 * SR)] = 0
ir /= np.max(np.abs(ir)) or 1
wet = fftconvolve(trilha, ir)[:N] * 0.22
trilha = trilha + wet

# equalização simples: corta graves demais e suaviza agudos (one-pole)
trilha = lfilter([1, -1], [1, -0.996], trilha) * 0.5      # passa-alta leve
trilha = lfilter([0.06], [1, -0.94], trilha) * 6.0        # passa-baixa suave

trilha = trilha / (np.max(np.abs(trilha)) or 1) * 0.5

# ---------------- mixagem com ducking ----------------
ve = np.abs(voz)
k = int(0.06 * SR)
ve = np.convolve(ve, np.ones(k) / k, mode="same")
ve = ve / (np.max(ve) or 1)
duck = 1.0 - 0.55 * np.minimum(1.0, ve * 2.2)
trilha = trilha * duck * 0.48

# fade in/out da trilha
fi = int(1.2 * SR)
trilha[:fi] *= np.linspace(0, 1, fi)
fo = int(1.6 * SR)
trilha[-fo:] *= np.linspace(1, 0, fo)

mix = voz * 0.95 + trilha
mix = np.tanh(mix * 1.05) * 0.92
mix = mix / (np.max(np.abs(mix)) or 1) * 0.89   # pico ~ -1 dBFS

def salva(path, mono):
    st = np.stack([mono, mono], axis=1)
    pcm = (np.clip(st, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2",
                    "-i", "-", path], input=pcm, check=True)

salva(os.path.join(BASE, "saida", "voz-loja.wav"), voz / (np.max(np.abs(voz)) or 1) * 0.9)
salva(os.path.join(BASE, "saida", "trilha-loja.wav"), trilha / (np.max(np.abs(trilha)) or 1) * 0.9)
salva(os.path.join(BASE, "saida", "final-loja.wav"), mix)

# em que segundo do reel começa "Quer encomendar" (entra o cartão de CTA)
cta_em = None
try:
    alin = json.load(open(os.path.join(VOZ, "alinhamento.json")))
    for w in alin[-1]["palavras"]:
        if (w.get("t") or "").strip().lower().startswith("quer"):
            cta_em = round(blocos[-1]["inicio"] + float(w["s"]), 3)
            break
except Exception as e:
    print("aviso: sem alinhamento da fala final:", e)

json.dump({"total": round(t_total, 3), "fps": 30, "blocos": blocos, "cta_em": cta_em},
          open(os.path.join(BASE, "saida", "timeline-loja.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps({"total": round(t_total, 3), "blocos": blocos}, ensure_ascii=False))
