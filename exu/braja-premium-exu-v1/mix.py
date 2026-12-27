"""Mixagem final do vídeo Brajá Premium Exu: voz, trilha da marca e efeitos sintetizados localmente."""
import numpy as np
import scipy.signal as sig
from scipy.io import wavfile
import subprocess

SR = 48000
DUR = 37.0
rng = np.random.default_rng(20261213)
N = int(SR * DUR)


def vazio():
    return np.zeros((N, 2), dtype=np.float64)


def coloca(dest, src, t, ganho=1.0):
    i = int(t * SR)
    n = min(len(src), N - i)
    if n <= 0 or i < 0:
        return
    if src.ndim == 1:
        dest[i : i + n, 0] += src[:n] * ganho
        dest[i : i + n, 1] += src[:n] * ganho
    else:
        dest[i : i + n] += src[:n] * ganho


def env_adsr(n, a, d, s_level, r):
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


def reverb(x, segundos=0.55, mix=0.28):
    n = int(segundos * SR)
    ir = ruido(n) * np.exp(-np.arange(n) / (0.28 * SR))
    ir = passa_baixa(ir, 5200)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    wet = sig.fftconvolve(x, ir)[: len(x)]
    return (1 - mix) * x + mix * wet


def whoosh(dur=0.58, brilho="subida"):
    n = int(dur * SR)
    base = ruido(n)
    escuro = passa_baixa(base, 520, 2)
    claro = passa_alta(banda(base, 900, 6800), 1400, 2)
    curva = np.linspace(0, 1, n) ** 2
    if brilho == "descida":
        curva = curva[::-1]
    x = escuro * (1 - curva) + claro * curva
    x = x * (np.hanning(n) ** 1.5)
    x = reverb(x, 0.45, 0.22)
    return x / (np.max(np.abs(x)) + 1e-9)


def tick(f=1500.0, dur=0.09):
    n = int(dur * SR)
    t = np.arange(n) / SR
    corpo = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.012)
    corpo += 0.4 * np.sin(2 * np.pi * f * 2.02 * t) * np.exp(-t / 0.006)
    clique = passa_alta(ruido(n), 3000) * np.exp(-t / 0.0025) * 0.55
    x = corpo * 0.8 + clique
    return x / (np.max(np.abs(x)) + 1e-9)


