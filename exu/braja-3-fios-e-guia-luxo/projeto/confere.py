"""folha de quadros a cada 0,75 s, tamanho 360 px; e trechos de imagem parada. python3 confere.py arquivo..."""
import subprocess,sys,os,re
for f in sys.argv[1:]:
    n=os.path.basename(f)[:-4]; r=subprocess.run(['ffmpeg','-v','info','-y','-threads','2','-i',f,'-an','-filter_complex','[0:v]scale=360:-2,split[a][b];[a]fps=4/3,tile=8x4[o];[b]freezedetect=n=0.0005:d=0.25[z]','-map','[o]','-frames:v','1','-q:v','3',f'provas/final-{n}.jpg','-map','[z]','-f','null','-'],capture_output=True,text=True).stderr
    print(n,'parado:',re.findall(r'freeze_(?:start|end): ([\d.]+)',r))
