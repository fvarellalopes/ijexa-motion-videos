#!/bin/bash
# folhas de quadros da versão 5: a resposta "Os dois" com os certos verdes, e o vídeo inteiro
cd "$(dirname "$0")"; L=../entrega-v13/tiktok-shop/a-guia-arrebentou-tiktok-shop.mp4; W=../entrega-v13/whatsapp/a-guia-arrebentou-whatsapp.mp4; O=provas/folhas; rm -rf $O; mkdir -p $O
s(){ python3 -c "import sys;a,b,n=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);print(' '.join(f'{a+(b-a)*i/(n-1):.3f}' for i in range(n)))" "$@"; }
bash quadros5.sh $L $O/os-dois.jpg $(s 50.6 52.4 7) $(s 52.5 53.1 14) $(s 53.3 56.1 7)
bash quadros5.sh $L $O/video-inteiro-1-de-2.jpg $(s 0.5 34.5 35)
bash quadros5.sh $L $O/video-inteiro-2-de-2.jpg $(s 35.5 66.5 32)
ffmpeg -nostdin -v error -y -ss 53.0 -i $L -frames:v 1 $O/os-dois-53.0s.png
sha256sum $L $W
