#!/bin/bash
# no desktop: junta as partes e o som; 4 arquivos: com foto e sem foto, nas duas versoes
cd "$(dirname "$0")";mkdir -p ../entrega;cd partes
faz(){ printf "file 'a.mp4'\nfile 'b.mp4'\nfile '$2.mp4'\nfile 'c.mp4'\nfile 'd.mp4'\nfile '$3.mp4'\n">l-$1.txt
o=../../entrega/Reel-223-contas-v2-$1.mp4;ffmpeg -v error -y -f concat -safe 0 -i l-$1.txt -i ../../mix/reel.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 21 -maxrate 7M -bufsize 14M -threads 5 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart $o
echo "$1 $(ffprobe -v error -select_streams v -count_packets -show_entries format=duration,size:stream=width,height,nb_read_packets -of csv=p=0 $o|tr '\n' ' ') $(ffmpeg -v error -xerror -i $o -f null - && echo integro)"; }
(faz com-foto-whatsapp mf fw;faz sem-foto-whatsapp m fw)& (faz com-foto-tiktok-shop mf fl;faz sem-foto-tiktok-shop m fl)& wait