def boom(dur=0.72, f0=102.0, f1=42.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f0 * (f1 / f0) ** (t / dur)
    fase = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(fase) * np.exp(-t / 0.25)
    x += 0.25 * passa_baixa(ruido(n), 220) * np.exp(-t / 0.07)
    x = np.tanh(x * 1.3)
    return x / (np.max(np.abs(x)) + 1e-9)


def chime(f=1174.66, dur=2.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for mult, amp, dec in [(1, 1.0, 1.4), (2.76, 0.42, 0.78), (5.4, 0.18, 0.42), (8.93, 0.08, 0.25)]:
        x += amp * np.sin(2 * np.pi * f * mult * t + rng.uniform(0, 6)) * np.exp(-t / dec)
    x *= 1 - np.exp(-t / 0.004)
    x = reverb(x, 0.85, 0.32)
    return x / (np.max(np.abs(x)) + 1e-9)


def papel(dur=0.11):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = banda(ruido(n), 1800, 8000) * (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.028)
    x = reverb(x, 0.28, 0.16)
    return x / (np.max(np.abs(x)) + 1e-9)


def pad(dur, f=110.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for mult, amp in [(1, 1.0), (1.5, 0.5), (2, 0.3), (3, 0.1)]:
        for det in (-0.15, 0.15):
            x += amp * np.sin(2 * np.pi * (f * mult + det) * t + rng.uniform(0, 6))
    x *= 1 + 0.12 * np.sin(2 * np.pi * 0.23 * t)
    x = passa_baixa(x, 1300)
    e = env_adsr(n, 1.8, 0.5, 0.72, 2.2)
    return (x * e) / (np.max(np.abs(x)) + 1e-9)


def carrega_voz():
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "assets/audio/voz.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    v = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    v = passa_alta(v, 95, 2)
    v = np.tanh(v * 1.5) / 1.5
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.76
    out = np.zeros(N)
    n = min(len(v), N)
    out[:n] = v[:n]
    return out


def carrega_trilha():
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "assets/marca/trilha.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    t = np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)
    out = np.zeros((N, 2))
    n = min(len(t), N)
    out[:n] = t[:n]
    m = np.max(np.abs(out)) + 1e-9
    return out / m * 0.5


voz = carrega_voz()
mus = carrega_trilha()

t = np.arange(N) / SR
vol = np.ones(N)
vol *= np.clip(t / 0.75, 0, 1) ** 0.7
vol *= np.clip((32.4 - t) / 2.0, 0, 1) ** 1.3
mus *= vol[:, None]

# Ducking suave guiado pela voz
amp = np.abs(voz)
atk = np.exp(-1 / (0.012 * SR))
rel = np.exp(-1 / (0.26 * SR))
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

# Efeitos sincronizados às cenas e palavras-chave
fx = vazio()
coloca(fx, boom(), 0.02, 0.42)
coloca(fx, chime(1568.0, 2.2), 0.35, 0.09)

# Cortes de cena (lâmina + cristais 3D): 4.15, 11.10, 17.85, 26.00, 29.95
cortes = [4.15, 11.10, 17.85, 26.00, 29.95]
for idx, c in enumerate(cortes):
    coloca(fx, whoosh(0.56, "subida" if idx % 2 == 0 else "descida"), c - 0.02, 0.18)
    if idx in (0, 2, 4):
        coloca(fx, boom(0.55, 92, 40), c + 0.06, 0.15)

# S2: 7 fios (7.44) e cores preto/vermelho/dourado (8.88, 9.60, 10.48)
for i in range(7):
    coloca(fx, tick(1320 + i * 85), 7.38 + i * 0.075, 0.065)
coloca(fx, tick(1040), 8.88, 0.06)
coloca(fx, tick(1240), 9.60, 0.06)
coloca(fx, tick(1480), 10.48, 0.07)

# S3: chicote (12.40), caveiras de howlita (14.72), firmas de Murano (16.80)
coloca(fx, papel(), 12.35, 0.14)
coloca(fx, tick(1380), 14.70, 0.08)
coloca(fx, chime(1760.0, 1.6), 16.78, 0.07)

# S4: búzios (19.07), caixão e punhal (20.85), tridente dourado (23.35)
coloca(fx, papel(), 18.40, 0.15)
coloca(fx, papel(), 20.85, 0.16)
coloca(fx, tick(1520), 21.63, 0.06)
coloca(fx, tick(1640), 22.43, 0.06)
coloca(fx, chime(1318.5, 2.0), 23.42, 0.10)

# S5: 120 cm artesanal (26.43)
coloca(fx, chime(1568.0, 2.0), 26.43, 0.08)

# S6: CTA TikTok Shop + Laroyê Exu + pad final até 37.0s
coloca(fx, pad(7.6, 110.0), 29.4, 0.11)
coloca(fx, chime(1046.5, 2.8), 30.30, 0.14)
coloca(fx, boom(0.55, 86, 38), 32.55, 0.12)
coloca(fx, chime(1318.5, 2.5), 33.87, 0.10)

mix = mus + fx
mix[:, 0] += voz
mix[:, 1] += voz

pk = np.max(np.abs(mix))
if pk > 0.92:
    mix = np.tanh(mix / pk * 1.55) / 1.55
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89

wavfile.write("assets/audio/mix.wav", SR, mix.astype(np.float32))
print("mix.wav ok:", mix.shape, "dur:", round(len(mix) / SR, 2), "s")
