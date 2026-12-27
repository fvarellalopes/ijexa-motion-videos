from pathlib import Path
import subprocess as sp
def run(*args):sp.run(['ffmpeg','-nostdin','-loglevel','error','-y',*args],check=True)
for folder in ['masters','leves']: Path('../'+folder).mkdir(exist_ok=True)
for k in 'AB':
 inputs=[];mix=''
 for i,(name,start,speed) in enumerate([('hook-'+k.lower(),65,.84 if k=='A' else .91),('problema',3520,1),('conversa',8030,1),('confirma',14520,1),('cta',17630,.95)]):
  inputs+=['-i','linha_'+name+'.wav']
  mix+=f'[{i}:a]aresample=48000,highpass=f=75,atempo={speed},adelay={start}:all=1,pan=stereo|c0=c0|c1=c0[v{i}];'
 mix+='[5:a]atrim=end=20,afade=t=out:st=19:d=1,volume=0.61[m];[m][v0][v1][v2][v3][v4]amix=inputs=6:duration=first:normalize=0,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000'
 run(*inputs,'-i','base.wav','-filter_complex',mix,'-t','20','../'+k+'.wav')
for fmt,flt in [('9x16','null'),('4x5','split[p][t];[p]crop=1080:1080:0:0,scale=900:900,pad=1080:900:90:0:0x400c20[u];[t]crop=1080:500:0:1080,scale=972:450,pad=1080:450:54:0:0x400c20[v];[u][v]vstack'),('1x1','split[p][t];[p]crop=1080:1080:0:0,scale=730:730,pad=1080:730:175:0:0x400c20[u];[t]crop=1080:500:0:1080,scale=756:350,pad=1080:350:162:0:0x400c20[v];[u][v]vstack'),('16x9','split[p][t];[p]crop=1080:1080:0:0[u];[t]crop=1080:840:0:1080,scale=840:654,pad=840:1080:0:213:0x400c20[v];[u][v]hstack')]:
 for k in 'AB':
  stem='Entidade-'+fmt+'-'+k+'.mp4'
  cut='[0:v]trim=end_frame=480,setpts=PTS-STARTPTS,' if k=='A' else '[2:v]trim=end_frame=84,setpts=PTS-STARTPTS[h];[0:v]trim=start_frame=84:end_frame=480,setpts=PTS-STARTPTS[r];[h][r]concat=n=2:v=1:a=0,'
  run('-i','../base.mp4','-i','../'+k+'.wav',*(['-ss','20','-i','../base.mp4'] if k=='B' else []),'-filter_complex',cut+flt+',setsar=1[out]','-map','[out]','-map','1:a','-r','24','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','../masters/'+stem)
  run('-i','../masters/'+stem,'-vf','scale=1280:720' if fmt=='16x9' else 'scale=720:-2','-c:v','libx264','-preset','veryfast','-crf','23','-c:a','copy','-movflags','+faststart','../leves/'+stem)
  print(stem,flush=True)
