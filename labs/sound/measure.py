"""Measure recordings. Starter for the project "Five copies: which can you trust?".

usage: python3 measure.py original.wav copy-a.wav copy-b.wav ...

read() and level() are finished. The three functions marked TODO are yours: each returns None until you write it.
"""
import math
import struct
import sys
import wave

TONES = (1000, 2000, 3000, 8000, 10000, 12000)


def read(path):
    """The sample rate and the samples of a mono 16-bit WAV file."""
    with wave.open(path) as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise SystemExit(f"{path}: this tool reads mono 16-bit files only")
        count = w.getnframes()
        return w.getframerate(), struct.unpack(f"<{count}h", w.readframes(count))


def level(samples, freq, rate):
    """How strong the tone of `freq` hertz is, in dBFS. Below -99 it says -99: there is no such tone."""
    a = b = 0.0
    for k, v in enumerate(samples):
        angle = 2 * math.pi * freq * k / rate
        a += v * math.cos(angle)
        b += v * math.sin(angle)
    height = 2 * math.hypot(a, b) / len(samples) / 32768
    return max(-99.0, 20 * math.log10(height)) if height else -99.0


def peak(samples):
    """TODO: the largest swing in dBFS, upwards or downwards. 32768 is full scale."""


def at_limit(samples):
    """TODO: how many samples are 32767 or -32768."""


def step(samples):
    """TODO: the largest whole number that divides every sample. math.gcd(a, b) does it for two numbers."""


def main():
    for path in sys.argv[1:]:
        rate, samples = read(path)
        print(f"{path}: {rate} Hz, {len(samples)} samples, {len(samples) / rate:.3f} s")
        found = peak(samples)
        print("  peak", "TODO" if found is None else f"{found:.1f} dBFS", "| at the limit", at_limit(samples), "| step", step(samples))
        for freq in TONES:
            if freq < rate / 2:
                print(f"  {freq:6} Hz {level(samples, freq, rate):7.1f} dBFS")


if __name__ == "__main__":
    main()
