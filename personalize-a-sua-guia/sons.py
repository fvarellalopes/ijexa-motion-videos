# previa so dos sons das trocas, nos tempos do roteiro (sem voz e sem musica)
import subprocess, numpy as np, wave, random
S='../compartilhado/prototipo-ijexa/sons/wav/'; R=48000; out=np.zeros(int(44*R)); random.seed(7)
def le(n,v=1.0):
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',S+n+'.wav','-ac','1','-af',f'asetrate={int(R*v)},aresample={R}','-f','f32le','-'],capture_output=True,check=True).stdout; return np.frombuffer(b,'f4').astype(float)
C=[le(f'conta-{i}',v) for i in(1,2,3,4) for v in(.95,1,1.05)]
def poe(x,t,g=1): i=int(t*R); x=x[:len(out)-i]; out[i:i+len(x)]+=x*g
def corre(a,b,n,g=.5):                       # contas correndo pelo fio, acelerando
    for k in range(n): u=k/(n-1); poe(random.choice(C),a+(b-a)*u**.75,g+.2*u)
poe(C[1],.7,.8); poe(le('cristal-2'),1.3)     # 1 abertura
corre(4.7,6.6,28); poe(le('cristal-1'),6.8,.9)  # 2 cores
corre(8.4,10.3,28); poe(le('cristal-3'),10.5,.9) # 3 sequencia
poe(C[4],12.4,.8); poe(le('firma-2'),13.1)    # 4 entremeio
poe(C[7],16.4,.7); poe(le('firma-1'),17.1)    # 5 firma
poe(le('pingente-2'),19.7,.6); poe(le('pingente-1'),20.5); poe(le('pingente-1',1.12),21.4); poe(le('pingente-1',.94),22.2) # 6
corre(24.4,25.0,12,.5); corre(25.4,26.3,24,.55); poe(le('firma-2'),26.6,.8) # 7 fios: 1, 3, 7 e volta a 1
p=le('punhado')[::-1]; poe(p[-int(1.0*R):],27.3,.8); corre(28.5,29.4,20); poe(le('guia-pronta'),29.4) # 8
out*=10**(-3/20)/abs(out).max()
w=wave.open('/tmp/mj/s.wav','wb'); w.setparams((1,2,R,0,'NONE','')); w.writeframes((out[:int(31*R)]*32767).astype('<i2').tobytes()); w.close()
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i','/tmp/mj/s.wav','-b:a','128k','previa-dos-sons.mp3'],check=True)
