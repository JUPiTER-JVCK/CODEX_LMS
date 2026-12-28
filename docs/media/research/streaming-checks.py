#!/usr/bin/env python3
"""Check the numbers, pictures, run blocks, supplied files, exercise solutions, lab models and book references of streaming.md.

Standard library, Python 3.12 or later. Runs the project's maker when ffmpeg is installed. Writes only to temporary folders.
"""

import contextlib
import functools
import http.server
import importlib.util
import io
import itertools
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
BRIEF = HERE.with_name("streaming.md").read_text(encoding="utf-8")
FLAT = re.sub(r"\s+", " ", BRIEF)

# The ASCII pictures of section 4. Their lines count towards study time.
PICTURES = {
    "play-early": r"""
 network ==> [ ######........ ] ==> screen
               playback buffer
 fills unevenly                 takes 1 s of film each second
 empty buffer: the picture stops
""",
    "segments": r"""
 index.m3u8                      the folder
 #EXTM3U                         index.m3u8
 #EXT-X-TARGETDURATION:6         seg0.ts  [key frame ......]
 #EXT-X-MEDIA-SEQUENCE:0         seg1.ts  [key frame ......]
 #EXTINF:6.000000,               seg2.ts  [key frame ......]
 seg0.ts
 #EXTINF:6.000000,
 seg1.ts
 #EXTINF:4.500000,
 seg2.ts
 #EXT-X-ENDLIST
""",
    "ladder": r"""
 #EXTM3U
 #EXT-X-STREAM-INF:BANDWIDTH=1400000,AVERAGE-BANDWIDTH=900000,
     RESOLUTION=640x360,CODECS="avc1.64001e"      (one line in the file)
 low/index.m3u8
 #EXT-X-STREAM-INF:BANDWIDTH=4200000,AVERAGE-BANDWIDTH=2800000,
     RESOLUTION=1280x720,CODECS="avc1.64001f"
 mid/index.m3u8
 #EXT-X-STREAM-INF:BANDWIDTH=8000000,AVERAGE-BANDWIDTH=5500000,
     RESOLUTION=1920x1080,CODECS="avc1.640028"
 high/index.m3u8
""",
    "adapt": r"""
 segment      1      2      3      4      5      6
 link        fast   fast   slow   slow   fast   fast
 asks for    low    high   high   low    low    high
                           ^ old news           ^ back up
""",
    "dash": r"""
 <MPD type="static" mediaPresentationDuration="PT4.0S">
   <Period>
     <AdaptationSet contentType="video">
       <Representation id="0" codecs="avc1.64000b" width="160" height="90">
         <SegmentTemplate
            initialization="init-stream$RepresentationID$.m4s"
            media="chunk-stream$RepresentationID$-$Number%05d$.m4s"/>
""",
    "live": r"""
 now                              one segment later
 #EXT-X-MEDIA-SEQUENCE:40         #EXT-X-MEDIA-SEQUENCE:41
 seg40.ts   <- about to leave     seg41.ts
 seg41.ts   <- start here         seg42.ts   <- start here
 seg42.ts                         seg43.ts
 seg43.ts                         seg44.ts   <- just arrived
""",
    "scale": r"""
 unicast     server ===3 copies===> router ---> viewer viewer viewer
 multicast   server ===1 copy=====> router ---> viewer viewer viewer
 broadcast   transmitter )))        every receiver in range
""",
    "broadcast": r"""
 camera -> encoder -> 188-byte packets -> transmitter ))) aerial -> screen
              |
              +-----> segments -> CDN -> internet -> player -> screen
""",
    "rtp": r"""
  0                   1                   2                   3
 |V=2|P|X|  CC   |M|     PT      |        sequence number        |
 |                           timestamp                           |
 |                             SSRC                              |
 |  payload: 160 bytes of G.711 for 20 ms of speech              |
""",
    "jitter-buffer": r"""
 sent      |    |    |    |    |    |      every 20 ms
 arrives     |    |  |          | ||       uneven
 plays           |    |    |    |    |     even, a fixed time later
                           ^ its packet came too late: a gap
""",
    "webrtc": r"""
 signalling: the application's own, often HTTPS   (swaps the SDP)
 ----------------------------------------------------------------
 media       Opus, G.711, VP8, H.264
 SRTP        RTP, encrypted; keys from DTLS
 ICE         finds a path (STUN) or relays (TURN)
 UDP
""",
}

