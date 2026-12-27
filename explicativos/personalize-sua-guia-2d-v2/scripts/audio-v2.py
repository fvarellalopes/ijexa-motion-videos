from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
assets = root / "assets"
source = assets / "imported/ijexa"
swaps_ms = [6500, 7200, 7900, 8600, 9300, 10000]
branches = "".join(f"[tap{i}]" for i in range(len(swaps_ms)))
music = "[0:a]apad=whole_dur=19,atrim=duration=19,afade=t=in:d=0.16,afade=t=out:st=17.9:d=1.1,volume=0.8[bed]"
split = f"[1:a]atrim=duration=0.23,afade=t=out:st=0.12:d=0.11,volume=0.35,asplit={len(swaps_ms)}{branches}"
delays = [
    f"[tap{i}]adelay={milliseconds}:all=1[cut{i}]"
    for i, milliseconds in enumerate(swaps_ms)
]
cuts = "".join(f"[cut{i}]" for i in range(len(swaps_ms)))
mix = f"[bed]{cuts}amix=inputs={1 + len(swaps_ms)}:duration=first:normalize=0[mix]"
subprocess.run(
    [
        "ffmpeg", "-y", "-v", "error", "-i", str(source / "trilha-original.wav"),
        "-i", str(source / "toque-vidro.wav"), "-filter_complex",
        ";".join([music, split, *delays, mix]), "-map", "[mix]", "-c:a", "aac",
        "-b:a", "160k", str(assets / "generated/trilha.m4a"),
    ],
    check=True,
)
