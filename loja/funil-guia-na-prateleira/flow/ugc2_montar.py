#!/usr/bin/env python3
"""UGC hook A: clipe simples (Flow) + clipe detalhada (Flow) + CTA. Texto queimado e voz Fish reaproveitada."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = "/caminho/do/projeto/funil-guia-prateleira"
CLIP1 = "/caminho/OpenBot/Downloads/Woman_holding_beaded_necklace_f82a45c0.mp4"
CLIP2 = "/caminho/OpenBot/Downloads/Woman_showing_handmade_bead_guia_b25e9408.mp4"
CTA = os.path.join(ROOT, "scenes_final/9x16_a/05.jpg")
OUT = os.path.join(ROOT, "output")
TMP = "/tmp/funil_check/ugc"
os.makedirs(TMP, exist_ok=True)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DARK = (23, 18, 7, 255)
W, H = 1080, 1920
PANEL_Y = 1500

def wrap(draw, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) > maxw and cur:
            lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    return lines

def panel(text, path, panel_y=1500):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 170], fill=DARK)
    d.text((70, 58), "CONTAS DE IJEXÁ", font=ImageFont.truetype(SANSB, 44), fill=(255,255,255,255))
    d.rectangle([0, panel_y, W, H], fill=DARK)
    size = 66
    while size > 40:
        f = ImageFont.truetype(SERIF, size)
        lines = wrap(d, text, f, W - 140)
        if (len(lines) + 1) * int(size * 1.3) <= (H - panel_y - 40): break
        size -= 4
    y = panel_y + 40
    for ln in lines:
        d.text((70, y), ln, font=f, fill=(255,255,255,255))
        y += int(size * 1.3)
    im.save(path)

p1 = os.path.join(TMP, "panel1.png"); p2 = os.path.join(TMP, "panel2.png")
panel("Sua guia é bonita. Mas ela foi feita para a sua entidade?", p1, 1560)
panel("Cor, medida e pingente de prateleira não nascem da orientação da sua casa.", p2, 1660)

mute_out = os.path.join(OUT, "funil-guia-prateleira_9x16_hook-a_ugc2_mudo.mp4")
voz_out  = os.path.join(OUT, "funil-guia-prateleira_9x16_hook-a_ugc2_voz.mp4")
mix = os.path.join(TMP, "mix_ugc.wav")

fc = (
 "[0:v]scale=1080:1920:flags=lanczos,fps=30,setpts=PTS-STARTPTS[v0];"
 "[v0][2:v]overlay=0:0[v0p];"
 "[1:v]setpts=1.75*PTS,scale=1080:1920:flags=lanczos,fps=30,settb=AVTB[v1];"
 "[v1][3:v]overlay=0:0[v1p];"
 "[4:v]loop=loop=-1:size=1,fps=30,trim=duration=4,setpts=PTS-STARTPTS[v2];"
 "[v0p][v1p][v2]concat=n=3:v=1:a=0,format=yuv420p[v]"
)
cmd = ["ffmpeg","-y","-v","error",
 "-i",CLIP1,"-i",CLIP2,"-i",p1,"-i",p2,"-loop","1","-i",CTA,
 "-filter_complex",fc,"-map","[v]","-c:v","libx264","-preset","medium","-crf","19",
 "-movflags","+faststart","-t","15",mute_out]
subprocess.run(cmd, check=True)
print("mudo ok", mute_out)

# voz: linhas Fish nos tempos das cenas (0,15 / 4,15 / 11,15)
A = os.path.join(ROOT,"audio")
fc2 = ("[0:a]adelay=150:all=1[a0];[1:a]adelay=4150:all=1,atempo=1.12[a1];"
       "[2:a]adelay=11150:all=1[a2];[a0][a1][a2]amix=inputs=3:duration=longest:normalize=0,"
       "loudnorm=I=-16:TP=-1.5:LRA=11[a]")
subprocess.run(["ffmpeg","-y","-v","error",
 "-i",os.path.join(A,"linha_hook-a.wav"),"-i",os.path.join(A,"linha_problema.wav"),"-i",os.path.join(A,"linha_cta.wav"),
 "-filter_complex",fc2,"-map","[a]","-ar","48000","-ac","2",mix], check=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",mute_out,"-i",mix,"-map","0:v","-map","1:a",
 "-c:v","copy","-c:a","aac","-b:a","160k","-t","15","-movflags","+faststart",voz_out], check=True)
print("voz ok", voz_out)