RUNS = {
    "play-early": '''
def watch(film, link, start=5):
    store, playing, stopped = 0.0, False, 0
    for second in range(40):
        speed = 1.0 if 10 <= second < 20 else link   # Mbit/s: a ten-second dip
        store += speed / film                        # seconds of film that arrive
        if not playing and store >= start:
            playing = True
        elif playing and store < 1:
            playing = False
        if playing:
            store -= 1
        else:
            stopped += 1
        if second % 5 == 4:
            print(f"after {second + 1:2} s: {store:4.1f} s in store, {stopped} s without a picture")

watch(film=3, link=6)
''',
    "ladder": '''
sizes = [610_000, 580_000, 600_000, 1_800_000, 640_000, 590_000]   # bytes
rates = [size * 8 / 6 for size in sizes]                           # 6 s segments
print("kbit/s:", [round(rate / 1000) for rate in rates])
print(f"BANDWIDTH (peak)     {max(rates) / 1000:.0f} kbit/s")
print(f"AVERAGE-BANDWIDTH    {sum(rates) / len(rates) / 1000:.0f} kbit/s")
''',
    "live": '''
def delay(piece, held=3, encode=1, network=1):
    smallest = encode + held * piece + network    # the newest piece has just appeared
    return smallest, smallest + piece             # ...or is almost one piece old

for name, piece in (("6 s segments", 6), ("1 s parts", 1)):
    low, high = delay(piece)
    print(f"{name}: {low} to {high} s behind the camera")
''',
    "rtp": '''
import struct

first = bytes.fromhex("80000064 9c40a1f0 deadbeef")    # two headers,
second = bytes.fromhex("80000066 9c40a330 deadbeef")   # one after the other
for packet in (first, second):
    byte0, byte1, sequence, stamp, source = struct.unpack("!BBHII", packet)
    print(f"version {byte0 >> 6}, type {byte1 & 0x7F}, sequence {sequence}, time {stamp}, source {source:08x}")
a, b = (struct.unpack("!BBHII", p) for p in (first, second))
print("missing between them:", b[2] - a[2] - 1)
print("apart:", (b[3] - a[3]) / 8000 * 1000, "ms")
''',
}

MAKE = r'''
import shutil, subprocess, sys
from pathlib import Path

LADDER = [("low", 160, 90, "20k", 1, 30), ("mid", 240, 136, "45k", 2, 20), ("high", 320, 180, "90k", 3, 20)]

def make(out):
    out = Path(out)
    shutil.rmtree(out, ignore_errors=True)
    master = ["#EXTM3U", "#EXT-X-VERSION:6"]
    for name, w, h, rate, marks, gop in LADDER:
        d = out / name
        d.mkdir(parents=True)
        boxes = "".join(f",drawbox=x={6 + 12 * i}:y=6:w=8:h=8:color=white:t=fill" for i in range(marks))
        graph = (f"color=c=0x205080:s={w}x{h}:r=10:d=12[bg];color=c=0xf0c040:s={w // 5}x{h // 3}:r=10:d=12[box];"
                 f"[bg][box]overlay=x='mod(t*{w // 4},{w})':y={h // 3}{boxes},noise=alls=20:allf=t:enable='between(t,6,8)',format=yuv420p")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", graph, "-c:v", "libx264", "-preset", "veryslow",
                        "-b:v", rate, "-maxrate", rate, "-bufsize", rate, "-g", str(gop), "-keyint_min", str(gop), "-sc_threshold", "0",
                        "-bf", "0", "-threads", "1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-f", "hls", "-hls_time", "2",
                        "-hls_playlist_type", "vod", "-hls_flags", "split_by_time" if gop == 30 else "independent_segments",
                        "-hls_segment_filename", str(d / "seg%d.ts"), str(d / "index.m3u8")], check=True)
        lines = (d / "index.m3u8").read_text().split("\n")
        durations = [float(x[8:-1]) for x in lines if x.startswith("#EXTINF:")]
        lines[1] = "#EXT-X-VERSION:6"
        if "#EXT-X-INDEPENDENT-SEGMENTS" not in lines:
            lines.insert(lines.index("#EXT-X-PLAYLIST-TYPE:VOD") + 1, "#EXT-X-INDEPENDENT-SEGMENTS")
        (d / "index.m3u8").write_text("\n".join(lines))
        sizes = [(d / f"seg{i}.ts").stat().st_size for i in range(len(durations))]
        peak = max(round(s * 8 / t) for s, t in zip(sizes, durations))
        average = round(sum(sizes) * 8 / sum(durations))
        data = (d / "seg0.ts").read_bytes()
        at = data.find(b"\x00\x00\x01\x67") + 4
        codec = "avc1." + data[at:at + 3].hex()
        declared = average if name == "high" else peak                       # fault 1
        master += [f"#EXT-X-STREAM-INF:BANDWIDTH={declared},AVERAGE-BANDWIDTH={average},RESOLUTION={w}x{h},CODECS=\"{codec}\"",
                   f"{name}/index.m3u8"]
    (out / "mid" / "seg4.ts").unlink()                                       # fault 3 (fault 2 is split_by_time)
    (out / "master.m3u8").write_text("\n".join(master) + "\n")

if __name__ == "__main__":
    make(sys.argv[1])
'''

LIVE = r'''
"""A pretend live broadcast of the high rendition, on http://127.0.0.1:8001/live.m3u8. Standard library only."""
import functools
import http.server
import time

PIECES, SECONDS, WINDOW = 6, 2, 3
START = time.time() - WINDOW * SECONDS          # as if we went on air a moment ago


def playlist(elapsed):
    done = int(elapsed // SECONDS)              # a segment exists only once it is complete
    first = done - WINDOW
    lines = ["#EXTM3U", "#EXT-X-VERSION:6", f"#EXT-X-TARGETDURATION:{SECONDS}", f"#EXT-X-MEDIA-SEQUENCE:{first}",
             f"#EXT-X-DISCONTINUITY-SEQUENCE:{max(first - 1, 0) // PIECES}"]
    for n in range(first, done):
        if n and n % PIECES == 0:
            lines.append("#EXT-X-DISCONTINUITY")    # the six pieces start again, and so do their clocks
        lines += [f"#EXTINF:{SECONDS}.000000,", f"high/seg{n % PIECES}.ts"]
    return "\n".join(lines) + "\n"


class Live(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/live.m3u8":
            return super().do_GET()
        body = playlist(time.time() - START).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/vnd.apple.mpegurl")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", f"max-age={SECONDS // 2}")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("live playlist: http://127.0.0.1:8001/live.m3u8   (Ctrl+C to stop)")
    http.server.ThreadingHTTPServer(("127.0.0.1", 8001), functools.partial(Live, directory=".")).serve_forever()
'''

