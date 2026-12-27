#!/bin/bash
# roda NO DESKTOP: folha de quadros de cada filmagem, com o tempo escrito
cd "$(dirname "$0")/../originais"; mkdir -p ../provas
um(){ f=$1; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"); d=${d%.*}; r=2; [ "$d" -gt 20 ] && r=1; n=$(basename "$f"|cut -c1-13)
nice ffmpeg -v error -y -hwaccel none -i "$f" -vf "fps=$r,scale=200:-2,drawtext=text='%{pts}':x=4:y=4:fontsize=22:fontcolor=yellow:box=1:boxcolor=black,tile=12x6" -frames:v 1 -q:v 4 ../provas/v-$n.jpg; echo "$f $d"; }
export -f um; ls *.MOV *.mov | xargs -P4 -I{} bash -c 'um {}'
