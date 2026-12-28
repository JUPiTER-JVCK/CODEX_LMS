#!/usr/bin/env python3
"""Check every number, picture, run block, code solution and book reference in sound.md. Standard library; writes nothing."""

import base64
import cmath
import contextlib
import functools
import io
import math
import random
import re
import struct
import wave
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
BRIEF = HERE.with_name("sound.md").read_text(encoding="utf-8")
FLAT = re.sub(r"\s+", " ", BRIEF)

# The ASCII pictures of section 4, as the builder starts from them. Their lines count towards study time.
PICTURES = {
    "waves": r"""
 peak   _               _
      /   \           /   \
 ----+-----+---------+-----+---- rest
              \     /
 trough         \_/
      |<---- one period --->|
 ||||| |  |  |  ||||| |  |  |    air: bunched, spread
""",
    "level": r"""
   0 dBFS  ============  full scale
  -6 dBFS  ------        half
 -20 dBFS  --            a tenth
""",
    "sampling": r"""
        o---o
      o       o
 ----o---------o---------o----  one stem at each o
                 o     o
                   o-o
 list: 0  11585  16384  11585  0  ...
""",
    "aliasing": r"""
 7000 Hz  /\/\/\/\/\/\/\/\
 samples  o    o    o    o    o
 1000 Hz  \____/''''\____/''''
""",
    "bits": r"""
     __--""--__              ______  <- cut flat
   _|          |_           /      \
 _|              |_        /        \
 steps over the curve      clipping
""",
    "pcm": r"""
 [header: rate, channels, bits][L0 R0][L1 R1][L2 R2]
""",
    "playback": r"""
 numbers -> DAC ->  _|""|_  -> filter -> ~~~ -> amplifier -> speaker
""",
    "path": r"""
 air -> mic -> filter -> ADC -> buffer -> driver -> mixer -\
                                                          program
 ear <- speaker <- amp <- DAC <- buffer <- driver <- mixer -/
""",
    "pc-audio": r"""
 memory <== DMA ==> [controller: digital only]
                          |  clock, sync
                          |  data out, data in     <- the link
                    [codec: ADC, DAC, mixer]
                          |
                       sockets
""",
    "smaller": r"""
 level  #
        #.
        # . .     mask line
        # : . . .
        +---------- frequency
""",
}

# The three run blocks, run below.
RUNS = {
    "sampling": """
import math

def sample(freq, rate, n):
    return [round(16384 * math.sin(2 * math.pi * freq * k / rate)) for k in range(n)]

print("1,000 Hz at 8,000:", sample(1000, 8000, 8))
print("4,000 Hz at 8,000:", sample(4000, 8000, 8))
""",
    "bits": """
import math, random

def snr(bits):
    half = 2 ** (bits - 1)
    noise = power = 0
    for k in range(48000):
        v = 0.99 * math.sin(2 * math.pi * 997 * k / 48000)
        q = max(-half, min(half - 1, round(v * half))) / half
        noise += (q - v) ** 2
        power += v * v
    return 10 * math.log10(power / noise)

for bits in (8, 16):
    print(f"{bits:2} bits: {snr(bits):.1f} dB")

random.seed(1)
tiny = [0.4 * math.sin(2 * math.pi * 1000 * k / 48000) for k in range(48)]
print("without dither:", sorted({round(v) for v in tiny}))
print("with dither:   ", sorted({round(v + random.random() - random.random()) for v in tiny}))
""",
    "pcm": """
import struct

frames = struct.pack("<4h", 1, -1, 2, -2)   # left, right, left, right
print(len(frames), "bytes:", frames.hex(" "))
for name, rate, bits, channels in (("CD", 44100, 16, 2), ("telephone", 8000, 8, 1)):
    per_second = rate * bits // 8 * channels
    print(f"{name}: {per_second} bytes a second, {per_second * 8 / 1000} kbit/s")
""",
}


