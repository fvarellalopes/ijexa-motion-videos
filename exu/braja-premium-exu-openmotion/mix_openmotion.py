"""Mixagem do vídeo de vendas OpenMotion: Sabrina Locutora + atabaques fortes do Google Flow Music (sem sinos)."""
import numpy as np
import scipy.signal as sig
from scipy.io import wavfile
import subprocess

SR = 48000
DUR = 44.5
FLOW_OFFSET_SEC = 43.2  # Trecho de alta energia de atabaques sem sinos/chimes
rng = np.random.default_rng(20261214)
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


def passa_alta(x, f, ordem=2):
    b, a = sig.butter(ordem, f / (SR / 2), btype="high")
    return sig.lfilter(b, a, x)


def passa_baixa(x, f, ordem=2):
    b, a = sig.butter(ordem, f / (SR / 2), btype="low")
    return sig.lfilter(b, a, x)


def whoosh_suave(dur=0.36):
    n = int(dur * SR)
    base = rng.standard_normal(n)
    x = passa_baixa(passa_alta(base, 140, 2), 1100, 2) * (np.hanning(n) ** 1.5)
    return x / (np.max(np.abs(x)) + 1e-9)


def impacto_pele(dur=0.45, f0=94.0, f1=42.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f0 * (f1 / f0) ** (t / dur)
    fase = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(fase) * np.exp(-t / 0.14)
    x += 0.16 * passa_baixa(rng.standard_normal(n), 170) * np.exp(-t / 0.035)
    return np.tanh(x * 1.25) / (np.max(np.abs(np.tanh(x * 1.25))) + 1e-9)


def carrega_voz():
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "assets/audio/voz-sabrina.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    v = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    v = passa_alta(v, 90, 2)
    v = np.tanh(v * 1.30) / 1.30
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.80
    out = np.zeros(N)
    n = min(len(v), N)
    out[:n] = v[:n]
    return out


def carrega_atabaques():
    raw = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            str(FLOW_OFFSET_SEC),
            "-i",
            "assets/audio/flow_heavier_atabaques.m4a",
            "-t",
            str(DUR),
            "-ac",
            "2",
            "-ar",
            str(SR),
            "-f",
            "f32le",
            "-",
        ],
        capture_output=True,
        check=True,
    ).stdout
    t = np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)
    out = np.zeros((N, 2))
    n = min(len(t), N)
    out[:n] = t[:n]
    out[:, 0] = passa_baixa(out[:, 0], 8200, 2)
    out[:, 1] = passa_baixa(out[:, 1], 8200, 2)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.50


voz = carrega_voz()
mus = carrega_atabaques()

t = np.arange(N) / SR
vol = np.ones(N)
vol *= np.clip(t / 0.18, 0, 1) ** 0.7
vol *= np.clip((DUR - t) / 1.35, 0, 1) ** 1.3
mus *= vol[:, None]

amp = np.abs(voz)
atk = np.exp(-1 / (0.014 * SR))
rel = np.exp(-1 / (0.24 * SR))
env = np.empty_like(amp)
acc = 0.0
for i, a in enumerate(amp):
    coef = atk if a > acc else rel
    acc = coef * acc + (1 - coef) * a
    env[i] = acc
env = env / (np.percentile(env, 97) + 1e-9)
duck = 1.0 - 0.60 * np.clip(env, 0, 1) ** 0.85
mus *= duck[:, None]
mus *= 0.48

# Efeitos orgânicos sutis nas viradas (zero sinos/metais)
fx = vazio()
coloca(fx, impacto_pele(0.42, 92, 42), 0.02, 0.20)
coloca(fx, impacto_pele(0.48, 98, 44), 6.25, 0.22)   # Virada Problema -> Solução
coloca(fx, whoosh_suave(0.32), 12.75, 0.10)          # Entrada Prova 1
coloca(fx, whoosh_suave(0.32), 20.92, 0.10)          # Entrada Prova 2
coloca(fx, whoosh_suave(0.32), 28.82, 0.10)          # Entrada Escala 120 cm
coloca(fx, impacto_pele(0.48, 90, 40), 36.25, 0.22)  # Entrada CTA TikTok Shop

mix = mus + fx
mix[:, 0] += voz
mix[:, 1] += voz
pk = np.max(np.abs(mix))
if pk > 0.92:
    mix = np.tanh(mix / pk * 1.45) / 1.45
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89

wavfile.write("assets/audio/mix-vendas.wav", SR, mix.astype(np.float32))
subprocess.run(
    [
        "ffmpeg", "-y", "-v", "error", "-i", "assets/audio/mix-vendas.wav",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=9",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
        "assets/audio/master-vendas.wav",
    ],
    check=True,
)
subprocess.run(
    ["ffmpeg", "-y", "-v", "error", "-i", "assets/audio/master-vendas.wav", "-b:a", "128k", "assets/audio/master-vendas-check.mp3"],
    check=True,
)
print("master-vendas.wav ok:", mix.shape, "dur:", round(len(mix) / SR, 2), "s")
