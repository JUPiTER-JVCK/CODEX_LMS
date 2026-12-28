#!/usr/bin/env python3
"""Check every number, printed output, lab model, code solution and book reference written in video.md.

Standard library only. It writes nothing in the repository: the project clips are made in a temporary folder, and only when
ffmpeg with libx264 is installed (the exact byte counts are compared with ffmpeg 6.1.1, the version they were measured with).
The builder copies make() into labs/video/make.py, the code between "starter: begin" and "starter: end" into the project
starter, solve() into the finished facts.py, and toy_frame()/toy_code() into the quality lab.
"""

import contextlib
import hashlib
import io
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
BRIEF = HERE.with_name("video.md").read_text(encoding="utf-8")
FLAT = re.sub(r"\s+", " ", BRIEF)


def says(*phrases):
    for phrase in phrases:
        if phrase not in FLAT:
            raise AssertionError(f"brief is missing: {phrase}")


def close(value, wanted, tolerance=0.005):
    if abs(value - wanted) > tolerance:
        raise AssertionError(f"{value} is not {wanted} (+/- {tolerance})")


# ------------------------------------------------------------------------------------------------ section 4: drafts and time
def sections():
    part = BRIEF.split("\n## 4. Sections", 1)[1].split("\n## 5. Labs", 1)[0]
    for chunk in re.split(r"\n### ", part)[1:]:
        head, body = chunk.split("\n", 1)
        ident = re.match(r"`([a-z-]+)`", head)
        name = ident.group(1) if ident else "opening"
        draft = body.split("**Draft.**", 1)[1] if "**Draft.**" in body else ""
        draft = re.split(r"\n\*\*(?:Picture|Claims)\.\*\*", draft)[0]
        if "**Picture.**" in body:
            picture = body.split("**Picture.**", 1)[1].split("**Claims.**", 1)[0]
            draft += "".join("\n\n" + m.group(0) for m in re.finditer(r"```ascii\n.*?```", picture, flags=re.S))
        yield name, head, draft


def blocks_of(name, head, draft):
    """The drafted part of a section as the blocks tools/restructure.py counts. Output blocks, the glossary terms and the
    `summary` field are not blocks. The practice section's note to the builder is left out."""
    out = []
    if name != "opening":
        out.append({"t": "h", "level": 2, "id": name, "text": head.split(" - ", 1)[1]})
    if name == "practice":
        return out
    for i, piece in enumerate(re.split(r"(```\w+\n.*?```)", draft, flags=re.S)):
        if i % 2:
            kind, code = re.match(r"```(\w+)\n(.*?)```", piece, flags=re.S).groups()
            if kind != "output":
                out.append({"t": "code", "lang": "run" if kind == "python" else kind, "code": code})
            continue
        for para in re.split(r"\n\s*\n", piece):
            para = para.replace("**Analogy.**", "").replace("**Before the lab.**", "").strip()
            if not para or para.startswith(("**Terms.**", "In short:")):
                continue
            rows = para.split("\n")
            if para.startswith("|"):
                cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows if not set(r) <= set("|- :")]
                out.append({"t": "table", "head": cells[0], "rows": cells[1:]})
            elif para.startswith("- "):
                out.append({"t": "ul", "items": [{"text": r[2:]} for r in rows]})
            else:
                out.append({"t": "p", "text": para})
    return out


def study_time():
    sys.path.insert(0, str(ROOT / "tools"))
    import restructure
    check = BRIEF.split("### Checkpoint `video-check`", 1)[1].split("\n## 8.", 1)[0]
    questions = len(re.findall(r"^\d+\. ", check, flags=re.M))
    labs = dict.fromkeys(re.findall(r"^### `lab-video-[a-z]+` \(`[a-z]+`\), in `([a-z-]+)`", BRIEF, flags=re.M), {"t": "widget", "name": "lab", "args": {}})
    py = len(re.findall(r"^\*\*`video-ex-[a-z]+`\*\* \(py\)", BRIEF, flags=re.M))
    think = len(re.findall(r"^\*\*`video-ex-[a-z]+`\*\* \(think\)", BRIEF, flags=re.M))
    assert (len(labs), py, think, questions) == (5, 3, 4, 10), (len(labs), py, think, questions)
    for name, _, _ in sections():                         # every lab has a drafted introduction in its section
        body = BRIEF.split(f"\n### `{name}` - ", 1)[-1].split("\n### ", 1)[0]
        assert ("**Before the lab.**" in body) == (name in labs), name
    assert "`art`" not in BRIEF.split("\n## 4. Sections", 1)[1].split("\n## 5. Labs", 1)[0]

    rows, everything = [], []
    for name, head, draft in sections():
        blocks = blocks_of(name, head, draft)
        extra = ""
        if name in labs:
            blocks.append(labs[name])
            extra = "1 lab"
        if name == "practice":
            blocks += [{"t": "exercise", "type": "py"}] * py + [{"t": "exercise", "type": "think"}] * think
            blocks.append({"t": "checkpoint", "questions": [None] * questions})
            extra = f"{py} py, {think} think, {questions} questions"
        words = sum(len(restructure.text_of([b]).split()) for b in blocks if b["t"] in ("h", "p", "table", "ul"))
        code = sum(bool(x.strip()) for b in blocks if b["t"] == "code" for x in b["code"].splitlines())
        runs = sum(b["t"] == "code" and b["lang"] == "run" for b in blocks)
        rows.append((name, words, code, runs, extra, restructure.minutes(blocks)))
        everything += blocks
    total = restructure.minutes(everything)
    words, code, runs = (sum(r[i] for r in rows) for i in (1, 2, 3))
    short = {f"{py} py, {think} think, {questions} questions": "practice items", "1 lab": "lab", "": ""}
    items = [f"{n} {w}/{c}/{r}{'+' + short[e] if e else ''} {m:.1f}" for n, w, c, r, e, m in rows]
    table = ["Words/code lines/`run` blocks, then minutes: " + "; ".join(items) + ".",
             f"**Total** {words}/{code}/{runs} + {len(labs)} labs, {py} py, {think} think, {questions} questions = **{total:.1f}**."]
    shown = restructure.in_fives(total)
    if "--table" in sys.argv:
        print("\n".join(table))
        print(total, shown)
        return
    assert 90 <= shown <= 200, shown
    for row in table:
        assert row in BRIEF, f"time table row is missing or stale: {row}"
    says(f"**{shown} minutes**", f"{total:.1f}, shown in fives")


