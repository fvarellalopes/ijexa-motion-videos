#!/bin/bash
# no desktop: UMA versão por vez, em 3 partes, com teto de memória e trava contra gravação dupla. uso: bash rende.sh loja whats
cd "$(dirname "$0")"; exec 9>/var/tmp/forca.trava; flock -n 9 || { echo "já existe uma gravação rodando"; exit 1; }
[ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -gt 6000 ] || { echo "pouca memória livre, não começo"; exit 1; }
export OMP_NUM_THREADS=1; ulimit -v 4000000; n=3; mkdir -p ../entrega/tiktok-shop ../entrega/whatsapp provas
for k in "$@"; do
 for a in $(seq 0 $((n-1))); do nice -n 15 python3 forca.py render $k $a $n </dev/null 9>&- | grep parte & done; wait
 nice -n 15 python3 som_forca.py $k 9>&-
 [ $k = loja ] && o=../entrega/tiktok-shop/guia-luxo-exu-forca-tiktok-shop.mp4 || o=../entrega/whatsapp/guia-luxo-exu-forca-whatsapp.mp4
 for a in $(seq 0 $((n-1))); do echo "file /var/tmp/forca-$k-$a.mkv"; done > /var/tmp/l-$k.txt
 nice -n 15 ffmpeg -nostdin -v error -y -f concat -safe 0 -i /var/tmp/l-$k.txt -i provas/$k.wav -map 0:v -map 1:a -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' -c:v libx264 -preset medium -crf 19 -maxrate 3000k -bufsize 6000k -threads 4 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t $(ffprobe -v error -show_entries format=duration -of csv=p=0 provas/$k.wav) $o && rm -f /var/tmp/forca-$k-?.mkv && ls -la $o
done; echo FIM $(date +%T)
