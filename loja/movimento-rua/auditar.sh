set -e
ffmpeg -hide_banner -i Movimento.mp4 -vn -af ebur128=peak=true -f null - 2>&1|tail -15
for t in 16.85 19.5;do ffmpeg -v error -ss "$t" -i Movimento.mp4 -frames:v 1 -f image2pipe -vcodec png -|tesseract stdin stdout -l por --psm 6 2>/dev/null; done
ffmpeg -loglevel error -y -i Movimento.mp4 -vf "select='eq(n,59)+eq(n,62)+eq(n,119)+eq(n,122)+eq(n,179)+eq(n,182)+eq(n,239)+eq(n,242)+eq(n,299)+eq(n,302)+eq(n,359)+eq(n,362)+eq(n,419)+eq(n,422)+eq(n,479)',scale=180:320,tile=5x3" -frames:v 1 -q:v 2 transicoes.jpg
