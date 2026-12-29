FIX

Chapter `video` at 14432d0 (`media/wave-b`), compared with the approved brief `docs/media/research/video.md` and its review.
Built and tested in a copy, port 8961, with the placements entry of the brief's section 8 applied.
The labs, the figures and the project are right. The checks, some lab wording and some text need work.
All changes below were applied together in the copy and tested (see the end). They are also in `proposed.patch` beside this file
(chapter, lab, `make.py`, test; `git apply` from the root). Leading spaces of the first line of an old text are left out; every old text stands exactly once.

# To fix (9)

**1. `video-ex-search`: the check accepts wrong answers.** The task says: smallest sum, "then the magnitude of the shift". No test has such a tie.
A solution without any tie rule (`min(fits, key=miss)`) passes, and so does one that takes the *largest* move. Tried in the page: accepted. With the new line both fail.

`chapters/ch_video.py`

Old:
```
assert best_shift([0,8,0], [8,1,8], 1, 1, 1) == -1
```
New:
```
assert best_shift([0,8,0], [8,1,8], 1, 1, 1) == -1
       assert best_shift([4,4,4,4], [4,4,4,4], 1, 2, 1) == 0, "all three shifts miss by 0, so take the smallest move"
```

**2. `video-ex-raw`: the check accepts rounding up.** The task says "nearest whole bit". `math.ceil` passes, because the only fraction tested is .72. The new case ends in .48.

`chapters/ch_video.py`

Old:
```
assert bits_per_second(4, 2, 5, "4:2:0", 10) == 600
```
New:
```
assert bits_per_second(4, 2, 5, "4:2:0", 10) == 600
       assert bits_per_second(640, 480, 30000 / 1001, "4:2:0", 8) == 110_481_518, "the nearest whole bit is below this one"
```

**3. `lab-video-sync` says the opposite of what it shows.** (a) With sound 200 ms early, "the clock adds 3 ms to the starting gap" stands under a gap that has shrunk to 197 ms.
(b) The verdict for the worst case reads "at or above the acceptability threshold". A reader whose first language is not English reads "acceptable".

`src/ws-video.js`

Old:
```
' the clock adds ' + number(value - +start.value) + ' ms to the starting gap.',
```
New:
```
' the fast clock has moved the sound ' + number(value - +start.value) + ' ms later than at the start.',
```

`src/ws-video.js`

Old:
```
      const verdict = magnitude >= limit ? 'at or above the acceptability threshold'
        : magnitude >= noticed ? 'at or above the detection threshold' : 'below the detection threshold';
```
New:
```
      const verdict = magnitude >= limit ? 'too much. Viewers no longer accept it'
        : magnitude >= noticed ? 'viewers notice it, but still accept it' : 'viewers do not notice it';
```

`src/ws-video.js`

Old:
```
'ITU-R BT.1359 model: ' + verdict + '.');
```
New:
```
'By the average limits in ITU-R BT.1359: ' + verdict + '.');
```

**4. `lab-video-quality` on a phone draws a dark grid over both thumbnails.** At 390 px a cell is 4.59 px wide, and the overlapping edges show as lines.
The chapter teaches the reader to look for blocks, so the lab must not add its own. Whole-pixel cells remove it. Desktop stays as it is.

`src/ws-video.js`

Old:
```
cell = Math.min(6, (kit.width - 32) / 64, (kit.height - 34) / 24);
```
New:
```
cell = Math.max(1, Math.floor(Math.min(6, (kit.width - 32) / 64, (kit.height - 34) / 24)));
```

`src/ws-video.js`

Old:
```
const left = (kit.width - 64 * cell - 12) / 2 + n * (32 * cell + 12);
```
New:
```
const left = Math.floor((kit.width - 64 * cell - 12) / 2) + n * (32 * cell + 12);
```

`src/ws-video.js`

Old:
```
kit.box(x, y, cell + 0.2, cell + 0.2, '--video-pixel-black');
```
New:
```
kit.box(x, y, cell, cell, '--video-pixel-black');
```

`src/ws-video.js`

