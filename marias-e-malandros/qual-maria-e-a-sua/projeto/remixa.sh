#!/bin/bash
# refaz só o som de um vídeo pronto, sem mexer na imagem. uso: bash remixa.sh loja|whats
cd "$(dirname "$0")"; k=$1; [ $k = loja ] && o=../entrega/tiktok-shop/qual-maria-tiktok-shop.mp4 || o=../entrega/whatsapp/qual-maria-whatsapp.mp4
nice python3 som_maria.py $k && ffmpeg -nostdin -v error -y -i $o -i provas/$k.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest /var/tmp/mix-$k.mp4 && mv /var/tmp/mix-$k.mp4 $o
