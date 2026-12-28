"""Make the six recordings of the project "Five copies: which can you trust?".

usage: python3 make.py [FOLDER]       (Python 3, standard library only; writes into the current folder if none is given)

Do not read this before you have named the faults yourself: every one of them is explained below.
"""
import math
import struct
import sys
import wave
from pathlib import Path

RATE, COUNT = 48000, 24000                      # half a second


def tone(freq, height):
    return [height * math.sin(2 * math.pi * freq * k / RATE) for k in range(COUNT)]


def fit(values):
    """Whole numbers that a signed 16-bit sample can hold. Whatever is too large is cut off."""
    return [max(-32768, min(32767, round(v))) for v in values]


def low_pass(samples, cut, taps=101):
    """Weaken everything above `cut` hertz: every new sample is a weighted average of the 101 samples around it."""
    middle, weights = taps // 2, []
    for i in range(taps):
        t = i - middle
        ideal = 2 * cut / RATE if t == 0 else math.sin(2 * math.pi * cut * t / RATE) / (math.pi * t)
        weights.append(ideal * (0.54 - 0.46 * math.cos(2 * math.pi * i / (taps - 1))))
    total, last = sum(weights), len(samples) - 1
    return [sum(w * samples[i + middle - j] for j, w in enumerate(weights) if 0 <= i + middle - j <= last) / total
            for i in range(len(samples))]


def save(path, samples, rate):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    # 1,000 Hz at half of full scale and 10,000 Hz at a quarter
    original = fit(a + b for a, b in zip(tone(1000, 16384), tone(10000, 8192)))
    save(folder / "original.wav", original, RATE)
    # A: three times louder than the format allows, so the tops are cut off
    save(folder / "copy-a.wav", fit(3 * v for v in original), RATE)
    # B: only every 1,024th step is used. 65,536 / 1,024 = 64 steps, which is 6 bits in a 16-bit file
    save(folder / "copy-b.wav", fit(1024 * round(v / 1024) for v in original), RATE)
    # C: every sixth sample is kept and nothing is filtered first, so 10,000 Hz folds down to 2,000 Hz
    save(folder / "copy-c.wav", original[::6], RATE // 6)
    # D: the same rate, but filtered first. 10,000 Hz is gone, and nothing false has taken its place
    save(folder / "copy-d.wav", fit(low_pass(original, 3400)[::6]), RATE // 6)
    # E: the samples of the original behind a header with the wrong rate
    save(folder / "copy-e.wav", original, 44100)


if __name__ == "__main__":
    main()