Old:
```
kit.box(x, y, cell + 0.2, cell + 0.2, '--video-pixel-white', value / 255);
```
New:
```
kit.box(x, y, cell, cell, '--video-pixel-white', value / 255);
```

**5. `timestamps`: "its" points at the wrong thing.** After the inserted sentence, "691 of its 1,237 bytes" means the clip, which has 1,527. The 1,237 are the first frame.

`chapters/ch_video.py`

Old:
```
The first frame is large and the rest are 29 to 57 bytes. These counts come from reading the sample tables of the book’s own clip. To be fair, 691 of its 1,237 bytes are
```
New:
```
These counts were read from the sample tables of the book’s own clip. The first frame is large and the rest are 29 to 57 bytes. To be fair, 691 of the first frame’s 1,237 bytes are
```

**6. `codecs`: the patent sentence is stronger than the brief.** The brief has "Via LA **says** it licenses" and a closing sentence with date and "not legal advice". Both were dropped.

`chapters/ch_video.py`

Old:
```
Via LA licenses a pool of H.264 patents. The Alliance for Open Media publishes a royalty-free patent licence for AV1, with conditions.'
```
New:
```
Via LA says it licenses a pool of H.264 patents. The Alliance for Open Media publishes a royalty-free patent licence for AV1, with conditions. These are their own statements in December 2026, not legal advice.'
```

**7. `frames`: "field" is used before it is explained.** The brief had "(the next section)". The run block below it prints "fields a second" too.

`chapters/ch_video.py`

Old:
```
A 24-frame film shown in a 60-field system spreads each picture across fields, alternating three and two. This is **3:2 pull-down**.
```
New:
```
Some television systems send 60 half-pictures a second, called fields (the next section explains them). There, the first picture of a 24-frame film fills three fields, the next one two, then three again. This is **3:2 pull-down**.
```

**8. Ten of the brief's eleven analogies are gone**, without a word in the report. The approved chapters kept most of theirs, and they are what a beginner holds on to. Shortened here to one or two sentences each. With them the formula gives 115.9 minutes, still shown as 115.

`chapters/ch_video.py`

Old:
```
At 25 frames a second each one lasts 40 ms.'
```
New:
```
At 25 frames a second each one lasts 40 ms. Think of a flip book: flip slowly and you see drawings, flip fast and you see a runner.'
```

`chapters/ch_video.py`

Old:
```
with two more wires for horizontal and vertical sync.'
```
New:
```
with two more wires for horizontal and vertical sync. Composite is a soup: everything arrives together, and you must strain it apart. Component is the same food on three plates.'
```

`chapters/ch_video.py`

Old:
```
**Uncompressed video** stores every sample of every frame. The sum
```
New:
```
**Uncompressed video** stores every sample of every frame, like posting a film as one photograph per envelope. The sum
```

`chapters/ch_video.py`

Old:
```
What is left for your data is the **net bit rate**.'
```
New:
```
What is left for your data is the **net bit rate**. In the same way, a lorry’s gross weight includes the lorry and the packing. You paid for the net.'
```

`chapters/ch_video.py`

Old:
```
give very different pictures at the same size."
```
New:
```
give very different pictures at the same size. Sheet music works like that too: it fixes what the notes mean, not how well a tune is arranged."
```

`chapters/ch_video.py`

Old:
```
So `.mp4` does not say which codec is inside. An
```
New:
```
So `.mp4` does not say which codec is inside. A lunch box does not tell you the recipe. An
```

`chapters/ch_video.py`

Old:
```
Frequent key frames mean quick jumps and quick recovery from damage, and a bigger file.'
```
New:
```
“Same as yesterday, but the chair moved left” works until you lose yesterday. Frequent key frames mean quick jumps and quick recovery from damage, and a bigger file.'
```

`chapters/ch_video.py`

Old:
```
P('An encoder is told what to hold steady.'),
```
New:
```
P('An encoder is told what to hold steady. It is like a removal van. Fix the care taken, and the number of trips varies. Fix the trips, and the care varies.'),
```

`chapters/ch_video.py`

Old:
```
That time is the **presentation timestamp**. An
```
New:
```
That time is the **presentation timestamp**. Think of a recipe printed in the order you shop, with the serving time written beside each dish. An
```

