#!/bin/bash
# folha de quadros do vídeo pronto, em 360 px. uso: bash quadros5.sh arquivo.mp4 saida.jpg t1 t2 ...
cd "$(dirname "$0")"; f=$1; o=$2; shift 2; d=$(mktemp -d); i=0
for t in "$@"; do i=$((i+1)); ffmpeg -nostdin -v error -y -ss $t -i $f -frames:v 1 -vf scale=360:-2 $d/$(printf %02d $i).png; done
python3 - "$d" "$o" "$@" <<'P'
import sys,glob
from PIL import Image,ImageDraw
d,o,*ts=sys.argv[1:]; fs=sorted(glob.glob(d+'/*.png')); c=7; S=Image.new('RGB',(c*366,((len(fs)-1)//c+1)*646),'gray')
for i,f in enumerate(fs): m=Image.open(f).convert('RGB'); ImageDraw.Draw(m).rectangle((0,0,44,14),fill='black'); ImageDraw.Draw(m).text((4,2),ts[i],fill='yellow'); S.paste(m,((i%c)*366,(i//c)*646))
S.save(o,quality=88)
P
