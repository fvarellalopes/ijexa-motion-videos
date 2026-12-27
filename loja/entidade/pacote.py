import zipfile,pathlib,subprocess,re
P=pathlib.Path
for name,files in [('Entidade-editavel',list(P('projeto').glob('*'))),('Masters',list(P('masters').glob('*.mp4'))),('Leves',list(P('leves').glob('*.mp4')))]:
 if name!='Entidade-editavel' and len(files)!=8:continue
 with zipfile.ZipFile(name+'.zip','w',8 if name=='Entidade-editavel' else 0) as z:
  for p in files:
   if p.is_file():z.write(p)
 with zipfile.ZipFile(name+'.zip') as z:
  assert z.testzip()==None
  print(name,len(z.namelist()))
  if name=='Entidade-editavel':
   z.extractall('teste2');p=P('teste2/projeto');h=(p/'index.html').read_text();subprocess.run(['python3','montar.py'],cwd=p,check=True);assert h==(p/'index.html').read_text();assert all((p/x).exists() for x in re.findall(r'src="([^"]+)"|url\(([^)]+)\)',h) for x in x if x)
   assert (p/'exportar.py').read_bytes()==P('projeto/exportar.py').read_bytes()
