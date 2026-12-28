#!/bin/bash
# junta os trechos gravados e o som. uso: bash junta-arrebentou.sh loja whats
cd "$(dirname "$0")"; T=/var/tmp; mkdir -p ../entrega-v13/tiktok-shop ../entrega-v13/whatsapp
um(){ v=$1; [ $v = loja ] && { o=../entrega-v13/tiktok-shop/a-guia-arrebentou-tiktok-shop.mp4; f=gel; } || { o=../entrega-v13/whatsapp/a-guia-arrebentou-whatsapp.mp4; f=gew; }
{ for a in $(cat $T/partes-ge.txt); do echo "file '$T/troca5-ge-$a.mkv'"; done; echo "file '$T/troca5-$f-1854.mkv'"; } > $T/lista-ge-$v.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $T/lista-ge-$v.txt -i provas/arr-$v.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 21 -maxrate 1350k -bufsize 2700k -r 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -movflags +faststart -shortest $o; ls -la $o; }; for v in "$@"; do um $v; done