def says(*phrases):
    for phrase in phrases:
        if phrase not in FLAT:
            raise AssertionError(f"brief is missing: {phrase}")


def close(value, wanted, tolerance=0.05):
    if abs(value - wanted) > tolerance:
        raise AssertionError(f"{value} is not {wanted} (+/- {tolerance})")


def db(ratio):
    return 20 * math.log10(ratio)


def tone(freq, rate, n, amp):
    return [amp * math.sin(2 * math.pi * freq * k / rate) for k in range(n)]


def level_db(samples, freq, rate, full=32768):
    total = sum(v * cmath.exp(-2j * math.pi * freq * k / rate) for k, v in enumerate(samples))
    amp = 2 * abs(total) / len(samples)
    return db(amp / full) if amp else -999.0


def alias(freq, rate):
    return abs(freq - rate * round(freq / rate))


def reader_words(text):
    """Words as a reader meets them: no link targets, bold marks, list dashes, table labels or box labels."""
    text = re.sub(r"\]\([^)]*\)", "", text).replace("[", "").replace("**", "")
    text = re.sub(r"(?m)^Table \([^\n]*\n", "", text)
    text = re.sub(r"(?m)^- ", "", text)
    text = re.sub(r"(?m)^(Analogy\.|Box \(`\w+`\):) ", "", text).replace("Draft. ", "")
    return len(text.split())


def itemise():
    words, lines = {}, {}
    words["opening"] = reader_words(re.search(r'\*\*Opening situation\.\*\* "(.*?)"\n', BRIEF, re.S).group(1))
    section4 = BRIEF.split("## 4. Sections")[1].split("## 5. Labs")[0]
    for part in re.split(r"\n(?=### )", section4)[1:]:
        head = part.split("\n")[0]
        found = re.match(r"### `([\w-]+)` - (.*)", head)
        if not found:
            continue                                   # "In short" is the summary field and is not counted
        ident, title = found.groups()
        if ident == "mistakes":
            words[ident] = reader_words(title) + reader_words(part.split("\n", 1)[1])
            continue
        body = part[part.index("**Draft.**"):part.index("**Picture.**")]
        words[ident] = reader_words(title) + reader_words(body)
    words["mistakes"] += reader_words(re.search(r'\*\*Closing paragraph:\*\* "(.*?)"\n', BRIEF, re.S).group(1))
    for ident in words:
        code = PICTURES.get(ident, "") + RUNS.get(ident, "")
        lines[ident] = sum(bool(x.strip()) for x in code.splitlines())
    assert set(PICTURES) <= set(words) and set(RUNS) <= set(words)
    return words, lines


def study_time():
    source = (ROOT / "tools/restructure.py").read_text(encoding="utf-8")
    assert "PACE = {'words': 200, 'code': 6}" in source
    assert "'run': 0.5, 'py': 12, 'js': 12, 'terminal': 5, 'think': 5, 'question': 1, 'lab': 5" in source
    assert "return max(5, 5 * round(x / 5))" in source
    words, lines = itemise()
    total_words, total_lines = sum(words.values()), sum(lines.values())
    minutes = total_words / 200 + total_lines / 6 + len(RUNS) * 0.5 + 5 * 5 + 3 * 12 + 4 * 5 + 10 * 1
    stated = 5 * round(minutes / 5)
    print("  items (words/code lines):", {k: f"{words[k]}/{lines[k]}" for k in words})
    print(f"  words {total_words}, code lines {total_lines}, minutes {minutes:.1f} -> {stated}")
    for name, label in (("opening", "opening"), ("waves", "`waves`"), ("level", "`level`"), ("sampling", "`sampling`"),
                        ("aliasing", "`aliasing`"), ("bits", "`bits`"), ("pcm", "`pcm`"), ("playback", "`playback`"),
                        ("path", "`path`"), ("pc-audio", "`pc-audio`"), ("smaller", "`smaller`"),
                        ("mistakes", "`mistakes` and closing paragraph")):
        says(f"{label} {words[name]}/{lines[name]}")
    says(f"{total_words:,} words ({total_words / 200:.1f} minutes)", f"{total_lines} code lines ({total_lines / 6:.1f})",
         f"Sum {minutes:.1f}", f"shown as {stated}", f"**{stated} minutes**")
    assert 90 <= stated <= 200


