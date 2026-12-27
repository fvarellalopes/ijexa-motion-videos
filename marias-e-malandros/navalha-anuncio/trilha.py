from pathlib import Path
import wave

import numpy as np
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent
RATE = 48000
LENGTH = 13.2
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


for start, gain in [(0.01, .44), (.79, .22), (1.56, .29), (2.40, .47), (3.18, .24), (3.94, .41),
                    (4.75, .23), (5.58, .46), (6.43, .24), (7.50, .43), (7.88, .20), (8.30, .23),
                    (9.18, .29), (10.30, .44), (11.15, .21)]:
    play(drum(), start, gain)
    play(ticks(), start+.13, .12, .62)
for start, note, gain in [(0.03, 349, .09), (2.43, 261.6, .16), (3.98, 311.1, .15),
                          (5.61, 392, .18), (7.51, 261.6, .13), (7.90, 311.1, .13), (8.31, 392, .12),
                          (10.33, 261.6, .16), (10.71, 392, .12)]:
    play(bell(note), start, gain, .34)
    play(bell(note*1.5), start+.046, gain*.41, .72)
for at in (2.10, 3.80, 5.43, 7.20, 10.03):
    play(swipe(), at, .23, .59)
for i, note in enumerate((65.41, 98, 130.81, 155.56)):
    phase = .54 * i
    wobble = .21 * np.sin(2*np.pi * .22 * time + phase)
    pad = np.sin(2*np.pi * note * time + wobble) * (.65 + .35*np.sin(time*.64+phase)) * .028
    mix += pad[:, None] * np.sqrt([.67 if i % 2 else .33, .33 if i % 2 else .67])

mix *= np.minimum((LENGTH-time)/.7, 1)[:, None]
mix = np.tanh(mix * 1.48) * .88
with wave.open(str(ROOT / "assets" / "batida.wav"), "wb") as track:
    track.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
    track.writeframes((mix * 32767).astype("<i2").tobytes())
