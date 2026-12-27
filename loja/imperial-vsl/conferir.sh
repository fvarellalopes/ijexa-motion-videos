set -e
f=Imperial-VSL-v2.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,r_frame_rate "$f"
ffmpeg -y -v error -xerror -i "$f" -filter_complex "[0:v]select='eq(n,14)+eq(n,65)+eq(n,110)+eq(n,148)+eq(n,187)+eq(n,221)+eq(n,265)+eq(n,324)+eq(n,387)+eq(n,424)+eq(n,460)+eq(n,543)',scale=270:480,tile=4x3[v]" -map '[v]' -frames:v 1 contato.jpg -map 0:a -af ebur128=peak=true -f null -
ffmpeg -v error -xerror -i "$f" -f null -
ffmpeg -y -v error -ss 21 -i "$f" -frames:v 1 -vf crop=1000:800:40:850 conferir.png
tesseract conferir.png stdout -l por --psm 6
ffmpeg -y -v error -i "$f" -ar 48000 -ac 1 -f f32le som.raw
python3 - <<'PY'
import numpy as np
from scipy.io.wavfile import read
y=np.fromfile('som.raw',dtype='float32')
for p in ['voz','mix']:
 a=read('projeto/'+p+'.wav')[1]
 if a.ndim==2:a=a.mean(axis=1)
 print(p,'correlação por trecho', [round(float(np.corrcoef(y[i*48000:(i+1)*48000],a[i*48000:(i+1)*48000])[0,1]),3) for i in range(23)])
PY
