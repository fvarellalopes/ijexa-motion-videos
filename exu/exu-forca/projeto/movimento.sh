#!/bin/bash
# no desktop: deixa o movimento das cenas do Flow liso (24 -> 60 quadros), em partes, 4 por vez
cd "$(dirname "$0")/../originais"; T=/var/tmp/forca-mi; mkdir -p $T
um(){ set -- $1; nice -n 15 ffmpeg -nostdin -v error -y -ss $2 -t $3 -i $1.mp4 -an -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" -c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p -threads 2 $T/$4.mp4; }
export -f um; export T
printf '%s\n' "rei 0 1.4 ra1" "rei 1.25 1.4 ra2" "rei 2.5 1.6 ra3" "rei 3.9 1.9 rb1" "olhar 5 1.4 oc1" "olhar 6.25 1.4 oc2" "olhar 7.5 1.7 oc3" "chega 1 1.4 ca1" "chega 2.25 1.4 ca2" | xargs -P4 -I{} bash -c 'um "{}"'
E="-c:v libx264 -preset fast -crf 13 -pix_fmt yuv420p -r 60 -threads 4"; C='ffmpeg -nostdin -v error -y'
tr3="[0:v]trim=end=1.25,setpts=PTS-STARTPTS[a];[1:v]trim=end=1.25,setpts=PTS-STARTPTS[b];[2:v]setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3"
$C -i $T/ra1.mp4 -i $T/ra2.mp4 -i $T/ra3.mp4 -filter_complex "$tr3" $E rei-a.mp4; $C -i $T/oc1.mp4 -i $T/oc2.mp4 -i $T/oc3.mp4 -filter_complex "$tr3" $E olhar-c.mp4
$C -i $T/ca1.mp4 -i $T/ca2.mp4 -filter_complex "[0:v]trim=end=1.25,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2" $E chega-a.mp4; cp $T/rb1.mp4 rei-b.mp4
for f in rei-a rei-b olhar-c chega-a; do echo $f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f.mp4); done; rm -rf $T; echo PRONTO $(date +%T)
