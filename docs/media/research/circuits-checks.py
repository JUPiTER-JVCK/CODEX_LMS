#!/usr/bin/env python3.12
"""Check every number in circuits.md, and hold the project's supplied files.

    python3.12 circuits-checks.py                 run the checks
    python3.12 circuits-checks.py --write FOLDER  write the four project files into FOLDER
    python3.12 circuits-checks.py --table         print the time table of section 1
"""

import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BRIEF = (HERE / "circuits.md").read_text(encoding="utf-8")

# The supplied files of the project, as they stand before the reader repairs them.
FILES = {
    'divider.cir': r'''sensor output (5 V) into a 3.3 V input
V1 sensor 0 DC 5
R1 sensor pin 10k
R2 pin 0 100k
Rin pin 0 1meg
.control
op
print v(pin)
.endc
.end
''',
    'pullup.cir': r'''I2C data line released, 200 pF bus
V1 vdd 0 DC 3.3
R1 vdd sda 10k
C1 sda 0 200p IC=0
.control
tran 1n 10u uic
meas tran t30 when v(sda)=0.99 rise=1
meas tran t70 when v(sda)=2.31 rise=1
let rise = t70 - t30
print rise
.endc
.end
''',
    'reset.cir': r'''reset line held low by a capacitor at power-on
V1 vdd 0 DC 3.3
R1 vdd rst 10k
C1 rst 0 100n IC=0
.control
tran 1u 50m uic
meas tran t70 when v(rst)=2.31 rise=1
.endc
.end
''',
    'bench.py': r'''# Plain-Python stand-in for the three netlists: resistors, one capacitor to ground, DC sources to ground.
import math
import sys

UNITS = (('meg', 1e6), ('k', 1e3), ('m', 1e-3), ('u', 1e-6), ('n', 1e-9), ('p', 1e-12))

def value(text):
    for suffix, factor in UNITS:
        if text.lower().endswith(suffix):
            return float(text[:-len(suffix)]) * factor
    return float(text)

def read(path):
    fixed, res, caps, inside = {'0': 0.0}, [], [], False
    with open(path) as f:
        lines = f.read().splitlines()[1:]            # the first line is the title
    for line in lines:
        w = line.split()
        if not w:
            continue
        if w[0] in ('.control', '.endc'):
            inside = w[0] == '.control'
        elif not inside and w[0][0] in 'Vv':
            fixed[w[1]] = value(w[-1])
        elif not inside and w[0][0] in 'Rr':
            res.append((w[1], w[2], value(w[3])))
        elif not inside and w[0][0] in 'Cc':
            caps.append((w[1], value(w[3])))
    return fixed, res, caps

def solve(fixed, res, extra):
    """Current into every free node adds to zero."""
    free = sorted({n for a, b, _ in res for n in (a, b)} - set(fixed))
    rows = [[0.0] * (len(free) + 1) for _ in free]
    for a, b, r in res:
        for x, y in ((a, b), (b, a)):
            if x in free:
                row = rows[free.index(x)]
                row[free.index(x)] += 1 / r
                if y in free:
                    row[free.index(y)] -= 1 / r
                else:
                    row[-1] += fixed[y] / r
    for node, (conductance, current) in extra.items():
        rows[free.index(node)][free.index(node)] += conductance
        rows[free.index(node)][-1] += current
    for c in range(len(free)):
        for i in range(len(free)):
            if i != c:
                k = rows[i][c] / rows[c][c]
                rows[i] = [p - k * q for p, q in zip(rows[i], rows[c])]
    return {n: rows[i][-1] / rows[i][i] for i, n in enumerate(free)}

fixed, res, caps = read(sys.argv[1])
for node, volts in solve(fixed, res, {}).items():
    print(f'{node} settles at {volts:.3f} V')
if caps:
    node, c = caps[0]
    supply = max(fixed.values())
    final = solve(fixed, res, {})[node]
    if final <= 0.7 * supply:                        # it would wait for ever
        sys.exit(f'{node} never reaches 70% of {supply:g} V: it stops at {final:.3f} V')
    # The resistance the capacitor sees: every source at 0 V, 1 A pushed into its node.
    resistance = solve(dict.fromkeys(fixed, 0.0), res, {node: (0.0, 1.0)})[node]
    t30, t70 = (-resistance * c * math.log(1 - part * supply / final) for part in (0.3, 0.7))
    print(f'30% after {t30:.4g} s, 70% after {t70:.4g} s, rise {t70 - t30:.4g} s')
''',
}