`chapters/ch_video.py`

Old:
```
and the gap grows all the time. [One
```
New:
```
and the gap grows all the time. Of two clocks set at noon, one may be set wrong (an offset) and one may run fast (drift). [One
```

**9. `test/video.py` passes with broken labs.** I broke the labs in 17 ways. On the original test I saw 15 of them run: 10 passed (blend drawn as weave, bob that loses no line, thumbnails showing the original twice, wrong total size, wrong stored order, swapped sync limits, Play that never moves, ...).
With the additions 16 of 17 are caught. Still missed: the strip in the motion lab drawn at the wrong scale. The last block needs the wording of point 3.

`test/video.py`

Old:
```
import os
from pathlib import Path
import runpy
```
New:
```
import os
from pathlib import Path
import re
import runpy
```

`test/video.py`

Old:
```
def select(box, label, option):
    before = results(box).inner_text()
    box.get_by_label(label, exact=True).select_option(str(option))
    assert results(box).inner_text() != before, (label, option, before)
```
New:
```
def drawing(box):
    return box.locator('canvas').evaluate('canvas => canvas.toDataURL()')


def cells(box, cell, top, columns, rows, pictures=1):
    """The colour in the middle of every cell of the pictures drawn side by side, 12 px apart."""
    return box.locator('canvas').evaluate("""(canvas, [cell, top, columns, rows, pictures]) => {
        const ctx = canvas.getContext('2d'), scale = canvas.width / canvas.clientWidth;
        const stride = columns * cell + 12, left = Math.floor((canvas.clientWidth - (stride * pictures - 12)) / 2);
        return Array.from({ length: pictures }, (_, n) => Array.from({ length: rows }, (_, y) => Array.from({ length: columns }, (_, x) =>
            [...ctx.getImageData(Math.floor((left + n * stride + (x + .5) * cell) * scale), Math.floor((top + (y + .5) * cell) * scale), 1, 1).data])));
    }""", [cell, top, columns, rows, pictures])


def select(box, label, option):
    before, picture = results(box).inner_text(), drawing(box)
    box.get_by_label(label, exact=True).select_option(str(option))
    assert results(box).inner_text() != before, (label, option, before)
    assert drawing(box) != picture, (label, option, 'the picture did not change')
```

`test/video.py`

Old:
```
    expect(results(motion)).to_contain_text('Smear 80 px')
    motion.get_by_role('button', name='Play').focus()
    page.keyboard.press('Enter')
```
New:
```
    expect(results(motion)).to_contain_text('Smear 80 px')
    select(motion, 'Shutter', .5)
    expect(results(motion)).to_contain_text('Smear 40 px')
    motion.get_by_role('button', name='Play').focus()
    page.keyboard.press('Enter')
    expect(motion.get_by_role('img')).to_have_attribute('aria-label', re.compile(r'^Frame [1-9]'))
```

`test/video.py`

Old:
```
    select(fields, 'Method', 'weave')

    models = runpy.run_path(str(RESEARCH))
    gop = lab(page, 'gop')
```
New:
```
    select(fields, 'Method', 'weave')
    models = runpy.run_path(str(RESEARCH))
    select(fields, 'Movement', 4)
    for method in ('bob', 'blend', 'weave'):
        select(fields, 'Method', method)
        wanted = models['field_frame'](4, method)
        wanted = wanted if method == 'bob' else (wanted,)
        for drawn, rows in zip(cells(fields, 9, 28, 32, 16, len(wanted)), wanted, strict=True):
            assert [[colour != drawn[0][31] for colour in row] for row in drawn] == [[value > 0 for value in row] for row in rows], method

    gop = lab(page, 'gop')
```

`test/video.py`

Old:
```
    expect(results(gop)).to_contain_text('Spoiled frames: 21, 22, 23')
```
New:
```
    expect(results(gop)).to_contain_text('Spoiled frames: 21, 22, 23')
    expect(results(gop)).to_contain_text(f"Total {sum({'I': 100, 'P': 30, 'B': 15}[kind] for kind in kinds)} bytes")
    expect(results(gop)).to_contain_text('Stored order: 0, 3, 1, 2, 4, 7, 5, 6, 8')
```

