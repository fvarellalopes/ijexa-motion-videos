import zipfile,tempfile,pathlib,subprocess,re
from pathlib import Path
for name,dirs in [('Imperial-editavel',['filme','textos']),('Imperial-formatos',['masters','leves'])]:
 with zipfile.ZipFile(name+'.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for folder in dirs:
   for p in Path(folder).glob('*'):
    if p.is_file():z.write(p)
 with zipfile.ZipFile(name+'.zip') as z:
  assert not z.testzip()
  if name.endswith('formatos'):assert len(z.namelist())==16
  else:
   with tempfile.TemporaryDirectory() as td:
    z.extractall(td)
    p=Path(td)/'filme';s=(p/'index.html').read_text()
    subprocess.run(['python3','criar.py','1080','1920'],cwd=p,check=True)
    assert (p/'index.html').read_text()==s
    for f in re.findall(r'src="([^"]+)"|url\(([^)]+)\)',s):assert (p/''.join(f)).exists()
    assert len(list((Path(td)/'textos').glob('*')))==16
 print(name,'OK')
