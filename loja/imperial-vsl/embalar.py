from pathlib import Path
import tempfile,zipfile,re,subprocess
with zipfile.ZipFile('VSL-editavel.zip','w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for f in Path('projeto').glob('*'):
  if f.is_file():z.write(f)
with zipfile.ZipFile('VSL-editavel.zip') as z,tempfile.TemporaryDirectory() as td:
 assert z.testzip() is None
 z.extractall(td)
 p=Path(td)/'projeto';s=(p/'index.html').read_text()
 subprocess.run(['python3','montar.py'],cwd=p,check=True)
 assert (p/'index.html').read_text()==s
 for f in re.findall(r'src="([^"]+)"|url\(([^)]+)\)',s):assert (p/''.join(f)).is_file()
 print('reabertura confirmada')
