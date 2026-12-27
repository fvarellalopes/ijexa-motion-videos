#!/usr/bin/env python3
"""Generate only revised first narration blocks for the catalog projects."""
from __future__ import annotations

import base64
import concurrent.futures
import json
import os
import pathlib
import time
import urllib.error
import urllib.request
import wave

REPO = pathlib.Path(__file__).resolve().parents[1]
CATALOG = REPO / "projetos-editaveis" / "catalogo-videos"
PROJECTS = CATALOG / "produtos"
BASE = CATALOG / "roteiros-base.json"
OPENINGS = CATALOG / "aberturas.json"
PROGRESS = CATALOG / "revisao-audio-progresso.json"
VOICE = "ID_REMOVIDO"
MODEL = "s3-pro-free"
MAX_WORKERS = 4
COMPLETED = {
    "guia-luxo-3-fios-pombagira-cigana-sete-saias",
    "guia-premium-maria-navalha",
}


def synthesize(job: tuple[dict, str, str], key: str) -> dict:
    product, text, url = job
    audio_dir = PROJECTS / product["slug"] / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    audio_path = audio_dir / "bloco-01.wav"
    timing_path = audio_dir / "bloco-01-tempos.json"
    last_error = "unknown"
    for attempt in range(4):
        payload = {
            "text": text,
            "reference_id": VOICE,
            "format": "pcm",
            "sample_rate": 44100,
            "language": "pt-BR",
            "latency": "normal",
        }
        request = urllib.request.Request(
            "https://api.fish.audio/v1/tts/stream/with-timestamp",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "Accept": "text/event-stream",
                "model": MODEL,
            },
        )
        try:
            raw = bytearray()
            events = {}
            with urllib.request.urlopen(request, timeout=120) as response:
                if response.headers.get_content_type() != "text/event-stream":
                    raise RuntimeError("unexpected response format")
                for line in response:
                    if not line.startswith(b"data: "):
                        continue
                    event = json.loads(line[6:])
                    raw.extend(base64.b64decode(event.get("audio_base64", "")))
                    if event.get("alignment") is not None:
                        events[event.get("chunk_seq", 0)] = {
                            name: value for name, value in event.items()
                            if name != "audio_base64"
                        }
            if not raw or not events:
                raise RuntimeError("incomplete timestamped audio")
            temp_audio = audio_path.with_suffix(".wav.tmp")
            temp_timing = timing_path.with_suffix(".json.tmp")
            with wave.open(str(temp_audio), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(44100)
                audio.writeframes(raw)
            temp_timing.write_text(
                json.dumps([events[index] for index in sorted(events)], ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            os.replace(temp_audio, audio_path)
            os.replace(temp_timing, timing_path)
            return {"slug": product["slug"], "status": "generated", "bytes": len(raw), "url": url}
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, ValueError) as error:
            last_error = f"{type(error).__name__}:{getattr(error, 'code', '')}"
            time.sleep(2 ** attempt)
    raise RuntimeError(f"{product['slug']}: {last_error}")


def main() -> None:
    products = json.loads(BASE.read_text(encoding="utf-8"))
    openings = json.loads(OPENINGS.read_text(encoding="utf-8"))
    jobs = []
    for product in products:
        if product["slug"] in COMPLETED:
            continue
        opening = openings.get(product["slug"])
        if not opening or opening["product_page"] != product.get("url"):
            raise SystemExit(f"Opening/source mismatch: {product['slug']}")
        project = PROJECTS / product["slug"]
        if not project.is_dir() or not (project / "audio/bloco-02.wav").exists():
            raise SystemExit(f"Missing editable project or retained narration: {product['slug']}")
        if opening["opening"] != product["audio_blocks"][0] or not (project / "audio/bloco-01.wav").exists() or not (project / "audio/bloco-01-tempos.json").exists():
            jobs.append((product, opening["opening"], product["url"]))

    byte_count = sum(len(text.encode("utf-8")) for _, text, _ in jobs)
    conservative_cost = byte_count * 15 / 1_000_000
    if conservative_cost > 2.0:
        raise SystemExit(f"The $2.00 approved cap would be exceeded: ${conservative_cost:.2f}")
    if not jobs:
        print("All opening blocks already match their source project text.")
        return
    key_file = os.environ.get("IJEXA_FISH_KEY_FILE")
    if not key_file:
        raise SystemExit("Configure IJEXA_FISH_KEY_FILE com o caminho seguro da chave.")
    key = pathlib.Path(key_file).read_text(encoding="utf-8").strip()
    if not key:
        raise SystemExit("Vault key is empty")

    results = []
    updated = {product["slug"]: text for product, text, _ in jobs}
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(synthesize, job, key): job for job in jobs}
        for future in concurrent.futures.as_completed(futures):
            try:
                result = future.result()
                results.append(result)
            except Exception as error:
                result = {"slug": futures[future][0]["slug"], "status": "failed", "error": type(error).__name__}
                results.append(result)
                failures.append(result["slug"])
            PROGRESS.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"{result['slug']} {result['status']}", flush=True)

    if failures:
        raise SystemExit(f"Audio not complete: {len(failures)} failed")
    for product in products:
        if product["slug"] in updated:
            product["audio_blocks"][0] = updated[product["slug"]]
    temp_base = BASE.with_suffix(".json.tmp")
    temp_base.write_text(json.dumps(products, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp_base, BASE)
    print(f"Generated {len(results)} first blocks; {byte_count} input bytes; conservative paid-rate estimate ${conservative_cost:.2f}.")


if __name__ == "__main__":
    main()
