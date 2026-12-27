import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
V='/caminho/compartilhado/voz-fish-ijexa/voz_fish_ijexa.py'
d=json.load(open('audio/falas.json'));so=sys.argv[1:]
def g(j):
    n,t=j
    for k in range(3):
        r=subprocess.run(['python3',V,'--texto',t,f'audio/voz/{n}.wav','--wav'],capture_output=True,text=True)
        if r.returncode==0:break
    s=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'audio/voz/{n}.wav'],capture_output=True,text=True).stdout.strip()
    return n,r.returncode,s,r.stderr[-200:] if r.returncode else ''
js=[(f'{k}{i+1}',t) for k,v in d.items() for i,t in enumerate(v)]
if so: js=[j for j in js if j[0] in so]
with ThreadPoolExecutor(4) as e:
    for r in e.map(g,js):print(*r)
