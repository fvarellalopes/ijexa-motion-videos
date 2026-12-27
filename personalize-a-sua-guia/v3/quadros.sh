cd "$(dirname "$0")"; g=../entrega-v3/tiktok-shop/personalize-v3-tiktok-shop.mp4; f=../entrega-v3/whatsapp/personalize-v3-whatsapp.mp4; rm -f provas/[kpq]-*.png
i=10; for t in 5.4 8.5 13.3 16.6 28.7 34.0 41.2 48.4; do ffmpeg -nostdin -v error -y -ss $t -i $g -frames:v 1 -vf scale=432:-2 provas/p-$i.png & i=$((i+1)); done; wait
ffmpeg -v error -y -pattern_type glob -i 'provas/p-*.png' -vf 'tile=4x2:padding=10:color=0xece2d0' -frames:v 1 -q:v 3 provas/previa.jpg &
nice ffmpeg -nostdin -v error -y -i $g -an -vf "fps=1.5,scale=170:-2,tile=14x7" -frames:v 1 -q:v 3 provas/k1.jpg &
nice ffmpeg -nostdin -v error -y -i $f -an -vf "fps=1.5,scale=170:-2,tile=14x7" -frames:v 1 -q:v 3 provas/k2.jpg &
nice ffmpeg -nostdin -v error -y -ss 45 -t 5 -i $g -an -vf "fps=5.6,scale=170:-2,tile=14x2" -frames:v 1 -q:v 3 provas/k3.jpg & wait; sha256sum $f $g
