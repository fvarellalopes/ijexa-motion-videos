cd "$(dirname "$0")"; g=../entrega-v4/tiktok-shop/personalize-v4-tiktok-shop.mp4; f=../entrega-v4/whatsapp/personalize-v4-whatsapp.mp4; rm -f provas/p-*.png
i=10; for t in 0.5 2.4 7.3 8.8 12.4 15.9 26.2 35.5; do ffmpeg -nostdin -v error -y -ss $t -i $g -frames:v 1 -vf scale=432:-2 provas/p-$i.png & i=$((i+1)); done; wait
ffmpeg -v error -y -pattern_type glob -i 'provas/p-*.png' -vf 'tile=4x2:padding=10:color=0x14070A' -frames:v 1 -q:v 3 provas/previa.jpg &
nice ffmpeg -nostdin -v error -y -i $g -an -vf "fps=2,scale=170:-2,tile=14x7" -frames:v 1 -q:v 3 provas/k1.jpg &
nice ffmpeg -nostdin -v error -y -i $f -an -vf "fps=2,scale=170:-2,tile=14x7" -frames:v 1 -q:v 3 provas/k2.jpg & wait; sha256sum $f $g; rm -rf /var/tmp/troca4-* /var/tmp/chrome-troca-*