`test/video.py`

Old:
```
    expect(results(quality)).to_contain_text('Frame 8')
```
New:
```
    expect(results(quality)).to_contain_text('Frame 8')
    select(quality, 'Encoding rule', 'step:64')
    decoded = [128] * 768
    for number in range(9):
        _, decoded, _ = models['toy_code'](models['toy_frame'](number), decoded, 64)
    for drawn, pixels in zip(cells(quality, 6, 30, 32, 24, 2), (models['toy_frame'](8), decoded), strict=True):
        assert all(abs(colour[0] - value) <= 2 for colour, value in zip(sum(drawn, []), pixels, strict=True))
```

`test/video.py`

Old:
```
    expect(results(sync)).to_contain_text('197 ms early')
```
New:
```
    expect(results(sync)).to_contain_text('197 ms early')
    for start, ppm, duration, verdict in ((-200, 50, 1, 'no longer accept'), (-200, 200, 10, 'still accept'), (0, 50, 60, 'still accept'),
                                          (0, 200, 10, 'do not notice'), (-100, 50, 10, 'still accept'), (40, 50, 60, 'no longer accept')):
        for label, option in (('Sound at start', start), ('Sound clock fast by', ppm), ('Elapsed time', duration)):
            sync.get_by_label(label, exact=True).select_option(str(option))
        expect(results(sync)).to_contain_text(verdict)
```

# Smaller things (not blocking)

**S1. `bit-rate` picture** is the only one cut off at 390 px ("17.82 gro"). "After coding" also says the opposite of what is meant.

`chapters/ch_video.py`

Old:
```
    HDMI 4K60 · rates in Gbit/s
    ⟪m:████████████████████████⟫⟪c:▓▓▓▓▓⟫⟪y:░░░░░░░⟫ 17.82 gross
    ⟪m:█⟫ picture 11.944    ⟪c:▓⟫ blanking 2.312
    ⟪y:░⟫ line code 3.564   14.256 after coding
```
New:
```
    HDMI 4K60, gross 17.82 Gbit/s
    ⟪m:████████████████████████⟫⟪c:▓▓▓▓▓⟫⟪y:░░░░░░░⟫
    ⟪m:█⟫ picture 11.944    ⟪c:▓⟫ blanking 2.312
    ⟪y:░⟫ line code 3.564   without it 14.256
```

**S2. `lab-video-fields`** opens with no movement, so the comb the text announces is not there, and "softening the moving edge" is said of a bar that stands still. Start at 2 columns. The even still also paints six cells of row 11 in the line's colour, although its text says the line is lost.

`src/ws-video.js`

Old:
```
    const paint = graph(p, kit => {
      const pictures = fields(+offset.value, method.value);
```
New:
```
    offset.value = '2';
    const paint = graph(p, kit => {
      const pictures = fields(+offset.value, method.value);
```

`src/ws-video.js`

Old:
```
      const position = 'Even field starts at column 4, odd field at column ' + (4 + +offset.value) + '.';
```
New:
```
      const position = 'Even field starts at column 4, odd field at column ' + (4 + +offset.value) + '.' +
        (+offset.value ? '' : ' Nothing moves, so no edge is torn.');
```

`src/ws-video.js`

Old:
```
v ? (y === 11 ? '--warn' : '--accent') : '--line'
```
New:
```
v ? (y === 11 && (n === 1 || pictures.length === 1) ? '--warn' : '--accent') : '--line'
```

**S3. `video-ex-times`** rejects a correct tuple. The task does say "list", so this is a kindness.

`chapters/ch_video.py`

Old:
```
assert shown([2048] * 8, [4096,10240,4096,0,2048,4096,4096,4096], 4096, 16384) ==
```
New:
```
assert list(shown([2048] * 8, [4096,10240,4096,0,2048,4096,4096,4096], 4096, 16384)) ==
```

`chapters/ch_video.py`

Old:
```
assert shown([1024,3072,1024], [0,1024,0], 0, 1024) ==
```
New:
```
assert list(shown([1024,3072,1024], [0,1024,0], 0, 1024)) ==
```

`chapters/ch_video.py`

