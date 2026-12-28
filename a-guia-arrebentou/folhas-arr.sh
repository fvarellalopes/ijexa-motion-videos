#!/bin/bash
# folhas de quadros da versão 3: a cena nova do começo e o vídeo inteiro
cd "$(dirname "$0")"; L=../entrega-v11/tiktok-shop/a-guia-arrebentou-tiktok-shop.mp4; W=../entrega-v11/whatsapp/a-guia-arrebentou-whatsapp.mp4; O=provas/folhas; rm -rf $O; mkdir -p $O
s(){ python3 -c "import sys;a,b,n=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);print(' '.join(f'{a+(b-a)*i/(n-1):.3f}' for i in range(n)))" "$@"; }
bash quadros5.sh $L $O/cena-nova-de-0-a-4s.jpg $(s 0.0 4.1 42)
bash quadros5.sh $L $O/video-inteiro-1-de-2.jpg $(s 0.5 34.5 35)
bash quadros5.sh $L $O/video-inteiro-2-de-2.jpg $(s 35.5 64.5 30)
bash quadros5.sh $W $O/final-whatsapp.jpg $(s 60.0 64.5 7)
for t in 0.0 1.5 3.9; do ffmpeg -nostdin -v error -y -ss $t -i $L -frames:v 1 $O/cena-nova-$t.png; done
sha256sum $L $W
