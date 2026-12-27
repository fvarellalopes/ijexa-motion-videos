#!/bin/bash
# no PC desktop: grava as mãos (0 a 8 s e 40 a 44,5 s), o trecho comum (8 a 40 s) e os dois finais (44,5 a 49,5 s). Com trava e memória mínima.
cd "$(dirname "$0")"; exec 9>/var/tmp/troca.trava; flock -n 9 || { echo "já existe uma gravação rodando"; exit 1; }
[ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt 9000 ] || { echo "pouca memória livre"; exit 1; }
rm -f /var/tmp/troca5-*.mkv; run(){ nice -n 12 node servidor.mjs "$@" 9>&- | grep -iE "erro|fim|esgotado"; }
M="pg=maos.html jan=1080,2063 teto=1500"
run maos1 $M a=0 z=120 & run maos1 $M a=120 z=240 & run maos2 $M a=0 z=135 & wait; echo "maos prontas $(date +%T)"
run loja a=240 z=480 & run loja a=480 z=720 & run loja a=720 z=960 & run loja a=960 z=1200 & wait; echo "meio pronto $(date +%T)"
run loja a=1335 z=1485 & run whats a=1335 z=1485 & wait; echo "PRONTO $(date +%T)"; ls -la /var/tmp/troca5-*.mkv
