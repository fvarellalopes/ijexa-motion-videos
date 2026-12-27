"""Gera locução e pontos de corte locais, sem chamadas externas."""
from difflib import SequenceMatcher
from pathlib import Path
import json
import sys

from kokoro_onnx import Kokoro
import numpy as np
import onnxruntime as ort
import soundfile as sf
from PIL import ImageFont

BASE = Path(__file__).resolve().parent
CACHE = Path.home() / ".cache/hyperframes/tts"
LANGUAGE = "pt-br"
TARGET_RMS = 10 ** (-19 / 20)
CAPTION_FONT = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 51)
CAPTION_WIDTH = 865


def lines_for(text):
    lines = [""]
    for word in text.split():
        candidate = f"{lines[-1]} {word}".strip()
        if CAPTION_FONT.getlength(candidate) > CAPTION_WIDTH:
            lines.append(word)
        else:
            lines[-1] = candidate
    return lines


BREAKS = {
    "Na Guia Premium Vovó Catarina,": True,
    "No Brajá Premium de Omolu e Obaluaê,": True,
    "A Guia Luxo Oxum em amarelo e dourado": True,
    "Na Guia Luxo Zé Pilintra,": True,
    "Na Guia Luxo de Exu,": True,
    "Na Guia Luxo Rosa Branca,": True,
    "Na Guia Luxo Oxóssi,": True,
}


def align_split(model, text, left, timings, duration, samples, rate):
    if timings:
        phonemes = model.tokenizer.known(model.tokenizer.phonemize(text, LANGUAGE))
        prefix = model.tokenizer.known(model.tokenizer.phonemize(left, LANGUAGE))
        align = SequenceMatcher(a=prefix, b=phonemes, autojunk=False)
        matches = [m for m in align.get_matching_blocks() if m.size]
        if matches and sum(m.size for m in matches) >= 0.82 * len(prefix):
            boundary = max(m.b + m.size for m in matches)
            lookup = SequenceMatcher(a=phonemes, b="".join(t.token for t in timings), autojunk=False)
            indices = [m.b + min(m.size, boundary - m.a) for m in lookup.get_matching_blocks() if m.size and m.a < boundary]
            if indices and max(indices) < len(timings):
                candidate = timings[max(indices)].start
                if 0.55 < candidate < duration - 0.55:
                    return candidate

    guess = duration * (len(left) / len(text))
    low = max(0.55, guess - 0.25)
    high = min(duration - 0.55, guess + 0.25)
    points = np.arange(low, high, 0.015)
    return float(min(points, key=lambda pos: float(np.mean(samples[int(pos*rate)-240:int(pos*rate)+240] ** 2)))) if len(points) else guess


def captions_for(model, text, timings, samples, rate):
    duration = len(samples) / rate
    lines = lines_for(text)
    if len(lines) <= 2:
        return [{"at": 0, "end": duration, "lines": lines}]
    left = next((prefix for prefix in BREAKS if text.startswith(prefix)), None)
    if left is None:
        words = text.split()
        splits = [" ".join(words[:idx]) for idx in range(2, len(words)-2)]
        viable = [part for part in splits if len(lines_for(part)) <= 2 and len(lines_for(text[len(part):].strip())) <= 2]
        left = min(viable, key=lambda part: abs(2 * len(part) - len(text)))
    right = text[len(left):].strip()
    assert len(lines_for(left)) <= 2 and len(lines_for(right)) <= 2
    at = align_split(model, text, left, timings, duration, samples, rate)
    return [{"at": 0, "end": at, "lines": lines_for(left)},
            {"at": at, "end": duration, "lines": lines_for(right)}]


def main():
    scripts = json.loads((BASE.parent / "roteiros.json").read_text())
    selection = set(sys.argv[1:]) or {script["id"] for script in scripts}
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(str(CACHE / "models/kokoro-v1.0.onnx"),
                                   sess_options=options, providers=["CPUExecutionProvider"])
    model = Kokoro.from_session(session, str(CACHE / "voices/voices-v1.0.bin"))
    print(f"Tempos de fonema disponíveis: {model.has_timings}", flush=True)
    shared = {}
    for script in scripts:
        if script["id"] not in selection:
            continue
        folder = BASE / "audio" / script["id"]
        folder.mkdir(parents=True, exist_ok=True)
        sentences = [line for product in script["sequencia"] for line in product["locucao"]]
        sentences.append(script["cta"]["locucao"])
        output = []
        for index, text in enumerate(sentences):
            wav_path = folder / f"{index + 1:02d}.wav"
            if text not in shared:
                spoken = text.replace("WhatsApp", "Uótsap")
                audio, rate, timings = model.create_timed(spoken, voice="pf_dora", speed=0.97, lang=LANGUAGE)
                rms = np.sqrt(np.mean(audio ** 2))
                peak = np.max(np.abs(audio))
                if rms <= 0.002:
                    raise ValueError(f"Locução vazia: {text}")
                audio *= min(TARGET_RMS / rms, 0.86 / peak)
                fade = int(rate * 0.009)
                audio[:fade] *= np.linspace(0, 1, fade)
                audio[-fade:] *= np.linspace(1, 0, fade)
                caps = captions_for(model, text, timings, audio, rate)
                shared[text] = audio, rate, caps
            audio, rate, caps = shared[text]
            sf.write(wav_path, audio, rate, subtype="PCM_16")
            output.append({"text": text, "file": wav_path.name, "duration": len(audio) / rate, "cues": caps})
        (folder / "falas.json").write_text(json.dumps(output, ensure_ascii=False, indent=2))
        print(script["id"], [round(clip["duration"], 2) for clip in output], flush=True)


if __name__ == "__main__":
    main()
