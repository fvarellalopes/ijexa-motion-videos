#!/bin/bash
# junta os trechos gravados e o som. uso: bash junta-arrebentou.sh loja whats
cd "$(dirname "$0")"; T=/var/tmp; mkdir -p ../entrega-v11/tiktok-shop ../entrega-v11/whatsapp
um(){ v=$1; [ $v = loja ] && { o=../entrega-v11/tiktok-shop/a-guia-arrebentou-tiktok-shop.mp4; f=gcl; } || { o=../entrega-v11/whatsapp/a-guia-arrebentou-whatsapp.mp4; f=gcw; }
{ for a in $(cat $T/partes-gc.txt); do echo "file '$T/troca5-gc-$a.mkv'"; done; echo "file '$T/troca5-$f-1794.mkv'"; } > $T/lista-gc-$v.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $T/lista-gc-$v.txt -i provas/arr-$v.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 21 -maxrate 1350k -bufsize 2700k -r 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -movflags +faststart -shortest $o; ls -la $o; }; for v in "$@"; do um $v; done