Old:
```
assert shown([1024] * 3, [2048,3072,1024], 1024, 1024) ==
```
New:
```
assert list(shown([1024] * 3, [2048,3072,1024], 1024, 1024)) ==
```

`chapters/ch_video.py`

Old:
```
assert shown([1], [-1], 0, 2) ==
```
New:
```
assert list(shown([1], [-1], 0, 2)) ==
```

`chapters/ch_video.py`

Old:
```
assert shown([], [], 1024, 1024) ==
```
New:
```
assert list(shown([], [], 1024, 1024)) ==
```

**S4. `bit-rate`:** 622 is 19.6 times 31.67, and "times more" is unclear. (The brief has the same words.)

`chapters/ch_video.py`

Old:
```
needs 622, twenty times more.
```
New:
```
needs 622 Mbit/s, about twenty times as much.
```

**S5. `key-frames`:** the added sentence on closed groups is hard to read and does not say why it is there.

`chapters/ch_video.py`

Old:
```
In a closed group its pictures only need references within the group.
```
New:
```
In a closed group, no picture needs one from outside the group. The lab below uses closed groups.
```

**S6. `sync` sources:** the limits are about picture and sound together, not about listening.

`chapters/ch_video.py`

Old:
```
The listening thresholds come from
```
New:
```
The two limits for lip sync come from
```

**S7. Subtitle** differs from the approved one.

`chapters/ch_video.py`

Old:
```
'Still pictures, a clock, and the art of storing less.'
```
New:
```
'Still pictures, a clock, and the art of not storing them.'
```

**S8. Read date:** `sound`, `images` and `screens` date their sources, `video` does not. The line must stand *before* the closing paragraph, because `restructure.py check` reads the last one.

`chapters/ch_video.py`

Old:
```
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
```
New:
```
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The sources linked in this chapter were read on 28 December 2026.'),
```

**S9. `make.py` does not give the same files with every FFmpeg.** FFmpeg 6.1.1 (the version of the brief) writes a zip of 83,326 bytes instead of 85,276. The encoded pictures are the same, only the tables of the container differ. The code itself can stay.

`labs/video/make.py`

Old:
```
"""Make the synthetic clips. Requires FFmpeg with libx264."""
```
New:
```
"""Make the synthetic clips. Requires FFmpeg with libx264.

Another FFmpeg version may arrange the bytes inside a file differently, so the file hashes can differ from clips.zip.
"""
```

**S10. Project, "Measure":** names of code and boxes stand without code marks, unlike the rest of the book.

`chapters/ch_video.py`

Old:
```
Complete the solve function in facts.py. The starter gives you boxes, find, u32, table, kind, scale, sizes, edits and chunks.
```
New:
```
Complete the `solve` function in `facts.py`. The starter gives you `boxes`, `find`, `u32`, `table`, `kind`, `scale`, `sizes`, `edits` and `chunks`.
```

`chapters/ch_video.py`

Old:
```
record whether moov or mdat comes first.
```
New:
```
record whether `moov` or `mdat` comes first.
```

`chapters/ch_video.py`

Old:
```
In each trak, read mdia/hdlr for its kind and mdia/mdhd for ticks per second. Read mdia/minf/stbl for its sample tables.
```
New:
```
In each `trak`, read `mdia/hdlr` for its type (picture or sound) and `mdia/mdhd` for ticks per second. Read `mdia/minf/stbl` for its sample tables.
```

`chapters/ch_video.py`

Old:
```
Expand stts into sample durations. Read the one-based key numbers from stss and byte sizes from stsz. Use stco and stsc to locate every sample.
```
New:
```
Turn `stts` into one duration for each sample. Read the numbers of the key frames, counted from 1, from `stss` and the byte sizes from `stsz`. Use `stco` and `stsc` to find where every sample lies.
```

`chapters/ch_video.py`

Old:
```
Read edts/elst. Its durations use moov/mvhd ticks.
```
New:
```
Read `edts/elst`. Its durations use the ticks of `moov/mvhd`.
```

