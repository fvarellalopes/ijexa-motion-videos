from pathlib import Path
import subprocess as s, zipfile,re
p=Path('projeto')
with zipfile.ZipFile('Movimento-editavel.zip','w',8) as z:
 for f in p.iterdir():
  if f.is_file():z.write(f)
with zipfile.ZipFile('Movimento-editavel.zip') as z:
 assert not z.testzip()
 z.extractall('reabrir')
q=Path('reabrir/projeto')
for f in ['textos.py','animar.py']:
 s.run(['python3',f],cwd=q,check=True)
h=(q/'index.html').read_text()
assert h==(p/'index.html').read_text()
files=re.findall(r'src="([^"]+)"|url\(([^)]+)\)',h)
assert all((q/x).is_file() for pair in files for x in pair if x)
print(len(files),'recursos verificados')
if len(list(Path('.').glob('*.mp4')))==8:
 with zipfile.ZipFile('Movimento-formatos.zip','w') as z:
  for f in Path('.').glob('*.mp4'):z.write(f)
  for f in [p/'Movimento.srt',p/'Movimento.vtt']:z.write(f,f.name)
 with zipfile.ZipFile('Movimento-formatos.zip') as z:assert not z.testzip()
