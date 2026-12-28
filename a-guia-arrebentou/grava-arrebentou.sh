#!/bin/bash
# no PC desktop: grava o trecho comum em partes (3 por vez) e os dois finais. uso: bash grava-arrebentou.sh [so-finais]
cd "$(dirname "$0")"; exec 9>/var/tmp/troca.trava; flock -n 9 || { echo "já existe uma gravação rodando"; exit 1; }
[ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt 9000 ] || { echo "pouca memória livre"; exit 1; }
run(){ nice -n 12 node servidor.mjs "$@" pg=arrebentou.html teto=3000 9>&- | grep -iE "erro|fim|esgotado"; }
F=1854; N=1998; P=6; p=$(( (F+P-1)/P ))
if [ "$1" != so-finais ]; then : > /var/tmp/partes-gf.txt
for k in $(seq 0 $((P-1))); do a=$((k*p)); echo $a >> /var/tmp/partes-gf.txt; case " $SO " in *" $k "*|"  ") ;; *) continue;; esac; a=$((k*p)); z=$((a+p)); [ $z -gt $F ] && z=$F; rm -f /var/tmp/troca5-gf-$a.mkv; run gf p=ana v=loja a=$a z=$z porta=$((8911+k)) & sleep .5; [ $((k%3)) -eq 2 ] && wait; done; wait; fi
rm -f /var/tmp/troca5-gfl-$F.mkv /var/tmp/troca5-gfw-$F.mkv; run gfl p=ana v=loja a=$F z=$N porta=8931 & run gfw p=ana v=whats a=$F z=$N porta=8932 & wait; rm -rf /var/tmp/chrome-troca-gf-* /var/tmp/chrome-troca-gfl-* /var/tmp/chrome-troca-gfw-*; echo "PRONTO $(date +%T)"; ls -la /var/tmp/troca5-gf*.mkv