Nothing to change, only to know: the heading "A container is not a codec" became "Containers: tracks, formats and timing" (its ID is right). `test/video.py` reads `docs/media/research/video-checks.py`, so that file must stay in the repository. Run on its own, that file now stops at `assert "video" not in chapters`, as it was meant for the time before the build.

# Language: the worst five

**1. `real`.** "Divide the video bit rate into the uncompressed figure": which number is on top?

`chapters/ch_video.py`

Old:
```
Divide the video bit rate into the uncompressed figure for that size. That is your compression ratio.
```
New:
```
Work out the uncompressed bit rate for that size and frame rate. Divide it by the video bit rate. The result is your compression ratio.
```

**2. "Parity" for "even or odd lines"**, in the glossary and in question 2.

`chapters/ch_video.py`

Old:
```
'one parity of picture lines in interlaced video, captured at a single time'
```
New:
```
'every other line of a picture in interlaced video, all captured at one moment'
```

`chapters/ch_video.py`

Old:
```
'The two fields divide the lines by parity.'
```
New:
```
'One field takes the even lines, the other the odd lines.'
```

**3. "Chroma" and "luma"** in question 4 are never explained in this chapter.

`chapters/ch_video.py`

Old:
```
'Four pixels share two chroma values and keep four luma values.'
```
New:
```
'Four pixels keep four brightness values and share two colour values: 6 values × 8 bits ÷ 4 pixels.'
```

**4. "Repair copy C"** is written as a telegram.

`chapters/ch_video.py`

Old:
```
Use the sound track’s elst address from find. The first entry starts eight bytes into its contents. Overwrite its four-byte duration with zero, and measure the new file to millisecond precision.
```
New:
```
Use `find` to get the address of the sound track’s `elst`. The first entry starts eight bytes after that address, and its first four bytes are the duration. Write zero over them. Then measure the new file. The beep should be back at its old time, to the nearest millisecond.
```

**5. "Random access point"** in question 8 is a harder term than the one it explains.

`chapters/ch_video.py`

Old:
```
'A key frame is a random access point.'
```
New:
```
'Nothing before a key frame is needed to decode it.'
```

No American spelling found. "Frame", "sample" and "codec" have two meanings and get their warnings.

# For the lead

1. **Three old texts of section 8 no longer match.** Replace them with these; each stands exactly once today:
   - Item 2, `chapters/ch_images.py`. Old: `All the while something did the arithmetic. Next: [Inside the Machine: From One Switch to a Program](#machine) builds it from one kind of switch.`
     New: `Next: [Video: Frames and Codecs](#video) puts such pictures one after another and gives them a clock.`
   - Item 8, `chapters/ch_screens.py`, `tv-names`. Old: `one after the other, each holding every other line.`
     New: the same, then ` [Video](#video/interlace) shows what that does to a moving edge.`
   - Item 8, `refresh`. Old: `if the content also changes 120 times a second.`
     New: the same, then ` [Video](#video/frames) treats the content’s side.` (curly apostrophe: the text is a Python string in single quotes)
2. **Items 4, 5 and 6 match once each.** For item 4 use the final sentence of `video.review.md`, point 1, not the one in the brief. Item 7: add the sentence after "so a browser can play while downloading." `streaming` wants a link at the same place, so apply the two together.
3. **Item 1:** right as written. **Item 3:** right, nothing to do.
4. **`interframe`:** the four old strings stand once each in `packages/apex/vendor/src/web/MotionCompSection.tsx`. By the review the change goes into `packages/apex/build.mjs`. NOT RUN here (`npm run apex`, `test/apexviz.py`).
5. **The six consistency failures** (M11, M15, four of M16) are only the generated Welcome map, README and wiki tables. After items 1 to 8, `add_v3_updates.py`, build and `sync_docs.py`, `consistency.py` gives **problems: 0** in my copy. `restructure.py check --phase 4` then has one left: `webproto` still announces `capture` instead of `streaming` (a `streaming` item).
6. **`test/artviz.py`** fails only with "scenes and captions differ: streaming" until the caption of `streaming` is in `placements.json`. `video` is fine.
7. **RFCs.** The chapter names none, so nothing is missing from `data/rfcs.json` today. The brief's source 14, **RFC 9559 (Matroska)**, is not in the catalogue and was rightly left out. If you want it cited, add `"9559": {"title": "Matroska Media Container Format Specification"}` (title read today at rfc-editor.org), then link it in `containers`.
8. **Not in section 8, needed for a new chapter:** `video` in the browser matrix of `.github/workflows/ci.yml` (line 113), `ITEMS` in `test/navviz.py` (1598 today), the count in `apple/Tests/CodexCoreTests/CodexCoreTests.swift` (206 today), and `docs/restructure/BLUEPRINT.md`. The `ble` link in `codecs` waits for that chapter.

