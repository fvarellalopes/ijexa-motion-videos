#!/usr/bin/env python3
"""Prepare local product assets and Fish Audio phrase blocks for the catalog."""
import base64
import concurrent.futures
import argparse
import json
import pathlib
import time
import urllib.parse
import urllib.error
import urllib.request
import wave

ROOT = pathlib.Path(__file__).resolve().parent
PRODUCTS = json.loads((ROOT / "roteiros-base.json").read_text())
KEY = pathlib.Path(
    "/caminho/da/chave/.vault/"
    "AGENTE/FISH_AUDIO_API_KEY"
)
VOICE = "ID_REMOVIDO"
MODEL = "s2.1-pro"
MAX_WORKERS = 4


def download(url, path):
    if path.exists() and path.stat().st_size > 1000:
        return "cached"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=40) as response:
        data = response.read()
    if len(data) < 1000:
        raise RuntimeError("empty or invalid media")
    path.write_bytes(data)
    return "downloaded"


def synthesize(job):
    product, index, text = job
    out = ROOT / "produtos" / product["slug"] / "audio"
    out.mkdir(parents=True, exist_ok=True)
    audio_path = out / f"bloco-{index:02}.wav"
    alignment_path = out / f"bloco-{index:02}-tempos.json"
    if audio_path.exists() and alignment_path.exists():
        return product["slug"], index, "cached", audio_path.stat().st_size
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
            "Authorization": f"Bearer {KEY.read_text().strip()}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "model": MODEL,
        },
    )
    last_error = "unknown error"
    for attempt in range(4):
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
                            key: value for key, value in event.items()
                            if key != "audio_base64"
                        }
            if not raw or not events:
                raise RuntimeError("incomplete timestamped audio")
            with wave.open(str(audio_path), "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(44100)
                audio.writeframes(raw)
            alignment_path.write_text(json.dumps([events[k] for k in sorted(events)], ensure_ascii=False, indent=2))
            return product["slug"], index, "generated", len(raw)
        except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, ValueError) as error:
            last_error = f"{type(error).__name__}: {getattr(error, 'code', '')}"
            time.sleep(2 ** attempt)
    raise RuntimeError(f"{product['slug']} block {index}: {last_error}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", help="produce only one catalog slug")
    parser.add_argument("--include-no-photos", action="store_true", help="also generate voice blocks for products without photos")
    args = parser.parse_args()
    eligible = [p for p in PRODUCTS if (p["images"] or args.include_no_photos) and p["slug"] not in {
        "guia-luxo-3-fios-pombagira-cigana-sete-saias", "guia-premium-maria-navalha"
    }]
    if args.slug:
        eligible = [p for p in eligible if p["slug"] == args.slug]
        if not eligible:
            raise SystemExit("Requested product is not in the photo-ready queue.")
    results = []
    jobs = []
    for product in eligible:
        folder = ROOT / "produtos" / product["slug"]
        images = folder / "assets"
        images.mkdir(parents=True, exist_ok=True)
        image_paths = []
        for i, url in enumerate(product["images"][:3], 1):
            suffix = pathlib.PurePosixPath(urllib.parse.urlparse(url).path).suffix or ".jpg"
            path = images / f"galeria-{i}{suffix}"
            try:
                download(url, path)
                image_paths.append(str(path))
            except Exception as error:
                results.append({"slug": product["slug"], "kind": "image", "index": i,
                                "status": "failed", "detail": type(error).__name__})
        product["local_images"] = image_paths
        for i, text in enumerate(product["audio_blocks"], 1):
            jobs.append((product, i, text))
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(synthesize, job): job for job in jobs}
        for future in concurrent.futures.as_completed(futures):
            job = futures[future]
            try:
                slug, index, status, byte_count = future.result()
                results.append({"slug": slug, "kind": "audio", "index": index,
                                "status": status, "bytes": byte_count})
            except Exception as error:
                results.append({"slug": job[0]["slug"], "kind": "audio", "index": job[1],
                                "status": "failed", "detail": str(error)})
            if len(results) % 25 == 0:
                (ROOT / "progresso-audio.json").write_text(
                    json.dumps(results, ensure_ascii=False, indent=2))
    (ROOT / "progresso-audio.json").write_text(json.dumps(results, ensure_ascii=False, indent=2))
    failed = [item for item in results if item["status"] == "failed"]
    print(f"assets/audio completed: {len(results)-len(failed)}; failed: {len(failed)}")


if __name__ == "__main__":
    main()
