from io import BytesIO
from pathlib import Path
from subprocess import check_output
from PIL import Image

video = "como-encomendar-v3.mp4"
grade = [
    (0, 1.4, 4.4, 6.7, 10.7, 13.4),
    (16.3, 19.6, 23.4, 25.7, 30.2, 32.8),
]
for n, tempos in enumerate(grade, 1):
    folha = Image.new("RGB", (1080, 1280))
    for i, tempo in enumerate(tempos):
        pix = check_output(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(tempo),
            "-i", video, "-vf", "scale=360:640", "-frames:v", "1", "-threads", "1",
            "-f", "image2pipe", "-vcodec", "png", "-"])
        folha.paste(Image.open(BytesIO(pix)).convert("RGB"), (360*(i%3), 640*(i//3)))
    folha.save(Path("revisao")/f"final-{n}.jpg", quality=93)