# What was checked

| # | Result |
| --- | --- |
| 1 Brief | All 15 sections and the opening, 5 labs, 7 exercises, 10 questions, 7 project steps, 23 terms and the table are there; heading, exercise and lab IDs match. Review points for the builder: 3, 4, 5, 6 done; 1, 2 and 7 are the lead's. Missing: the analogies (To fix 8), the patent wording (6), small points above. Two text pictures became a lab or a table: allowed. No warning box in brief or chapter |
| 2 Numbers | Recomputed and right: rates, pull-down, 59.94 and 29.97, 622 and 5,972 Mbit/s, HDMI split (the bar is to scale), 39.27 and 31.67, 2.7 GB, clip bytes, sound limits. The 6 `run` blocks print what is shown (run in the page). Mac commands are marked NOT RUN |
| Sources | Read again today: BT.1359 (45, 125, 90, 185 ms), EBU R37 (40, 60 ms), EN 300 744 (31.67), AOM patent licence, Via LA, Microsoft blend. All support the text. The other sources were not opened again |
| 3 Labs | Every setting of four labs and 120 settings of the key-frame lab: each control changes text or picture, no setting shows an asked answer, one right choice each, feedback fits. Text alternatives match the evidence. Fields and quality agree with the brief's models. No request except the page, no page error. Radio buttons and Check work by keyboard. Play is absent with reduced motion, runs by keyboard, and stops when the page is left. Looked at in light, dark and 390 px: faults only in To fix 4, S1, S2 |
| 4 Exercises | In the page's own Python. 16 correct variants: 14 accepted, a tuple and a generator rejected (S3). 51 wrong ones: 47 rejected. Accepted: rounding up (To fix 2), two wrong tie rules (To fix 1), and "one pixel too many" with extra guards against running off the list, too contrived to matter; without the guards it stops with an error |
| 5 Project | Done from an empty folder with the two downloads and my own `solve`, written from the text of "Measure": every figure in the table comes out. Both repairs of C bring the beep to 1.000 s, in Python and in ffmpeg 6.1.1. Starter and solution share the same helpers. No fault is named before "Compare", where solution and recipe are. NOT RUN: Finder, QuickTime Player, `mdls`, `avconvert` |
| `clips.zip` | 85,276 bytes: six `.mov` files in `clips/`, mode 644, nothing executable. Synthetic. Metadata: only handler names, "Lavc libx264" and the encoder's settings; no name, path or date of a person. `make.py` with FFmpeg 6.1.1 gives the same pictures and sound, not the same bytes (S9); two runs are identical |
| 6 Safety | No outside call, no practice site, no foreign media |
| 7 IDs, 8 homes | `restructure.py check` and `consistency.py` find no renamed or reused ID; link texts are right. No concept explained twice at length |
| 9 Tests | At 14432d0 plus placements: `test/video.py`, `test/blocks.py video`, `test/sources.py`, `ui_style --check`, `lint_ascii` pass, `test/links.py` 0 problems; `artviz` see above. Time: 114.7, shown as 115 |

**With all changes above together:** build, `test/video.py`, `test/blocks.py video`, `ui_style`, `lint_ascii`, `sources` pass; 115.9 minutes, shown as 115; the wrong answers of To fix 1 and 2 are rejected. With the lead's items 1 to 8 on top (without `interframe`): `consistency.py` 0 problems, `test/links.py` 0 problems.

**NOT RUN:** `npm test` and the full suites (the lead runs them), anything on a Mac, Safari or WebKit, a real phone or screen reader, `npm run apex`.
The copy is back at 14432d0 with no changes. My server is stopped.
