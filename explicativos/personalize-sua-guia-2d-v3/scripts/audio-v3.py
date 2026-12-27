from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
assets = root / "assets"
source = assets / "imported/ijexa"
DURACAO = 23.6

# toques de vidro em cada troca de detalhe + entrada do cartao final
# tiquetaque das contas entrando + toque nos pingentes e nos cortes
toques = [(int(5920 + i * 42), 0.14) for i in range(28)]
toques += [
    (7100, 0.32), (9420, 0.34), (10620, 0.34), (11620, 0.34),
    (13200, 0.24), (16400, 0.24), (19600, 0.26),
]

musica = (
    f"[0:a]apad=whole_dur={DURACAO},atrim=duration={DURACAO},"
    f"afade=t=in:d=0.2,afade=t=out:st={DURACAO - 1.4}:d=1.3,volume=0.78[bed]"
)
split = (
    f"[1:a]atrim=duration=0.23,afade=t=out:st=0.12:d=0.11,asplit={len(toques)}"
    + "".join(f"[tap{i}]" for i in range(len(toques)))
)
delays = []
for i, (ms, vol) in enumerate(toques):
    delays.append(f"[tap{i}]volume={vol},adelay={ms}:all=1[cut{i}]")
cuts = "".join(f"[cut{i}]" for i in range(len(toques)))
mix = f"[bed]{cuts}amix=inputs={1 + len(toques)}:duration=first:normalize=0[mix]"

subprocess.run(
    [
        "ffmpeg", "-y", "-v", "error",
        "-stream_loop", "-1", "-i", str(source / "trilha-original.wav"),
        "-i", str(source / "toque-vidro.wav"),
        "-filter_complex", ";".join([musica, split, *delays, mix]),
        "-map", "[mix]", "-c:a", "aac", "-b:a", "160k",
        str(assets / "generated/trilha-v4.m4a"),
    ],
    check=True,
)
print("trilha-v4.m4a pronta")