# The check_stream.py starter.
STARTER = r'''
def first_video(data):
    """The flags byte of the first transport packet that starts a picture, or 0."""
    for at in range(0, len(data), 188):
        packet = data[at:at + 188]
        assert packet[0] == 0x47, "not a transport stream"
        starts, has_field = packet[1] & 0x40, packet[3] & 0x20
        payload = packet[4 + (1 + packet[4] if has_field else 0):]
        if starts and payload[:3] == b"\x00\x00\x01" and 0xE0 <= payload[3] <= 0xEF:
            return packet[5] if has_field and packet[4] else 0
    return 0
'''

SOLUTIONS = {
    "summary": '''
def summary(text):
    lines = text.splitlines()
    durations = [float(x[8:].split(",")[0]) for x in lines if x.startswith("#EXTINF:")]
    target = next(int(x.split(":")[1]) for x in lines if x.startswith("#EXT-X-TARGETDURATION:"))
    fits = all(int(d + 0.5) <= target for d in durations)
    return len(durations), sum(durations), fits, "#EXT-X-ENDLIST" not in lines
''',
    "choose": '''
def choose(variants, throughput, share):
    fitting = [v for v in variants if v[0] <= share * throughput]
    return (max(fitting) if fitting else min(variants))[1]
''',
    "lost": '''
def lost(numbers):
    first, seen, highest = numbers[0], {0}, 0
    for number in numbers[1:]:
        step = (number - first - highest + 32768) % 65536 - 32768
        seen.add(highest + step)
        highest = max(highest, highest + step)
    return highest + 1 - sum(1 for at in seen if at >= 0)
''',
    "jitter": '''
def jitter(transits):
    estimate = 0.0
    for before, after in zip(transits, transits[1:]):
        estimate += (abs(after - before) - estimate) / 16
    return estimate
''',
}


def playlist_text(target, durations, *extra, ended=True):
    lines = ["#EXTM3U", f"#EXT-X-TARGETDURATION:{target}", *extra, ""]
    for n, duration in enumerate(durations):              # a string brings its own comma and title
        lines += [f"#EXTINF:{duration}" if "," in str(duration) else f"#EXTINF:{duration},", f"s{n}.ts"]
    return "\n".join(lines + (["#EXT-X-ENDLIST"] if ended else [])) + "\n"


def check_summary(summary):
    def is_(text, count, seconds, fits, live):
        got = summary(text)
        assert (got[0], round(got[1], 3), got[2], got[3]) == (count, seconds, fits, live), got
    is_(playlist_text(6, [6.0, 6.4, 3.0]), 3, 15.4, True, False)
    is_(playlist_text(6, [6.0, 6.6], ended=False), 2, 12.6, False, True)
    is_(playlist_text(4, [4.0, 2.5], "#EXT-X-PLAYLIST-TYPE:EVENT"), 2, 6.5, True, False)
    is_(playlist_text(6, [6.6, "6.0,Title one"]), 2, 12.6, False, False)     # an early long one, and a title


def check_choose(choose):
    ladder = [(3_000_000, "mid"), (1_000_000, "low"), (6_000_000, "high")]
    assert choose(ladder, 5_000_000, 0.8) == "mid"
    assert choose(ladder, 4_000_000, 0.75) == "mid"          # an exact fit
    assert choose(ladder, 20_000_000, 0.8) == "high"
    assert choose(ladder, 500_000, 0.8) == "low"             # nothing fits
    assert choose(ladder, 7_000_000, 0.8) == "mid"           # 6 Mbit/s fits under 7, not under 5.6


def check_lost(lost):
    for numbers, wanted in (([1, 2, 3], 0), ([1, 2, 5], 2), ([10, 12, 11], 0), ([65534, 65535, 1], 1),
                            ([5, 5, 6], 0), ([100, 102, 101, 101, 104], 1), ([65535, 1, 0, 2], 0),
                            ([101, 100, 103], 1)):
        assert lost(numbers) == wanted, (numbers, lost(numbers))


def check_jitter(jitter):
    for transits, wanted in (([50, 50, 50], 0.0), ([40, 56], 1.0), ([40, 56, 40], 1.9375), ([56, 40], 1.0)):
        assert abs(jitter(transits) - wanted) < 1e-9, (transits, jitter(transits))


CHECKS = {"summary": check_summary, "choose": check_choose, "lost": check_lost, "jitter": check_jitter}

