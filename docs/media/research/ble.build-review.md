FIX

Chapter `ble` at 560bb47, compared with its base 098cd03, the approved brief `docs/media/research/ble.md` and its review.
Built and tested in a copy, port 8963. The chapter, the lab, the figures and the project are right, and close to the brief.
Two things need work: a command in the download that never ends, and a test that misses faults in the picture and in the printed figures.
All changes below were tried together in the copy and tested. They are also in `proposed.patch` beside this file (`git apply` from the root; checked against 560bb47).
Every old text stands exactly once.

# To fix (2)

**1. The download `make_a2dp.py` prints an `ffmpeg` command that never ends.** The sine source has no duration, so `tone.sbc` grows until the reader stops it or the disk is full. Tried: 7 MB in 3 seconds, still running.
With `duration=1` it stops by itself, and its first five frames are byte for byte the five in the file. The capture does not change. The SHA-256 on the page is made by the build.

`labs/ble/make_a2dp.py`

Old:
```
sine=frequency=1000:sample_rate=44100 -ac 2
```
New:
```
sine=frequency=1000:sample_rate=44100:duration=1 -ac 2
```

**2. `test/ble.py` lets faults through.** I broke 19 things, one at a time: 7 were caught, 12 passed.
Missed were: names under the frame swapped, wrong frame length in the picture, "limit 512" for mono, the parts exchanged in the text alternative, the question with bitpool 33 (136 would be wrong), 119 and 512 changed in the text, a wrong formula picture, two wrong findings in the last project step, a wrong 129.5 in step 5, and a wrong answer marked in the new checkpoint.
With the lines below all of these fail except the last, and so do two more that I added (text alternative without the limit, a wrong colour beside a name). The checkpoint stays uncovered by this test. I read its questions: one right answer each, and the right one is marked.

`test/ble.py`

Old:
```
# ---- the lab ---------------------------------------------------------------------------------------------------------------------
```
New:
```
# ---- the lab ---------------------------------------------------------------------------------------------------------------------
# every text that is painted is noted at its canvas, so that the words in the picture can be read back
LISTEN = """(() => {
    const paint = CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText = function (text, x, y) {
        (this.canvas.said ||= []).push([text, x, y]);
        return paint.apply(this, arguments);
    };
})()"""


def painted(box):
    """The seven texts of the last drawing, each with the colour of the small box in front of it."""
    return box.locator('canvas').evaluate("""canvas => {
        const dpi = canvas.width / canvas.clientWidth, c = canvas.getContext('2d');
        return canvas.said.slice(-7).map(([text, x, y]) => [text, [...c.getImageData(Math.round((x - 9) * dpi), Math.round(y * dpi), 1, 1).data.slice(0, 3)].join()]);
    }""")
```

`test/ble.py`

Old:
```
    seen = {}
    for setting in
```
New:
```
    names = ('Header', 'Join flags', 'Scale factors', 'Samples')
    legend = [list(pair) for pair in zip(names, tokens(box, '--mute', '--fg', '--v3-alt', '--v3-accent'))]
    seen = {}
    for setting in
```

`test/ble.py`

Old:
```
        assert f'{length} bytes' in words and f'{kbit:,.0f} kbit/s, {verdict} the limit of {limit}' in words, (setting, words)
```
New:
```
        assert words == (f'One frame of {length} bytes: ' + ', '.join(f'{name.lower()} {parts[name]} bits' for name in names)
                         + f'. The bit rate is {kbit:,.0f} kbit/s, {verdict} the limit of {limit}.'), (setting, words)
        said = painted(box)
        assert [said[i][0] for i in (0, 5, 6)] == [f'One frame: {length} bytes', f'Bit rate: {kbit:,.0f} kbit/s, {verdict} the limit', f'limit {limit}'], (setting, said)
        assert said[1:5] == legend, (setting, said, legend)
```

`test/ble.py`

Old:
```
    group = box.get_by_role('group')
```
New:
```
    group = box.get_by_role('group')
    asked = re.fullmatch(r'Dual channel, ([\d.]+) kHz, (\d+) blocks, (\d+) bands, bitpool (\d+)\. How many bytes is one frame\?', group.locator('legend').inner_text())
    rate, *rest = asked.groups()
    assert sbc(float(rate), 'dual', *map(int, rest))[1] == 136, 'the right answer belongs to the question'
```

`test/ble.py`

