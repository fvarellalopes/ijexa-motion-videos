#!/bin/bash
# no PC desktop: grava 3 s das cenas 1, 4 e 6 e tira os quadros para conferir os movimentos. uso: bash testa-arr.sh
cd "$(dirname "$0")"; rm -rf provas/tq; mkdir -p provas/tq
run(){ nice -n 12 node servidor.mjs "$@" pg=arrebentou.html teto=3000 2>&1 | grep -iE "erro|fim|esgotado|rola|aviso"; }
i=0; for a in ${1:-0 660 1245}; do i=$((i+1)); rm -f /var/tmp/troca5-gt-$a.mkv; run gt p=ana v=loja a=$a z=$((a+90)) porta=$((8950+i)) & sleep .5; done; wait
for a in ${1:-0 660 1245}; do ffmpeg -nostdin -v error -y -i /var/tmp/troca5-gt-$a.mkv -vf "select=not(mod(n\,3)),scale=270:-2,tile=10x3" -frames:v 1 -q:v 3 provas/tq/t-$a.jpg; done; ls -la provas/tq /var/tmp/troca5-gt-*