# Wrong solutions for each function, two or more; each must fail its check.
WRONG = {
    "summary": (
        SOLUTIONS["summary"].replace("int(d + 0.5) <= target", "d <= target"),
        SOLUTIONS["summary"].replace('"#EXT-X-ENDLIST" not in lines', '"#EXT-X-PLAYLIST-TYPE:VOD" not in lines'),
        SOLUTIONS["summary"].replace("all(int(d + 0.5) <= target for d in durations)", "int(durations[-1] + 0.5) <= target"),
        SOLUTIONS["summary"].replace('float(x[8:].split(",")[0])', "float(x[8:-1])"),
    ),
    "choose": (
        SOLUTIONS["choose"].replace("<= share", "< share"),
        SOLUTIONS["choose"].replace("max(fitting)", "fitting[-1]").replace("min(variants)", "variants[0]"),
        SOLUTIONS["choose"].replace("share * throughput", "throughput"),                      # forgets the share
        "def choose(v, t, s):\n    return min(v, key=lambda x: abs(x[0] - s * t))[1]\n",     # nearest to the budget
    ),
    "lost": (
        "def lost(numbers):\n    return max(numbers) - min(numbers) + 1 - len(set(numbers))\n",
        "def lost(numbers):\n    return sum((b - a - 1) % 65536 for a, b in zip(numbers, numbers[1:]) if b != a)\n",
        SOLUTIONS["lost"].replace("sum(1 for at in seen if at >= 0)", "len(seen)"),           # counts what came before
        "def lost(n):\n    at = {(x - n[0]) % 65536 for x in n}\n    return max(at) + 1 - len(at)\n",
    ),
    "jitter": (
        "def jitter(t):\n    steps = [abs(b - a) for a, b in zip(t, t[1:])]\n    return sum(steps) / len(steps)\n",
        SOLUTIONS["jitter"].replace("abs(after - before)", "(after - before)"),
    ),
}


def says(*phrases):
    for phrase in phrases:
        assert re.sub(r"\s+", " ", phrase) in FLAT, f"brief is missing: {phrase}"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(Path(path).parent))
    spec.loader.exec_module(module)
    sys.path.pop(0)
    return module


# ------------------------------------------------------------------------------------------------ study time

LABS = {"play-early": "strbuffer", "adapt": "strabr", "live": "strlive", "jitter-buffer": "strjitter"}
EXERCISES = [{"t": "exercise", "type": "py"}] * 3 + [{"t": "exercise", "type": "think"}] * 4
QUIZ = {"t": "checkpoint", "questions": [None] * 10}


def sections():
    """(ID, title, the words a reader meets) for each section of the brief's section 4."""
    part4 = BRIEF.split("## 4. Sections")[1].split("## 5. Labs")[0]
    for chunk in re.split(r"\n(?=### )", part4)[1:]:
        head = chunk.split("\n")[0]
        found = re.match(r"### `([\w-]+)` - (.*)", head)
        ident, title = found.groups() if found else ("opening", "")
        paragraphs, wanted = [title], False
        for paragraph in re.split(r"\n\s*\n", chunk.split("\n", 1)[1].strip()):
            label = re.match(r"\*\*(Draft|Analogy|Picture|Claims|Before the lab|Terms)\.\*\* ?", paragraph)
            text = paragraph[label.end():] if label else paragraph
            if label:
                wanted = label.group(1) in ("Draft", "Analogy", "Before the lab")
            if wanted and text.strip():
                paragraphs.append(re.sub(r"(?m)^\|[ :|-]+\|$|[|]|^- |^\d+\. ", " ", text))
        yield ident, title, "\n".join(paragraphs)


def timetable():
    tool = load(ROOT / "tools/restructure.py", "restructure")
    rows, chapter = [], []
    for ident, _, words in sections():
        text = re.sub(r"\]\([^)]*\)", "]", words)
        blocks = [{"t": "p", "text": text}]
        code = []
        if ident in PICTURES:
            code.append({"t": "code", "lang": "ascii", "code": PICTURES[ident]})
        if ident in RUNS:
            code.append({"t": "code", "lang": "run", "code": RUNS[ident]})
        extra = [{"t": "widget", "name": LABS[ident]}] if ident in LABS else []
        note = "1 lab" if extra else ""
        if ident == "practice":
            extra, note = EXERCISES + [QUIZ], "3 py, 4 think, 10 questions"
        lines = "+".join(str(sum(bool(x.strip()) for x in c["code"].splitlines())) + (" run" if c["lang"] == "run" else "")
                         for c in code)
        rows.append((ident, len(text.split()), lines, note, tool.minutes(blocks + code + extra)))
        chapter += blocks + code + extra
    total = tool.minutes(chapter)
    assert abs(total - sum(r[4] for r in rows)) < 0.001
    out = [f"`{i}` | {w} | {l or '-'} | {n or '-'} | {m:.1f}" for i, w, l, n, m in rows]
    words = sum(r[1] for r in rows)
    out.append(f"**Total** | {words} | - | - | **{total:.1f}**, shown as **{tool.in_fives(total)}**")
    return out, total, tool.in_fives(total)


def study_time():
    rows, total, shown = timetable()
    assert {i for i, *_ in sections()} >= set(PICTURES) | set(RUNS) | set(LABS)
    for row in rows:
        says(row)
    says(f"**{shown} minutes**")
    assert 90 <= shown <= 200
    print(f"  {total:.1f} minutes, shown as {shown}")


# ------------------------------------------------------------------------------------------------ run blocks and arithmetic

def run_blocks():
    printed = {}
    for name, code in RUNS.items():
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(code, {})
        printed[name] = out.getvalue()
        print("  " + out.getvalue().rstrip().replace("\n", "\n  "))
    assert "BANDWIDTH (peak)     2400 kbit/s" in printed["ladder"] and "AVERAGE-BANDWIDTH    1071 kbit/s" in printed["ladder"]
    assert 1071 < 2400 / 2
    assert "6 s segments: 20 to 26 s" in printed["live"] and "1 s parts: 5 to 6 s" in printed["live"]
    assert "missing between them: 1" in printed["rtp"] and "apart: 40.0 ms" in printed["rtp"]
    assert re.search(r"after 40 s: +[\d.]+ s in store", printed["play-early"])