# The run blocks of the chapter, as the reader meets them.
RUNS = {
    'loop': '''volts = 5.0
for ohms in (250, 1_000, 10_000):
    amps = volts / ohms
    print(f"{ohms} ohm: {amps * 1000:g} mA, {volts * amps * 1000:g} mW")
''',
    'divider': '''def tap(vin, r1, r2):
    return vin * r2 / (r1 + r2)
for a in (0.95, 1.0, 1.05):
    for b in (0.95, 1.0, 1.05):
        print(f"R1 x{a}, R2 x{b}: {tap(5, 10_000 * a, 15_000 * b):.2f} V")
''',
    'capacitor': '''import math
for n in range(1, 6):
    print(f"after {n} tau: {1 - math.exp(-n):.1%}")
''',
    'amplifier': '''import math
gain, room = 10, 2.5
for peak_in in (0.1, 0.2, 0.4):
    wanted = gain * peak_in
    flat = 0 if wanted <= room else 1 - 2 / math.pi * math.asin(room / wanted)
    print(f"{peak_in} V in: wants {wanted:g} V peak, flat {flat:.0%} of the time")
''',
    'oscillator': '''def ring(n, delay_ns=10):
    out, changes = [0] * n, []
    for step in range(200):
        i = step % n                      # one gate at a time, in order
        new = 1 - out[i - 1]
        if i == 0 and new != out[0]:
            changes.append(step * delay_ns)
        out[i] = new
    return changes

for n in (3, 4, 5):
    t = ring(n)
    print(n, "gates:", "settles" if t[-1] < 1000 else f"period {t[-1] - t[-3]} ns")
''',
    'clock': '''vco = 12_000_000 * 125
print(f"oscillator {vco / 1e6:g} MHz, output {vco / 6 / 2 / 1e6:g} MHz")
for ppm in (1, 30, 100):
    print(f"{ppm} ppm: {ppm * 86_400 / 1e6:.2f} s a day")
''',
    'motion': '''for back_emf in (0, 5):
    amps = (6 - back_emf) / 2
    print(f"back EMF {back_emf} V: {amps} A, {amps ** 2 * 2} W in the winding")
print(f"speaker: {2.5 ** 2 / 2 / 8:.2f} W, {2.5 / 8 * 1000:.0f} mA")
''',
}

# What each run block must print.
PRINTS = {
    'loop': ('250 ohm: 20 mA, 100 mW', '1000 ohm: 5 mA, 25 mW', '10000 ohm: 0.5 mA, 2.5 mW'),
    'divider': (': 2.88 V', ': 3.00 V', ': 3.12 V'),
    'capacitor': ('after 1 tau: 63.2%', 'after 5 tau: 99.3%'),
    'amplifier': ('0.1 V in: wants 1 V peak, flat 0%', '0.4 V in: wants 4 V peak, flat 57%'),
    'oscillator': ('3 gates: period 60 ns', '4 gates: settles', '5 gates: period 100 ns'),
    'clock': ('oscillator 1500 MHz, output 125 MHz', '30 ppm: 2.59 s a day'),
    'motion': ('back EMF 0 V: 3.0 A, 18.0 W', 'back EMF 5 V: 0.5 A, 0.5 W', 'speaker: 0.39 W, 312 mA'),
}

# One tolerance for every comparison of a computed value, bench.py against ngspice included.
TOL = 0.005

def require(*phrases):
    for phrase in phrases:
        if phrase not in BRIEF:
            raise AssertionError(f"brief is missing: {phrase}")


def near(value, wanted, tolerance=TOL):
    """Relative comparison, TOL unless said otherwise."""
    if abs(value - wanted) > tolerance * abs(wanted):
        raise AssertionError(f"{value!r} is not {wanted!r}")


def parallel(*r):
    return 1 / sum(1 / x for x in r)


