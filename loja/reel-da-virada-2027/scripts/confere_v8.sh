#!/bin/bash
# roda no desktop: confere os MP4 prontos
cd "$(dirname "$0")/../saida"
um(){ f=Reel-1-Virada-2027-v8-$1.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,pix_fmt -show_entries format=size,duration -of compact $f
ffmpeg -v error -xerror -i $f -f null - && echo "$1 decodifica sem erro"
ffmpeg -hide_banner -i $f -vn -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):' | tail -2
ffmpeg -v error -y -i $f -vf "fps=1,scale=216:-2,tile=10x4" -frames:v 1 folha-final-$1.jpg; }
um whatsapp & um tiktok-shop & wait
f=Reel-1-Virada-2027-v8-whatsapp.mp4
for t in 9 16; do ffmpeg -v error -y -ss $t -i $f -frames:v 1 -q:v 2 quadro-${t}s.jpg; done
ffmpeg -v error -y -i quadro-9s.jpg -i quadro-16s.jpg -filter_complex hstack,scale=1440:-2 quadros-9s-e-16s.jpg
for x in ../../ref/Reel-1-Virada-2027-v4.mp4 $f; do ffmpeg -v error -i $x -map 0:a -c copy -f md5 -; done
