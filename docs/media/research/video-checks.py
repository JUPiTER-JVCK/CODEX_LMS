#!/usr/bin/env python3
"""Check every number, printed output, lab model, code solution and book reference written in video.md.

Standard library only. It writes nothing in the repository: the project clips are made in a temporary folder, and only when
ffmpeg with libx264 is installed (the exact byte counts are compared with ffmpeg 6.1.1, the version they were measured with).
The builder copies make() into labs/video/make.py, boxes()/find()/table() into the project starter, and
toy_frame()/toy_code() into the quality lab.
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
        yield name, head, draft


def measure(draft):
    blocks = re.findall(r"```(\w+)\n(.*?)```", draft, flags=re.S)
    code = sum(bool(x.strip()) for kind, text in blocks if kind in ("python", "ascii") for x in text.splitlines())
    runs = sum(kind == "python" for kind, _ in blocks)
    prose = re.sub(r"```\w+\n.*?```", " ", draft, flags=re.S).replace("**Analogy.**", " ")
    prose = re.sub(r"\]\([^)]*\)", "]", prose)
    words = len([w for w in prose.split() if re.search(r"\w", w)])
    return words, code, runs


def study_time():
    source = (ROOT / "tools/restructure.py").read_text(encoding="utf-8")
    assert "PACE = {'words': 200, 'code': 6}" in source
    assert "'run': 0.5, 'py': 12, 'js': 12, 'terminal': 5, 'think': 5, 'question': 1, 'lab': 5" in source
    words = code = runs = 0
    for name, _, draft in sections():
        w, c, r = measure(draft)
        if name != "practice":
            print(f"  {name:28} words {w:4}  code lines {c:3}  run blocks {r}")
        words, code, runs = words + w, code + c, runs + r
    labs = len(re.findall(r"^### `lab-video-", BRIEF, flags=re.M))
    py = len(re.findall(r"^\*\*`video-ex-[a-z]+`\*\* \(py\)", BRIEF, flags=re.M))
    think = len(re.findall(r"^\*\*`video-ex-[a-z]+`\*\* \(think\)", BRIEF, flags=re.M))
    check = BRIEF.split("### Checkpoint `video-check`", 1)[1].split("\n## 8.", 1)[0]
    questions = len(re.findall(r"^\d+\. ", check, flags=re.M))
    drafted = words / 200 + code / 6 + 0.5 * runs + 5 * labs + 12 * py + 5 * think + questions
    print(f"  total words {words}, code lines {code}, run {runs}, labs {labs}, py {py}, think {think}, questions {questions}")
    print(f"  drafted {drafted:.1f} min; with 800 words still to write {drafted + 4:.1f} min")
    assert (labs, py, think, questions) == (5, 3, 4, 10)
    assert runs == 6, runs
    assert abs(words - 2500) < 250, words
    assert abs(code - 50) < 12, code
    assert 90 <= 5 * round((drafted + 4) / 5) <= 200
    assert 5 * round((drafted + 4) / 5) == 120, drafted
    says("**120 minutes**", "**about 120**", f"gives {5 * round(drafted / 5)} minutes for what is drafted")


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
    says("40 ms", "moves 40 pixels", "115.2 minutes", "3,110,400 bytes", "14.256", "11.944", "31.67 Mbit/s", "2.7 GB", "59.94", "29.97")


# ------------------------------------------------------------------------------------------------ lab models
def lab_motion():
    jump = lambda speed, fps: speed / fps
    blur = lambda speed, fps, share: speed / fps * share
    close(blur(600, 25, 0.5), 12)
    close(jump(600, 25), 24)
    close(600 / 2 * 0.02, 6)
    offered = {blur(s, f, o) for s in (240, 960) for f in (12, 24, 48) for o in (0.5, 1)}
    assert 600 not in (240, 960) and 25 not in (12, 24, 48)
    assert len(offered) > 4
    says("**Right:** 12 px.", "**24 px:**", "**6 px:**")


def field_frame(speed, method):
    def picture(t):
        x = 4 + speed * t
        return [[1 if (x <= c < x + 6 or r == 11) else 0 for c in range(32)] for r in range(16)]
    a, b = picture(0), picture(1)
    woven = [a[r] if r % 2 == 0 else b[r] for r in range(16)]
    if method == "weave":
        return woven
    if method == "bob":
        out = []
        for r in range(16):
            if r % 2 == 0:
                out.append(a[r])
            else:
                below = a[r + 1] if r < 15 else a[r - 1]
                out.append([(p + q) // 2 for p, q in zip(a[r - 1], below)])
        return out
    return [[(p + q) / 2 for p, q in zip(woven[r], woven[min(r + 1, 15)])] for r in range(16)]


def lab_fields():
    for speed in (0, 1, 2, 4):
        pictures = [field_frame(speed, m) for m in ("weave", "bob", "blend")]
        assert pictures[0] != pictures[1] != pictures[2] != pictures[0], speed
        assert sum(field_frame(speed, "weave")[11]) == 32 and sum(field_frame(speed, "bob")[11]) < 32   # the thin line is lost
    for method in ("weave", "bob", "blend"):
        if method != "bob":                                                        # bob shows one field, which starts at 0 for any speed
            assert field_frame(0, method) != field_frame(4, method)
    assert field_frame(0, "bob") == field_frame(4, "bob")                          # see the note below
    close(500 / 50, 10)
    says("**Right:** 10 px.")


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
    assert len(range(240, 251)) == 11 and 250 // 120 * 120 == 240 and 250 - 120 + 1 == 131
    says("**Right:** 11.", "**131:**")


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
    runs = [toy_run("step", v) for v in (4, 16, 64)] + [toy_run("budget", v) for v in (100, 250, 500)]
    assert len({tuple(r) for r in runs}) == 6
    for b in (100, 250, 500):
        assert all(s <= b for s, _ in toy_run("budget", b))
    says("still frames 6 bytes, the cut 628, error about 4", "jumps to 31.2")


def lab_sync():
    gap = lambda start, ppm, minutes: start + ppm * 1e-6 * minutes * 60 * 1000
    close(gap(0, 100, 40), 240, 1e-6)
    offered = [gap(s, p, m) for s in (-200, -100, 0, 40, 100) for p in (50, 200, 1000) for m in (1, 10, 60)]
    assert len(set(offered)) > 30
    assert 100 not in (50, 200, 1000) and 40 not in (1, 10, 60)
    assert 1e-4 * 2400 == 0.24 or abs(1e-4 * 2400 - 0.24) < 1e-12
    says("**Right:** 240 ms late.", "45 ms when the sound came early and 125 ms when it came late", "about 90 ms and 185 ms", "no more than 40 ms early or 60 ms late")


# ------------------------------------------------------------------------------------------------ exercises
def exercises():
    space = {}
    for code in re.findall(r"```solution\n(.*?)```", BRIEF, flags=re.S):
        exec(code, space)
    bps = space["bits_per_second"]
    assert bps(1920, 1080, 25, "4:2:0", 8) == 622_080_000
    assert bps(1920, 1080, 30, "4:2:2", 10) == 1_244_160_000
    prev = [0, 0, 9, 7, 5, 0, 0, 0, 0, 0, 0, 0]
    cur = [0, 0, 0, 0, 9, 7, 5, 0, 0, 0, 0, 0]
    assert space["best_shift"](prev, cur, 4, 4, 3) == 2
    assert space["best_shift"](prev, prev, 2, 4, 3) == 0
    offsets = [4096, 10240, 4096, 0, 2048, 4096, 4096, 4096]
    assert space["shown"]([2048] * 8, offsets, 4096, 16384) == [0, 0.5, 0.25, 0.125, 0.375, 0.625, 0.75, 0.875]
    says("622,080,000", "1,244,160,000")


# ------------------------------------------------------------------------------------------------ MP4 reading (project solution)
def boxes(data, start=0, end=None):
    end = len(data) if end is None else end
    while start + 8 <= end:
        size, kind = struct.unpack(">I4s", data[start:start + 8])
        head = 8
        if size == 1:
            size, head = struct.unpack(">Q", data[start + 8:start + 16])[0], 16
        elif size == 0:
            size = end - start
        if size < head:
            raise ValueError("broken box size")
        yield kind.decode("latin-1"), start + head, start + size
        start += size


def find(data, start, end, path):
    for kind, a, b in boxes(data, start, end):
        if kind == path[0]:
            if len(path) == 1:
                yield a, b
            else:
                yield from find(data, a, b, path[1:])


def u32(data, at, n=1):
    return struct.unpack(f">{n}I", data[at:at + 4 * n])


def table(data, box, width):
    a = box[0]
    return [u32(data, a + 8 + 4 * width * i, width) for i in range(u32(data, a + 4)[0])]


def tracks(data):
    moov = next(find(data, 0, len(data), ["moov"]))
    movie_scale = u32(data, next(find(data, *moov, ["mvhd"]))[0] + 12)[0]
    for trak in find(data, *moov, ["trak"]):
        one = lambda *path: next(find(data, *trak, list(path)), None)
        stbl = one("mdia", "minf", "stbl")
        get = lambda name: next(find(data, *stbl, [name]), None)
        track = {"type": data[one("mdia", "hdlr")[0] + 8:][:4].decode("latin-1"),
                 "codec": data[get("stsd")[0] + 12:][:4].decode("latin-1"),
                 "scale": u32(data, one("mdia", "mdhd")[0] + 12)[0], "movie_scale": movie_scale,
                 "stts": table(data, get("stts"), 2),
                 "ctts": table(data, get("ctts"), 2) if get("ctts") else [],
                 "key": [r[0] for r in table(data, get("stss"), 1)] if get("stss") else None,
                 "offsets": [r[0] for r in table(data, get("stco"), 1)], "stsc": table(data, get("stsc"), 3),
                 "edits": [], "edit_at": []}
        a = get("stsz")[0]
        same, count = u32(data, a + 4, 2)
        track["sizes"] = [same] * count if same else list(u32(data, a + 12, count))
        elst = one("edts", "elst")
        if elst:
            for i in range(u32(data, elst[0] + 4)[0]):
                at = elst[0] + 8 + 12 * i
                track["edits"].append(struct.unpack(">IiI", data[at:at + 12]))
                track["edit_at"].append(at)
        yield track


def chunks(track):
    for number, offset in enumerate(track["offsets"], 1):
        yield offset, [n for first, n, _ in track["stsc"] if first <= number][-1]


def video_samples(data, track):
    i = 0
    for offset, per in chunks(track):
        for _ in range(per):
            yield data[offset:offset + track["sizes"][i]]
            offset += track["sizes"][i]
            i += 1


def facts(data):
    out = {"moov_first": data.find(b"moov") < data.find(b"mdat")}
    for t in tracks(data):
        ticks = sum(n * d for n, d in t["stts"])
        count = sum(n for n, _ in t["stts"])
        if t["type"] == "vide":
            out.update(codec=t["codec"], frames=count, fps=count * t["scale"] / ticks, durations=sorted({d / t["scale"] for _, d in t["stts"]}),
                       keys=len(t["key"]), video_bytes=sum(t["sizes"]), sha=hashlib.sha256(b"".join(video_samples(data, t))).hexdigest())
        elif t["type"] == "soun":
            pcm = b"".join(data[offset:offset + 2 * per] for offset, per in chunks(t))
            values = struct.unpack(f"<{len(pcm) // 2}h", pcm)
            delay = sum(d for d, media, _ in t["edits"] if media == -1) / t["movie_scale"]
            onset = next(i for i, v in enumerate(values) if abs(v) > 1000)
            out.update(delay=delay, beep=onset / t["scale"] + delay)
    return out


def repair(data):
    """Write zero over the duration of the sound track's empty edit."""
    fixed = bytearray(data)
    for t in tracks(data):
        if t["type"] == "soun":
            for (duration, media, _), at in zip(t["edits"], t["edit_at"]):
                if media == -1:
                    fixed[at:at + 4] = bytes(4)
    return bytes(fixed)


