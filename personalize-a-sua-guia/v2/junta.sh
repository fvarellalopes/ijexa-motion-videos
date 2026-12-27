#!/bin/bash
# no desktop: junta imagem e som. uso: bash junta.sh loja whats
cd "$(dirname "$0")"; # trecho refeito (título de Sequência) entra por cima da gravação
um(){ v=$1; [ $v = loja ] && r=482 || r=470; [ $v = loja ] && o=../entrega-v2/tiktok-shop/personalize-v2-tiktok-shop.mp4 || o=../entrega-v2/whatsapp/personalize-v2-whatsapp.mp4
nice ffmpeg -nostdin -v error -y -i /var/tmp/troca2-$v.mkv -i provas/$v.wav -i /var/tmp/troca2-$v-$r.mkv -filter_complex "[2:v]setpts=PTS-STARTPTS+$r/30/TB[s];[0:v][s]overlay=eof_action=pass:format=yuv420[o]" -map '[o]' -map 1:a -c:v libx264 -preset slow -crf 20 -maxrate 2500k -bufsize 5000k -threads 5 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -movflags +faststart -shortest $o; ls -la $o; }; for v in "$@"; do um $v & done; wait
