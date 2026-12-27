import subprocess,sys,glob,json
for f in sys.argv[1:] or sorted(glob.glob('../entrega/*/*.mp4')):
    p=json.loads(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_read_packets,sample_rate','-of','json',f],capture_output=True,text=True).stdout)
    v,a=p['streams'][:2]; d=float(p['format']['duration'])
    e=subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',f,'-f','null','-'],capture_output=True,text=True)
    print('/'.join(f.split('/')[-2:]),v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_read_packets'],a['codec_name'],a['sample_rate'],round(d,2),'s',int(p['format']['size'])//10**6,'MB','decode',e.returncode,e.stderr[:80],flush=True)