Old:
```
        # a packet that lost a byte is not called whole
```
New:
```
        # the findings of the last step, and the rate that an earlier step gives away
        table = {row[0]: row[1] for b in steps['blocks'] if b['t'] == 'table' for row in b['rows']}
        assert table['PSMs'].startswith(f'`0x{recipe["SDP"]:04x}` for SDP, then `0x{recipe["AVDTP"]:04x}` for AVDTP twice'), table
        assert table['A media packet'] == '22 bytes up to and including the count byte, then 235 bytes: five frames of 47, each with bitpool 17', table
        assert [x.hex() for x in re.findall(b'\x07\x06\x00\x00(.{4})', pcap, re.S)] == ['3fff0235', '21150235'], 'what is offered and what is set'
        assert table['The sink offers'] == '44.1 and 48 kHz, all four modes, 4 to 16 blocks, 4 or 8 bands, bitpool 2 to 53', table
        assert table['The source sets'] == '44.1 kHz, joint stereo, 16 blocks, 8 bands, bitpool 2 to 53', table
        assert any('You should get 129.5 kbit/s.' in b.get('text', '') for b in steps['blocks'])
        # a packet that lost a byte is not called whole
```

`test/ble.py`

Old:
```
    block = next(b for b in blocks if b['t'] == 'code' and b['lang'] == 'run' and 'def sbc(' in b['code'])
```
New:
```
    place = [b.get('id') for b in blocks]
    section = blocks[place.index('a2dp'):place.index('weak')]
    prose = ' '.join(b['text'] for b in section if b['t'] == 'p')
    _, length, _, kbit, _ = sbc(44.1, 'joint', 16, 8, 53)
    for text in (f'a bitpool of 53 for high quality. That makes a frame of {length} bytes and a rate of {kbit:.0f} kbit/s, under a quarter of',
                 f'{44.1 * 16 * 2:,.0f}. A2DP allows at most {sbc(44.1, "mono", 16, 8, 53)[4]} kbit/s for mono and {sbc(44.1, "dual", 16, 8, 53)[4]} for two channels.'):
        assert text in prose, text
    # the two sums of the picture, worked out as they are printed
    picture = next(b['code'] for b in section if b['t'] == 'code' and 'round_up' in b['code'])
    one, two = (' '.join(x.split()).replace(' x ', ' * ') for x in re.search(r'mono, dual:(.+?)stereo, joint:(.+?)J = 1', picture, re.S).groups())
    for mode, blocks_, bands, pool in itertools.product(MODES, (4, 8, 12, 16), (4, 8), (17, 53)):
        names = {'blocks': blocks_, 'bands': bands, 'bitpool': pool, 'channels': 1 if mode == 'mono' else 2, 'J': int(mode == 'joint'), 'round_up': math.ceil}
        assert eval(one if mode in ('mono', 'dual') else two, names) == sbc(44.1, mode, blocks_, bands, pool)[1], (mode, blocks_, bands, pool)
    block = next(b for b in blocks if b['t'] == 'code' and b['lang'] == 'run' and 'def sbc(' in b['code'])
```

`test/ble.py`

Old:
```
        page = browser.new_page(accept_downloads=True)
```
New:
```
        page = browser.new_page(accept_downloads=True)
        page.add_init_script(LISTEN)
```

# Smaller things (not blocking)

**S1. `frames.py`: how to use it.** A beginner who types `HEXSTREAM` as printed gets a `ValueError`. The text does not say to save the file either.

`chapters/ch_wl_02_ble.py`

Old:
```
The program below does the last two steps. Give it the hex stream you copied:
```
New:
```
The program below does the last two steps. Save it as `frames.py`, and type the hex stream you copied in place of `HEXSTREAM`:
```

**S2. "A fixed pocket money"** is not English, and the comparison is hard to follow.

`chapters/ch_wl_02_ble.py`

Old:
```
Think of a fixed pocket money: two children share it, or (dual channel) each gets the full sum.
```
New:
```
Think of two children and their pocket money: either they share one sum, or (dual channel) each child gets the full sum.
```

**S3. The link-key claims have no source** in the section. The brief names the HCI specification (source 6). I opened it: it supports both sentences.

`chapters/ch_wl_02_ble.py`

Old:
```
specification.html) (slots and links), [HCI over a serial line]
```
New:
```
specification.html) (slots and links), [HCI]({SPEC}Core_v7.0/out/en/host-controller-interface/host-controller-interface--hci--functional-specification.html) (link keys), [HCI over a serial line]
```

