import json
from pathlib import Path
linhas=['Sua guia, como '+n+' merece!' for n in ['seu Exu','sua Pombagira','seu Malandro','seu Pilintra','sua Padilha','sua Navalha']]+['Conte pra gente\nA cor. A medida. O pingente.','Crie uma guia que represente sua entidade.\nWhatsApp (46) 92000-2084']
def tm(x):return f'00:00:{x:06.3f}'
s=''.join(f'{i+1}\n{tm(i*2.5)} --> {tm((i+1)*2.5)}\n{t}\n\n' for i,t in enumerate(linhas))
Path('Movimento.vtt').write_text('WEBVTT\n\n'+s)
Path('Movimento.srt').write_text(s.replace('.500',',500').replace('.000',',000'))
json.dump([dict(inicio=i*2.5,fim=(i+1)*2.5,texto=t) for i,t in enumerate(linhas)],open('roteiros.json','w'),indent=2,ensure_ascii=False)