def arithmetic():
    assert 6 / 3 - 1 == 1 and abs((2 / 3 - 1) + 1 / 3) < 1e-9            # play-early
    assert 3 * 6 == 18                                                     # hold-back with 6 s segments
    assert 100_000 * 5 / 1000 == 500 and 200_000 * 5 / 1_000_000 == 1     # Gbit/s, Tbit/s
    payload = 64_000 * 0.020 / 8
    assert payload == 160 and (160 + 12 + 8 + 20) * 8 / 0.020 == 80_000   # RTP over UDP over IPv4
    assert 3 * 2 == 6 and round(6 / 0.4) == 15                             # streaming-ex-call
    assert (2 + 0 + 3 * 4 + 1, 2 + 4 + 3 * 4 + 1) == (15, 19)              # streaming-ex-delay
    says("500 Gbit/s", "1 Tbit/s", "80 kbit/s", "160 bytes", "18 seconds", "fifteen times", "15 to 19 s")


# ------------------------------------------------------------------------------------------------ the lab models

def buffer_lab(film, link, start, dip):
    store, playing, stopped, stalls, trace, began = 0.0, False, 0, 0, [], None
    for second in range(60):
        store += (1 if dip and 10 <= second < 20 else link) / film
        if not playing and store >= start - 1e-9:
            playing = True
            began = second if began is None else began
        elif playing and store < 1 - 1e-9:
            playing, stalls = False, stalls + 1
        if playing:
            store -= 1
        else:
            stopped += 1
        trace.append(round(store, 2))
    return began, stalls, stopped, tuple(trace)


def abr_lab(share=None, pin=None):
    link, rates = [8, 8, 2, 2, 8, 8], [1, 3, 6]
    store, last, table = 0.0, None, []
    for n, speed in enumerate(link):
        if pin:
            choice = pin
        else:
            choice = max([r for r in rates if last and r <= share * last + 1e-9], default=rates[0])
        took = choice * 4 / speed
        stall = max(0.0, took - store) if n else 0.0
        store = max(0.0, store - took) + 4 if n else 4.0
        last = speed
        table.append((choice, took, store, stall))
    return tuple(table)


def live_lab(segment, parts):
    piece = 1 if parts else segment
    return 1 + 3 * piece + 1, 1 + 4 * piece + 1, 60 / piece, 60 / segment


TRAVEL = [45, 50, 47, 92, 46, 44, 61, 128, 49, 47, 52, 48]


def jitter_lab(wait):
    in_time = [t for t in TRAVEL if t <= wait]
    return len(TRAVEL) - len(in_time), sum(wait - t for t in in_time) / len(in_time)


def labs():
    base = dict(film=3, link=4, start=5, dip=True)
    for control, values in (("film", (2, 3, 6)), ("link", (2, 4, 8)), ("start", (2, 5, 10)), ("dip", (True, False))):
        assert len({buffer_lab(**{**base, control: v}) for v in values}) == len(values), control
    controls = {"film": (2, 3, 6), "link": (2, 4, 8), "start": (2, 5, 10), "dip": (True, False)}
    for setting in itertools.product(*controls.values()):          # from anywhere, every control changes the evidence
        here = dict(zip(controls, setting))
        for control, values in controls.items():
            assert len({buffer_lab(**{**here, control: v}) for v in values}) == len(values), (here, control)
    # the question: 5 Mbit/s film, 4 Mbit/s link, 10 s stored
    assert abs(10 / (1 - 4 / 5) - 50) < 1e-9 and abs(10 / (4 / 5) - 12.5) < 1e-9
    assert 5 not in (2, 3, 6)

    assert len({abr_lab(share=s) for s in (0.5, 0.8, 1.5)}) == 3
    assert len({abr_lab(pin=p) for p in (1, 3, 6)}) == 3
    assert [row[0] for row in abr_lab(share=0.8)] == [1, 6, 6, 1, 1, 6]   # the picture in `adapt`
    rates = (1, 3, 6)                                                     # the question: 7 Mbit/s, 80%
    assert max(r for r in rates if r <= 0.8 * 7) == 3
    assert max(r for r in rates if r <= 7) == 6 and min(rates, key=lambda r: abs(r - 0.8 * 7)) == 6
    assert 5.6 not in {round(share * last, 1) for share in (0.5, 0.8, 1.5) for last in (8, 2)}
    assert any(row[3] for row in abr_lab(share=1.5)) and not any(row[3] for row in abr_lab(pin=1))

    for parts in (False, True):
        assert len({live_lab(s, parts) for s in (2, 4, 6)}) == 3
    assert all(live_lab(s, True) != live_lab(s, False) for s in (2, 4, 6))
    smallest = 1 + 3 * 10 + 1
    assert smallest == 32 and smallest + 10 == 42 and 10 not in (2, 4, 6)

    assert len({jitter_lab(d) for d in (50, 75, 100, 130)}) == 4
    assert [jitter_lab(d)[0] for d in (50, 75, 100, 130)] == [4, 2, 1, 0]
    assert len(TRAVEL) == 12 and 80 not in (50, 75, 100, 130)
    says("travel times " + ", ".join(map(str, TRAVEL)) + " ms", "**Right:** 50 s.", "**Right:** 3.",
         "**Right:** 32 s.", "**Right:** 80 ms.")


