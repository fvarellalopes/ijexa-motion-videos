#!/bin/bash
# no desktop: junta imagem e som. uso: bash junta.sh loja whats
cd "$(dirname "$0")"; # trechos refeitos (quadro inicial-final) entram por cima da gravação
um(){ v=$1; [ $v = loja ] && r=1015-1077 || r=1031-1101; [ $v = loja ] && o=../entrega/tiktok-shop/personalize-tiktok-shop.mp4 || o=../entrega/whatsapp/personalize-whatsapp.mp4
s=/var/tmp/troca-$v-${r%-*}.mkv; nice ffmpeg -nostdin -v error -y -i /var/tmp/troca-$v.mkv -i provas/$v.wav -i $s -filter_complex "[2:v]setpts=PTS-STARTPTS+${r%-*}/30/TB[s];[0:v][s]overlay=eof_action=pass:format=yuv420[o]" -map '[o]' -map 1:a -c:v libx264 -preset slow -crf 19 -maxrate 3000k -bufsize 6000k -threads 5 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest $o; ls -la $o; }; for v in "$@"; do um $v & done; wait
