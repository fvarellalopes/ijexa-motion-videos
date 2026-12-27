"""Mixagem final do vídeo Brajá Premium Exu v3: locução comercial + atabaques do Google Flow Music (sem sinos/chimes)."""
import numpy as np
import scipy.signal as sig
from scipy.io import wavfile
import subprocess

SR = 48000
DUR = 34.0
FLOW_OFFSET_SEC = 17.3  # Entra direto no groove forte de atabaques e coincide a virada/clímax com o CTA (S6)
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


def ruido(n):
    return rng.standard_normal(n)


def passa_alta(x, f, ordem=2):
    b, a = sig.butter(ordem, f / (SR / 2), btype="high")
    return sig.lfilter(b, a, x)


def passa_baixa(x, f, ordem=2):
    b, a = sig.butter(ordem, f / (SR / 2), btype="low")
    return sig.lfilter(b, a, x)


def whoosh_grave(dur=0.42, brilho="subida"):
    """Ar grave discreto para transição de lâmina, sem agudos metálicos."""
    n = int(dur * SR)
    base = ruido(n)
    escuro = passa_baixa(base, 260, 2)
    medio = passa_baixa(passa_alta(base, 280, 2), 1400, 2)
    curva = np.linspace(0, 1, n) ** 1.6
    if brilho == "descida":
        curva = curva[::-1]
    x = escuro * (1 - curva) + medio * curva * 0.65
    x = x * (np.hanning(n) ** 1.4)
    return x / (np.max(np.abs(x)) + 1e-9)


def grave_organico(dur=0.50, f0=96.0, f1=44.0):
    """Subgrave orgânico curto (pele de tambor grave), sem timbre metálico."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f0 * (f1 / f0) ** (t / dur)
    fase = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(fase) * np.exp(-t / 0.16)
    x += 0.18 * passa_baixa(ruido(n), 180) * np.exp(-t / 0.04)
    x = np.tanh(x * 1.25)
    return x / (np.max(np.abs(x)) + 1e-9)


def carrega_voz():
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "assets/audio/voz.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    v = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    v = passa_alta(v, 85, 2)
    # Presença comercial limpa sem saturar
    v = np.tanh(v * 1.35) / 1.35
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.80
    out = np.zeros(N)
    n = min(len(v), N)
    out[:n] = v[:n]
    return out


def carrega_atabaques_flow():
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
    # Leve filtro passa-baixa acima de 8.5 kHz para deixar os atabaques quentes e a voz 100% destacada
    out[:, 0] = passa_baixa(out[:, 0], 8500, 2)
    out[:, 1] = passa_baixa(out[:, 1], 8500, 2)
    m = np.max(np.abs(out)) + 1e-9
    return out / m * 0.52


voz = carrega_voz()
mus = carrega_atabaques_flow()

t = np.arange(N) / SR
vol = np.ones(N)
# Entrada rápida (0.20s) para o atabaque aparecer já no primeiro segundo, fade suave nos últimos 1.2s
vol *= np.clip(t / 0.20, 0, 1) ** 0.7
vol *= np.clip((DUR - t) / 1.25, 0, 1) ** 1.25
mus *= vol[:, None]

# Ducking guiado pela voz: mantém o pulso dos atabaques presente durante a fala e abre nas pausas e no final
amp = np.abs(voz)
atk = np.exp(-1 / (0.015 * SR))
rel = np.exp(-1 / (0.24 * SR))
env = np.empty_like(amp)
acc = 0.0
for i, a in enumerate(amp):
    coef = atk if a > acc else rel
    acc = coef * acc + (1 - coef) * a
    env[i] = acc
env = env / (np.percentile(env, 97) + 1e-9)
duck = 1.0 - 0.58 * np.clip(env, 0, 1) ** 0.85
mus *= duck[:, None]
mus *= 0.50

# Efeitos discretos (zero sinos, zero chimes, zero ticks metálicos)
fx = vazio()
coloca(fx, grave_organico(0.45, 92, 42), 0.02, 0.20)
cortes = [3.74, 9.82, 15.87, 23.07, 26.62]
for idx, c in enumerate(cortes):
    coloca(fx, whoosh_grave(0.38, "subida" if idx % 2 == 0 else "descida"), c, 0.11)
coloca(fx, grave_organico(0.50, 88, 40), 26.80, 0.22)

mix = mus + fx
mix[:, 0] += voz
mix[:, 1] += voz

pk = np.max(np.abs(mix))
if pk > 0.92:
    mix = np.tanh(mix / pk * 1.45) / 1.45
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89

wavfile.write("assets/audio/mix.wav", SR, mix.astype(np.float32))

# Normalização final para -14 LUFS / -1.5 dBTP
subprocess.run(
    [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        "assets/audio/mix.wav",
        "-af",
        "loudnorm=I=-14:TP=-1.5:LRA=9",
        "-ar",
        str(SR),
        "-ac",
        "2",
        "-c:a",
        "pcm_s16le",
        "assets/audio/master.wav",
    ],
    check=True,
)
print("mix.wav + master.wav ok:", mix.shape, "dur:", round(len(mix) / SR, 2), "s")
