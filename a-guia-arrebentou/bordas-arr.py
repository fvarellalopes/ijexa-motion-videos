"""Mede as quatro bordas de todos os quadros de um vídeo: acusa faixa (linha da borda diferente da linha 12 px para dentro). uso: python3 bordas-arr.py video.mp4"""
import sys,subprocess,numpy as np
W,H=1080,1920; f=sys.argv[1]; p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',f,'-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE); n=0; R={k:[] for k in('cima','baixo','esq','dir')}
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    m=np.frombuffer(b,np.uint8).reshape(H,W).astype(np.int16); n+=1
    for k,a,c in (('cima',m[0],m[12]),('baixo',m[H-1],m[H-13]),('esq',m[:,0],m[:,12]),('dir',m[:,W-1],m[:,W-13])): R[k].append((float(np.abs(a-c).mean()),float(a.mean())))
print(f,n,'quadros')
for k,v in R.items():
    d=np.array([x[0] for x in v]); i=np.where(d>float(sys.argv[2]) if len(sys.argv)>2 else d>14)[0]; g=[]
    for j in i:
        if g and j-g[-1][1]<=3: g[-1][1]=j
        else: g.append([j,j])
    print(f' {k}: diferença máxima {d.max():.1f} (quadro {d.argmax()}, {d.argmax()/30:.2f} s) | trechos acima do limite:',' '.join(f'{a/30:.2f}-{b/30:.2f}s' for a,b in g) or 'nenhum')