def sunrise():
    """The one-second clip of formats#everyday, read from the book's own sample."""
    import base64
    cwd = Path.cwd()
    sys.path.insert(0, str(ROOT / "chapters"))
    import os
    os.chdir(ROOT)
    try:
        import samples
        data = base64.b64decode(samples.samples("mp4")[0]["b64"])
    finally:
        os.chdir(cwd)
    t = next(tracks(data))
    assert t["type"] == "vide" and t["codec"] == "avc1" and t["scale"] == 16384
    durations = [d for n, d in t["stts"] for _ in range(n)]
    offsets = [o for n, o in t["ctts"] for _ in range(n)]
    start = t["edits"][0][1]
    at, shown = 0, []
    for d, o in zip(durations, offsets):
        shown.append((at + o - start) * 1000 // t["scale"])
        at += d
    assert shown == [0, 500, 250, 125, 375, 625, 750, 875], shown
    assert t["sizes"] == [1237, 57, 48, 38, 40, 41, 29, 37] and t["key"] == [1], t["sizes"]
    first = next(video_samples(data, t))
    units, i = [], 0
    while i < len(first):
        n = int.from_bytes(first[i:i + 4], "big")
        units.append((first[i + 4] & 31, n + 4))
        i += n + 4
    assert units == [(6, 691), (5, 546)], units          # 6: the encoder's note (SEI), 5: the IDR picture
    assert sum(t["sizes"]) == 1527 and 96 * 64 * 3 // 2 == 9216 and 9216 * 8 == 73728
    says("691 of its 1,237 bytes", "546 bytes, against 9,216")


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
    """Write original.mov and a.mov to e.mov into folder."""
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


def project():
    if not shutil.which("ffmpeg"):
        print("  project clips: SKIPPED (ffmpeg not installed)")
        return
    version = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split()[2]
    with tempfile.TemporaryDirectory() as folder:
        make(folder)
        data = {p.stem: p.read_bytes() for p in Path(folder).glob("*.mov")}
    found = {name: facts(blob) for name, blob in data.items()}
    o = found["original"]
    assert o["codec"] == "avc1" and o["frames"] == 72 and o["keys"] == 3 and o["fps"] == 24 and o["delay"] == 0
    close(o["beep"], 1.0, 0.001)
    a, b, c, d, e = (found[k] for k in "abcde")
    assert a["frames"] == 63 and a["fps"] == 21 and a["durations"] == [1 / 24, 1 / 12]
    assert b["keys"] == 1 and b["video_bytes"] < 0.75 * o["video_bytes"]
    assert c["delay"] == 0.5 and c["sha"] == o["sha"]
    close(c["beep"], 1.5, 0.001)
    assert d["video_bytes"] < 0.3 * o["video_bytes"] and d["frames"] == 72
    assert e["moov_first"] and not o["moov_first"] and e["sha"] == o["sha"]
    fixed = facts(repair(data["c"]))
    assert fixed["delay"] == 0 and fixed["sha"] == o["sha"]
    close(fixed["beep"], 1.0, 0.001)
    total = sum(map(len, data.values()))
    if version.startswith("6.1.1"):
        assert (o["video_bytes"], a["video_bytes"], b["video_bytes"], d["video_bytes"]) == (17809, 17871, 11810, 3972), found
        assert total == 385549, total
        says("17,809 video bytes", "11,810 bytes", "3,972 video bytes", "About 386 KB")
        close(total * 4 / 3 / 1000, 515, 2)
    else:
        print(f"  project clips: ffmpeg {version}, exact byte counts not compared")
    print(f"  project clips: made and measured with ffmpeg {version}, {total} bytes")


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
    coming = {"images", "sound", "video"}                 # earlier or own briefs
    own = {name for name, _, _ in sections()}
    for link in re.findall(r"\]\(#([a-z0-9/-]+)\)", BRIEF):
        chapter, _, section = link.partition("/")
        if chapter == "video":
            assert not section or section in own, link
        elif chapter in coming:
            assert not section, f"section link into an unbuilt chapter: {link}"
        else:
            assert link in routes, link
    for ident in ("streaming", "screens", "ble"):
        assert f"](#{ident}" not in BRIEF
    assert "video" not in chapters
    everything = restructure.text_of([b for c in loaded["chapters"] for b in c["blocks"]])
    for new in ("lab-video-", "video-ex-", "video-check", "video-project"):
        assert new not in everything, new
    for quoted in ("The player has to go back to the last complete picture.", "The payload is not the cable rate.",
                   "**Goodput** is the useful part after overhead."):
        assert quoted in everything, quoted


def limits():
    count = len(BRIEF.split())
    assert count <= 6000, count
    print(f"  brief: {count} words")


if __name__ == "__main__":
    for check in (study_time, run_blocks, numbers, lab_motion, lab_fields, lab_gop, lab_quality, lab_sync, exercises, sunrise, project, book, limits):
        check()
        print("ok", check.__name__)
