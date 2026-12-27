#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
OUT="$ROOT/../entrega/guia-editorial-ffmpeg.mp4"

ffmpeg -y \
  -loop 1 -framerate 1 -t 1 -i "$ROOT/maria-navalha-01.png" \
  -loop 1 -framerate 1 -t 1 -i "$ROOT/maria-mulambo-01.png" \
  -loop 1 -framerate 1 -t 1 -i "$ROOT/maria-navalha-06.png" \
  -loop 1 -framerate 1 -t 1 -i "$ROOT/maria-mulambo-02.png" \
  -filter_complex "
    [0:v]scale=840:840:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:220:color=#101014,zoompan=z='min(zoom+0.0012,1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s=1080x1920:fps=30,drawbox=x=62:y=124:w=956:h=1672:color=#c4934b@0.45:t=2,drawtext=fontfile='$FONT':text='MARIA NAVALHA':fontcolor=white:fontsize=52:x=(w-text_w)/2:y=150:enable='between(t,0,3)'[a];
    [1:v]scale=840:840:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:220:color=#110b15,zoompan=z='min(zoom+0.0015,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s=1080x1920:fps=30,drawbox=x=62:y=124:w=956:h=1672:color=#9b55a9@0.5:t=2,drawtext=fontfile='$FONT':text='MARIA MULAMBO':fontcolor=white:fontsize=52:x=(w-text_w)/2:y=150:enable='between(t,0,3)'[b];
    [2:v]scale=840:840:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:220:color=#101014,zoompan=z='min(zoom+0.0010,1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s=1080x1920:fps=30,drawbox=x=62:y=124:w=956:h=1672:color=#c4934b@0.45:t=2,drawtext=fontfile='$FONT':text='DETALHE DA PECA':fontcolor=white:fontsize=52:x=(w-text_w)/2:y=150:enable='between(t,0,3)'[c];
    [3:v]scale=840:840:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:220:color=#110b15,zoompan=z='min(zoom+0.0013,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s=1080x1920:fps=30,drawbox=x=62:y=124:w=956:h=1672:color=#9b55a9@0.5:t=2,drawtext=fontfile='$FONT':text='CONTAS DE IJEXA':fontcolor=white:fontsize=52:x=(w-text_w)/2:y=150:enable='between(t,0,3)'[d];
    [a][b][c][d]concat=n=4:v=1:a=0,format=yuv420p[v]
  " -map "[v]" -r 30 -c:v libx264 -crf 18 -preset medium -movflags +faststart "$OUT"

ffprobe -v error -show_entries format=duration:stream=codec_name,codec_type,width,height,r_frame_rate,avg_frame_rate \
  -of default=noprint_wrappers=1 "$OUT"