def run_blocks():
    printed = {}
    for name, code in RUNS.items():
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(code, {})
        printed[name] = out.getvalue()
        print("  " + out.getvalue().rstrip().replace("\n", "\n  "))
    assert "4,000 Hz at 8,000: [0, 0, 0, 0, 0, 0, 0, 0]" in printed["sampling"]
    eight, sixteen = re.findall(r"bits: ([\d.]+) dB", printed["bits"])
    says(f"({eight} and {sixteen} dB)")
    assert "without dither: [0]" in printed["bits"] and "with dither:    [-1, 0, 1]" in printed["bits"]
    assert "CD: 176400 bytes a second, 1411.2 kbit/s" in printed["pcm"] and "64.0 kbit/s" in printed["pcm"]


def waves_and_levels():
    close(1000 / 440, 2.27, 0.005)
    close(1000 / 343, 2.9, 0.05)
    close(343 / 20, 17, 0.2)
    close(100 * 343 / 1000, 34, 0.4)
    close(100 * 343 / 20000, 1.7, 0.02)
    close(db(2), 6, 0.03)
    close(db(10), 20)
    close(db(0.5), -6.0)
    close(db(0.1), -20)
    close(db(1 / math.sqrt(2)), -3.0, 0.02)
    close(db(0.0625), -24.1)
    close(db(0.125), -18, 0.1)
    close(db(0.25), -12, 0.1)
    close(db(0.02), -34, 0.05)
    close(db(0.25) / db(0.5), 2, 0.001)                                   # -12 dBFS is about two bits
    close(40 / 2 ** ((90 - 80) / 3), 4, 0.05)                             # WHO: 80 dB 40 h, halved every 3 dB
    says("2.27 ms", "2.9 ms", "17 m at 20 Hz", "34 cm at 1,000 Hz", "1.7 cm at 20,000 Hz", "-6.0 dBFS", "-24.1 dBFS")


