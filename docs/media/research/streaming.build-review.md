FIX

Chapter `streaming` at 14432d0 (`media/wave-b`), compared with the approved brief. Built and tested in a copy, port 8962, since stopped.
Seven things to fix, thirteen small ones, five sentences. Nothing is unsafe, and nothing was found that goes beyond the brief in recording or DRM.

Each old text below stands exactly once in its file at 14432d0. All changes of all three lists were applied together, in the order given, in a copy:
the chapter builds, `test/streaming.py` (new version), `links`, `sources`, `blocks streaming`, `artviz`, `ui_style --check` and `lint_ascii` have
0 problems, and the formula gives **120** minutes (115 as it stands; the brief says 120).

## To fix (7)

### 1. The opening picture fails the contrast test
`test/artviz.py` cannot see the picture until the lead adds its caption, so the builder could not have met this. With the caption: "dark: streaming: hard to read, 4.2 to 1"
for each of the numbers 1 to 4 (4.5 is needed). After the change: 183 pictures, 0 problems.

`src/ws-9-art-streaming.js`, old:
````js
A.text(x + 21, 84, i + 1, 'tx mid')
````
new:
````js
A.text(x + 21, 84, i + 1, 'tb mid')
````

### 2. The checks of all three Python exercises accept wrong answers, and each also stops a right one
Tried in the browser; "All checks passed" for each of these four:

| Exercise | Wrong solution that passes | Why |
| --- | --- | --- |
| `streaming-ex-playlist` | the target is always 6 | every test has target 6. The brief's checks had one with 4 |
| `streaming-ex-choose` | the share is always 0.8 | no test where another share changes the answer |
| `streaming-ex-rtp` | `lost` counts up to the last number received, not the highest | no list ends out of order after a gap |
| `streaming-ex-rtp` | `lost` measures each number from the first one | right only for the first 32,768 packets, eleven minutes of a call |

Correct solutions that stop with an error: `max(durations)` (a playlist without segments), `previous = transits[0]` (an empty list), and
`bandwidth / throughput <= share` (a throughput of 0). The tasks do not mention any of the three.
The task of `summary` also never says when `fits` is true, and a failing check says only "The check did not pass." The other chapters say what was expected.
After the change my 37 wrong variants are all rejected, and the given solutions and 8 other correct ways pass.

`chapters/ch_streaming.py`, old:
````python
'Write `summary(text)` to return (segments, seconds, fits, live). The file’s target duration is in seconds. For fits, round each segment duration to whole seconds, with halves rounded up, before comparing it with the target. A title can follow the duration and comma. Consider a playlist live if it has no `#EXT-X-ENDLIST`.'
````
new:
````python
'Write `summary(text)` to return `(segments, seconds, fits, live)`: how many segments the playlist lists, their total duration, whether every segment fits the target, and whether the playlist is live. A segment fits when its duration, rounded to whole seconds with halves rounded up, is at most the `#EXT-X-TARGETDURATION`. A title can follow the duration and comma. A playlist is live if it has no `#EXT-X-ENDLIST`.'
````

`chapters/ch_streaming.py`, old:
````python
       def test(text, expected):
           count, seconds, fits, live = summary(text)
           assert (count, round(seconds, 3), fits, live) == expected
````
new:
````python
       def test(text, expected, about):
           count, seconds, fits, live = summary(text)
           got = (count, round(seconds, 3), fits, live)
           assert got == expected, f"{about}: {got} instead of {expected}"
````

`chapters/ch_streaming.py`, old:
````python
       test(p + "#EXTINF:6.0,\na\n#EXTINF:6.4,\nb\n#EXTINF:3.0,\nc\n" + end, (3, 15.4, True, False))
       test(p + "#EXTINF:6.0,\na\n#EXTINF:6.6,\nb\n", (2, 12.6, False, True))
       test(p + "#EXTINF:6.5,\na\n#EXTINF:6.0,Title one\nb\n" + end, (2, 12.5, False, False))
       test(p + "#EXT-X-PLAYLIST-TYPE:EVENT\n#EXTINF:6.0,Title one\nb\n" + end, (1, 6.0, True, False))
       test(p + end, (0, 0, True, False))
