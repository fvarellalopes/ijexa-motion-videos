#!/bin/bash
# junta os trechos gravados e o som. uso: bash junta.sh loja whats
cd "$(dirname "$0")"; T=/var/tmp; mkdir -p ../entrega-v7/tiktok-shop ../entrega-v7/whatsapp
um(){ v=$1; [ $v = loja ] && o=../entrega-v7/tiktok-shop/pombagira-tiktok-shop.mp4 || o=../entrega-v7/whatsapp/pombagira-whatsapp.mp4
{ for a in $(cat $T/partes.txt); do echo "file '$T/troca5-loja-$a.mkv'"; done; echo "file '$T/troca5-$v-2130.mkv'"; } > $T/lista-$v.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $T/lista-$v.txt -i provas/$v.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 21 -maxrate 1900k -bufsize 3800k -r 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -movflags +faststart -shortest $o; ls -la $o; }; for v in "$@"; do um $v; done