def divider(vin, r1, r2, load=None):
    low = parallel(r2, load) if load else r2
    return vin * low / (r1 + low)


def ohm_and_networks():
    near(5 / 1000, 0.005)                                   # 5 mA
    near(5 * 5 / 1000, 0.025)                               # 25 mW
    near(3.3 / 330, 0.010)                                  # checkpoint
    near(parallel(3000, 6000), 2000)                        # checkpoint
    near(5 / 3000, 1.67e-3)
    near(5 * 1000 / 3000, 1.67)
    near(5 * 2000 / 3000, 3.33)
    near(parallel(1000, 2000), 667)
    near(5 / 1000 + 5 / 2000, 7.5e-3)
    near(5 / 2000, 2.5e-3)
    # circ-loop: 3 k in series with two 4 k in parallel, then one of them broken
    near(5 / (3000 + parallel(4000, 4000)) / 2, 0.50e-3)
    near(5 / (3000 + 4000), 0.714e-3)
    near(3000 + parallel(4000, 4000), 5000)
    near((3.3 - 2.0) / 0.005, 260)                          # teaching LED
    near((3.3 - 2.0) / 270, 4.8e-3, 0.01)
    require("5 mA flows", "here 25 mW", "3 kΩ and 1.67 mA", "667 Ω and 7.5 mA", "R = 260 Ω", "4.8 mA",
            "from 0.50 mA to 0.71 mA", "from 5 to 7 kΩ")


def dividers():
    near(divider(5, 10e3, 10e3), 2.5)
    near(divider(5, 10e3, 10e3, 10e3), 1.667)
    near(divider(5, 10e3, 10e3, 1e6), 2.488)
    near(divider(5, 10e3, 20e3, 10e3), 2.0)
    near(divider(5, 10e3, 15e3), 3.0)
    near(divider(5, 10e3 * 1.05, 15e3 * 0.95), 2.879)
    near(divider(5, 10e3 * 0.95, 15e3 * 1.05), 3.119)
    near(divider(9, 2000, 1000), 3.0)
    near(divider(5, 10e3, 30e3, 30e3), 3.0)                 # circ-divider
    near(divider(5, 10e3, 30e3), 3.75)
    for r2, wanted in ((100e3, 4.505), (15e3, 2.982)):
        near(divider(5, 10e3, r2, 1e6), wanted, 0.001)
    near(divider(5, 10.5e3, 15e3 * 0.95, 1e6 * 0.95), 2.86, 0.002)     # project stretch, all three 5 % off
    near(divider(5, 9.5e3, 15e3 * 1.05, 1e6 * 1.05), 3.10, 0.002)
    require("1.67 V; with 1 MΩ, 2.49 V", "from 2.88 to 3.12 V", "with load 10000, 1.667",
            "2.86 and 3.10 V", "3.0 V.")


def capacitor_and_pullup():
    tau = 10e3 * 100e-6
    near(tau, 1.0)
    near(1 - math.exp(-1), 0.632)
    if not 1 - math.exp(-5) > 0.99:
        raise AssertionError("five time constants")
    near(5 * (1 - math.exp(-1)), 3.16)
    k = math.log(0.7 / 0.3)
    near(k, 0.8473, 0.0001)
    near(k * 10e3 * 200e-12, 1695e-9)
    near(k * 4.7e3 * 200e-12, 796e-9)
    low = (3.3 - 0.4) / 0.003
    near(low, 967)
    near(1000e-9 / (k * 200e-12), 5901)
    near(300e-9 / (k * 400e-12), 885)
    if not 300e-9 / (k * 400e-12) < low:
        raise AssertionError("the window of circ-rc must be empty")
    near(2.9 / 885, 3.3e-3, 0.01)
    near(k * 1800 * 400e-12, 610e-9)
    near(k * 3300 * 400e-12, 1118e-9)
    near((3.3 - 0.6) / 0.006, 450)                          # the stronger parts of UM10204 note 4
    # project windows
    near(1 / (1 / (10e3 * 2.31 / 2.69) - 1e-6), 8.7e3, 0.01)
    near(1 / (1 / (10e3 * 3.3 / 1.7) - 1e-6), 19.8e3)
    near(5e-3 / (-math.log(0.3) * 100e-9), 42e3, 0.015)
    near(20e-3 / (-math.log(0.3) * 100e-9), 166e3)
    require("3.16 V after one second", "1,695 ns", "796 ns", "at least 967 Ω", "at most 885 Ω",
            "Rise time 610 ns", "1,118 ns", "about (967, 5901)",
            "450 Ω and 885 Ω works", "R2 from 8.7 to 19.7 kΩ", "R1 from 967 Ω to 5.9 kΩ", "R1 from 42 to 166 kΩ")