````
new:
````python
       test(p + "#EXTINF:6.0,\na\n#EXTINF:6.4,\nb\n#EXTINF:3.0,\nc\n" + end, (3, 15.4, True, False), "a finished playlist")
       test(p + "#EXTINF:6.0,\na\n#EXTINF:6.6,\nb\n", (2, 12.6, False, True), "live, and 6.6 rounds to 7")
       test(p + "#EXTINF:6.5,\na\n#EXTINF:6.0,Title one\nb\n" + end, (2, 12.5, False, False), "6.5 rounds up")
       test(p + "#EXT-X-PLAYLIST-TYPE:EVENT\n#EXTINF:6.0,Title one\nb\n" + end, (1, 6.0, True, False), "only the end line decides")
       test(p.replace("6", "4") + "#EXTINF:4.0,\na\n#EXTINF:5.0,\nb\n" + end, (2, 9.0, False, False), "the target is 4 here")
````

`chapters/ch_streaming.py`, old:
````python
       assert choose(ladder, 5_000_000, 0.8) == "mid"
       assert choose(ladder, 4_000_000, .75) == "mid"
       assert choose(ladder, 20_000_000, .8) == "high"
       assert choose(ladder, 500_000, .8) == "low"
       assert choose(ladder, 7_000_000, .8) == "mid"
       assert choose([(4, "only")], 0, .8) == "only"
````
new:
````python
       assert choose(ladder, 5_000_000, 0.8) == "mid", "the budget is 4 Mbit/s"
       assert choose(ladder, 4_000_000, .75) == "mid", "an exact fit counts"
       assert choose(ladder, 20_000_000, .8) == "high", "everything fits"
       assert choose(ladder, 500_000, .8) == "low", "nothing fits, so the lowest"
       assert choose(ladder, 7_000_000, .8) == "mid", "the budget is 5.6 Mbit/s, not 7"
       assert choose(ladder, 5_000_000, .5) == "low", "the share is 50% here, not 80%"
       assert choose([(4, "only")], 1, .8) == "only", "a list with one rendition"
````

`chapters/ch_streaming.py`, old:
````python
Treat the list as non-empty, with no gap above 1,000.
````
new:
````python
A long call wraps more than once. Neither list is empty, and no gap is above 1,000.
````

`chapters/ch_streaming.py`, old:
````python
           ([101,100,103], 1), ([65535], 0), ([0,3,65535,2], 1),
       ):
           assert lost(numbers) == wanted
````
new:
````python
           ([101,100,103], 1), ([65535], 0), ([0,3,65535,2], 1),
           ([1,5,3], 2), ([n * 500 % 65536 for n in range(200)], 199 * 499),
       ):
           assert lost(numbers) == wanted, f"lost({numbers[:6]}) gives {lost(numbers)} instead of {wanted}"
````

`chapters/ch_streaming.py`, old:
````python
           ([56,40], 1), ([12], 0), ([], 0),
       ):
           assert abs(jitter(transits) - wanted) < 1e-9
````
new:
````python
           ([56,40], 1), ([12], 0),
       ):
           assert abs(jitter(transits) - wanted) < 1e-9, f"jitter({transits}) gives {jitter(transits)} instead of {wanted}"
````

### 3. `live.py` ends in a traceback, and serves whatever folder it is started from
It says "Ctrl+C to stop"; Ctrl+C prints a Python traceback (`python3 -m http.server` does not). `directory="."` means that `python3 stream/live.py`, started in the
home folder, offers the home folder, although only to the same computer. Both come from the brief's own draft. After the change: "stopped", exit code 0, and the right files from any folder.

`labs/streaming/live.py`, old:
````python
import http.server
import time
````
new:
````python
import http.server
import time
from pathlib import Path
````

`labs/streaming/live.py`, old:
````python
    http.server.ThreadingHTTPServer(("127.0.0.1", 8001), functools.partial(Live, directory=".")).serve_forever()
````
new:
````python
    here = str(Path(__file__).resolve().parent)     # serve this folder only, wherever you start it from
    with http.server.ThreadingHTTPServer(("127.0.0.1", 8001), functools.partial(Live, directory=here)) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nstopped")
