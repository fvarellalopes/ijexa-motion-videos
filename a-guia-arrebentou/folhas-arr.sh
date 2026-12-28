#!/bin/bash
# folhas de quadros da versão 4: as casas do João e da Ana (falas trocadas) e o vídeo inteiro
cd "$(dirname "$0")"; L=../entrega-v12/tiktok-shop/a-guia-arrebentou-tiktok-shop.mp4; W=../entrega-v12/whatsapp/a-guia-arrebentou-whatsapp.mp4; O=provas/folhas; rm -rf $O; mkdir -p $O
s(){ python3 -c "import sys;a,b,n=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);print(' '.join(f'{a+(b-a)*i/(n-1):.3f}' for i in range(n)))" "$@"; }
bash quadros5.sh $L $O/casa-do-joao.jpg $(s 30.7 40.5 28)
bash quadros5.sh $L $O/casa-da-ana.jpg $(s 40.7 50.5 28)
bash quadros5.sh $L $O/video-inteiro-1-de-2.jpg $(s 0.5 34.5 35)
bash quadros5.sh $L $O/video-inteiro-2-de-2.jpg $(s 35.5 66.5 32)
bash quadros5.sh $W $O/final-whatsapp.jpg $(s 62.0 66.5 7)
sha256sum $L $W
