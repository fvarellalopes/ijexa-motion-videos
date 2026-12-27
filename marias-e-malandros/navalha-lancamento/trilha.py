from pathlib import Path
import wave

import numpy as np
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent
RATE = 48000
LENGTH = 12
rng = np.random.default_rng(45)
time = np.arange(RATE * LENGTH) / RATE
mix = np.zeros((len(time), 2))


def play(sound, start, weight=1, position=.5):
    origin = round(start * RATE)
    end = min(origin + len(sound), len(time))
    if end > origin:
        pan = np.sqrt([1-position, position])
        mix[origin:end] += sound[:end-origin, None] * weight * pan


def drum():
    t = np.arange(round(.33 * RATE)) / RATE
    pitch = 53 + 72 * np.exp(-t * 32)
    return np.sin(np.cumsum(2 * np.pi * pitch / RATE)) * np.exp(-t * 14) * np.minimum(t / .003, 1)


def texture(seconds, low, high):
    source = rng.normal(size=round(seconds * RATE))
    return sosfilt(butter(3, [low, high], btype="bandpass", fs=RATE, output="sos"), source)


def ticks():
    t = np.arange(round(.11 * RATE)) / RATE
    return texture(.11, 4200, 8500) * np.exp(-t * 55) * np.minimum(t / .002, 1)


def swipe():
    t = np.arange(round(.28 * RATE)) / RATE
    return texture(.28, 230, 5400) * np.sin(np.pi * t / .28)**2 * (t / .28)


def bell(note):
    t = np.arange(round(1.45 * RATE)) / RATE
    z = np.sin(2 * np.pi * note * t) + .18 * np.sin(2 * np.pi * note * 2.67 * t)
    return z * np.exp(-t * 4.8) * np.minimum(t / .021, 1)


for start, gain in [(0.01, .38), (.78, .21), (1.60, .42), (2.33, .22), (3.32, .34),
                    (4.13, .23), (5.20, .42), (6.03, .22), (7.27, .53), (8.13, .26), (9.59, .38)]:
    play(drum(), start, gain)
    play(ticks(), start+.13, .12, .62)
for start, note, gain in [(0.03, 349, .07), (1.62, 261.6, .13), (3.38, 311.1, .12),
                          (5.24, 392, .15), (7.34, 523.25, .17), (9.64, 261.6, .12), (10.03, 392, .09)]:
    play(bell(note), start, gain, .34)
    play(bell(note*1.5), start+.046, gain*.41, .72)
for at in (1.33, 3.12, 4.91, 7.00, 9.31):
    play(swipe(), at, .23, .59)
for i, note in enumerate((65.41, 98, 130.81, 155.56)):
    phase = .54 * i
    wobble = .21 * np.sin(2*np.pi * .22 * time + phase)
    pad = np.sin(2*np.pi * note * time + wobble) * (.65 + .35*np.sin(time*.64+phase)) * .028
    mix += pad[:, None] * np.sqrt([.67 if i % 2 else .33, .33 if i % 2 else .67])

mix *= np.minimum((LENGTH-time)/.7, 1)[:, None]
mix = np.tanh(mix * 1.48) * .88
with wave.open(str(ROOT / "assets" / "trilha.wav"), "wb") as track:
    track.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
    track.writeframes((mix * 32767).astype("<i2").tobytes())
