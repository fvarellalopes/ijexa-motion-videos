#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export HF_NO_BROWSER=1 DO_NOT_TRACK=1 CI=1
hf="$HOME/.npm/_npx/b47a5b0a36a4b486/node_modules/.bin/hyperframes"
[[ "$("$hf" --version)" = "0.9.65" ]]
mkdir -p producao-motion/render producao-motion/logs

videos=(
  01-oxum-imperial
  02-brajas-premium-oxossi-ogum
  03-pombagira-tres-composicoes
  04-acabamentos-omolu-vovo-catarina
  05-sete-fios-exu-caveira-oxossi
  06-duas-guias-de-exu
  07-maria-navalha-padilha-mulambo
  08-iemanja-braja-e-guia
  09-oxum-duas-cores
  10-detalhes-oxossi-ze-pilintra
)
if [[ "$#" = "0" ]]; then set -- 02 03 04 05 06 07 08 09 10; fi
for id in "$@"; do
  name="${videos[$((10#$id - 1))]}"
  stage="$PWD/producao-motion/render"
  project="$PWD/producao-motion/projetos/$id"
  manifest="$project/montagem.json"
  out="$PWD/entregas/$name"
  master="$stage/$id-final.mp4"
  light="$stage/$id-720.mp4"
  echo "$(date +%H:%M:%S) $id render HyperFrames"
  if ! "$hf" render "$project" -o "$master" --no-low-memory-mode -w 2 -q looks --strict --frames-cache-dir off >"producao-motion/logs/render-$id-final.log" 2>&1; then
    echo "$(date +%H:%M:%S) $id nova tentativa com um worker"
    "$hf" render "$project" -o "$master" --low-memory-mode -w 1 -q looks --strict --frames-cache-dir off >"producao-motion/logs/render-$id-retry.log" 2>&1
  fi
  ffmpeg -hide_banner -loglevel error -nostdin -y -i "$master" -vf scale=720:1280:flags=lanczos -c:v libx264 -preset fast -crf 22 -threads 2 -pix_fmt yuv420p -c:a copy -movflags +faststart "$light"
  python3 - "$manifest" "$master" "$light" <<'PY'
import json
import subprocess
import sys
duration = json.load(open(sys.argv[1]))["duracao"]
for path,width,height in zip(sys.argv[2:],(1080,720),(1920,1280)):
    probe=subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",path])
    details=json.loads(probe)
    video,audio=details["streams"]
    assert (video["codec_name"],video["width"],video["height"],video["r_frame_rate"],video["pix_fmt"]) == ("h264",width,height,"30/1","yuv420p"), path
    assert audio["codec_name"] == "aac", path
    assert abs(float(details["format"]["duration"])-duration) < 0.05, path
PY
  cp -- "$master" "$out-1080.mp4"
  cp -- "$light" "$out-720.mp4"
  cp -- "$project/legenda.srt" "$out.srt"
  cp -- "$project/legenda.vtt" "$out.vtt"
  echo "$(date +%H:%M:%S) $id entregue"
done
