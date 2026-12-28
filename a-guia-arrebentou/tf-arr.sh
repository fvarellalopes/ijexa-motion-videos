#!/bin/bash
# no PC desktop: quadros parados do filme nos tempos dados, em folha. uso: bash tf-arr.sh "0,0.6,1.2" [loja|whats]
cd "$(dirname "$0")"; rm -f provas/gf-*.png; nice -n 12 node servidor.mjs tf p=ana v=${2:-loja} pg=arrebentou.html tf=$1 a=1 porta=8961 teto=3000 2>&1 | grep -iE "erro|fim|esgotado|cena 0|aviso"; rm -rf /var/tmp/chrome-troca-tf*
python3 - <<'P'
import glob
from PIL import Image
fs=sorted(glob.glob('provas/gf-*.png'),key=lambda f:float(f.split('gf-')[1][:-4])); c=min(4,len(fs)); S=Image.new('RGB',(c*546,((len(fs)-1)//c+1)*966),'gray')
for i,f in enumerate(fs): m=Image.open(f).convert("RGB").resize((540,960)); S.paste(m,((i%c)*546,(i//c)*966))
S.save('provas/tf.jpg',quality=88)
P