def run_blocks():
    """Run every printed Python block and compare it with the output block that follows."""
    done = 0
    for name, _, draft in sections():
        for code, out in re.findall(r"```python\n(.*?)```\s*```output\n(.*?)```", draft, flags=re.S):
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                exec(code, {})
            if buffer.getvalue() != out:
                raise AssertionError(f"{name}: prints\n{buffer.getvalue()}\nbrief has\n{out}")
            done += 1
    assert done == 6, done


# ------------------------------------------------------------------------------------------------ numbers in the prose
def numbers():
    close(1000 / 25, 40)
    close(960 / 24, 40)
    close(960 / 48, 20)
    close(24 * 10 / 4, 60)
    close(25 / 24, 1.04, 0.002)
    close(120 * 24 / 25, 115.2)
    colour = 63 / 88 * 5_000_000
    close(colour * 2 / 455 * 2 / 525, 60000 / 1001, 1e-9)
    close(colour * 2 / 455, 15734.264, 0.005)
    close(13.5e6 / 858, colour * 2 / 455, 0.01)          # BT.601 samples a line reproduce the 525-line rate
    close(13.5e6 / 864, 625 * 25, 1e-9)
    assert 1920 * 1080 * 12 // 8 == 3_110_400
    close(1920 * 1080 * 12 * 25 / 1e6, 622.08)
    close(4400 * 2250 * 60 * 30 / 1e9, 17.82)
    close(4400 * 2250 * 60 * 24 / 1e9, 14.256, 1e-9)
    close(3840 * 2160 * 60 * 24 / 1e9, 11.944)
    close(17.82 * 8 / 10, 14.256, 1e-9)
    gross = 6048 * 6 / (924e-6)
    close(gross / 1e6, 39.27)
    close(gross * 7 / 8 * 188 / 204 / 1e6, 31.67)
    assert 19.5 < 622.08 / 31.67 < 20.5                   # "shrink twenty times"
    close(90 * 60 * 4e6 / 8 / 1e9, 2.7)
    close(1000 / 343, 3, 0.1)
    assert int(31.67 // 8) == 3
    rates = "120, 120/1.001, 100, 60, 60/1.001, 50, 30, 30/1.001, 25, 24, 24/1.001".split(", ")   # BT.2020-2, table 2
    whole = sorted(int(r) for r in rates if "/" not in r)
    divided = sorted(int(r.split("/")[0]) for r in rates if "/" in r)
    assert whole == [24, 25, 30, 50, 60, 100, 120] and divided == [24, 30, 60, 120]
    says("list 24, 25, 30, 50, 60, 100 and 120 frames a second, and four of them divided by 1.001 (24, 30, 60 and 120)")
    assert round(40 * 8 / (1920 * 1080 * 12 * 25 / 1e6) * 2) == 1          # the 8 Mbit/s bar is half a cell of 40
    close(14.256 - 11.944, 2.312, 1e-9)
    close(17.82 - 14.256, 3.564, 1e-9)
    says("blanking 2.312", "code 3.564", "40 ms", "moves 40 pixels", "115.2 minutes", "3,110,400 bytes", "14.256", "11.944", "31.67 Mbit/s", "2.7 GB", "59.94", "29.97")


# ------------------------------------------------------------------------------------------------ lab models
def lab_motion():
    jump = lambda speed, fps: speed / fps
    blur = lambda speed, fps, share: speed / fps * share
    close(blur(600, 25, 0.5), 12)
    close(jump(600, 25), 24)
    close(600 / 2 * 0.02, 6)
    offered = {blur(s, f, o) for s in (240, 960) for f in (12, 24, 48) for o in (0.5, 1)}
    assert 600 not in (240, 960) and 25 not in (12, 24, 48)
    assert len(offered) > 4 and 12 not in offered
    assert 12 not in {jump(v, f) for v in (240, 960) for f in (12, 24, 48)}
    says("**Right:** 12 px.", "**24 px:**", "**6 px:**")


def field_frame(speed, method):
    def picture(t):
        x = 4 + speed * t
        return [[1 if (x <= c < x + 6 or r == 11) else 0 for c in range(32)] for r in range(16)]
    a, b = picture(0), picture(1)
    woven = [a[r] if r % 2 == 0 else b[r] for r in range(16)]
    if method == "weave":
        return woven
    if method == "bob":                                    # two stills: one made from each field alone
        def fill(field, parity):
            out = []
            for r in range(16):
                if r % 2 == parity:
                    out.append(field[r])
                else:
                    above = field[r - 1] if r > 0 else field[r + 1]
                    below = field[r + 1] if r < 15 else field[r - 1]
                    out.append([(p + q) // 2 for p, q in zip(above, below)])
            return out
        return fill(a, 0), fill(b, 1)
    return [[(p + q) / 2 for p, q in zip(woven[r], woven[min(r + 1, 15)])] for r in range(16)]


def lab_fields():
    for speed in (0, 1, 2, 4):
        weave, bob, blend = (field_frame(speed, m) for m in ("weave", "bob", "blend"))
        assert weave != blend and weave != bob[0] and (speed == 0 or weave != bob[1]), speed
        assert sum(weave[11]) == 32 and sum(bob[0][11]) < 32 and sum(bob[1][11]) == 32    # the line is in one field only
    for method in ("weave", "bob", "blend"):
        assert field_frame(0, method) != field_frame(4, method), method              # the speed control changes all three
    close(500 / 50, 10)
    assert 10 not in (0, 1, 2, 4)                         # the offset on screen is the speed control, in columns
    says("**Right:** 10 px.", "**20 px:**", "two stills side by side")


def gop_types(interval, bframes):
    kinds = []
    for i in range(24):
        p = i % interval
        end = min(i - p + interval, 24) - 1
        kinds.append("I" if p == 0 else "P" if (not bframes or p % 3 == 0 or i == end) else "B")
    return kinds


def gop_refs(kinds, i):
    if kinds[i] == "I":
        return []
    before = next(j for j in range(i - 1, -1, -1) if kinds[j] != "B")
    if kinds[i] == "P":
        return [before]
    return [before, next(j for j in range(i + 1, 24) if kinds[j] != "B")]


def gop_needed(kinds, i):
    seen = {i}
    for j in gop_refs(kinds, i):
        seen |= gop_needed(kinds, j)
    return seen


def lab_gop():
    size = {"I": 100, "P": 30, "B": 15}
    totals = {}
    for interval in (4, 12, 24):
        for bframes in (False, True):
            kinds = gop_types(interval, bframes)
            totals[interval, bframes] = sum(size[k] for k in kinds)
            assert all(gop_refs(kinds, i) is not None for i in range(24))
            spoiled = [i for i in range(24) if 5 in gop_needed(kinds, i)]
            assert spoiled and all(i // interval == 5 // interval for i in spoiled)     # groups are closed
    assert len(set(totals.values())) == 6, totals                                       # every control changes the evidence
    assert len(gop_needed(gop_types(12, False), 23)) == 12 and len(gop_needed(gop_types(24, False), 23)) == 24
    assert 250 // 90 * 90 == 180 and len(range(180, 251)) == 71 and 250 - 90 + 1 == 161
    assert 90 not in (4, 12, 24) and 71 > 24              # the lab cannot show the case asked about
    says("**Right:** 71.", "**251:**", "**70:**", "**161:**")


def toy_frame(n):
    """32 x 24 grey frame n of the quality lab."""
    pixels = []
    for y in range(24):
        for x in range(32):
            v = 40 + 4 * x + 2 * y + (x * 7 + y * 13) % 23
            if n >= 8:
                v = 255 - v
            if 4 <= n < 8 and 8 <= y < 16 and 2 * (n - 4) + 4 <= x < 2 * (n - 4) + 12:
                v = 250
            pixels.append(v)
    return pixels


def toy_code(current, reference, step):
    """(bytes, decoded frame, mean error). Halves round towards zero; a zero 4 x 4 block costs one bit."""
    levels = [math.ceil(abs(c - r) / step - 0.5) * (1 if c >= r else -1) for c, r in zip(current, reference)]
    decoded = [min(255, max(0, r + k * step)) for r, k in zip(reference, levels)]

    def length(k):                                        # signed Exp-Golomb code length
        n = 2 * k - 1 if k > 0 else -2 * k
        return 2 * int(math.log2(n + 1)) + 1

    bits = 0
    for by in range(0, 24, 4):
        for bx in range(0, 32, 4):
            block = [levels[y * 32 + x] for y in range(by, by + 4) for x in range(bx, bx + 4)]
            bits += 1 + (sum(length(k) for k in block) if any(block) else 0)
    return (bits + 7) // 8, decoded, sum(abs(a - b) for a, b in zip(decoded, current)) / len(current)


def toy_run(mode, value):
    reference, out = [128] * 768, []
    for n in range(12):
        current = toy_frame(n)
        if mode == "step":
            size, decoded, error = toy_code(current, reference, value)
        else:
            for step in (1, 2, 4, 8, 16, 32, 64, 128):
                size, decoded, error = toy_code(current, reference, step)
                if size <= value:
                    break
        reference = decoded
        out.append((size, round(error, 1)))
    return out


def lab_quality():
    fixed = toy_run("step", 16)
    assert [fixed[n][0] for n in (1, 2, 3)] == [6, 6, 6] and fixed[8][0] == 628, fixed
    assert all(3.9 <= e <= 4.2 for _, e in fixed), fixed
    budget = toy_run("budget", 250)
    assert all(s <= 250 for s, _ in budget) and budget[8][1] == 31.2, budget
    assert budget[9][1] > budget[10][1] > budget[11][1]
    runs = [toy_run("step", v) for v in (4, 16, 64)] + [toy_run("budget", v) for v in (150, 250, 500)]
    assert len({tuple(r) for r in runs}) == 6
    for b in (150, 250, 500):
        assert all(s <= b for s, _ in toy_run("budget", b))
    low = toy_run("budget", 150)
    assert all(30 <= e <= 32 for _, e in low), low       # at 150 bytes the picture never recovers
    says("still frames never recover (error about 30 to 32)", "still frames take 6 bytes, the cut 628, error about 4", "jumps to 31.2", "at most 150, 250 or 500 bytes")


def lab_sync():
    gap = lambda start, ppm, minutes: start + ppm * 1e-6 * minutes * 60 * 1000
    close(gap(0, 100, 40), 240, 1e-6)
    offered = [gap(s, p, m) for s in (-200, -100, 0, 40, 100) for p in (50, 200, 1000) for m in (1, 10, 60)]
    assert len(set(offered)) > 30
    assert all(abs(abs(g) - 240) > 1 for g in offered), "a setting shows the answer"
    assert 100 not in (50, 200, 1000) and 40 not in (1, 10, 60)
    assert 1e-4 * 2400 == 0.24 or abs(1e-4 * 2400 - 0.24) < 1e-12
    says("**Right:** 240 ms late.", "45 ms when the sound came early and 125 ms when it came late", "about 90 ms and 185 ms", "no more than 40 ms early or 60 ms late")


# ------------------------------------------------------------------------------------------------ exercises
PREV = [0, 0, 9, 7, 5, 0, 0, 0, 0, 0, 0, 0]
CUR = [0, 0, 0, 0, 9, 7, 5, 0, 0, 0, 0, 0]
OFFSETS = [4096, 10240, 4096, 0, 2048, 4096, 4096, 4096]
CASES = {
    "bits_per_second": [((1920, 1080, 25, "4:2:0", 8), 622_080_000), ((1920, 1080, 30, "4:2:2", 10), 1_244_160_000),
                        ((1280, 720, 50, "4:4:4", 8), 1_105_920_000), ((720, 480, 30000 / 1001, "4:2:2", 8), 165_722_278)],
    "best_shift": [((PREV, CUR, 4, 4, 3), 2), ((PREV, PREV, 2, 4, 3), 0), ((CUR, PREV, 2, 4, 3), -2),
                   (([5, 1, 9, 3, 0, 1, 0, 2], [7, 6, 2, 2, 8, 9, 2, 7], 0, 3, 1), -1),
                   (([1, 2, 3, 0, 0, 0, 0, 0], [0, 1, 2, 3, 9, 9, 9, 9], 1, 3, 1), 1)],
    "shown": [(([2048] * 8, OFFSETS, 4096, 16384), [0, 0.5, 0.25, 0.125, 0.375, 0.625, 0.75, 0.875]),
              (([1024, 3072, 1024], [0, 1024, 0], 0, 1024), [0, 2, 4]),
              (([1024] * 3, [2048, 3072, 1024], 1024, 1024), [1, 3, 2])],
}


def passes(function, name):
    try:
        return all(function(*args) == wanted for args, wanted in CASES[name])
    except Exception:
        return False


def mutants():
    """Wrong solutions. Each must fail at least one check of the brief."""
    samples = {"4:4:4": 3, "4:2:2": 2, "4:2:0": 1.5}

    def shift(miss=None, fits=None, pick=None):
        def best(prev, cur, start, size, reach):
            score = miss or (lambda p, c, v, s, n: sum(abs(c[i] - p[i - v]) for i in range(s, s + n)))
            inside = fits or (lambda v, p, s, n: 0 <= s - v and s - v + n <= len(p))
            shifts = [v for v in range(-reach, reach + 1) if inside(v, prev, start, size)]
            key = lambda v: (score(prev, cur, v, start, size), abs(v))
            return pick(shifts, key) if pick else min(shifts, key=key)
        return best

    def times(step):
        def shown(durations, offsets, start, scale):
            return step(durations, offsets, start, scale)
        return shown

    def before(d, o, start, scale):                        # adds the duration before using the time
        t, out = 0, []
        for dur, off in zip(d, o):
            t += dur
            out.append((t + off - start) / scale)
        return out

    def running(value, items):
        total = 0
        for x in items:
            yield total
            total += x

    return {
        "bits_per_second": {
            "frame rate cut to a whole number": lambda w, h, f, c, d: round(w * h * samples[c] * d * int(f)),
            "own: truncates instead of rounding": lambda w, h, f, c, d: int(w * h * samples[c] * d * f),
            "own: always 8 bits": lambda w, h, f, c, d: round(w * h * samples[c] * 8 * f),
        },
        "best_shift": {
            "first pixel only": shift(miss=lambda p, c, v, s, n: abs(c[s] - p[s - v])),
            "compares the two peaks": lambda prev, cur, start, size, reach: cur.index(max(cur)) - prev.index(max(prev)),
            "differences without abs": shift(miss=lambda p, c, v, s, n: sum(c[i] - p[i - v] for i in range(s, s + n))),
            "ignores size": shift(miss=lambda p, c, v, s, n: sum(abs(c[i] - p[i - v]) for i in range(s, len(p)) if 0 <= i - v < len(p)),
                                  fits=lambda v, p, s, n: True),
            "ignores size, keeps the bounds": shift(miss=lambda p, c, v, s, n: sum(abs(c[i] - p[i - v]) for i in range(s, len(c))
                                                                                  if 0 <= i - v < len(p))),
            "ignores reach": lambda prev, cur, start, size, reach: shift()(prev, cur, start, size, len(prev)),
            "no bounds check": shift(fits=lambda v, p, s, n: True),
            "own: sign reversed": lambda *a: -shift()(*a),
            "own: compares from position 0": lambda prev, cur, start, size, reach: shift()(prev, cur, 0, size, reach),
        },
        "shown": {
            "offsets[0] instead of start": times(lambda d, o, s, c: [(t + x - o[0]) / c for t, x in zip(running(0, d), o)]),
            "own: every duration like the first": times(lambda d, o, s, c: [(i * d[0] + x - s) / c for i, x in enumerate(o)]),
            "own: adds the duration first": times(before),
            "own: ignores the offsets": times(lambda d, o, s, c: [(t - s) / c for t in running(0, d)]),
        },
    }


def exercises():
    space = {}
    for code in re.findall(r"```solution\n(.*?)```", BRIEF, flags=re.S):
        exec(code, space)
    for name in CASES:
        assert passes(space[name], name), f"the solution fails: {name}"
        for label, wrong in mutants()[name].items():
            assert not passes(wrong, name), f"{name}: a wrong solution passes ({label})"
    says("622,080,000", "1,244,160,000", "1,105,920,000", "165,722,278", "rounded to whole bits", "gives -2", "gives -1",
         "gives 0, 2 and 4", "gives 1, 3 and 2", "([5,1,9,3,0,1,0,2], [7,6,2,2,8,9,2,7], 0, 3, 1)",
         "([1,2,3,0,0,0,0,0], [0,1,2,3,9,9,9,9], 1, 3, 1)", "earlier block would leave the list")


# ------------------------------------------------------------------------------------------------ MP4 reading
# starter: begin  (handed to the reader as facts.py)
def boxes(data, start=0, end=None):
    """Every box between start and end as (name, first byte of its contents, end)."""
    end = len(data) if end is None else end
    while start + 8 <= end:
        size, name = struct.unpack(">I4s", data[start:start + 8])
        head = 8
        if size == 1:
            size, head = struct.unpack(">Q", data[start + 8:start + 16])[0], 16
        elif size == 0:
            size = end - start
        if size < head:
            raise ValueError("broken box size")
        yield name.decode("latin-1"), start + head, start + size
        start += size


def find(data, start, end, path):
    """Every box reached by the path of names, as (first byte of its contents, end)."""
    for name, a, b in boxes(data, start, end):
        if name == path[0]:
            if len(path) == 1:
                yield a, b
            else:
                yield from find(data, a, b, path[1:])


def u32(data, at, n=1):
    return struct.unpack(f">{n}I", data[at:at + 4 * n])


def table(data, box, width):
    """stts (width 2), stss (width 1), stco (width 1), stsc (width 3): rows of numbers."""
    a = box[0]
    return [u32(data, a + 8 + 4 * width * i, width) for i in range(u32(data, a + 4)[0])]


def kind(data, trak):
    """'vide' or 'soun', from mdia/hdlr."""
    a = next(find(data, *trak, ["mdia", "hdlr"]))[0]
    return data[a + 8:a + 12].decode("latin-1")


def scale(data, box):
    """Ticks a second, from mvhd or mdhd (version 0)."""
    return u32(data, box[0] + 12)[0]


def sizes(data, box):
    """stsz: the size of every sample."""
    same, count = u32(data, box[0] + 4, 2)
    return [same] * count if same else list(u32(data, box[0] + 12, count))


def edits(data, box):
    """elst: (duration, media time, rate) for each entry; entry i starts at byte 8 + 12 * i. Media time is signed."""
    a = box[0]
    return [struct.unpack(">IiI", data[a + 8 + 12 * i:a + 20 + 12 * i]) for i in range(u32(data, a + 4)[0])]


def chunks(data, stco, stsc):
    """(where each chunk starts, how many samples it holds)."""
    rows = table(data, stsc, 3)
    for number, (offset,) in enumerate(table(data, stco, 1), 1):
        yield offset, [per for first, per, _ in rows if first <= number][-1]
# starter: end


def solve(data):
    """The finished facts.py. It uses nothing but the starter."""
    top = [name for name, _, _ in boxes(data)]
    out = {"moov_first": top.index("moov") < top.index("mdat")}
    moov = next(find(data, 0, len(data), ["moov"]))
    movie = scale(data, next(find(data, *moov, ["mvhd"])))
    for trak in find(data, *moov, ["trak"]):
        stbl = next(find(data, *trak, ["mdia", "minf", "stbl"]))
        box = lambda name: next(find(data, *stbl, [name]), None)
        ticks = scale(data, next(find(data, *trak, ["mdia", "mdhd"])))
        each, stts = sizes(data, box("stsz")), table(data, box("stts"), 2)
        where, i = [], 0
        for offset, per in chunks(data, box("stco"), box("stsc")):
            for _ in range(per):
                where.append((offset, each[i]))
                offset += each[i]
                i += 1
        bytes_ = b"".join(data[a:a + n] for a, n in where)
        elst = next(find(data, *trak, ["edts", "elst"]), None)
        delay = sum(d for d, media, _ in (edits(data, elst) if elst else []) if media == -1) / movie
        if kind(data, trak) == "vide":
            frames = sum(n for n, _ in stts)
            seconds = sum(n * d for n, d in stts) / ticks
            keys = [row[0] for row in table(data, box("stss"), 1)]
            out.update(frames=frames, fps=frames / seconds, durations=sorted({d / ticks for _, d in stts}), keys=len(keys),
                       to_last=frames - keys[-1] + 1, video_bytes=sum(each), sha=hashlib.sha256(bytes_).hexdigest())
        else:
            values = struct.unpack(f"<{len(bytes_) // 2}h", bytes_)
            first = next(i for i, v in enumerate(values) if abs(v) > 1000)
            out.update(delay=delay, beep=first / ticks + delay)
    return out


def repair(data, one_entry=False):
    """Project step 5: zero the empty edit's duration, or (one_entry) keep only the second entry."""
    fixed = bytearray(data)
    moov = next(find(data, 0, len(data), ["moov"]))
    for trak in find(data, *moov, ["trak"]):
        if kind(data, trak) != "soun":
            continue
        a = next(find(data, *trak, ["edts", "elst"]))[0]
        assert edits(data, (a, None))[0][1] == -1 and len(edits(data, (a, None))) == 2
        if one_entry:
            fixed[a + 4:a + 8] = struct.pack(">I", 1)
            fixed[a + 8:a + 20] = data[a + 20:a + 32]
        else:
            fixed[a + 8:a + 12] = bytes(4)
    return bytes(fixed)


def sunrise():
    """The one-second clip of formats#everyday, read from the book's own sample."""
    import base64
    import os
    cwd = Path.cwd()
    sys.path.insert(0, str(ROOT / "chapters"))
    os.chdir(ROOT)
    try:
        import samples
        data = base64.b64decode(samples.samples("mp4")[0]["b64"])
    finally:
        os.chdir(cwd)
    moov = next(find(data, 0, len(data), ["moov"]))
    trak = next(find(data, *moov, ["trak"]))
    stbl = next(find(data, *trak, ["mdia", "minf", "stbl"]))
    box = lambda name: next(find(data, *stbl, [name]))
    assert kind(data, trak) == "vide" and data[box("stsd")[0] + 12:][:4] == b"avc1"
    ticks = scale(data, next(find(data, *trak, ["mdia", "mdhd"])))
    assert ticks == 16384
    durations = [d for n, d in table(data, box("stts"), 2) for _ in range(n)]
    offsets = [o for n, o in table(data, box("ctts"), 2) for _ in range(n)]
    start = edits(data, next(find(data, *trak, ["edts", "elst"])))[0][1]
    at, shown = 0, []
    for d, o in zip(durations, offsets):
        shown.append((at + o - start) * 1000 // ticks)
        at += d
    assert shown == [0, 500, 250, 125, 375, 625, 750, 875], shown
    each = sizes(data, box("stsz"))
    assert each == [1237, 57, 48, 38, 40, 41, 29, 37] and table(data, box("stss"), 1) == [(1,)], each
    offset = table(data, box("stco"), 1)[0][0]
    first = data[offset:offset + each[0]]
    units, i = [], 0
    while i < len(first):
        n = int.from_bytes(first[i:i + 4], "big")
        units.append((first[i + 4] & 31, n + 4))
        i += n + 4
    assert units == [(6, 691), (5, 546)], units          # 6: the encoder's note (SEI), 5: the IDR picture
    assert sum(each) == 1527 and 96 * 64 * 3 // 2 == 9216 and 9216 * 8 == 73728
    assert (min(each[1:]), max(each[1:])) == (29, 57)
    says("691 of its 1,237 bytes", "546 bytes, against 9,216", "29 to 57 bytes")


# ------------------------------------------------------------------------------------------------ the project's clips
W, H, FPS, SECONDS, RATE = 160, 120, 24, 3, 8000


def picture(n):
    pixels = bytearray()
    left = (n * 2) % (W - 24)
    lit = n >= FPS and n % FPS < 3                       # the square: three frames from 1 s and from 2 s
    for y in range(H):
        for x in range(W):
            t = ((x // 2 * 37 + y // 2 * 91) ^ (x // 2 * (y // 2))) % 48
            colour = (40 + x // 2 + t, 60 + y // 2 + t, 90 + t)
            if 70 <= y < 94 and left <= x < left + 24:
                colour = (230, 190, 40) if (x - left + y) // 4 % 2 else (60, 40, 20)
            if 8 <= x < 40 and 8 <= y < 40:
                colour = (255, 255, 255) if lit else (20, 20, 20)
            pixels += bytes(colour)
    return bytes(pixels)


def beeps():
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        values = []
        for i in range(SECONDS * RATE):
            second, k = divmod(i, RATE)
            values.append(round(8000 * math.sin(2 * math.pi * 1000 * k / RATE)) if second >= 1 and k < RATE // 10 else 0)
        w.writeframes(struct.pack(f"<{len(values)}h", *values))
    return buffer.getvalue()


def make(folder):
    """Write original.mov, a.mov to e.mov and clips.zip into folder."""
    folder = Path(folder)
    raw, sound = folder / "frames.rgb", folder / "beep.wav"
    raw.write_bytes(b"".join(picture(n) for n in range(FPS * SECONDS)))
    sound.write_bytes(beeps())

    def ffmpeg(*args):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)

    def clip(name, crf="26", key="24", late=None, drop=False):
        ffmpeg("-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", f"{W}x{H}", "-framerate", FPS, "-i", raw,
               *(["-itsoffset", late] if late else []), "-i", sound,
               *(["-vf", "select='not(eq(mod(n\\,8)\\,5))'", "-fps_mode", "passthrough"] if drop else []),
               "-c:v", "libx264", "-preset", "veryslow", "-crf", crf, "-pix_fmt", "yuv420p", "-g", key, "-keyint_min", key,
               "-sc_threshold", "0", "-bf", "0", "-threads", "1", "-x264-params", "no-info=1", "-c:a", "pcm_s16le",
               "-fflags", "+bitexact", "-flags:v", "+bitexact", "-map_metadata", "-1", folder / name)

    clip("original.mov")
    clip("a.mov", drop=True)
    clip("b.mov", key="600")
    clip("c.mov", late="0.5")
    clip("d.mov", crf="45")
    ffmpeg("-i", folder / "original.mov", "-c", "copy", "-movflags", "+faststart", "-fflags", "+bitexact",
           "-map_metadata", "-1", folder / "e.mov")
    raw.unlink()
    sound.unlink()
    with zipfile.ZipFile(folder / "clips.zip", "w") as archive:
        for name in ("original", "a", "b", "c", "d", "e"):
            entry = zipfile.ZipInfo(f"{name}.mov", date_time=(2026, 1, 1, 0, 0, 0))     # fixed, so a rerun is identical
            entry.compress_type, entry.create_system, entry.external_attr = zipfile.ZIP_DEFLATED, 3, 0o100644 << 16
            archive.writestr(entry, (folder / f"{name}.mov").read_bytes(), compresslevel=9)


def project():
    if not shutil.which("ffmpeg"):
        print("  project clips: SKIPPED (ffmpeg not installed)")
        return
    version = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split()[2]
    with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as again:
        make(folder)
        make(again)
        packed = (Path(folder) / "clips.zip").read_bytes()
        assert packed == (Path(again) / "clips.zip").read_bytes(), "two runs differ"
    with zipfile.ZipFile(io.BytesIO(packed)) as archive:
        data = {name[:-4]: archive.read(name) for name in archive.namelist()}
    assert sorted(data) == ["a", "b", "c", "d", "e", "original"]
    found = {name: solve(blob) for name, blob in data.items()}       # all six, with the starter alone
    o = found["original"]
    assert o["frames"] == 72 and o["keys"] == 3 and o["fps"] == 24 and o["delay"] == 0 and o["to_last"] == 24
    close(o["beep"], 1.0, 0.001)
    a, b, c, d, e = (found[k] for k in "abcde")
    assert a["frames"] == 63 and a["fps"] == 21 and a["durations"] == [1 / 24, 1 / 12]
    assert b["keys"] == 1 and b["to_last"] == 72 and b["video_bytes"] < 0.75 * o["video_bytes"]
    assert c["delay"] == 0.5 and c["sha"] == o["sha"]
    close(c["beep"], 1.5, 0.001)
    assert d["video_bytes"] < 0.3 * o["video_bytes"] and d["frames"] == 72
    assert e["moov_first"] and not o["moov_first"] and e["sha"] == o["sha"]
    for one_entry in (False, True):
        mended = repair(data["c"], one_entry)
        fixed = solve(mended)
        assert fixed["delay"] == 0 and fixed["sha"] == o["sha"]
        close(fixed["beep"], 1.0, 0.001)
        with tempfile.NamedTemporaryFile(suffix=".mov") as clip:
            clip.write(mended)
            clip.flush()
            start = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=start_time",
                                    "-of", "csv=p=0", clip.name], capture_output=True, text=True, check=True).stdout.strip()
        assert float(start) == 0, start
    total = sum(map(len, data.values()))
    if version.startswith("6.1.1"):
        assert (o["video_bytes"], a["video_bytes"], b["video_bytes"], d["video_bytes"]) == (17809, 17871, 11810, 3972), found
        assert total == 385549, total
        says("17,809 video bytes", "11,810 bytes", "3,972 video bytes")
        says(f"About {round(len(packed) / 1000)} KB, {round(len(packed) * 4 / 3 / 1000)} KB as base64")
    else:
        print(f"  project clips: ffmpeg {version}, exact byte counts not compared")
    print(f"  project clips: ffmpeg {version}, clips {total} bytes, zip {len(packed)} bytes")


# ------------------------------------------------------------------------------------------------ the book
def book():
    sys.path.insert(0, str(ROOT / "tools"))
    import os
    cwd = Path.cwd()
    os.chdir(ROOT)
    try:
        import restructure
        loaded = restructure.load()
    finally:
        os.chdir(cwd)
    chapters = {c["id"]: c for c in loaded["chapters"]}
    routes = set(chapters)
    for c in loaded["chapters"]:
        routes |= {f"{c['id']}/{b['id']}" for b in c["blocks"] if b["t"] == "h"}
    own = {name for name, _, _ in sections()}
    sibling = {name: HERE.with_name(f"{name}.md").read_text(encoding="utf-8") for name in ("sound", "images", "screens")}
    for link in re.findall(r"\]\(#([a-z0-9/-]+)\)", BRIEF):
        chapter, _, section = link.partition("/")
        if chapter == "video":
            assert not section or section in own, link
        elif chapter == "images" and chapter not in routes:
            assert not section, f"section link into a brief still in check: {link}"
        elif chapter in ("sound", "screens") and chapter not in routes:
            assert not section or section in set(re.findall(r"^### `([a-z0-9-]+)`", sibling[chapter], flags=re.M)), link
        else:
            assert link in routes, link
    for ident in ("streaming", "ble"):
        assert f"](#{ident}" not in BRIEF
    assert "video" not in chapters
    everything = restructure.text_of([b for c in loaded["chapters"] for b in c["blocks"]])
    for new in ("lab-video-", "video-ex-", "video-check", "video-project"):
        assert new not in everything, new
    for quoted in ("The player has to go back to the last complete picture.", "The payload is not the cable rate.",
                   "**Goodput** is the useful part after overhead."):
        assert everything.count(quoted) == 1, quoted
        says(quoted)
    for name, quoted in (("images", "Something did all that arithmetic. [Inside the Machine](#machine) builds it from one kind of switch."),
                         ("screens", "one after the other."), ("screens", "when the content also changes 120 times a second.")):
        assert sibling[name].count(quoted) == 1, (name, quoted)
        says(quoted)

    lab = "packages/apex/vendor/src/web/MotionCompSection.tsx"
    source = (ROOT / lab).read_text(encoding="utf-8")
    lines = source.split("\n")
    block = BRIEF.split("**Only if Gotti says yes.**", 1)[1].split("\n## 9.", 1)[0]
    old = re.findall(r"^- Line (\d+),(?: old:)? `([^`]+)`", block, flags=re.M)
    assert [n for n, _ in old] == ["89", "98", "90", "159"], old
    for number, text in old:
        assert text in lines[int(number) - 1] and source.count(text) == 1, (number, text)
    says(lab)
    for text in re.findall(r"new:? `([^`]+)`", block, flags=re.I):
        assert "'" not in text and "{" not in text and "<" not in text, text      # safe inside the strings and JSX
    for gone in ("says which pictures those are", "Possible erratum"):
        assert gone not in BRIEF


def limits():
    count = len(BRIEF.split())
    assert count <= 6000, count
    print(f"  brief: {count} words")


if __name__ == "__main__":
    for check in (study_time, run_blocks, numbers, lab_motion, lab_fields, lab_gop, lab_quality, lab_sync, exercises, sunrise, project, book, limits):
        check()
        print("ok", check.__name__)
