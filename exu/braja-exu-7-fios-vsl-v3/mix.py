"""Mistura a VSL: voz, trilha da marca e efeitos sintetizados localmente.

Sem biblioteca de terceiros para os efeitos: tudo é gerado aqui, então não há
dúvida de licença. A trilha é a da própria Contas de Ijexá.
"""
import numpy as np
import scipy.signal as sig
from scipy.io import wavfile
import subprocess

SR = 48000
DUR = 38.4
rng = np.random.default_rng(20261212)
N = int(SR * DUR)


def vazio():
    return np.zeros((N, 2), dtype=np.float64)


def coloca(dest, src, t, ganho=1.0):
    i = int(t * SR)
    n = min(len(src), N - i)
    if n <= 0:
        return
    if src.ndim == 1:
        dest[i:i + n, 0] += src[:n] * ganho
        dest[i:i + n, 1] += src[:n] * ganho
    else:
        dest[i:i + n] += src[:n] * ganho


def env_adsr(n, a, d, s_level, r):
    """Envelope simples em amostras."""
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    sus = max(0, n - a_n - d_n - r_n)
    partes = [
        np.linspace(0, 1, a_n, endpoint=False),
        np.linspace(1, s_level, d_n, endpoint=False),
        np.full(sus, s_level),
        np.linspace(s_level, 0, r_n),
    ]
    e = np.concatenate(partes)
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def ruido(n):
    return rng.standard_normal(n)


def banda(x, lo, hi, ordem=2):
    b, a = sig.butter(ordem, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return sig.lfilter(b, a, x)


def passa_alta(x, f, ordem=2):
    b, a = sig.butter(ordem, f / (SR / 2), btype="high")
    return sig.lfilter(b, a, x)


def passa_baixa(x, f, ordem=2):
    b, a = sig.butter(ordem, f / (SR / 2), btype="low")
    return sig.lfilter(b, a, x)


def reverb(x, segundos=0.55, mix=0.3):
    n = int(segundos * SR)
    ir = ruido(n) * np.exp(-np.arange(n) / (0.3 * SR))
    ir = passa_baixa(ir, 5200)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    wet = sig.fftconvolve(x, ir)[: len(x)]
    return (1 - mix) * x + mix * wet


# ---------------------------------------------------------------- efeitos
def whoosh(dur=0.62, brilho="subida"):
    n = int(dur * SR)
    base = ruido(n)
    escuro = passa_baixa(base, 500, 2)
    claro = passa_alta(banda(base, 900, 7000), 1400, 2)
    curva = np.linspace(0, 1, n) ** 2
    if brilho == "descida":
        curva = curva[::-1]
    x = escuro * (1 - curva) + claro * curva
    e = np.hanning(n) ** 1.5
    x = x * e
    x = reverb(x, 0.5, 0.22)
    return x / (np.max(np.abs(x)) + 1e-9)


def tick(f=1500.0, dur=0.09):
    n = int(dur * SR)
    t = np.arange(n) / SR
    corpo = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.012)
    corpo += 0.4 * np.sin(2 * np.pi * f * 2.02 * t) * np.exp(-t / 0.006)
    clique = passa_alta(ruido(n), 3000) * np.exp(-t / 0.0025) * 0.55
    x = corpo * 0.8 + clique
    return x / (np.max(np.abs(x)) + 1e-9)


