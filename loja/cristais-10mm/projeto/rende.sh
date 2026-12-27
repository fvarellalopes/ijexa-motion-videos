#!/bin/bash
# gera os 8 vídeos (2 por vez), mistura o som e registra o tempo
um(){ python3 videos.py render $1 $2 && python3 som.py $1 $2 && echo "ok $1 $2 $(date +%T)"; }
export -f um
for v in capa tir cav tran; do echo "$v"; echo "$v --loja"; done | xargs -P2 -I{} bash -c 'um {}'
echo FIM