def coil_and_relay():
    near(5 / 167, 30e-3, 0.01)
    near(5 * 5 / 167, 0.150)
    near(3.3 / 167, 19.8e-3)                                # the relay straight on the 3.3 V pin
    near(0.8 * 5, 4.0)                                      # Omron: must operate at 80 % or less
    if not (3.3 < 4.0 and 3.3 / 167 > 0.016 and 3.3 / 60 > 0.016):
        raise AssertionError("the pin must fail both ways")
    near(3.3 / 60, 55e-3)                                   # the 3 V version
    near(0.1 * 0.030 / 1e-6, 3000)                          # spike, 30 mA stopped in 1 us
    near(0.5 * 0.1 * 0.030 ** 2, 45e-6)
    tau = 0.1 / 167

    def to_zero(drop):
        return tau * math.log(1 + (5 / 167) * 167 / drop)

    near(to_zero(0.7), 1.26e-3)
    near(to_zero(0.7 + 12), 0.20e-3, 0.02)
    near(to_zero(0.7 + 24), 0.11e-3, 0.02)
    near(5 + 0.7, 5.7)
    near(5 + 12.7, 17.7)
    near(5 + 24.7, 29.7)
    require("about 3,000 V", "only 45 µJ", "167 Ω coil made for 5 V: 30 mA, about 150 mW", "only from 4 V",
            "19.8 mA", "No: 55 mA", "1.26 ms at 5.7 V", "0.20 ms at 17.7 V", "0.11 ms, 29.7 V")


def clipped_share(gain, amplitude, headroom=2.5):
    peak = gain * amplitude
    return 0.0 if peak <= headroom else 1 - 2 / math.pi * math.asin(headroom / peak)


def amplifier():
    gain = 1 + 9000 / 1000
    near(gain, 10)
    near(20 * math.log10(gain), 20)
    near(1 + 4000 / 1000, 5)
    near(1 + 19000 / 1000, 20)
    near(clipped_share(10, 0.4), 0.570)
    # the same share, counted on samples of the clamped sine
    n = 100000
    flat = sum(abs(10 * 0.4 * math.sin(2 * math.pi * (i + 0.5) / n)) > 2.5 for i in range(n)) / n
    near(flat, 0.570)
    if max(g for g in (4, 7, 8, 15) if 0.22 * g <= 1.65) != 7:
        raise AssertionError("circ-amp must have one answer")
    if {4, 7, 8, 15} & {5, 10, 20}:
        raise AssertionError("circ-amp offers a gain the lab shows")
    near(0.22 * 8, 1.76)
    require("20 dB", "flat 57 % of the time", "0.22 × 8 = 1.76 V")


def run_blocks():
    """Run each block as written and look for the lines the chapter's text relies on."""
    for name, code in RUNS.items():
        out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                             check=True, timeout=60).stdout
        for wanted in PRINTS[name]:
            if wanted not in out:
                raise AssertionError(f"run block {name}: no {wanted!r} in {out!r}")
    require(*(f"**Run block:** `{name}`" for name in RUNS))


def all_at_once(n):
    """The wrong method: every gate updated together. Returns the last outputs of the first gate."""
    out, seen = [0] * n, []
    for _ in range(40):
        out = [1 - out[i - 1] for i in range(n)]
        seen.append(out[0])
    return seen


