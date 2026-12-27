#!/bin/bash
# junta os trechos gravados e o som. uso: bash junta.sh loja whats
# ordem: mãos 0–8 s, trecho comum 8–40 s, mãos 40–44,5 s, final 44,5–49,5 s da versão
cd "$(dirname "$0")"; T=/var/tmp; mkdir -p ../entrega-v5/tiktok-shop ../entrega-v5/whatsapp
um(){ v=$1; [ $v = loja ] && o=../entrega-v5/tiktok-shop/conexao-tiktok-shop.mp4 || o=../entrega-v5/whatsapp/conexao-whatsapp.mp4
printf "file '%s'\n" $T/troca5-maos1-0.mkv $T/troca5-maos1-120.mkv $T/troca5-loja-240.mkv $T/troca5-loja-480.mkv $T/troca5-loja-720.mkv $T/troca5-loja-960.mkv $T/troca5-maos2-0.mkv $T/troca5-$v-1335.mkv > $T/lista-$v.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $T/lista-$v.txt -i provas/$v.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 20 -maxrate 2200k -bufsize 4400k -r 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -movflags +faststart -shortest $o; ls -la $o; }; for v in "$@"; do um $v; done
