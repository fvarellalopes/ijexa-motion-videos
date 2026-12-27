"""Gera a locução e os tempos com Kokoro em português, a partir de roteiro.json."""
import json
from pathlib import Path
import subprocess

from kokoro_onnx import Kokoro
import numpy as np
import onnxruntime as ort
import soundfile as sf

ROOT = Path(__file__).resolve().parent
CACHE = Path.home() / ".cache/hyperframes/tts"
RATE = 24_000

def preparar_voz():
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(
        str(CACHE / "models/kokoro-v1.0.onnx"),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    return Kokoro.from_session(session, str(CACHE / "voices/voices-v1.0.bin"))

def ajustar_velocidade(audio, fator):
    if fator <= 1.0:
        return audio
    changed = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1",
         "-i", "pipe:0", "-af", f"atempo={fator:.5f}", "-f", "f32le", "pipe:1"],
        input=audio.astype("<f4").tobytes(),
    )
    return np.frombuffer(changed, dtype="<f4").copy()

def main():
    roteiro = json.loads((ROOT / "roteiro.json").read_text())
    voz = preparar_voz()
    track = np.zeros(roteiro[-1]["fim"] * RATE, dtype=np.float32)
    captions = []
    for i, scene in enumerate(roteiro):
        takes = []
        for lines in scene["falas"]:
            text = " ".join(lines)
            samples, rate = voz.create(text, voice="ef_dora", speed=1.02, lang="pt-br")
            assert rate == RATE and len(samples)
            window = np.flatnonzero(np.abs(samples) > 0.003)
            samples = samples[max(0, window[0] - 300):window[-1] + 650].copy()
            rms = np.sqrt(np.mean(samples ** 2))
            samples *= min(.105 / rms, .81 / np.max(np.abs(samples)))
            fade = np.linspace(0, 1, 240)
            samples[:len(fade)] *= fade
            samples[-len(fade):] *= fade[::-1]
            takes.append((lines, samples))
        lead = .22
        gap = .13
        tail = .23 if i < 6 else .85
        available = scene["fim"] - scene["inicio"] - lead - tail - gap * (len(takes) - 1)
        factor = max(1, sum(len(s) / RATE for _, s in takes) / available)
        print(i + 1, "atempo", round(factor, 2), flush=True)
        if factor > 1.25:
            raise ValueError(f"Revise a fala da cena {i+1}; ritmo rápido demais.")
        cursor = round((scene["inicio"] + lead) * RATE)
        for lines, samples in takes:
            samples = ajustar_velocidade(samples, factor)
            end = cursor + len(samples)
            assert end <= scene["fim"] * RATE
            track[cursor:end] = samples
            captions.append({
                "inicio": round(cursor / RATE, 3),
                "fim": round(min(end / RATE + .10, scene["fim"] - .05), 3),
                "linhas": lines,
            })
            cursor = end + round(gap * RATE)
    from io import BytesIO
    buffer = BytesIO()
    sf.write(buffer, track, RATE, format="WAV", subtype="PCM_16")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "wav", "-i", "pipe:0", "-af",
         "loudnorm=I=-16:TP=-2:LRA=8", "-ar", "48000", str(ROOT / "assets/narracao.wav")],
        input=buffer.getvalue(), check=True,
    )
    (ROOT / "legendas-tempos.json").write_text(json.dumps(captions, ensure_ascii=False, indent=2)+"\n")

if __name__ == "__main__":
    main()
