from pathlib import Path
import json,urllib.request as u,os,sys,subprocess
lines=['Sua guia, como seu Exu merece!','Como a sua Pombagira merece!','Pro seu Malandro.','Pro seu Zé Pilintra.','Pra sua Maria Padilha.','Pra sua Maria Navalha.','A cor, a medida, o pingente.','Crie uma guia que represente sua entidade.']
for i,s in enumerate(lines):
 f=Path(f'projeto/fala{i}.wav')
 if f.exists():continue
 body=dict(text=s,format='wav',reference_id='ID_REMOVIDO',prosody={'speed':1.08 if i!=7 else 1.13})
 req=u.Request('https://api.fish.audio/v1/tts',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FISH_AUDIO_API_KEY'],'model':'s3-pro-free'})
 try:
  with u.urlopen(req,timeout=45) as r: data=r.read()
 except u.HTTPError as e: print('HTTP',e.code);sys.exit(1)
 assert data[:4]==b'RIFF'
 f.write_bytes(data)
 print(i,subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]).decode().strip(),flush=True)