````

The same file lies in `stream.zip`, so replace it there too. This keeps every other entry, the dates and the rights; run it at the top of the checkout:
````python
import zipfile
p = 'labs/streaming/stream.zip'
with zipfile.ZipFile(p) as z:
    items = [(i, z.read(i)) for i in z.infolist()]
with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for i, data in items:
        if i.filename == 'stream/live.py':
            data = open('labs/streaming/live.py', 'rb').read()
        z.writestr(i, data, zipfile.ZIP_DEFLATED, 9)
````
Result: 85,966 bytes, SHA-256 `3d15dfb40c697c6cad63960588ce33504dd54bfa9653f39c4173149e46c8cb47`.

### 4. `lab-streaming-buffer` contradicts itself by one second
With the first setting it says "Playback starts after 2 s" and "Seconds stopped: 1"; with film 2 and link 4 "after 1 s" and "0". The model starts playing *within* that second.
The `run` block just above counts it as the second figure does ("2 s without a picture"). The numbers are right, the words are not.

`src/ws-streaming.js`, old:
````js
        : 'Playback starts after ' + result.began + ' s.';
      const stopped = 'Stalls: ' + result.stalls + '. Seconds stopped: ' + result.stopped + '.';
````
new:
````js
        : 'Playback starts in second ' + result.began + '.';
      const stopped = 'Stalls: ' + result.stalls + '. Seconds without a picture: ' + result.stopped + '.';
````

(`test/streaming.py` looks for the old words; its new text is in small point 13.)

### 5. `webrtc`: who can listen to a meeting is no longer said
The brief: the server "must be able to open the encryption to do so, so the meeting's operator is inside the circle of trust". The chapter has "terminate the transport encryption at the server",
which a beginner cannot turn into that meaning. RFC 7667 says the server needs "to be able to decrypt the media".

`chapters/ch_streaming.py`, old:
````python
Its standard WebRTC connections terminate the transport encryption at the server. An application that needs end-to-end media encryption can add an extra layer such as SFrame.
````
new:
````python
To do so, the server has to open the encryption. So whoever runs the meeting could see and hear it, unless the application adds a second layer of encryption, such as SFrame.
````

### 6. All eleven analogies of the brief are missing
Every section draft from `play-early` to `webrtc` has one, approved with the brief, and `sound`, `images`, `screens` and `circuits` kept theirs. For a beginner they are part of the explanation,
and their absence is what takes the chapter from 120 to 115 minutes. The last pair sets the time (or run `tools/study_times.py --write`).

`chapters/ch_streaming.py`, old:
````python
but cannot save a link that stays too slow.
````
new:
````python
but cannot save a link that stays too slow. Think of a water tank with the tap on: you can draw steadily as long as the tank is not empty.
````

`chapters/ch_streaming.py`, old:
````python
predicted from frames the player never received.
````
new:
````python
predicted from frames the player never received. It is like a serial in weekly parts with a contents page: you can begin at any part that does not open in mid-sentence.
````

`chapters/ch_streaming.py`, old:
````python
so that the next segment of one can follow the last segment of another.
````
new:
````python
so that the next segment of one can follow the last segment of another. Think of the same atlas in pocket, desk and wall sizes, page for page.
````

`chapters/ch_streaming.py`, old:
````python
Each choice is a bet about the next few seconds.
````
new:
````python
Each choice is a bet about the next few seconds. The player is like a driver who chooses a speed from the road just covered: the next bend is unknown.
````

`chapters/ch_streaming.py`, old:
````python
is the ISO standard for this kind of delivery.
````
new:
````python
is the ISO standard for this kind of delivery. HLS and DASH are like two timetables, laid out differently, for the same trains.
````

`chapters/ch_streaming.py`, old:
````python
DASH has low-latency tools of its own.
````
new:
````python
DASH has low-latency tools of its own. Whole segments are a bakery that sells whole batches only. Parts hand out each loaf as it is ready.
````

`chapters/ch_streaming.py`, old:
````python
and one more receiver costs it nothing.
````
new:
````python
and one more receiver costs it nothing. Unicast posts every reader a photocopy. A transmitter pins up one notice where all can see it.
````