def boom(dur=0.75, f0=105.0, f1=43.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f0 * (f1 / f0) ** (t / dur)
    fase = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(fase) * np.exp(-t / 0.26)
    x += 0.25 * passa_baixa(ruido(n), 220) * np.exp(-t / 0.07)
    x = np.tanh(x * 1.3)
    return x / (np.max(np.abs(x)) + 1e-9)


def chime(f=1046.5, dur=2.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for mult, amp, dec in [(1, 1.0, 1.5), (2.76, 0.42, 0.8), (5.4, 0.2, 0.45), (8.93, 0.1, 0.28)]:
        x += amp * np.sin(2 * np.pi * f * mult * t + rng.uniform(0, 6)) * np.exp(-t / dec)
    x *= 1 - np.exp(-t / 0.004)
    x = reverb(x, 0.9, 0.34)
    return x / (np.max(np.abs(x)) + 1e-9)


def papel(dur=0.11):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = banda(ruido(n), 1800, 8000) * (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.028)
    x = reverb(x, 0.3, 0.16)
    return x / (np.max(np.abs(x)) + 1e-9)


def sopro(dur=1.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = banda(ruido(n), 700, 5200) * np.sin(np.pi * t / dur) ** 2
    x = reverb(x, 0.8, 0.3)
    return x / (np.max(np.abs(x)) + 1e-9)


def pad(dur, f=110.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for mult, amp in [(1, 1.0), (1.5, 0.5), (2, 0.32), (3, 0.12)]:
        for det in (-0.15, 0.15):
            x += amp * np.sin(2 * np.pi * (f * mult + det) * t + rng.uniform(0, 6))
    x *= 1 + 0.12 * np.sin(2 * np.pi * 0.23 * t)
    x = passa_baixa(x, 1400)
    e = env_adsr(n, 2.2, 0.5, 0.72, 2.4)
    return (x * e) / (np.max(np.abs(x)) + 1e-9)


# ---------------------------------------------------------------- voz
def carrega_voz():
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "assets/audio/voz.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True).stdout
    v = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    v = passa_alta(v, 95, 2)
    v = passa_alta(v, 95, 2)
    v = np.tanh(v * 1.6) / 1.6            # compressão suave
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.74
    out = np.zeros(N)
    out[: len(v)] = v
    return out


# ---------------------------------------------------------------- trilha
def carrega_trilha():
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "assets/marca/trilha.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True).stdout
    t = np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)
    out = np.zeros((N, 2))
    out[: len(t)] = t
    m = np.max(np.abs(out)) + 1e-9
    out = out / m * 0.5
    return out


voz = carrega_voz()
mus = carrega_trilha()

# curva de volume da trilha: entra macia, cede no fim, sem corte seco
t = np.arange(N) / SR
vol = np.ones(N)
vol *= np.clip(t / 0.9, 0, 1) ** 0.7
vol *= np.clip((33.6 - t) / 1.6, 0, 1) ** 1.4
vol *= np.clip((DUR - t) / 1.2, 0, 1) ** 0.8
mus *= vol[:, None]

# ducking pela voz
amp = np.abs(voz)
atk = np.exp(-1 / (0.012 * SR))
rel = np.exp(-1 / (0.28 * SR))
env = np.empty_like(amp)
acc = 0.0
for i, a in enumerate(amp):
    coef = atk if a > acc else rel
    acc = coef * acc + (1 - coef) * a
    env[i] = acc
env = env / (np.percentile(env, 97) + 1e-9)
duck = 1 - 0.72 * np.clip(env, 0, 1) ** 0.8
mus *= duck[:, None]
mus *= 0.42

# ---------------------------------------------------------------- efeitos
fx = vazio()
coloca(fx, boom(), 0.02, 0.45)
coloca(fx, whoosh(0.55, "subida"), 1.16, 0.16)
coloca(fx, chime(1568.0, 2.2), 1.52, 0.10)
for i in range(7):
    coloca(fx, tick(1350 + i * 90), 1.46 + i * 0.085, 0.075 - i * 0.004)
coloca(fx, sopro(1.2), 3.42, 0.07)

cortes = [5.62, 10.12, 14.72, 21.52, 29.72]
for i, c in enumerate(cortes):
    coloca(fx, whoosh(0.6, "subida" if i % 2 == 0 else "descida"), c - 0.02, 0.19)
    if i in (0, 3):
        coloca(fx, boom(0.6, 92, 40), c + 0.06, 0.16)

coloca(fx, papel(), 6.3, 0.16)
coloca(fx, tick(1180), 8.0, 0.05)
for i in range(3):
    coloca(fx, tick(1420 + i * 120), 8.86 + i * 0.14, 0.055)
coloca(fx, tick(980), 11.04, 0.09)
coloca(fx, tick(1600), 13.92, 0.06)
coloca(fx, whoosh(0.4, "descida"), 13.86, 0.08)

for i, tt in enumerate([15.52, 16.32, 17.42]):
    coloca(fx, papel(), tt, 0.2 - i * 0.03)
coloca(fx, tick(1240), 16.1, 0.05)
coloca(fx, tick(1400), 17.0, 0.045)
coloca(fx, tick(1560), 17.8, 0.045)

coloca(fx, sopro(2.0), 22.6, 0.07)
coloca(fx, sopro(1.6), 24.5, 0.06)
coloca(fx, chime(1318.5, 2.4), 26.4, 0.07)

coloca(fx, chime(1046.5, 3.0), 30.26, 0.16)
coloca(fx, boom(0.55, 88, 38), 31.5, 0.13)
coloca(fx, papel(), 33.12, 0.1)
coloca(fx, tick(900, 0.12), 35.6, 0.1)
coloca(fx, tick(880, 0.12), 36.28, 0.08)
coloca(fx, pad(7.4, 110.0), 30.8, 0.1)

mix = mus + fx
mix[:, 0] += voz
mix[:, 1] += voz

# limitação suave
pk = np.max(np.abs(mix))
if pk > 0.92:
    mix = np.tanh(mix / pk * 1.6) / 1.6
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89

def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


ini, fim = int(9 * SR), int(30 * SR)
print("voz  media", round(db(voz[ini:fim]), 1), "dB")
print("mus  media", round(db(mus[ini:fim]), 1), "dB")
print("fx   media", round(db(fx[ini:fim]), 1), "dB")
import os
if os.environ.get("STEMS"):
    wavfile.write("/tmp/stem-voz.wav", SR, np.stack([voz, voz], 1).astype(np.float32))
    wavfile.write("/tmp/stem-mus.wav", SR, mus.astype(np.float32))
wavfile.write("assets/audio/mix.wav", SR, mix.astype(np.float32))
print("mix.wav", mix.shape, "pico", round(float(np.max(np.abs(mix))), 3))