**S4. H.263 and LC3 have no source** either. The brief names them (sources 13 and 14). Both opened.

`chapters/ch_wl_02_ble.py`

Old:
```
mSBC is in the [Hands-Free Profile]({SPEC}hfp_v1-10_1777579152/HFP_v1.10/out/en/index-en.html).
```
New:
```
mSBC is in the [Hands-Free Profile]({SPEC}hfp_v1-10_1777579152/HFP_v1.10/out/en/index-en.html), H.263 in the [VDP specification]({SPEC}vdp_v1-1_1767010666/VDP_v1.0/out/en/index-en.html), and LC3 in the [Basic Audio Profile]({SPEC}bap_v1-0-3_1782503972/BAP_v1.0.3/out/en/index-en.html).
```

# Language: the worst five

**1. `bredr`.** Three facts in one sentence, and "where" does not mean a place.

`chapters/ch_wl_02_ble.py`

Old:
```
In L2CAP, where BLE used fixed channels, a Classic program opens a channel when it needs one and names the service by a **PSM** (protocol/service multiplexer), a number much like a port number.
```
New:
```
In L2CAP, BLE used fixed channels. A Classic program opens a channel when it needs one. It names the service it wants by a **PSM** (protocol/service multiplexer), a number much like a port number.
```

**2. `bredr`.** "By demand" and "strict turns" are too short to understand.

`chapters/ch_wl_02_ble.py`

Old:
```
The central chooses by demand; strict turns would be [round robin](#os-internals/scheduling).
```
New:
```
The central may ask a busy device more often than a quiet one. If every device simply had its turn, that would be [round robin](#os-internals/scheduling).
```

**3. `a2dp`.** "It" could be A2DP, AVDTP or the sound. "Buffer" is not explained.

`chapters/ch_wl_02_ble.py`

Old:
```
It runs on the data link, so a lost packet can be sent again while the sink plays from a buffer.
```
New:
```
The sound travels on the data link, so a lost packet can be sent again. Meanwhile the sink plays the sound that it has already stored in a buffer.
```

**4. `a2dp`.** Bands, stretch and block arrive together. "Bands" were radio bands so far in this part of the book.

`chapters/ch_wl_02_ble.py`

Old:
```
SBC splits a short stretch of sound into 4 or 8 frequency bands, giving one sample per band in each **block**.
```
New:
```
SBC splits the sound into 4 or 8 frequency bands, from low tones to high ones. A **block** holds one sample for each band.
```

**5. `a2dp`.** "With a flag per band (the last is always 0)" is a telegram.

`chapters/ch_wl_02_ble.py`

Old:
```
Joint stereo can store a band as the sum and difference of left and right, with a flag per band (the last is always 0).
```
New:
```
In joint stereo, a band can be stored in another way: as the sum of left and right, and their difference. One flag for each band says whether this was done. (The flag of the last band is always 0.)
```

No American spelling found. "Codec", "channel", "frame", "SDP" and "profile" have second meanings, and each has its short warning in the right place.

# The builder's departures

| Departure | Judgement |
| --- | --- |
| `ble-ex-route` has no check | Right. The brief calls it "think", and the answer is four short lines of words |
| Six project steps, not five | Right. Saving the file and comparing the findings became steps; the optional Mac command stands at the end of the last one. Nothing of the brief is lost |
| `frames.py` | Good. It is the solution of steps 4 and 5 and stands in the last step only. It refuses a packet that has lost a byte. See S1 |
| `make_a2dp.py` as a download | Good: the reader can see that the capture is made up. See To fix 1 |
| "Do not use the times of the packets" | Needed. By the times, 235 bytes every 5 ms would be 376 kbit/s |
| Warnings for second meanings | Good, short |
| Simplified run block | Same results as the brief's. It says that dual channel is not covered |

# For the lead

