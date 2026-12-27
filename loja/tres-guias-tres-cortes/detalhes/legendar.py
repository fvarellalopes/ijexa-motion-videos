from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EDITS = Path(__file__).resolve().parent
OUTPUTS = ROOT / "entrega"

FILMS = {
    "navalha": ("maria-navalha-editorial-revisado",
                "maria-navalha-com-detalhes"),
    "mulambo": ("maria-mulambo-detalhes",
                "maria-mulambo-com-detalhes"),
}

if __name__ == "__main__":
    for name, (master, target) in FILMS.items():
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-i", str(OUTPUTS / f"{master}.mp4"),
             "-vf", f"ass={name}.ass",
             "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-threads", "3",
             "-c:a", "copy", "-movflags", "+faststart",
             str(OUTPUTS / f"{target}.mp4")],
            cwd=EDITS, check=True,
        )
