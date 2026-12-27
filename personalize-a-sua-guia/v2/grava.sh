#!/bin/bash
# no desktop: grava só a imagem, uma versão por vez em 4 partes, com trava e memória mínima. uso: bash grava.sh loja whats
cd "$(dirname "$0")"; exec 9>/var/tmp/troca.trava; flock -n 9 || { echo "já existe uma gravação rodando"; exit 1; }
[ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt 9000 ] || { echo "pouca memória livre"; exit 1; }
for v in "$@"; do n=$(python3 -c "import json,math;print(round(json.load(open('site/tempo-$v.json'))['dur']*30))"); p=$(( (n+3)/4 ))
 for k in 0 1 2 3; do a=$((k*p)); z=$((a+p)); [ $z -gt $n ] && z=$n; nice -n 12 node servidor.mjs $v a=$a z=$z teto=1200 9>&- & sleep .3; done; wait
 for k in 0 1 2 3; do echo "file /var/tmp/troca2-$v-$((k*p)).mkv"; done > /var/tmp/troca2-$v.txt; ffmpeg -nostdin -v error -y -f concat -safe 0 -i /var/tmp/troca2-$v.txt -c copy /var/tmp/troca2-$v.mkv && echo "imagem $v pronta, $n quadros, $(date +%T)"
done; echo PRONTO