def oscillator_and_clock():
    # Updating all gates at once would make four gates flip for ever and five repeat every 20 ns.
    for n in (4, 5):
        if all_at_once(n)[-4:] not in ([0, 1, 0, 1], [1, 0, 1, 0]):
            raise AssertionError(f"all-at-once, {n} gates")
    near(15 / 2 + 3, 10.5)
    near(30e-6 * 86400, 2.6, 0.01)
    near(20e-6 * 86400, 1.7, 0.02)                          # circ-clock question
    if 2 ** 15 != 32768:
        raise AssertionError("watch crystal")
    near(12e6 * 125, 1500e6)
    near(12e6 * 125 / (6 * 2), 125e6)
    legal = [750e6 <= 12e6 * fb <= 1600e6 for fb in (50, 100, 125, 133)]
    if legal != [False, True, True, True]:
        raise AssertionError("circ-clock must offer one illegal feedback divider")
    if not 12e6 * 133 / (5 * 2) > 133e6:
        raise AssertionError("circ-clock must offer an illegal output")
    require("period of 100 ns: 10 MHz", "10.5 pF", "30 ppm is 2.6 seconds a day", "32,768 Hz",
            "12 MHz × 125 = 1,500 MHz", "1.7 s, as before", "feedback divider 50, 100, 125, 133")


def motion():
    near((6 - 5) / 2, 0.5)
    near(6 / 2, 3.0)
    near(6 * 6 / 2, 18)
    near(2.5 ** 2 / 2 / 8, 0.39, 0.01)
    near(2.5 / 8, 0.312, 0.01)
    require("it takes 0.5 A", "3 A flows and 18 W heats the winding", "at most 0.39 W", "up to 312 mA")


def sections():
    """The chapter's sections in section 4 of the brief, in order."""
    body = BRIEF.split("## 4. ")[1].split("\n## 5. ")[0]
    parts = re.split(r"^### `([a-z-]+)`", body, flags=re.M)[1:]
    return dict(zip(parts[::2], parts[1::2]))


def measure(name, text):
    """(words the reader reads, code lines, run blocks) of one outlined section."""
    lines = sum(bool(x.strip()) for block in re.findall(r"^```text\n(.*?)^```", text, re.M | re.S)
                for x in block.splitlines())
    text = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    words = 0
    for para in text.split("\n\n")[1:]:                    # the first piece is the heading
        if para.startswith(("**Picture", "**Lab", "**Claims", "**Run block", "**Method", "**Box", "**Terms")):
            continue
        para = re.sub(r"\*\*(Draft|Analogy|After the lab)\.\*\*", "", para)
        para = re.sub(r"\s*\[(SOURCE [0-9, ]+|TESTED|UNVERIFIED)\]", "", para)
        words += sum(bool(re.search(r"\w", w)) for w in para.split())
    terms = re.search(r"^\*\*Terms:\*\*(.*)$", text, re.M)
    if terms:
        words += len(terms.group(1).split())
    run = name in RUNS
    if run:
        lines += sum(bool(x.strip()) for x in RUNS[name].splitlines())
    return words, lines, int(run)


def study_time():
    source = (ROOT / "tools" / "restructure.py").read_text(encoding="utf-8")
    names = {}
    exec("\n".join(re.findall(r"^(?:PACE|EACH) = .*$", source, re.M)), names)
    pace, each = names["PACE"], names["EACH"]
    got = {name: measure(name, text) for name, text in sections().items()}
    words, lines, runs = (sum(v[i] for v in got.values()) for i in range(3))
    labs = len(re.findall(r"^### `circ-", BRIEF, re.M))
    py = len(re.findall(r"^\*\*`circ-ex-[^\n]*\(py\)", BRIEF, re.M))
    think = len(re.findall(r"^\*\*`circ-ex-[^\n]*\(think\)", BRIEF, re.M))
    questions = len(checkpoint_rows())
    parts = {
        "words": words / pace["words"],
        "code lines": lines / pace["code"],
        "run blocks": runs * each["run"],
        "labs": labs * each["lab"],
        "py exercises": py * each["py"],
        "think exercises": think * each["think"],
        "questions": questions * each["question"],
    }
    total = sum(parts.values())
    minutes = 5 * round(total / 5)
    if not 90 <= minutes <= 200:
        raise AssertionError(f"time {total}")
    counts_of = {"words": words, "code lines": lines, "run blocks": runs, "labs": labs,
                 "py exercises": py, "think exercises": think, "questions": questions}
    table = ("Words / code lines by section: "
             + " · ".join(f"`{n}` {w}/{c}" for n, (w, c, _) in got.items() if w or c) + ".\n\n"
             + "Minutes: " + " · ".join(f"{key} {counts_of[key]} = {value:.1f}" for key, value in parts.items())
             + f". Total {total:.1f}, in fives **{minutes}**.")
    return table, minutes


