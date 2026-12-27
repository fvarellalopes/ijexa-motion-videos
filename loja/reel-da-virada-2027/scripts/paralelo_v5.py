from multiprocessing import Pool
import sys, time, os
sys.path.insert(0, 'scripts')
from gera_v5 import quadro, FPS, N, QD

def faz(rng):
    ini, fim = rng
    t0 = time.time()
    for i in range(ini, fim):
        quadro(i/FPS).save(f"{QD}/f-{i:05d}.jpg", quality=93)
    return f"{ini}-{fim}: {time.time()-t0:.0f}s"

if __name__ == "__main__":
    n = 6
    ch = [(i*N//n, (i+1)*N//n) for i in range(n)]
    with Pool(n) as p:
        for r in p.imap_unordered(faz, ch):
            print(r, flush=True)
    print("TUDO OK", N)
