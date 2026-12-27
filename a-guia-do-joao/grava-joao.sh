#!/bin/bash
# na máquina de gravação: grava o trecho comum em partes (3 por vez) e os dois finais. uso: bash grava-joao.sh [so-finais]
cd "$(dirname "$0")"; exec 9>/var/tmp/troca.trava; flock -n 9 || { echo "já existe uma gravação rodando"; exit 1; }
[ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt 9000 ] || { echo "pouca memória livre"; exit 1; }
run(){ nice -n 12 node servidor.mjs "$@" pg=historia.html teto=3000 9>&- | grep -iE "erro|fim|esgotado"; }
F=2937; N=3015; P=9; p=$(( (F+P-1)/P ))
if [ "$1" != so-finais ]; then rm -f /var/tmp/troca5-hj*.mkv; : > /var/tmp/partes-hj.txt
for k in $(seq 0 $((P-1))); do a=$((k*p)); z=$((a+p)); [ $z -gt $F ] && z=$F; echo $a >> /var/tmp/partes-hj.txt; run hj v=loja a=$a z=$z porta=$((8911+k)) & sleep .5; [ $((k%3)) -eq 2 ] && wait; done; wait; fi
rm -f /var/tmp/troca5-hjl-$F.mkv /var/tmp/troca5-hjw-$F.mkv; run hjl v=loja a=$F z=$N porta=8931 & run hjw v=whats a=$F z=$N porta=8932 & wait; echo "PRONTO $(date +%T)"; ls -la /var/tmp/troca5-hj*.mkv