def times():
    table, minutes = study_time()
    require(table, f"**{minutes} minutes**")


def checkpoint_rows():
    checkpoint = BRIEF.split("### Checkpoint")[1].split("---\n\n## 8")[0]
    return [line for line in checkpoint.splitlines() if line.startswith("| ")][2:]


def counts():
    words = len(BRIEF.split())
    if words > 6000:
        raise AssertionError(f"brief has {words} words")
    for n in range(1, 11):
        if not re.search(rf"^## {n}\. ", BRIEF, re.M):
            raise AssertionError(f"heading {n} is missing")
    rows = checkpoint_rows()
    if len(rows) != 10:
        raise AssertionError(f"{len(rows)} checkpoint questions")
    if len(re.findall(r"^\*\*`circ-ex-", BRIEF, re.M)) != 6:
        raise AssertionError("exercise count")
    if len(re.findall(r"^### `circ-", BRIEF, re.M)) != 6:
        raise AssertionError("lab count")
    return words


def new_ids():
    """No source of the book may already use an ID or widget name that the brief proposes."""
    taken = re.compile(r"""['"#/](?:lab-)?circ(?:uits|-[a-z-]+|loop|divider|rc|amp|clock|relay)['"/)]""")
    hits = []
    for folder in ("chapters", "data", "src"):
        for path in (ROOT / folder).rglob("*"):
            if path.suffix not in (".py", ".json", ".js") or "circuits" in path.name or "new" in path.parts:
                continue
            found = taken.search(path.read_text(encoding="utf-8", errors="ignore"))
            if found:
                hits.append(f"{path.relative_to(ROOT)}: {found.group()}")
    if hits:
        raise AssertionError("IDs already in use: " + "; ".join(hits))


