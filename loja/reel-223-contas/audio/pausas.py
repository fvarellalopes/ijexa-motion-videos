import sys,wave,numpy as np
for f in sys.argv[1:]:
    w=wave.open(f);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
    h=sr//100;e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(2*h)/(2*h),'same')[::h])+1e-6);z=e>e.max()-36
    S=[];a=None;q=0
    for i,b in enumerate(list(z)+[False]*30):
        if b:
            if a is None:a=i
            u=i
        elif a is not None and i-u>22:S.append((a/100,u/100));a=None
    print(f,len(x)/sr,' '.join('%.2f-%.2f'%s for s in S))
