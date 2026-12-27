#!/bin/bash
# no PC desktop: grava o trecho comum (0 a 77 s) em 6 partes e os dois finais (77 a 82 s), cada parte na sua porta. Com trava e memória mínima.
cd "$(dirname "$0")"; exec 9>/var/tmp/troca.trava; flock -n 9 || { echo "já existe uma gravação rodando"; exit 1; }
[ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt 9000 ] || { echo "pouca memória livre"; exit 1; }
rm -f /var/tmp/troca5-*.mkv; run(){ nice -n 12 node servidor.mjs "$@" teto=1500 9>&- | grep -iE "erro|fim|esgotado"; }
F=2190; N=2340; P=6; p=$(( (F+P-1)/P )); : > /var/tmp/partes.txt
for k in $(seq 0 $((P-1))); do a=$((k*p)); z=$((a+p)); [ $z -gt $F ] && z=$F; echo $a >> /var/tmp/partes.txt; run loja a=$a z=$z porta=$((8811+k)) & sleep .4; [ $k -eq 2 ] && wait; done; wait # 3 por vez: com 8 juntas a placa de vídeo largava cenas e a guia sumia
run loja a=$F z=$N porta=8831 & run whats a=$F z=$N porta=8832 & wait; echo "PRONTO $(date +%T)"; ls -la /var/tmp/troca5-*.mkv
