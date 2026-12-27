#!/bin/bash
# no desktop: junta imagem e som. uso: bash junta.sh loja whats
cd "$(dirname "$0")"
um(){ v=$1; [ $v = loja ] && o=../entrega-v4/tiktok-shop/personalize-v4-tiktok-shop.mp4 || o=../entrega-v4/whatsapp/personalize-v4-whatsapp.mp4
nice ffmpeg -nostdin -v error -y -i /var/tmp/troca4-$v.mkv -i provas/$v.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 20 -maxrate 2200k -bufsize 4400k -threads 5 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -movflags +faststart -shortest $o; ls -la $o; }; for v in "$@"; do um $v & done; wait
