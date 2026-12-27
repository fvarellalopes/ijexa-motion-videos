#!/bin/bash
# roda no desktop: junta imagem e som. WhatsApp usa o som exato da v4; loja termina em "para 2027?"
set -e; cd "$(dirname "$0")/.."
ffmpeg -v error -y -i saida/mudo.mp4 -i ../ref/Reel-1-Virada-2027-v4.mp4 -map 0:v -map 1:a -c copy -movflags +faststart saida/Reel-1-Virada-2027-v8-whatsapp.mp4
python3 scripts/audio_loja_v8.py >/dev/null
M=$(ffmpeg -hide_banner -i saida/final-loja.wav -af loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
v(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i saida/mudo-tiktok-shop.mp4 -i saida/final-loja.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.8:LRA=11:linear=true:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset),aresample=48000" -c:a aac -b:a 192k -movflags +faststart saida/Reel-1-Virada-2027-v8-tiktok-shop.mp4
