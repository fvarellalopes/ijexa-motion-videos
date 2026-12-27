set -e
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration Cristais-3D.mp4
ffmpeg -v error -xerror -i Cristais-3D.mp4 -f null -
for f in base.mp4 Cristais-3D.mp4; do ffmpeg -v error -i "$f" -map 0:a -c copy -f hash -; done
ffmpeg -v error -y -i Cristais-3D.mp4 -vf "select='eq(n,10)+eq(n,43)+eq(n,58)+eq(n,60)+eq(n,65)+eq(n,98)+eq(n,154)+eq(n,218)+eq(n,281)+eq(n,341)+eq(n,399)+eq(n,470)',scale=265:-2,tile=4x3" -frames:v 1 -q:v 2 qa.jpg