def sampling_and_alias():
    assert [r // 2 for r in (8000, 44100, 48000)] == [4000, 22050, 24000]
    assert all(abs(v) < 1e-6 for v in tone(4000, 8000, 64, 16384))        # exactly half the rate: all zeros
    seven, one = tone(7000, 8000, 64, 1), tone(1000, 8000, 64, 1)
    assert all(abs(a + b) < 1e-9 for a, b in zip(seven, one))             # the same list, upside down
    assert all(abs(a - b) < 1e-9 for a, b in zip(tone(9000, 8000, 64, 1), one))
    assert alias(7000, 8000) == alias(9000, 8000) == 1000
    assert alias(8000, 11025) == 3025
    assert alias(10000, 11025) == 1025
    assert 11025 / 2 == 5512.5 and 10000 - 5512.5 == 4487.5
    assert alias(10000, 48000 // 6) == 2000
    says("7,000 Hz", "lands on 3,025 Hz", "**Right:** 1,025 Hz", "4,487.5 Hz")


def quantise(samples, bits):
    half = 2 ** (bits - 1)
    return [max(-half, min(half - 1, round(v * half))) for v in samples]


def snr_db(samples, bits):
    half = 2 ** (bits - 1)
    out = quantise(samples, bits)
    noise = sum((q / half - v) ** 2 for q, v in zip(out, samples))
    return 10 * math.log10(sum(v * v for v in samples) / noise)


def bits():
    assert (2 ** 8, 2 ** 16, 2 ** 24) == (256, 65536, 16777216)
    close(6.02 * 8 + 1.76, 50, 0.1)
    close(6.02 * 16 + 1.76, 98, 0.1)
    assert quantise([0, 0.5, 1.0, -1.0], 8) == [0, 64, 127, -128]
    sine = tone(997, 48000, 48000, 0.99)
    assert 49 <= snr_db(sine, 8) <= 51 and 97 <= snr_db(sine, 16) <= 99
    close(db(2 ** 8), 48, 0.2)                                            # eight more bits
    small = tone(1000, 48000, 48000, 0.4)                                 # dither keeps a 0.4-step tone
    assert set(round(v) for v in small) == {0}
    random.seed(1)
    dithered = [round(v + random.random() - random.random()) for v in small]
    close(level_db(dithered, 1000, 48000, full=1), db(0.4), 0.5)
    # lab-sound-bits: span of a 1 kHz tone in 16 bits
    for dbfs, span_wanted, bits_wanted in ((-24, 4137, 12), (-36, 1039, 10)):
        s = [round(v) for v in tone(1000, 48000, 480, 32768 * 10 ** (dbfs / 20))]
        span = max(s) - min(s) + 1
        assert span == span_wanted, span
        close(math.log2(span), bits_wanted, 0.05)
    assert 16 - round(36 / 6.02) == 10 and 16 - round(36 / 3) == 4
    says("`quantise([0, 0.5, 1.0, -1.0], 8) == [0, 64, 127, -128]`", "above -36 dBFS", "**Right:** 10.")


def sizes():
    assert 44100 * 2 * 2 == 176400
    close(176400 * 8 / 1000, 1411.2, 0.001)
    close(176400 * 60 / 1e6, 10.6, 0.05)
    assert 8000 * 8 == 64000
    close(1000 * 44100 / 48000, 918.75, 0.001)
    close(60 * 48000 / 44100, 65.3, 0.05)
    assert 128000 * 60 // 8 == 960000
    close(176400 * 60 / 960000, 11, 0.05)
    assert 44100 * 2 * 2 * 180 == 31752000
    assert 128000 * 180 // 8 == 2880000
    close(31752000 / 2880000, 11, 0.05)
    says("176,400 bytes", "1,411.2 kbit/s", "10.6 MB", "64 kbit/s", "918.75 Hz", "960,000 bytes",
         "31,752,000 bytes", "2,880,000 bytes", "65.3 seconds")


def delays_and_links():
    close(1000 * 512 / 48000, 10.7)
    close(2000 * 512 / 48000, 21.3)
    close(1000 * 4096 / 48000, 85.3)
    close(2000 * 4096 / 48000, 171, 0.5)
    close(2000 * 256 / 96000, 5.3)
    close(1000 * 256 / 96000, 2.7)
    close(2000 * 256 / 48000, 10.7)
    assert 16 + 12 * 20 == 256 and 256 * 48000 == 12288000                # AC-link
    assert 48000 * 441 == 44100 * 480                                     # 441 samples in 480 frames
    assert 1000 * 48000 == 48_000_000 and 500 * 48000 == 24_000_000       # HD Audio link
    says("10.7 ms", "21.3 ms", "85.3 ms", "171 ms", "**Right:** 5.3 ms", "12,288,000 / 256 = 48,000",
         "441 samples for every 480 frames", "48 and 24 Mbit/s")


def masking():
    def mask(freq, loud=-6, at=1000):
        return loud - 20 - 60 * abs(math.log2(freq / at))

    assert -40 < mask(1100) and -30 > mask(3000)                          # the drawn tones: dropped, kept
    assert -35 < mask(950)                                                # the right answer is dropped
    assert -20 > mask(900) and -50 > mask(2000) and -45 > mask(600)       # the three wrong ones are kept
    close(mask(900), -35, 0.5)
    close(mask(2000), -86, 0.5)
    close(mask(600), -70, 0.5)
    says("`L - 20 - 60 × |log2(f / fm)|`", "about -35 dBFS", "-86 dBFS", "about -70 dBFS")


def fir_lowpass(cut, rate, taps=101):
    middle, h = (taps - 1) / 2, []
    for i in range(taps):
        t = i - middle
        s = 2 * cut / rate if t == 0 else math.sin(2 * math.pi * cut * t / rate) / (math.pi * t)
        h.append(s * (0.54 - 0.46 * math.cos(2 * math.pi * i / (taps - 1))))
    gain = sum(h)
    return [v / gain for v in h]


def clamp(values):
    return [max(-32768, min(32767, round(v))) for v in values]


def wav_bytes(samples, rate):
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(struct.pack(f"<{len(samples)}h", *samples))
    return out.getvalue()


def project():
    rate, n = 48000, 24000
    original = clamp(a + b for a, b in zip(tone(1000, rate, n, 16384), tone(10000, rate, n, 8192)))
    close(level_db(original, 1000, rate), -6.0)
    close(level_db(original, 10000, rate), -12.0)

    a = clamp(3 * v for v in original)
    at_limit = sum(v in (32767, -32768) for v in a)
    assert at_limit == 11000
    close(100 * at_limit / n, 46, 0.5)
    close(db(math.hypot(*a) / math.hypot(*original)), 6.3)
    for freq, wanted in ((3000, -19.4), (8000, -15.9), (12000, -14.3)):
        close(level_db(a, freq, rate), wanted)
        assert level_db(original, freq, rate) < -60

    b = clamp(1024 * round(v / 1024) for v in original)
    noise = sum((x - y) ** 2 for x, y in zip(b, original))
    close(10 * math.log10(sum(v * v for v in original) / noise), 33.1)

    c = original[::6]
    close(level_db(c, 2000, 8000), -12.0)

    h = fir_lowpass(3400, rate)
    half = len(h) // 2
    smooth = [sum(h[j] * original[i + half - j] for j in range(len(h)) if 0 <= i + half - j < n) for i in range(n)]
    d = clamp(smooth[::6])
    assert level_db(d, 2000, 8000) < -60
    close(level_db(d, 1000, 8000), -6.0)

    with wave.open(io.BytesIO(wav_bytes(original, 44100))) as w:
        close(w.getnframes() / w.getframerate(), 0.544, 0.0005)
        e = list(struct.unpack(f"<{w.getnframes()}h", w.readframes(w.getnframes())))
    close(level_db(e, 918.75, 44100), -6.0)
    close(level_db(e, 1000, 44100), -53, 0.5)

    step = lambda s: functools.reduce(math.gcd, s, 0)
    assert step(b) == 1024
    assert [step(s) for s in (original, a, c, d, e)] == [1] * 5

    files = [wav_bytes(s, r) for s, r in ((original, rate), (a, rate), (b, rate), (c, 8000), (d, 8000), (original, 44100))]
    close(sum(map(len, files)) / 1000, 208, 0.5)
    close(sum(len(base64.b64encode(f)) for f in files) / 1000, 278, 0.5)
    says("11,000 of 24,000 samples", "3,000 Hz (-19.4 dBFS), 8,000 (-15.9), 12,000 (-14.3)", "46% of its samples", "RMS 6.3 dB up",
         "is 1,024 (elsewhere 1)", "33.1 dB", "-12.0 dBFS that was never recorded", "below -60 dBFS",
         "lasts 0.544 s, not 0.500 s", "reads -53 dBFS", "208 KB, or 278 KB as base64")


def exercises():
    high = tone(10000, 48000, 4800, 0.5)
    spaces = {}
    blocks = re.findall(r"```python\n(.*?)```", BRIEF, re.S)
    assert len(blocks) == 3
    for block, name in zip(blocks, ("quantise", "keep_every", "report")):
        space = {}
        exec(block, space)
        spaces[name] = space
    q = spaces["quantise"]
    assert q["quantise"]([0, 0.5, 1.0, -1.0], 8) == [0, 64, 127, -128]
    assert 49 <= q["snr_db"](tone(997, 48000, 48000, 0.99), 8) <= 51
    kept = spaces["keep_every"]["keep_every"](high, 6)
    averaged = spaces["keep_every"]["average_every"](high, 6)
    close(level_db(kept, 2000, 8000, full=1), level_db(high, 10000, 48000, full=1), 0.001)
    close(level_db(kept, 2000, 8000, full=1) - level_db(averaged, 2000, 8000, full=1), 14.3)
    assert spaces["report"]["report"](wav_bytes([0, 16384, -16384, 32767], 8000)) == (8000, 0.0005, 0.0, 1)


def book():
    """What the brief says it links to or changes is there: worded as it says, or already changed as it asks."""
    def read(name):
        return (ROOT / "chapters" / name).read_text(encoding="utf-8")

    sdr, codes = read("ch_rf_03_sdr.py"), read("ch_found_03_codes.py")
    physics, opencv, machine = read("ch_rf_00_physics.py"), read("ch_data_05_opencv.py"), read("ch_found_02_machine.py")
    for old, new in (("a real signal in a false place.", "#sound/aliasing"),
                     ("Everything above 14.4 MHz, half the rate, is mirrored below it [DS].", "#sound/aliasing"),
                     ("are cut off", "#sound/bits"), ("the rounding noise", "#sound/bits"),
                     ("('alias (sampling)',", "#sound/aliasing"), ("('clipping',", "#sound/bits")):
        assert old in sdr or new in sdr, old
    assert "about 6 dB per bit." in physics
    assert "This is aliasing." in opencv
    assert "showed how bits are written so that they take less space" in machine
    assert "You have seen what can be done with bits, but not what does it." in codes or "](#sound)" in codes
    for source, anchors in ((physics, ("decibels", "overload", "waves")), (sdr, ("rate", "direct", "gain", "decimation")),
                            (opencv, ("image-resampling",)), (codes, ("lossy", "huffman")),
                            (read("ch_found_formats.py"), ("chunks", "everyday", "numbers")),
                            (read("ch_found_hw_embedded.py"), ("voltage", "analyser")),
                            (read("ch_found_hdmi.py"), ("control",)), (read("ch_pr_02_game.py"), ("sound",))):
        for anchor in anchors:
            assert re.search(rf"H[23]\(.*['\"]{anchor}['\"]\)", source), anchor
    assert "hwemb-sample" in read("ch_found_hw_embedded.py")
    everything = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "chapters").glob("ch_*.py") if p.name != "ch_sound.py")
    for ident in ("lab-sound-", "sound-ex-", "sound-checkpoint", "sound-project"):
        assert ident not in everything, ident
    for name in ("afinfo", "afplay", "afconvert"):
        assert f"CMD('{name}'" not in everything, name
    assert re.findall(r"(?m)^## (\d+)\.", BRIEF) == [str(i) for i in range(1, 11)]
    used = {int(n) for n in re.findall(r"SOURCE (\d+)", BRIEF)}
    listed = {int(n) for n in re.findall(r"(?m)^(\d+)\. https://", BRIEF)}
    assert used <= listed and listed == set(range(1, len(listed) + 1)), used - listed
    for word in ("openstax.org/", "ss64.com/", "ccrma.stanford.edu/", "intel.com/content"):
        assert word not in BRIEF, word


def word_limit():
    words = len(BRIEF.split())
    print("  words in the brief:", words)
    assert words <= 6000, words


def main():
    checks = (study_time, run_blocks, waves_and_levels, sampling_and_alias, bits, sizes, delays_and_links, masking, project,
              exercises, book, word_limit)
    for check in checks:
        check()
        print("ok", check.__name__)


if __name__ == "__main__":
    main()
