#!/bin/bash
# no contêiner (servidor reserva) ou no PC desktop: tamanho, duração, decodificação inteira, volume e folha de quadros de cada vídeo pronto. uso: bash checa.sh arquivo...
cd "$(dirname "$0")"; mkdir -p provas/final
um(){ f=$1; n=$(basename $f .mp4); i=$(ffprobe -v error -count_packets -show_entries format=duration,size:stream=codec_name,width,height,nb_read_packets -of csv=p=0 $f | tr '\n' ' ')
e=$(nice ffmpeg -v error -xerror -i $f -f null - 2>&1 && echo ok); l=$(ffmpeg -hide_banner -i $f -af ebur128=peak=true -vn -f null - 2>&1 | grep -E '^ +(I|Peak):' | tail -2 | tr -s ' \n' ' ')
nice ffmpeg -v error -y -i $f -an -vf "fps=2,scale=240:-2,tile=14x4" -frames:v 1 -q:v 3 provas/final/$n.jpg
p=$(ffmpeg -hide_banner -i $f -vf "freezedetect=n=0.0003:d=0.4,blackdetect=d=0.1" -an -f null - 2>&1 | grep -oE '(freeze_start|black_start): ?[0-9.]+' | tr '\n' ' '); echo "$n | $i| decod $e |$l| parado/preto: ${p:-nada}"; }
export -f um; printf '%s\n' "$@" | xargs -P2 -I{} bash -c 'um {}'