1. **Your list, items 1 to 4 and 6 to 8:** each old text stands exactly once, and the new text is right. Item 4 still matches after my patch. `#hardware/usb` exists on the `hardware` branch.
2. **Item 5: leave it out.** The `hardware` branch already says in `plug`: "A [Bluetooth](#ble) device introduces itself too, by radio instead of through a plug." The proposed sentence would say it twice, and the first paragraph there now leads into the picture. If you want the closer link, change only the target, `](#ble)` to `](#ble/bredr)`, in that sentence.
3. **Missing from the list:** `docs/restructure/BLUEPRINT.md`, "Together about 278 hours of study and 159 hours of projects." This was already out of date: the columns of the table add up to 300 and 168. With item 8 it is 300 and 169, before `hdmi` and `hardware`. Correct it once at the end of wave C.
4. **Items 1 to 3 and 6 to 9 applied here on top of my patch:** `add_v3_updates.py --check` is up to date, `sync_docs.py` writes one wiki file, `consistency.py` gives problems: 0, `test/links.py` problems: 0, `test/navviz.py` and `test/sound.py` 0 problems.
5. **`ble-checks.py`** fails after building, as the brief says. Do not add it to CI.
6. In CI without tshark, `test/ble.py` skips only the reading with tshark. The new lines above do not need it.

# What was checked

| # | Result |
| --- | --- |
| 1 Brief | Both sections, all seven new IDs, both analogies, both pictures, the run block, lab, exercise, three questions, project, ten terms, seven text changes and the approved PHY changes are there. All six points "For the builder" are carried out (the USB link waits for `hardware`). Nothing important was added |
| Old chapter | Compared block by block: five paragraphs changed, all named in the brief, and new blocks inserted. All other blocks are identical: headings, exercises, checkpoint, cards, tables and every warning box. Old terms unchanged, new ones at the end |
| 2 Numbers | Recomputed: 119, 83, 115 and 70 bytes, their rates, 1,411, under a quarter, 47, 235, 22, 129.5, 136, 74, 75, 124. The run block, the save command and `frames.py` were run again and print what is shown. Wireshark 5.0 and `system_profiler` are marked NOT RUN |
| Sources | Read again today: A2DP (formula B.9, table 4.7, limits of 4.3.2.6, last join flag 0), baseband (seven active, answer only after being addressed), HCI over UART (types 1 to 4), HCI (link-key events), HFP (mSBC, 16 kHz), VDP (H.263 baseline), BAP (LC3), Core architecture (five PHYs), Apple's page, the list of adopted versions. All support the text. AVDTP, RFCOMM, SDP, change history and PacketLogger pages were not opened again |
| 3 Lab | All 96 settings against my own formula: right. 96 different texts, so every control changes the evidence. 136 is never shown. The longest and shortest frames look right. No request after the page is loaded, none to another site, no page error. By keyboard: five fields, the answers and Check, each with a visible 2 px ring. Looked at in light and dark, 1100 and 390 px: nothing cut off, colours distinct; the bars also have words and a table |
| 4 Exercises | No new exercise has a check. The three wrong answers of the lab each get their own reply. For the project's own test, six wrong frame lengths are rejected and three other ways of writing the right one are accepted |
| 5 Project | From an empty folder with only `a2dp-hex.txt`: the save command, then tshark 4.2.2. PSMs 1, 0x19, 0x19; the five commands; offered and set values; five frames of 47 bytes in all four packets; 129.5 kbit/s. The bytes that tshark shows start with the HCI type, so byte 22 is the count byte as the text says. Only step 1 is open at the start, and the findings are in the last step. (For these settings, forgetting to round up gives the same 47; no harm) |
| The capture | Made again by `make_a2dp.py`: identical bytes. One address, `c2:5e:10:00:00:03`: its "locally administered" bit is set, so no manufacturer owns it. No name, no person, no text |
| 6 Safety | Nothing about listening to, following or attacking devices. PacketLogger is named only to say why it is left out. No calls to other sites |
| 7 Homes | Lossy coding, CD sound, timing, polling order, serial lines and endpoints are linked, not explained again |
| 8 Tests | At 560bb47: `test/ble.py`, `test/links.py`, `test/sources.py`, `test/blocks.py ble`, `ui_style.py --check`, `lint_ascii.py`, `test/restructure.py` all pass. `consistency.py` shows the two M16 lines that your list names |
| Time | 145.95 minutes by the formula, shown as 145; with my changes 146.3, still 145 |

**With all changes above together:** the same seven tests pass, and all 14 broken versions that I tried again fail (the 11 above, the 2 new ones and a changed digit in the hex file).

**NOT RUN:** `npm test` and the full suites, the Wireshark window (only tshark), Wireshark 5.0, anything on a Mac, Safari, a real phone or a screen reader, `test/ble.py` on a machine without tshark.
The copy is back at 560bb47. My server is stopped.
