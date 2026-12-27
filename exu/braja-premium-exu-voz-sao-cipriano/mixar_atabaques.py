"""Mixa as narrações da voz São Cipriano com os atabaques do Google Flow Music (sem sinos)."""
import subprocess
from pathlib import Path
import numpy as np
import scipy.signal as sig
from scipy.io import wavfile

SR = 48000
BASE = Path("/caminho/do/projeto")
OUT = BASE / "braja-premium-exu-voz-sao-cipriano"
ATABAQUES = BASE / "braja-premium-exu-v3/assets/audio/flow_heavier_atabaques.m4a"


def passa_alta(x, f, ordem=2):
    b, a = sig.butter(ordem, f / (SR / 2), btype="high")
    return sig.lfilter(b, a, x)


def passa_baixa(x, f, ordem=2):
    b, a = sig.butter(ordem, f / (SR / 2), btype="low")
    return sig.lfilter(b, a, x)


def mixar(slug: str, flow_offset: float, music_gain: float, duck_depth: float):
    voz_wav = OUT / f"Braja-Premium-Exu-{slug}-voz-Sao-Cipriano.wav"
    raw_v = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(voz_wav), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    v = np.frombuffer(raw_v, dtype=np.float32).astype(np.float64)
    # Preserva o grave natural da voz São Cipriano (highpass 65 Hz)
    v = passa_alta(v, 65, 2)
    v = np.tanh(v * 1.25) / 1.25
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.82

    lead_in = 0.35
    tail_out = 2.0
    dur = lead_in + (len(v) / SR) + tail_out
    n_total = int(dur * SR)

    voz = np.zeros(n_total, dtype=np.float64)
    i0 = int(lead_in * SR)
    voz[i0 : i0 + len(v)] = v[: n_total - i0]

    raw_m = subprocess.run(
        [
            "ffmpeg", "-v", "error",
            "-ss", str(flow_offset),
            "-i", str(ATABAQUES),
            "-t", f"{dur:.3f}",
            "-ac", "2", "-ar", str(SR), "-f", "f32le", "-",
        ],
        capture_output=True,
        check=True,
    ).stdout
    m = np.frombuffer(raw_m, dtype=np.float32).astype(np.float64).reshape(-1, 2)
    mus = np.zeros((n_total, 2), dtype=np.float64)
    nm = min(len(m), n_total)
    mus[:nm] = m[:nm]
    mus[:, 0] = passa_baixa(mus[:, 0], 8200, 2)
    mus[:, 1] = passa_baixa(mus[:, 1], 8200, 2)
    mus = mus / (np.max(np.abs(mus)) + 1e-9) * 0.50

    t = np.arange(n_total) / SR
    vol = np.ones(n_total)
    vol *= np.clip(t / 0.22, 0, 1) ** 0.7
    vol *= np.clip((dur - t) / 1.30, 0, 1) ** 1.3
    mus *= vol[:, None]

    # Ducking suave guiado pela voz
    amp = np.abs(voz)
    atk = np.exp(-1 / (0.015 * SR))
    rel = np.exp(-1 / (0.26 * SR))
    env = np.empty_like(amp)
    acc = 0.0
    for i, a in enumerate(amp):
        coef = atk if a > acc else rel
        acc = coef * acc + (1 - coef) * a
        env[i] = acc
    env = env / (np.percentile(env, 97) + 1e-9)
    duck = 1.0 - duck_depth * np.clip(env, 0, 1) ** 0.85
    mus *= duck[:, None]
    mus *= music_gain

    mix = mus.copy()
    mix[:, 0] += voz
    mix[:, 1] += voz
    pk = np.max(np.abs(mix))
    if pk > 0.92:
        mix = np.tanh(mix / pk * 1.40) / 1.40
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89

    raw_out = OUT / f"mix-{slug}-tmp.wav"
    master_wav = OUT / f"Braja-Premium-Exu-{slug}-mix-Sao-Cipriano.wav"
    master_mp3 = OUT / f"Braja-Premium-Exu-{slug}-mix-Sao-Cipriano.mp3"
    wavfile.write(str(raw_out), SR, mix.astype(np.float32))

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_out),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=9",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(master_wav),
        ],
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(master_wav),
            "-b:a", "192k", str(master_mp3),
        ],
        check=True,
    )
    raw_out.unlink(missing_ok=True)
    print(f"[{slug}] mix OK: {dur:.2f}s -> {master_mp3.name}")


def main():
    mixar("v3", flow_offset=17.3, music_gain=0.46, duck_depth=0.60)
    mixar("openmotion", flow_offset=43.2, music_gain=0.46, duck_depth=0.62)


if __name__ == "__main__":
    main()