# ------------------------------------------------------------------------------------------------ exercises

def exercises():
    for name, source in SOLUTIONS.items():
        space = {}
        exec(source, space)
        CHECKS[name](space[name])
        assert len(WRONG[name]) >= 2
        for wrong in WRONG[name]:
            assert wrong != source, name
            space = {}
            exec(wrong, space)
            function = next(v for k, v in space.items() if k != "__builtins__")
            try:
                CHECKS[name](function)
            except (AssertionError, ValueError):      # a wrong solution may also just stop
                continue
            raise AssertionError(f"a wrong {name} passes:\n{wrong}")


# ------------------------------------------------------------------------------------------------ the supplied files

def probe(*args):
    return subprocess.run(["ffprobe", "-v", "error", *args], capture_output=True, text=True).stdout


def rendition(folder):
    lines = (folder / "index.m3u8").read_text().splitlines()
    durations = [float(x[8:-1]) for x in lines if x.startswith("#EXTINF:")]
    paths = [folder / x for x in lines if x and not x.startswith("#")]
    return lines, durations, paths


def frames(path):
    """How many pictures ffprobe can decode from one file on its own."""
    return len(re.findall(r"(?m)^[01]", probe("-select_streams", "v", "-show_entries", "frame=key_frame", "-of", "csv=p=0", str(path))))


def codec_of(data):
    at = data.find(b"\x00\x00\x01\x67") + 4
    return "avc1." + data[at:at + 3].hex()


