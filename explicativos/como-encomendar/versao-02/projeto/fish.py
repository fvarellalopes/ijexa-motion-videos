"""Solicita fala ao modelo gratuito do Fish Audio. A chave fica no cofre."""
from pathlib import Path
import json
import os
from urllib.request import Request, urlopen

FISH_MODEL = "s2.1-pro-free"
LETICIA = "ID_REMOVIDO"
SONIA = "ID_REMOVIDO"

def gerar(texto, voz, destino):
    if destino.exists() and destino.stat().st_size > 4096:
        return
    key = Path(os.environ["FISH_KEY_FILE"]).read_text().strip()
    body = {
        "text": texto, "reference_id": voz, "format": "wav", "sample_rate": 44100,
        "latency": "normal", "temperature": 0.72,
    }
    req = Request("https://api.fish.audio/v1/tts",
        data=json.dumps(body,ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Model": FISH_MODEL, "Authorization": "Bearer "+key},
        method="POST")
    with urlopen(req,timeout=60) as response:
        audio = response.read()
    assert audio.startswith(b"RIFF") and audio[8:12] == b"WAVE" and len(audio)>4096
    destino.write_bytes(audio)

if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    from urllib.error import HTTPError

    root = Path(__file__).resolve().parent
    scenes = json.loads((root/"roteiro.json").read_text())
    takes = root/"tomadas"
    takes.mkdir(parents=True,exist_ok=True)
    instruction = "[português brasileiro, tom próximo e caloroso, ritmo natural de conversa, sorriso discreto]"
    def cena(i, scene):
        text = " ".join(" ".join(lines) for lines in scene["falas"])
        path = takes/f"{i:02}.wav"
        try:
            gerar(f"{instruction} {text}", LETICIA, path)
        except HTTPError as error:
            raise RuntimeError(f"Fish Audio retornou HTTP {error.code} na cena {i}.") from None
        print(i, path.stat().st_size, flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(cena,i,s) for i,s in enumerate(scenes,1)]
        for job in jobs:
            job.result()
