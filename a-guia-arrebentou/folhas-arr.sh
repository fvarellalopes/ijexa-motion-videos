#!/bin/bash
# folhas de quadros da versão 6: as mãos com polegar inteiro em cada cena, e o vídeo inteiro
cd "$(dirname "$0")"; L=../entrega-v14/tiktok-shop/a-guia-arrebentou-tiktok-shop.mp4; W=../entrega-v14/whatsapp/a-guia-arrebentou-whatsapp.mp4; O=provas/folhas; rm -rf $O; mkdir -p $O
s(){ python3 -c "import sys;a,b,n=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);print(' '.join(f'{a+(b-a)*i/(n-1):.3f}' for i in range(n)))" "$@"; }
bash quadros5.sh $L $O/maos-juntando-as-contas-todos-os-quadros.jpg $(s 25.4 26.8 43)
bash quadros5.sh $L $O/video-inteiro-1-de-2.jpg $(s 0.5 34.5 35)
bash quadros5.sh $L $O/video-inteiro-2-de-2.jpg $(s 35.5 66.5 32)
i=0; for t in 5.5 25.9 26.4 33.0 39.0 49.5 53.5; do i=$((i+1)); ffmpeg -nostdin -v error -y -ss $t -i $L -frames:v 1 -vf scale=540:-2 $O/m$i.png; done
ffmpeg -nostdin -v error -y -i $O/m1.png -i $O/m2.png -i $O/m3.png -i $O/m4.png -i $O/m5.png -i $O/m6.png -i $O/m7.png -filter_complex hstack=inputs=7 -q:v 3 $O/polegares-em-cada-cena.jpg; rm $O/m?.png
sha256sum $L $W