def only_three_faults(site, first_video):
    """Everything a careful reader can compare holds, except the three faults the project is about."""
    master = (site / "master.m3u8").read_text().splitlines()
    variants = [(master[i + 1], dict(re.findall(r'([A-Z-]+)=("[^"]*"|[^,]*)', line.split(":", 1)[1])))
                for i, line in enumerate(master) if line.startswith("#EXT-X-STREAM-INF:")]
    assert [u for u, _ in variants] == ["low/index.m3u8", "mid/index.m3u8", "high/index.m3u8"]
    missing, no_key, wrong_peak, measured = [], [], [], {}
    for uri, attributes in variants:
        name = uri.split("/")[0]
        lines, durations, paths = rendition(site / name)
        assert durations == [2.0] * 6 and "#EXT-X-TARGETDURATION:2" in lines and lines[-1] == "#EXT-X-ENDLIST"
        assert "#EXT-X-INDEPENDENT-SEGMENTS" in lines
        assert sorted(p.name for p in (site / name).iterdir()) == sorted({"index.m3u8"} | {p.name for p in paths if p.exists()})
        counters, sizes = {}, []
        for n, path in enumerate(paths):
            if not path.exists():
                missing.append(f"{name}/{path.name}")
                counters = {}
                continue
            data = path.read_bytes()
            sizes.append(len(data))
            assert len(data) % 188 == 0
            if b"\x00\x00\x01\x67" in data:          # a segment with no key frame carries no description of itself
                assert codec_of(data) == attributes["CODECS"].strip('"'), path
                size = probe("-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(path))
                assert size.split()[0] == attributes["RESOLUTION"], (path, size)
            else:
                assert name == "low", path
            times = [float(x) for x in re.findall(r"(?m)^([\d.]+)", probe(
                "-select_streams", "v", "-show_entries", "packet=pts_time", "-of", "csv=p=0", str(path)))]
            # twenty pictures a tenth apart, starting where the segment before stopped: two seconds, as declared
            assert len(times) == 20 and all(abs(t - (1.4 + 2 * n + k / 10)) < 0.001 for k, t in enumerate(times)), (path, times)
            for at in range(0, len(data), 188):
                packet = data[at:at + 188]
                pid = (packet[1] & 0x1F) << 8 | packet[2]
                if packet[3] & 0x10:
                    assert pid not in counters or packet[3] & 15 == (counters[pid] + 1) % 16, (path, at)
                    counters[pid] = packet[3] & 15
            key = bool(first_video(data) & 0x40)
            flags = probe("-select_streams", "v", "-show_entries", "packet=flags", "-of", "csv=p=0", str(path))
            assert flags.startswith("K") == key, (path, flags[:10])
            if not key:
                no_key.append(f"{name}/{path.stem}")
        peak, average = max(sizes) * 4, round(sum(sizes) * 8 / (2 * len(sizes)))
        declared = int(attributes["BANDWIDTH"]), int(attributes["AVERAGE-BANDWIDTH"])
        measured[name] = (declared, peak, average, sizes)
        if declared[0] != peak:
            wrong_peak.append(name)
        if len(sizes) == 6:
            assert declared[1] == average, (name, declared, average)
        else:                                   # the declared average counts the segment that is gone, a whole number of packets
            gone = [t - sum(sizes) for t in range(declared[1] * 3 // 2 - 2, declared[1] * 3 // 2 + 3)
                    if round(t * 8 / 12) == declared[1] and (t - sum(sizes)) % 188 == 0]
            assert gone and 0 < gone[0] < max(sizes), gone
    assert wrong_peak == ["high"] and measured["high"][0][0] == measured["high"][2]                   # fault 1
    assert missing == ["mid/seg4.ts"]                                                                 # fault 2 or 3
    assert no_key == ["low/seg1", "low/seg2", "low/seg4", "low/seg5"]                                 # the key frames
    for name, seen in (("low", 120), ("mid", None), ("high", 120)):
        play = subprocess.run(["ffmpeg", "-v", "warning", "-i", str(site / name / "index.m3u8"), "-f", "null", "-"],
                              capture_output=True, text=True)
        if seen:
            assert play.returncode == 0 and not play.stderr, (name, play.stderr[:300])
            assert frames(site / name / "index.m3u8") == seen, name
        else:
            assert "Failed to open segment 4 " in play.stderr, play.stderr[:300]
    assert frames(site / "low/seg2.ts") == 0 and frames(site / "low/seg1.ts") == 10
    return measured


def step_one(folder, python):
    """Step 1 of the project, run from the project folder as the reader runs it, on a port of its own."""
    server = subprocess.Popen([python, "-u", "-m", "http.server", "0", "--bind", "127.0.0.1"], cwd=folder, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        port = re.search(r"port (\d+)", server.stdout.readline())
        assert port, f"{python}: the server did not start in the project folder"
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"http://127.0.0.1:{port.group(1)}/master.m3u8", timeout=5) as reply:
            assert reply.read().startswith(b"#EXTM3U")
        with opener.open(f"http://127.0.0.1:{port.group(1)}/low/seg0.ts", timeout=5) as reply:       # step 2
            print(f"  step 1 from the project folder: {Path(python).name}, .ts served as {reply.headers['Content-Type']}")
    finally:
        server.terminate()
        server.wait()
        server.stdout.close()


def project():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("  NOT RUN: ffmpeg is not installed")
        return
    version = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.split()[2]
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        (temp / "make.py").write_text(MAKE, encoding="utf-8")
        for name in ("a", "b"):
            subprocess.run([sys.executable, "-I", str(temp / "make.py"), str(temp / name)], check=True)
        files = sorted(p.relative_to(temp / "a") for p in (temp / "a").rglob("*") if p.is_file())
        assert files == sorted(p.relative_to(temp / "b") for p in (temp / "b").rglob("*") if p.is_file())
        assert all((temp / "a" / f).read_bytes() == (temp / "b" / f).read_bytes() for f in files)

        site = temp / "stream"                                  # the one folder inside the zip
        shutil.copytree(temp / "a", site)
        (site / "check_stream.py").write_text("import urllib.request\n" + STARTER, encoding="utf-8")
        (site / "live.py").write_text(LIVE.lstrip(), encoding="utf-8")
        for script in ("make.py", "check_stream.py", "live.py"):
            assert Path(script).stem not in sys.stdlib_module_names, script
        packed = io.BytesIO()
        with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for f in sorted(p for p in site.rglob("*") if p.is_file()):
                archive.write(f, str(f.relative_to(temp)))
        kilobytes, text = len(packed.getvalue()) / 1000, len(packed.getvalue()) * 4 / 3000
        print(f"  zip {kilobytes:.1f} KB, base64 {text:.0f} thousand characters")
        assert 80 < kilobytes < 90 and 108 < text < 118

        space = {}
        exec(STARTER, space)
        measured = only_three_faults(site, space["first_video"])
        for python in filter(None, (sys.executable, shutil.which("python3.14"))):
            step_one(site, python)

        high, mid = measured["high"], measured["mid"]
        print(f"  high declares {high[0][0]} and peaks at {high[1]}; mid average {mid[2]} measured, {mid[0][1]} declared")
        if version.startswith("6.1.1"):
            says(f"declared {high[0][0]:,} bit/s; segment 3 is {max(high[3]):,} bytes in 2 s = {high[1]:,}",
                 f"average of {mid[2]:,} bit/s against {mid[0][1]:,} declared")

        # live.py: the playlist function, then the server on a port of its own
        live = {"__name__": "live"}
        exec(LIVE, live)
        at = lambda t: int(re.search(r"MEDIA-SEQUENCE:(\d+)", live["playlist"](t)).group(1))
        assert [at(6), at(8), at(14)] == [0, 1, 4]
        assert "#EXT-X-DISCONTINUITY\n" in live["playlist"](14) and "#EXT-X-ENDLIST" not in live["playlist"](14)
        wider = {"__name__": "live"}                                              # the stretch step
        assert LIVE.count("PIECES, SECONDS, WINDOW = 6, 2, 3") == 1
        exec(LIVE.replace("= 6, 2, 3", "= 6, 2, 5"), wider)
        assert wider["playlist"](10).count("#EXTINF") == 5 and "MEDIA-SEQUENCE:0" in wider["playlist"](10)
        handler = functools.partial(live["Live"], directory=str(site))
        handler.func.log_message = lambda *a: None
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_address[1]}"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with opener.open(base + "/live.m3u8", timeout=5) as reply:
                    assert reply.headers["Content-Type"] == "application/vnd.apple.mpegurl"
                    assert reply.read().startswith(b"#EXTM3U")
                request = urllib.request.Request(base + "/high/seg0.ts", headers={"Range": "bytes=0-99"})
                with opener.open(request, timeout=5) as reply:                 # http.server ignores ranges
                    assert reply.status == 200 and len(reply.read()) == (site / "high/seg0.ts").stat().st_size
            finally:
                server.shutdown()
                thread.join()

        # the MPD of the `dash` picture is what ffmpeg writes
        dash = temp / "dash"
        dash.mkdir()
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=25", "-t", "4", "-vf", "format=yuv420p",
                        "-c:v", "libx264", "-g", "50", "-f", "dash", "-seg_duration", "2", str(dash / "manifest.mpd")], check=True)
        manifest = (dash / "manifest.mpd").read_text()
        for words in re.findall(r'[\w]+="[^"]*"', PICTURES["dash"]):
            if version.startswith("6.1.1") or not words.startswith("codecs"):
                assert words in manifest, words


