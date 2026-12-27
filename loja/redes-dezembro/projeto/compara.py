import numpy as np,scipy.signal as sig,subprocess,glob
SR=48000
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def med(x):
    F,P=sig.welch(x,SR,nperseg=4096);t=P[F<2000].sum(); return [round(float(10*np.log10(P[(F>=a)&(F<z)].sum()/t+1e-12)),1) for a,z in((2000,5000),(5000,8000),(8000,11000),(11000,15000))]
for v,g in enumerate(sorted(glob.glob('../entrega/whatsapp/*.mp4')),1):
    n=g.split('/')[-1].replace('-whatsapp',''); a=rd('../entrega/'+n); b=rd(g); z=np.load(f'provas/voz-v{v}.npy'); m=np.load(f'provas/fundo-v{v}.npy')
    k=2400; q=min(len(z),len(a),len(b))//k*k; at=np.sqrt((z[:q].reshape(-1,k)**2).mean(1))>.05
    s=np.repeat(at,k); print(n,'fala',round(at.mean(),2),'| antes',med(a[:q][s]),'| agora',med(b[:q][s]),'| voz-musica dB(sem abaixar)',round(20*np.log10(np.sqrt((z[:q][s]**2).mean())/np.sqrt((m[:q][s]**2).mean())),1),'pico amostra',round(abs(b).max(),3),'clip',int((abs(b)>.99).sum()))
