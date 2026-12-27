import subprocess,glob,os,sys
from PIL import Image,ImageDraw,ImageOps
Image.MAX_IMAGE_PIXELS=None
os.makedirs('avaliacao',exist_ok=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
for f in sorted(glob.glob('originais/*/*.[mM][oO][vV]')):
    d=dur(f); n=24; fps=n/d
    o='avaliacao/'+f.split('/')[1]+'-'+os.path.basename(f)[:9]+'.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-skip_frame','default','-i',f,'-vf',f"fps={fps},scale=200:-2,drawtext=text='%{{pts\\:flt}}':fontcolor=yellow:box=1:boxcolor=black:fontsize=22,tile=12x2",'-frames:v','1',o])
    print(o,round(d,1))
