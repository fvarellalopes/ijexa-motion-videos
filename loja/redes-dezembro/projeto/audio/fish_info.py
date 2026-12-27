import sys,json,urllib.request
sys.path.insert(0,'/caminho/compartilhado/voz-fish-ijexa'); from voz_fish_ijexa import chave,VOZ_ID
def g(u):
    try: return json.load(urllib.request.urlopen(urllib.request.Request('https://api.fish.audio'+u,headers={'Authorization':'Bearer '+chave()}),timeout=30))
    except Exception as e: return repr(e)
print({k:v for k,v in g('/wallet/self/api-credit').items() if k!='user_id'} if isinstance(g('/wallet/self/api-credit'),dict) else g('/wallet/self/api-credit'))
p=g('/wallet/self/package'); print({k:v for k,v in p.items() if k not in('user_id','_id')} if isinstance(p,dict) else p)
m=g('/model/'+VOZ_ID)
if isinstance(m,dict):
    m.pop('author',None); print(json.dumps(m,ensure_ascii=False)[:1800])
else: print(m)