def write(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in FILES.items():
        (folder / name).write_text(text, encoding="utf-8")


def bench(folder, name):
    """What bench.py says, and it must say it within 30 seconds."""
    run = subprocess.run([sys.executable, "-I", str(folder / "bench.py"), str(folder / name)],
                         capture_output=True, text=True, timeout=30)
    if run.returncode and "never reaches" not in run.stderr:
        raise AssertionError(f"bench.py {name}: {run.stderr}")
    return run.stdout + run.stderr


def spice(folder, name):
    run = subprocess.run(["ngspice", "-b", name], cwd=folder, capture_output=True, text=True, timeout=120)
    return dict(re.findall(r"^(v\(pin\)|t30|t70|rise)\s*=\s*([0-9.e+-]+)", run.stdout, re.M))


def measured(tool, folder, name):
    """The one value the requirement is about, or None when the tool cannot measure it."""
    key = {"divider.cir": "v(pin)", "pullup.cir": "rise", "reset.cir": "t70"}[name]
    if tool == "ngspice":
        found = spice(folder, name).get(key)
    else:
        pattern = {"v(pin)": r"pin settles at ([0-9.]+) V", "rise": r"rise ([0-9.e+-]+) s",
                   "t70": r"70% after ([0-9.e+-]+) s"}[key]
        match = re.search(pattern, bench(folder, name))
        found = match and match.group(1)
    return None if found is None else float(found)


def meets(name, value, netlist):
    """The requirement of section 6."""
    if value is None:
        return False
    if name == "divider.cir":
        return 2.31 <= value <= 3.3
    if name == "pullup.cir":
        r1 = re.search(r"^R1 vdd sda (\S+)", netlist, re.M).group(1)
        ohms = float(r1.rstrip("k")) * (1000 if r1.endswith("k") else 1)
        return value <= 1000e-9 and (3.3 - 0.4) / ohms <= 0.003
    return 5e-3 <= value <= 20e-3


# name, what it is, line to replace, replacement, value by bench.py (None: never gets there),
# value by ngspice, passes
CASES = (
    ("divider.cir", "supplied", None, None, 4.505, 4.505, False),
    ("divider.cir", "right", "R2 pin 0 100k", "R2 pin 0 15k", 2.982, 2.982, True),
    ("divider.cir", "too low", "R2 pin 0 100k", "R2 pin 0 4.7k", 1.594, 1.594, False),
    ("divider.cir", "too high", "R2 pin 0 100k", "R2 pin 0 27k", 3.622, 3.622, False),
    ("divider.cir", "stretch, low end", "R1 sensor pin 10k\nR2 pin 0 100k\nRin pin 0 1meg",
     "R1 sensor pin 10.5k\nR2 pin 0 14.25k\nRin pin 0 950k", 2.86, 2.86, True),
    ("divider.cir", "stretch, high end", "R1 sensor pin 10k\nR2 pin 0 100k\nRin pin 0 1meg",
     "R1 sensor pin 9.5k\nR2 pin 0 15.75k\nRin pin 0 1050k", 3.10, 3.10, True),
    ("pullup.cir", "supplied", None, None, 1695e-9, 1695e-9, False),
    ("pullup.cir", "right", "R1 vdd sda 10k", "R1 vdd sda 4.7k", 796e-9, 796e-9, True),
    ("pullup.cir", "fast but 29 mA", "R1 vdd sda 10k", "R1 vdd sda 100", 16.95e-9, 16.95e-9, False),
    ("reset.cir", "supplied", None, None, 1.204e-3, 1.204e-3, False),
    ("reset.cir", "right", "R1 vdd rst 10k", "R1 vdd rst 47k", 5.659e-3, 5.659e-3, True),
    ("reset.cir", "too slow", "R1 vdd rst 10k", "R1 vdd rst 1meg", 120.4e-3, None, False),
    ("reset.cir", "never gets there", "C1 rst 0", "R2 rst 0 10k\nC1 rst 0", None, None, False),
)


def project():
    have_spice = shutil.which("ngspice") is not None
    for name, label, old, new, by_bench, by_spice, passes in CASES:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            write(folder)
            path = folder / name
            text = path.read_text(encoding="utf-8")
            if old:
                if text.count(old) != 1:
                    raise AssertionError(f"{name} {label}: cannot make the change")
                text = text.replace(old, new)
                path.write_text(text, encoding="utf-8")
            tools = [("bench.py", by_bench)] + ([("ngspice", by_spice)] if have_spice else [])
            for tool, wanted in tools:
                value = measured(tool, folder, name)
                if (value is None) != (wanted is None):
                    raise AssertionError(f"{name} {label} {tool}: got {value}")
                if wanted is not None:
                    near(value, wanted)
                # A value that only bench.py can report is past the netlist's 50 ms, and fails there too.
                if meets(name, value, text) != passes:
                    raise AssertionError(f"{name} {label} {tool}: pass is not {passes}")
            if have_spice and by_bench is not None and by_spice is not None:
                near(measured("bench.py", folder, name), measured("ngspice", folder, name))
            if have_spice and name == "pullup.cir" and label == "supplied":
                out = spice(folder, name)
                require(*(out[key] for key in ("t30", "t70", "rise")))
    require("4.50 V, fail", "15k: 2.98 V", "1,695 ns, fail", "1.20 ms, fail", "47k: 5.66 ms",
            "agree within 0.5 %")
    return have_spice


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--table":
        print(study_time()[0])
        return
    if len(sys.argv) == 3 and sys.argv[1] == "--write":
        write(Path(sys.argv[2]))
        print("wrote", ", ".join(FILES))
        return
    for check in (ohm_and_networks, dividers, capacitor_and_pullup, coil_and_relay, amplifier,
                  oscillator_and_clock, motion, run_blocks, times, new_ids):
        check()
        print("ok", check.__name__)
    have_spice = project()
    print("ok project: bench.py" + (" and ngspice" if have_spice else "; ngspice NOT RUN (not installed)"))
    print("ok counts:", counts(), "words")


if __name__ == "__main__":
    main()
