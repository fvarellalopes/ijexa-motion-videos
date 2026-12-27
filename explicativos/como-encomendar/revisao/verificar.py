"""Extrai quadros do MP4 e monta duas folhas de revisão a 360 px."""
import json
from io import BytesIO
from pathlib import Path
from subprocess import check_output
from PIL import Image

arquivo = Path("como-encomendar.mp4")
info = json.loads(check_output([
    "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(arquivo)
]))
video, audio = info["streams"]
assert (video["codec_name"], video["width"], video["height"], video["avg_frame_rate"], int(video["nb_frames"])) == ("h264", 1080, 1920, "30/1", 990)
assert audio["codec_name"] == "aac" and audio["channels"] == 2
assert abs(float(info["format"]["duration"]) - 33) < 0.02

for i, tempos in enumerate([
    (0,1.2,5.0,7.4,10.7,13.3),
    (16.3,19.1,22.4,24.5,29.6,32.8),
],1):
    folha = Image.new("RGB", (1080,1280))
    for j, t in enumerate(tempos):
        dados = check_output([
            "ffmpeg", "-nostdin", "-v", "error", "-ss", str(t), "-i", str(arquivo),
            "-frames:v", "1", "-vf", "scale=360:640", "-threads", "1",
            "-f", "image2pipe", "-vcodec", "png", "-"
        ])
        folha.paste(Image.open(BytesIO(dados)).convert("RGB"),(j%3*360,j//3*640))
    folha.save(f"revisao/final-{i}-360px.jpg",quality=93)
print("H.264, 1080 × 1920, 30 fps, 990 quadros, 33 s e áudio AAC estéreo.")