# ------------------------------------------------------------------------------------------------ the book

def book():
    """What the brief links to or changes is there, worded as it says, or already changed as it asks."""
    def read(path):
        return (ROOT / path).read_text(encoding="utf-8")

    for path, old, new in (
            ("chapters/ch_net_02_webproto.py", "Next: [Packet Capture with tcpdump](#capture), to see all of this on your own wire.", "#streaming"),
            ("chapters/ch_net_02_webproto.py", "WebRTC, a browser protocol for live sound and pictures that goes directly between the devices", "#streaming/webrtc"),
            ("data/base/capture.json", "[HTTP/2, QUIC and HTTP/3](#webproto) ended with the protocols themselves.", "#streaming"),
            ("docs/media/research/video.md", "called streaming, has problems of its own", "#streaming"),
            ("chapters/ch_net_03_routing.py", "sends each viewer a copy of their own.", "#streaming/scale"),
            ("chapters/ch_srv_05_reliability.py", "in hundreds of cities.", "#streaming/scale"),
            ("data/base/net-reach.json", "with `awk` in a few lines.", "#streaming/jitter-buffer"),
            ("chapters/ch_found_formats.py", "so a browser can play while downloading.", "#streaming/play-early"),
            ("data/part_openers.json", "resolve names, capture packets and read them", "follow a video stream"),
            ("data/placements.json", '"webproto"', '"streaming"'),
            ("src/ws-0-paths.js", "'webproto', 'capture'", "'streaming'"),
            ("chapters/ch_http_explore.py", "`.m3u8` is saved as the playlist, not stitched", "#streaming/segments")):
        text = read(path)
        assert old in text or new in text, (path, old)

    headings = {"formats": ["everyday"], "webproto": ["hol", "websocket", "quic"], "routing": ["one-sender-many-listeners"],
                "reliability": ["cache"], "vpn": ["handshakes", "leaks"], "sdr-decode": ["fm"],
                "http": ["caching-and-conditional-requests"], "ports": ["udp"], "networks": ["performance", "nat"],
                "net-reach": ["metrics", "nq"], "tcp": ["congestion"], "codes": ["repair"], "py-net": ["clients"]}
    titles = {"8216": "HTTP Live Streaming", "3550": "RTP: A Transport Protocol for Real-Time Applications"}
    catalogue = json.loads(read("data/rfcs.json"))["rfcs"]
    for number, title in titles.items():
        assert catalogue.get(number, {}).get("title", title) == title
        says(f'"{number}": {{"title": "{title}"}}')
    cited = set(re.findall(r"RFC (\d+)", " ".join(words for _, _, words in sections()) + " ".join(RUNS.values())))
    assert cited == set(titles), cited

    chapters = load(ROOT / "tools/restructure.py", "restructure").load()["chapters"]     # built from the sources
    everything = json.dumps(chapters)
    for chapter in chapters:
        have = {b.get("id") for b in chapter["blocks"] if b["t"].startswith("h")}
        for anchor in headings.pop(chapter["id"], []):
            assert anchor in have, f"{chapter['id']}#{anchor}"
    assert not headings, headings
    for brief, anchors in (("video.md", ["key-frames", "codecs", "bit-rate"]), ("sound.md", ["pcm"])):
        text = read("docs/media/research/" + brief)
        for anchor in anchors:
            assert f"### `{anchor}`" in text, anchor
    if not any(c["id"] == "streaming" for c in chapters):
        for ident in ("lab-streaming-", "streaming-ex-", "streaming-check", "streaming-project", "strbuffer", "strabr",
                      "strlive", "strjitter"):
            assert ident not in everything, ident

    for ident in ("lab-streaming-buffer", "lab-streaming-abr", "lab-streaming-live", "lab-streaming-jitter",
                  "streaming-ex-playlist", "streaming-ex-choose", "streaming-ex-rtp", "streaming-ex-delay",
                  "streaming-ex-cache", "streaming-ex-fan", "streaming-ex-call", "streaming-check", "streaming-project"):
        says(ident)
    assert re.findall(r"(?m)^## (\d+)\.", BRIEF) == [str(i) for i in range(1, 11)]
    used = {int(n) for group in re.findall(r"SOURCE ([\d, ]+)", BRIEF) for n in re.findall(r"\d+", group)}
    listed = [int(n) for n in re.findall(r"(?m)^(\d+)\. .*https://", BRIEF.split("## 10. Sources")[1])]
    assert listed == list(range(1, len(listed) + 1)) and used == set(listed), (used ^ set(listed))
    for host in ("openstax.org/", "ss64.com/", "ccrma.stanford.edu/"):
        assert host not in BRIEF, host
    assert "[UNVERIFIED]" not in BRIEF


def word_limit():
    words = len(BRIEF.split())
    print("  words in the brief:", words)
    assert words <= 6000, words


def main():
    if "--table" in sys.argv:
        print("\n".join(timetable()[0]))
        return
    for check in (study_time, run_blocks, arithmetic, labs, exercises, project, book, word_limit):
        check()
        print("ok", check.__name__)


if __name__ == "__main__":
    main()