`chapters/ch_streaming.py`, old:
````python
and nothing need come back.
````
new:
````python
and nothing need come back. It is like a town crier: everyone in earshot hears it at once, and nobody can ask for a sentence again.
````

`chapters/ch_streaming.py`, old:
````python
P('**RTCP** is the companion protocol.
````
new:
````python
P('RTP packets are like numbered, time-stamped postcards: a lost one leaves a gap you can see. **RTCP** is the companion protocol.
````

`chapters/ch_streaming.py`, old:
````python
Good receivers change the depth as the network changes.
````
new:
````python
Good receivers change the depth as the network changes. It is like a dinner for guests told to arrive by eight: serve later and fewer miss it, and everyone waits.
````

`chapters/ch_streaming.py`, old:
````python
The IETF defines the protocols that carry the data.
````
new:
````python
The IETF defines the protocols that carry the data. RTP is the parcel. WebRTC is the courier firm that finds the door, seals the box and agrees what may be sent.
````

`chapters/ch_streaming.py`, old:
````python
'webproto', 115,
````
new:
````python
'webproto', 120,
````

### 7. `test/streaming.py` passes with broken labs
I broke two labs in a second copy: the dip starting at second 5 with 1.5 Mbit/s, and a wrong sum in the live lab. The test still said "passed": it compares the buffer lab in one of 54 settings,
without the dip, and the live lab in one of 6, where the two formulas agree. The new text (small point 13) compares all settings, and it fails on the broken live lab.
It is listed there because it needs the new words of point 4: **apply point 4 and small point 13 together.**

## Smaller things (not blocking)

1. **`live`, text picture:** the last two rows of the right-hand column stand one place too far left.

`chapters/ch_streaming.py`, old:
````python
    seg42.ts               seg43.ts
    seg43.ts               seg44.ts · new
````
new:
````python
    seg42.ts                seg43.ts
    seg43.ts                seg44.ts · new
````

2. **The second HLS edition.** Codex is right: draft 22 (1 May 2026), no RFC number. The datatracker says "In Final Review" since 21 December, the RFC Editor's queue and index (read today) agree. The chapter's wording is true and dated, but "unnumbered Internet-Draft" is odd for a draft with the number 22, and "second-edition HLS draft" in `scale` will go stale. The link leads on to the RFC once it exists.

`chapters/ch_streaming.py`, old:
````python
The [second edition](https://datatracker.ietf.org/doc/draft-pantos-hls-rfc8216bis/) was still an unnumbered Internet-Draft when checked on 28 December 2026.
````
new:
````python
A [second edition](https://datatracker.ietf.org/doc/draft-pantos-hls-rfc8216bis/) is to replace it. On 28 December 2026 it was in its final review and had no RFC number yet.
````

`chapters/ch_streaming.py`, old:
````python
The second-edition HLS draft suggests
````
new:
````python
The second edition of HLS suggests
````

3. **`lab-streaming-buffer`, first setting:** the text invites the reader to watch the dip, but it starts with the dip off and a flat line. Start with one stall. Nothing explains the level line or the shaded band.

`src/ws-streaming.js`, old:
````js
    draw();
    question(p, 'A 5 Mbit/s film
````
new:
````js
    film.value = 3;
    link.value = 4;
    threshold.value = 5;
    dip.value = 'on';
    draw();
    question(p, 'A 5 Mbit/s film
````

`chapters/ch_streaming.py`, old:
````python
Watch the store of seconds through a ten-second dip."
````
new:
````python
Watch the store of seconds through a ten-second dip. The level line is the store needed to start, and the shaded band is the dip."
````

4. **`lab-streaming-live`:** the brief wants a labelled bar. The four names stand in a row, without saying which colour is which, and the upper bar has only three parts.

`src/ws-streaming.js`, old:
````js
      kit.label('Encoding · age · held back · network', left, 158);
````
new:
````js
      ['Encoding', 'Age', 'Held back', 'Network'].forEach((name, i) => {
        const x = left + [0, 0.25, 0.45, 0.75][i] * (kit.width - 2 * left);
        kit.box(x, 152, 10, 10, ink[i], 0.8);
        kit.label(name, x + 15, 158);
      });
````

5. **`lab-streaming-abr`, wide screen:** the numbers 1 to 6 stand beside their bars, not under them. "Get" and "Store" are hard to read as column heads.

`src/ws-streaming.js`, old:
````js
kit.label('' + (i + 1), x + stride / 2, bottom + 14, 'center');
````
new:
````js
kit.label('' + (i + 1), x + 4 + bar, bottom + 14, 'center');
````

`src/ws-streaming.js`, old:
````js
table(['Piece', 'Rate (Mbit/s)', 'Get (s)', 'Store (s)', 'Stall (s)'],
````
new:
````js
table(['Piece', 'Rate (Mbit/s)', 'Fetch (s)', 'Stored (s)', 'Stall (s)'],
````

6. **All four labs:** a question of two lines lies across the frame of its own box.

`src/streaming.add.css`, old:
````css
.streaming-question legend { padding-inline: 4px; }
````
new:
````css
.streaming-question legend { float: left; padding: 0; }
````

7. **`real`:** the brief's sentence on protected streams is gone.

`chapters/ch_streaming.py`, old:
````python
Use the supplied synthetic HLS files for this check.
````
new:
````python
Use your own files or the supplied ones: recording or copying protected streams is not part of this book.
````

8. **Project, answers:** the column "What the player notices" does not say it for the first fault, and the brief asks what a viewer would notice.

`chapters/ch_streaming.py`, old:
````python
'What the player notices'
````
new:
````python
'What a viewer notices'
````

`chapters/ch_streaming.py`, old:
````python
'The dangerous segment needs much more throughput than the playlist promises'
````
new:
````python
'On a link that just carries the declared rate, the picture stops at segment 3'
````

`chapters/ch_streaming.py`, old:
````python
Playback can stop when it reaches the missing piece
````
new:
````python
Playback can stop when it reaches the missing segment
````

9. **Project, `make.py`:** it works, and two runs here gave identical files. But with the same FFmpeg 6.1.1 and x264 as in the supplied files, `mid` comes out different (peak 71,440 instead of 72,192; average 28,827 instead of 29,328). `low` and `high` are byte for byte the same. The figures of the brief are therefore not wrong, and neither are the chapter's, which fit the zip.

`chapters/ch_streaming.py`, old:
````python
The recipe uses FFmpeg and libx264 to regenerate the synthetic media in a new folder.
````
new:
````python
The recipe makes such media in a new folder with FFmpeg and libx264. On another computer the sizes can differ a little, so the table is about the supplied files.
````

10. **Project, first picture:** neither the random-access bit nor `#EXT-X-INDEPENDENT-SEGMENTS` is explained anywhere, and fault three cannot be understood without them.

`chapters/ch_streaming.py`, old:
````python
Test the random-access bit with `flags & 0x40`. Compare the results against `#EXT-X-INDEPENDENT-SEGMENTS`.
````
new:
````python
Test the random-access bit with `flags & 0x40`: it says that a decoder can start here. The playlist line `#EXT-X-INDEPENDENT-SEGMENTS` promises that for every segment. Compare the two.
````

11. **Words.** "Chunks" for segments; "directory" and "filename" against `STYLE.md`; "loopback" unexplained; and "stream", which the brief lists as a clashing word, has no warning although `webproto` stands just before.

`chapters/ch_streaming.py`, old:
````python
Blaming the network for delay before counting the chunks and hold-back.
````
new:
````python
Blaming the network for a delay before counting the segments held back.
````

`chapters/ch_streaming.py`, old:
````python
Unzip, then serve only the project directory on loopback.
````
new:
````python
Unzip it, then serve only this folder, and only to your own computer: `127.0.0.1` is the address of the machine itself.
````

`chapters/ch_streaming.py`, old:
````python
Resolve each filename relative to the playlist that names it.
````
new:
````python
Read each file name relative to the playlist that names it.
````

`chapters/ch_streaming.py`, old:
````python
plays the start while the rest is still coming.
````
new:
````python
plays the start while the rest is still coming. (In [HTTP/2](#webproto) a stream is something else: one of several conversations on a connection.)
````

12. **Sources and NOT RUN.** The 188-byte packet has no named source. "The Mac command is NOT RUN" stands beside one command, but none of the project's commands was run on a Mac.

`chapters/ch_streaming.py`, old:
````python
describes that use of DASH.
````
new:
````python
describes that use of DASH. The packets of 188 bytes are described in [ETSI TR 101 290](https://www.etsi.org/deliver/etsi_tr/101200_101299/101290/01.04.01_60/tr_101290v010401p.pdf).
````

`chapters/ch_streaming.py`, old:
````python
The Mac command is **NOT RUN**.
````
new:
````python
On a Mac, all commands of this project are **NOT RUN**.
````

13. **`test/streaming.py`:** see "To fix" 7. It also gets the four wrong solutions of "To fix" 2.

`test/streaming.py`, old:
````python
    buffer = lab(page, 'buffer')
    for label, options in (
        ('Film rate', (3, 6, 2)), ('Link rate', (4, 8, 2)),
        ('Play after storing', (5, 10, 2)), ('Ten-second dip', ('on', 'off')),
    ):
        for choice in options:
            select(buffer, label, choice)
    begun, stalls, stopped, _ = spec['buffer_lab'](2, 2, 2, False)
    expect(evidence(buffer)).to_contain_text(f'Playback starts after {begun + 1} s')
    expect(evidence(buffer)).to_contain_text(f'Stalls: {stalls}. Seconds stopped: {stopped}.')
````
new:
````python
    buffer = lab(page, 'buffer')
    labels = ('Film rate', 'Link rate', 'Play after storing', 'Ten-second dip')
    for setting in product((2, 3, 6), (2, 4, 8), (2, 5, 10), ('on', 'off')):
        for label, option in zip(labels, setting):
            buffer.get_by_label(label, exact=True).select_option(str(option))
        begun, stalls, stopped, trace = spec['buffer_lab'](*setting[:3], setting[3] == 'on')
        shown = evidence(buffer).inner_text()
        assert f'Playback starts in second {begun + 1}.' in shown, (setting, shown)
        assert f'Stalls: {stalls}. Seconds without a picture: {stopped}.' in shown, (setting, shown)
        rows = evidence(buffer).get_by_role('row').all_inner_texts()[1:]
        assert [abs(float(row.split()[1]) - trace[10 * i + 9]) < 0.011 for i, row in enumerate(rows)] == [True] * 6, (setting, rows)
````

`test/streaming.py`, old:
````python
    for segment in (4, 6, 2):
        select(live, 'Segment length', segment)
    select(live, 'Partial segments', 'on')
    low, high, fetches, keyframes = spec['live_lab'](2, True)
    for phrase in (f'{low} to {high} s', f'{fetches:g} fetches', f'at least {keyframes:g} key frames'):
        expect(evidence(live)).to_contain_text(phrase)
    select(live, 'Partial segments', 'off')
````
new:
````python
    for segment in (4, 6, 2):
        select(live, 'Segment length', segment)
        for parts in ('on', 'off'):
            select(live, 'Partial segments', parts)
            low, high, fetches, keyframes = spec['live_lab'](segment, parts == 'on')
            for phrase in (f'{low} to {high} s behind', f'{fetches:g} fetches', f'at least {keyframes:g} key frames'):
                expect(evidence(live)).to_contain_text(phrase)
````

`test/streaming.py`, old:
````python
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
````
new:
````python
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from itertools import product
````

`test/streaming.py`, old:
````python
def lab(page, name):
````
new:
````python
# wrong answers of the build review, besides those of the brief: each replaces a function of the solution
WRONG = {
    'summary': ("""def summary(text):
    seconds = [float(x[8:].split(",")[0]) for x in text.splitlines() if x.startswith("#EXTINF:")]
    return len(seconds), sum(seconds), all(int(d + 0.5) <= 6 for d in seconds), "#EXT-X-ENDLIST" not in text
""",),
    'choose': ("""def choose(variants, throughput, share):
    fitting = [v for v in variants if v[0] <= 0.8 * throughput]
    return (max(fitting) if fitting else min(variants))[1]
""",),
    'lost': ("""def lost(n):
    at = {(x - n[0] + 32768) % 65536 - 32768 for x in n}
    return max(at) + 1 - sum(1 for a in at if a >= 0)
""", """def lost(n):
    at, last = {0}, 0
    for a, b in zip(n, n[1:]):
        last += (b - a + 32768) % 65536 - 32768
        at.add(last)
    return last + 1 - sum(1 for a in at if 0 <= a <= last)
"""),
}


def lab(page, name):
````

`test/streaming.py`, old:
````python
            for variant in variants:
````
new:
````python
            for variant in (*variants, *WRONG.get(name, ())):
````

Left alone: 390 px. The opening picture and wide text pictures scroll inside their frames, as in every chapter; the page does not.

## Language: the worst five

1. "Records the first sample time" can be read in two ways.

`chapters/ch_streaming.py`, old:
````python
'A **timestamp** records the first sample time. The clock uses 8,000 ticks a second for [telephone sound](#sound/pcm) and 90,000 for video.'
````
new:
````python
'A **timestamp** says when its first sample was taken. It counts the ticks of a media clock: 8,000 a second for [telephone sound](#sound/pcm), 90,000 for video.'
````

2. "Cost ... less in hand" and "splits the difference" are hard for a learner.

`chapters/ch_streaming.py`, old:
````python
Shorter segments help, and cost more requests, more key frames and less in hand. **Low-Latency HLS** splits the difference.
````
new:
````python
Shorter segments help. But they need more requests and more key frames, and the player has less in hand. **Low-Latency HLS** is a way between the two.
````

3. "Sees the sharpness pump."

`chapters/ch_streaming.py`, old:
````python
Switching at every small change is a fault too: the viewer sees the sharpness pump.
````
new:
````python
Switching at every small change is a fault too: the viewer sees the picture turn sharp and soft again and again.
````

4. Three conditions before the sum, and "target duration" is explained only later.

`chapters/ch_streaming.py`, old:
````python
For a single rendition with equal segments of the target duration, divide the largest segment’s size in bits by its duration.
````
new:
````python
If all segments are equally long, take the largest one and divide its size in bits by its duration.
````

5. "Suffer from far less": less of what?

`chapters/ch_streaming.py`, old:
````python
and warns that many calls and meetings suffer from far less.
````
new:
````python
and warns that a much shorter delay can already disturb a call or a meeting.
````

No American spelling found.

## For the lead

**Section 8 of the brief:** each old string occurs exactly once in this checkout, except these:
- **Item 4** is done: `chapters/ch_video.py` already says "called [streaming](#streaming), has problems of its own". So `video` cannot be merged without `streaming`.
- **Item 12** is done.
- Items 9 to 11 were read, and only 9 was applied in my copy (with item 1 of `video.md`). Items 1 to 3, 5 to 8 and 13 were not applied, only their old texts counted.

**Not in section 8, needed with this merge** (the figures count `video` and `streaming` together):
- `docs/restructure/BLUEPRINT.md`: row `net`, 17 to 18 chapters, `streaming` after `webproto`; row `algo`, 6 to 7, `video` after `images`. The hours too.
- `test/navviz.py`: `ITEMS` 1598 to 1630. With 120 minutes for `streaming` the book has 22,710 minutes, exactly 378.5 hours. The page then says 379 and the test, which rounds halves to the even number, expects 378. Line 207: `hours = round(sum(c.get('time') or 0 for c in CHAPTERS) / 60)` becomes `hours = int(sum(c.get('time') or 0 for c in CHAPTERS) / 60 + 0.5)`. It is right whatever `video` ends at. Not tried in the browser.
- `apple/Tests/CodexCoreTests/CodexCoreTests.swift`: 206 to 208.
- `test/uipolish.py`, `test_rfcs`: 37 chapters with an RFC list become 38 (`streaming`; `video` names none).
- `.github/workflows/ci.yml`: add `video streaming` to the list with `circuits images screens`.
- `tools/consistency.py`: six failures, M11 (Welcome map), M15 (README), M16 three times (three wiki pages) and `audit_phase9.py`. All are generated or lead-owned records; none is about the text of this chapter. I did not run the tools that clear them.

**RFCs named in the chapter:** 8216, 3550 and 3551. All three stand in `data/rfcs.json`, with the titles of the RFC Editor's index.
The builder left out the others of the brief because they are not in the file, which is the rule. So the codecs every browser must support, ICE, SFrame and WHIP have no named source.
If you want them, add these and one line at the end of `webrtc`:

| RFC | Title |
| --- | --- |
| 7667 | RTP Topologies |
| 7742 | WebRTC Video Processing and Codec Requirements |
| 7874 | WebRTC Audio Codec and Processing Requirements |
| 8445 | Interactive Connectivity Establishment (ICE): A Protocol for Network Address Translator (NAT) Traversal |
| 8825 | Overview: Real-Time Protocols for Browser-Based Applications |
| 8827 | WebRTC Security Architecture |
| 9605 | Secure Frame (SFrame): Lightweight Authenticated Encryption for Real-Time Media |
| 9725 | WebRTC-HTTP Ingestion Protocol (WHIP) |

## What was checked

| # | Result |
| --- | --- |
| 1 Brief | All sections and IDs, 4 labs, 7 exercises, 10 questions, 8 project steps, 24 terms and the table are there. Missing: the analogies ("To fix" 6), the sentence in small point 7, and two text pictures (`adapt`, `jitter-buffer`), which is right because the lab beside each draws the same. The other pictures are simpler than in the brief, with the same content. The five points of the brief's review are carried out |
| Added, all right | CMAF written out, the G.711 sum step by step, more checks, a solved file, an average that leaves the missing segment out |
| Boxes | None, as in the brief |
| 2 Numbers | All recomputed and right, the project's too: 41,109 against 130,096; 30,832 against 29,328. They differ from the brief because the `mid` files differ (small point 9) |
| Claims | Read again at the source: RFC 8216 (three target durations, peak bit rate), HLS draft 22 (two and three part durations, half a target duration), Apple's authoring rules (key frame at the start, 6 s, 2 s, 145 and 7,800 kbit/s), ITU-T G.114, the BBC figures, RFC 7667, Media over QUIC still a draft. The other sources were not opened again |
| 3 Output | The 4 `run` blocks give the printed output, in Python and in the browser. The Content-Type line comes out the same here. Safari is marked NOT RUN |
| 4 Labs | All 70 settings read: every control changes the evidence, one right choice each, no setting shows an asked answer, nothing moves, nothing is loaded but the page. The text alternative of each canvas agrees with the evidence. Radio buttons and Check work by keyboard |
| 5 Exercises | See "To fix" 2 |
| 6 Project | Done from an empty folder with the downloads, on Linux, Python 3.13: 17 segments answer 200, one 404; `low` starts with a key frame only at 0 and 3; `low/seg2.ts` alone gives no picture, `seg1.ts` ten of twenty. The brief's own check finds the three faults in the zip and no fourth. The starter stops with a clear message; starter and solution share the same `first_video`. No text names a fault before the closed last step |
| `live.py` | Listens on 127.0.0.1 only (a request to the machine's other address fails), refuses `../`, marks the restart. Only the standard library; by reading, nothing that would fail on macOS or Windows |
| `stream.zip` | 86 KB, one folder, 23 plain files, no executable rights, no names or paths of a person inside; x264 leaves its name and settings in the media. `live.py` and `check_stream.py` are the same as in `labs/streaming/`. No file has a standard module's name. `make.py` makes the media, not the zip |
| 7 Safety, IDs | The commit adds files and touches only `video` besides. No ID lost, changed or reused. No practice site, no foreign media |
| 8 One home | CDN, multicast, NAT traversal, bufferbloat: at most two sentences and a link |
| 9 Looks | 1280, 1100 and 390 px, light and dark: no overlap in the text, no sideways scrolling of the page |
| Tests as delivered | `streaming`, `links` (3,006 links), `sources`, `blocks streaming`, `ui_style --check`, `lint_ascii`: 0 problems. `artviz`: 4 problems ("To fix" 1) |

**NOT RUN:** macOS, Windows, Safari, `npm test`, the full suites, `tools/add_v3_updates.py`, `tools/sync_docs.py`.
