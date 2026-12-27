#!/bin/bash
# junta os trechos gravados e o som. uso: bash junta-joao.sh loja whats
cd "$(dirname "$0")"; T=/var/tmp; mkdir -p ../entrega-v8/tiktok-shop ../entrega-v8/whatsapp
um(){ v=$1; [ $v = loja ] && { o=../entrega-v8/tiktok-shop/a-guia-do-joao-tiktok-shop.mp4; f=hjl; } || { o=../entrega-v8/whatsapp/a-guia-do-joao-whatsapp.mp4; f=hjw; }
{ for a in $(cat $T/partes-hj.txt); do echo "file '$T/troca5-hj-$a.mkv'"; done; echo "file '$T/troca5-$f-2937.mkv'"; } > $T/lista-hj-$v.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $T/lista-hj-$v.txt -i provas/joao-$v.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 21 -maxrate 1350k -bufsize 2700k -r 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -movflags +faststart -shortest $o; ls -la $o; }; for v in "$@"; do um $v; done
