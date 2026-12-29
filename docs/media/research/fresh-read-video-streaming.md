# Fresh read of video and streaming

Read at `a400b52`, in the order of the book’s contents: `video` after [Digital Images](#images), `streaming` after [HTTP/2, HTTP/3 and WebSocket](#webproto). What an earlier chapter explains was looked up, not assumed. The reader is new to computing and reads English as a second language. Every old text below stands exactly once in its file. Nothing touches an ID, a locked box, the output of a program or a source link. The findings stand in order of weight.

## Video: Frames and Codecs (`chapters/ch_video.py`)

### What stopped the reader

#### 1. `bit-rate`

**Stopped at:** the program after “The fastest setting of an 8 MHz channel”: `6048, 6, 896e-6 * (1 + 1 / 32)`, `7 / 8`, `188 / 204`

**Why:** Five numbers arrive without a word. “Carrier” has not been explained in any earlier chapter, so I could run the program but not read it. Better comments cost no reading time. Checked: 896 × 33/32 = 924 µs, 6,048 × 6 ÷ 924 µs = 39.27 Mbit/s, and × 7/8 × 188/204 = 31.67. The output stays the same.

Old:

```text
    carriers, bits, symbol = 6048, 6, 896e-6 * (1 + 1 / 32)   # data carriers, bits each, seconds
```

New:

```text
    # 6,048 radio waves side by side (carriers), 6 bits on each, every 924 µs
    carriers, bits, symbol = 6048, 6, 896e-6 * (1 + 1 / 32)
```

Old:

```text
    net = gross * 7 / 8 * 188 / 204                            # inner code, then Reed-Solomon
```

New:

```text
    # inner code: 7 of 8 bits are data. Reed-Solomon: 188 of 204 bytes
    net = gross * 7 / 8 * 188 / 204
```

#### 2. `sync`

**Stopped at:** “Sound clock fast by 50 ppm” (lab), and why a fast clock makes the sound late

**Why:** “ppm” is used here for the first time (Circuits explains it later). I expected a fast clock to make the sound early. The reason stands only in the lab’s feedback, after the answer.

Old:

```text
and one may run fast (drift). [One timeline
```

New:

```text
and one may run fast (drift). The lab gives drift in parts per million (ppm). A fast sound clock takes extra samples, and the sound comes late. [One timeline
```

#### 3. `bit-rate`

**Stopped at:** “Take 4K at 60 Hz” and “The line code sends 10 bits for every 8”

**Why:** “4K” and “line code” have not been explained. [HDMI](#hdmi/timing), a later chapter, is their home, so a few words are enough here. Checked: 17.82 × 8/10 = 14.256.

Old:

```text
Take 4K at 60 Hz over [HDMI]
```

New:

```text
Take 4K (3840 × 2160) at 60 Hz over [HDMI]
```

Old:

```text
The line code sends 10 bits for every 8,
```

New:

```text
The line code, which keeps the receiver in step, sends 10 bits for every 8,
```

#### 4. `timestamps`

**Stopped at:** “a **time scale** of so many to the second” and “that is subtracted”

**Why:** The first is an idiom inside a definition. The second does not say from what it is subtracted, although the exercise “When is each frame shown?” depends on it.

Old:

```text
A file counts time in ticks, a **time scale** of so many to the second, and gives each sample a duration. Add the durations and you have when each sample is decoded.
```

New:

```text
A file counts time in ticks. Its **time scale** says how many make a second. Each sample has a duration in ticks. Add up the durations before a sample to know when it is decoded.
```

Old:

```text
It also names the media time at which showing begins, and that is subtracted.
```

New:

```text
It also names the time inside the track at which showing begins. Subtract that from every show time.
```

#### 5. `analog`

**Stopped at:** “In the United States system colour had to fit”, “two colour-difference signals”, `2 / 455`, `2 / 525`

**Why:** I read “system colour” as one term. “Colour difference” is new, although the reader knows Cb and Cr. The program divides by 455 and 525, and nobody says what they count. Checked: 455 ÷ 2 = 227.5 and 525 ÷ 2 = 262.5. The output stays the same.

Old:

```text
two colour-difference signals carried on a higher frequency,
```

New:

```text
two colour-difference signals (like Cb and Cr in [JPEG](#formats/jpeg)) carried on a higher frequency,
```

Old:

```text
In the United States system colour had to fit a signal
```

New:

```text
In the United States, colour had to fit a signal
```

Old:

```text
line = colour * 2 / 455            # lines a second
```

New:

```text
line = colour * 2 / 455            # lines a second (227.5 waves each)
```

Old:

```text
field = line * 2 / 525             # fields a second
```

New:

```text
field = line * 2 / 525             # fields a second (262.5 lines each)
```

#### 6. `quality`

**Stopped at:** “It is like a removal van. Fix the care taken, and the number of trips varies. Fix the trips, and the care varies.”

**Why:** A riddle for a second-language reader: “removal van” is British, “fix” first means “repair”, and nobody says whose care it is.

Old:

```text
It is like a removal van. Fix the care taken, and the number of trips varies. Fix the trips, and the care varies.
```

New:

```text
It is like moving house with a van. Always pack with the same care, and the number of trips varies. Allow only three trips, and the care varies.
```

#### 7. `frames`

**Stopped at:** “four of them divided by 1.001”, “Broadcasting grew up as two families, around 50 and around 60”, “4% fast … 115.2 minutes”, “A video frame here means one picture”

**Why:** No reason for 1.001, and no hint that one is coming. “Around 50” of what? 120 ÷ 1.04 gives 115.4 and not 115.2, because the exact factor is 25/24. The meaning of “frame” is given a second time, in the third paragraph after the definition in the first.

Old:

```text
(24, 30, 60 and 120). Film production
```

New:

```text
(24, 30, 60 and 120). 60 ÷ 1.001 is the 59.94 of [Analogue video](#video/analog). Film production
```

Old:

```text
Broadcasting grew up as two families, around 50 and around 60.
```

New:

```text
Broadcasting has two families of rates, around 50 and around 60 a second.
```

Old:

```text
can play it 4% fast. A two-hour film
```

New:

```text
can play it at 25, about 4% fast. A two-hour film
```

Old:

```text
A video frame here means one picture. In [PCM sound](#sound/pcm), a frame holds one sample from each channel.
```

New:

```text
In [PCM sound](#sound/pcm), a frame is something else: one sample from each channel.
```

#### 8. `key-frames`

**Stopped at:** “stores only the miss”; I-frame and key frame

**Why:** I had to guess the noun “the miss”, and the program then uses it as the name of a function. The text defines I-frame and key frame separately and never says how they relate, but the lab asks for key frames and draws “I”. In the lab the two are the same.

Old:

```text
so an encoder predicts and stores only the miss.
```

New:

```text
so an encoder predicts and stores only the miss (its error).
```

Old:

```text
The lab below uses closed groups.
```

New:

```text
The lab below uses closed groups, so its I-frames are key frames.
```

#### 9. `interlace`

**Stopped at:** “A picture tube flickered”; “the comb goes, but fine horizontal detail goes with it”

**Why:** No earlier chapter mentions the tube. “Goes” in the sense of “disappears” is an idiom, twice, and “horizontal detail” did not tell me what the lab shows: a line that is one row high.

Old:

```text
A picture tube flickered unless
```

New:

```text
A picture tube (an old television screen) flickered unless
```

Old:

```text
and the comb goes, but fine horizontal detail goes with it.
```

New:

```text
and the comb disappears, but detail one line high is lost too.
```

#### 10. practice: `video-ex-search`, `video-ex-raw`, `video-ex-rename`

**Stopped at:** “Minimise …, then the magnitude of the shift … take the smaller signed shift”; `sampling`, `depth`; “Will that help?”

**Why:** The task never says what to return, and the rule for a tie is hard to read: at equal distance only +v and −v are left, so it means the negative one. The second task does not say that `sampling` is a text and `depth` the bits of one value. The third answer never says no.

Old:

```text
Minimise the sum of absolute differences, then the magnitude of the shift. If those still tie, take the smaller signed shift.
```

New:

```text
Return the shift with the smallest sum of absolute differences. On a tie take the shorter move, then the negative one.
```

Old:

```text
Support 4:4:4, 4:2:2 and 4:2:0.
```

New:

```text
`sampling` is `"4:4:4"`, `"4:2:2"` or `"4:2:0"`, and `depth` is the bits per value.
```

Old:

```text
'The codec inside is the same. If the player
```

New:

```text
'No. The codec inside is the same. If the player
```

#### 11. `containers`, last section

**Stopped at:** “Renaming a file changes neither”; “the hardware that does the arithmetic from one kind of switch”

**Why:** Neither of what? Three marks stand in between. The last sentence reads as if the arithmetic came from the switch.

Old:

```text
Renaming a file changes neither.
```

New:

```text
Renaming a file changes neither codec nor container.
```

Old:

```text
Next, [Inside the Machine](#machine) builds the hardware that does the arithmetic from one kind of switch.
```

New:

```text
Next, [Inside the Machine](#machine) takes one kind of switch and builds the hardware that does the arithmetic.
```

#### 12. `codecs`

**Stopped at:** “The same word also names the analogue interface chip”

**Why:** The sentence on the chip explains the two meanings of “codec” a second time: [Sound](#sound/pc-audio) has done that.

Old:

```text
 The same word also names the [analogue interface chip](#sound/pc-audio) in a computer’s sound hardware.
```

New:

```text
 ([Sound](#sound/pc-audio) has a chip of that name.)
```

### Noticed, and better left alone

- Opening, “the bark lands on the dog’s open mouth”: a small riddle, solved by the section on lip sync. It is a good first paragraph.
- `frames`: the third paragraph defines five things and then the word “frame” for sound. Dense, but the lab in the same section sorts it out.
- `codecs`: “licenses a pool of H.264 patents” is lawyers’ language. The sentence quotes a statement, so its words should stay.
- `codecs`, table: “starting” block means that the encoder may split it further, and nobody says so. The point of the table, larger blocks in later formats, is clear without it.
- `raw`: how 4:2:0 comes to 12 bits is said only in the checkpoint (4 brightness and 2 colour values of 8 bits are 48 bits for 4 pixels). The JPEG section has prepared it.
- `timestamps`, program: 96 × 64 is the size of the picture. The next paragraph gives 9,216 bytes for one frame, so it can be worked out.
- `quality`: **CRF** is not written out. The approved brief does not write it out either, and the reader only needs to recognise it.
- `raw`, picture: “1080p25” is explained in parts (the “p” in `interlace`, the 25 in `frames`). The number beside it, 622 Mbit/s, is the one just worked out.
- `interlace`: the fence comparison stands after the lab, although it prepares it. Moving it is a matter of taste.
- `video-project`, step “Report”: “the six measurements” means one set for each of the six files. The heading and the table make that clear.
- Labs: every question can be answered from the text once the ppm sentence is there. The right answer to each question was worked out again and agrees.

## Streaming and Live Video (`chapters/ch_streaming.py`)

### What stopped the reader

#### 1. `segments`, `live`

**Stopped at:** `#EXT-X-TARGETDURATION:6`, then “three target durations from the end”

**Why:** The target duration is never explained, and three later places need it: the rule for live delay, the advice on caching and the first exercise. “Two part target durations” adds a second unknown term. The definition agrees with the exercise, which rounds to whole seconds.

Old:

```text
and any cache can keep them.
```

New:

```text
and any cache can keep them. Below, `#EXTINF` gives the length of a segment in seconds. Rounded, it may not exceed the **target duration**.
```

Old:

```text
at least two part target durations, with three recommended.
```

New:

```text
at least two, with three recommended.
```

#### 2. practice: project

**Stopped at:** “Python raises `HTTPError` for a 404. Catch it …, as in [HTTP clients](#py-net/clients)”; “Read each file name relative to the playlist”; “open another one for the requests”

**Why:** “As in” points at a chapter that comes later in the book. The reader has met `urlopen` once, in a table, and neither `HTTPError` nor `urljoin`. A new Terminal starts in the home folder, so `python3 check_stream.py` finds no file there.

Old:

```text
Python raises `HTTPError` for a 404. Catch it and record its status, as in [HTTP clients](#py-net/clients). Read each file name relative to the playlist that names it.
```

New:

```text
Fetch with `urllib.request.urlopen`. For a 404 it raises `urllib.error.HTTPError`: catch it and record its `code`. ([HTTP clients](#py-net/clients) comes later.) Each file name is relative to the playlist that names it: `urllib.parse.urljoin(playlist_url, name)`.
```

Old:

```text
open another one for the requests.
```

New:

```text
open another one in the same folder for the requests.
```

#### 3. `dash`

**Stopped at:** “`$Number%05d$` in the picture is a pattern”

**Why:** The picture stands four paragraphs further down, so I looked for it above. The sentence also does not say what the pattern turns into.

Old:

```text
`$Number%05d$` in the picture is a pattern. The player
```

New:

```text
`$Number%05d$` in the example below is a pattern: segment 7 becomes `00007`. The player
```

#### 4. `segments`

**Stopped at:** “MPEG transport stream (`.ts`) or fragmented MP4 (`.m4s`)”; “so HLS and DASH can share”

**Why:** Two formats and a second system in two sentences, all unexplained. The transport stream is explained six sections later, DASH three. The approved brief had the missing words (“the packet format of digital television”, “made of boxes”).

Old:

```text
HLS segments commonly use **MPEG transport stream** (`.ts`) or fragmented MP4 (`.m4s`).
```

New:

```text
HLS segments commonly use **MPEG transport stream** (`.ts`), the packet format of digital television, or fragmented MP4 (`.m4s`), made of boxes.
```

Old:

```text
package fragmented MP4 so HLS and DASH can share the same media files.
```

New:

```text
package fragmented MP4 so HLS and [DASH](#streaming/dash) can share the same media files.
```

#### 5. `live`

**Stopped at:** “1. A segment cannot be sent before it is complete.” and “rule 2 alone is 18 seconds”

**Why:** I tried to add the list up and could not see what point 1 costs. The program adds “almost one piece” for it. The points are not rules either.

Old:

```text
'A segment cannot be sent before it is complete.'
```

New:

```text
'A segment cannot be sent before it is complete. That costs up to one segment.'
```

Old:

```text
With 6-second segments, rule 2 alone is 18 seconds.
```

New:

```text
With 6-second segments, point 2 alone is 18 seconds.
```

#### 6. `webrtc`

**Stopped at:** “exchange their offers”; “A **selective forwarding unit** takes a stream”, then “the server has to open the encryption”; “swamp an uplink”

**Why:** Offers of what? Which server? The brief said that the forwarding unit is one, and the chapter lost it. “Swamp” is an idiom.

Old:

```text
exchange their offers, written in a format called SDP.
```

New:

```text
exchange their offers (formats and addresses), written in a format called SDP.
```

Old:

```text
sending nine copies of yourself would swamp an uplink. A **selective forwarding unit** takes a stream from each participant and forwards
```

New:

```text
sending nine copies of yourself could overload your upload. A **selective forwarding unit** is a server that takes a stream from each participant and forwards
```

#### 7. `choosing`

**Stopped at:** “Work on doing both jobs over QUIC”

**Why:** The table above has four rows. Which two jobs?

Old:

```text
Work on doing both jobs over [QUIC](#webproto/quic), called
```

New:

```text
Work on one protocol for match and conversation, over [QUIC](#webproto/quic) and called
```

#### 8. `jitter-buffer`

**Stopped at:** “move the estimate a sixteenth of the way towards it. One freak packet therefore nudges the figure”

**Why:** The rule is correct but needs one number to hold on to, and the exercise asks for it. From 0, a change of 16 ms gives 1 ms. “Freak” and “nudges” are idioms.

Old:

```text
One freak packet therefore nudges the figure and does not take it over.
```

New:

```text
From 0, a change of 16 ms moves it to 1 ms. One late packet changes it only a little.
```

#### 9. `broadcast`

**Stopped at:** “First, as Systems A to D: … Second: …”; “town crier: everyone in earshot”; “nothing need come back”; “draw level”

**Why:** Two sentences without a verb, with eight new names in them. Few second-language readers know a town crier. “Need come” and “draw level” are British idioms.

Old:

```text
First, as Systems A to D: ATSC, DVB-T, ISDB-T and DTMB. Second: ATSC 3.0, DVB-T2, DTMB-A and ISDB-T3.
```

New:

```text
The first, Systems A to D, is ATSC, DVB-T, ISDB-T and DTMB. The second is ATSC 3.0, DVB-T2, DTMB-A and ISDB-T3.
```

Old:

```text
and nothing need come back. It is like a town crier: everyone in earshot hears it at once, and nobody can ask for a sentence again.
```

New:

```text
and nothing has to come back. It is like news called out in a square: everyone near hears it at once, and nobody can ask for a sentence again.
```

Old:

```text
Low-latency streams can draw level.
```

New:

```text
Low-latency streams can catch up.
```

#### 10. `adapt`, `play-early`

**Stopped at:** “with much in hand they can risk more, and nearly empty they drop at once”; “buys safety against a slow patch”

**Why:** Who is nearly empty, and what do they drop? It could also mean that they stop. “Slow patch” is an idiom.

Old:

```text
with much in hand they can risk more, and nearly empty they drop at once.
```

New:

```text
with much film stored they can risk more, and with little they choose a lower rendition at once.
```

Old:

```text
That costs a wait and buys safety against a slow patch, but cannot save a link that stays too slow.
```

New:

```text
That costs a wait and helps through a short slow period, but cannot save a link that stays too slow.
```

#### 11. practice: `streaming-ex-rtp`

**Stopped at:** “Numbers wrap at 65,536”

**Why:** The section on RTP says that the number rises by one and never that it starts again. This is the first place that needs it.

Old:

```text
Numbers wrap at 65,536 and may come out of order or repeat.
```

New:

```text
After 65,535 comes 0 (numbers wrap). They may come out of order or repeat.
```

#### 12. `scale`, `segments`, `dash`

**Stopped at:** “the broadcast freezes”; “a serial in weekly parts”; “This is **DRM**”

**Why:** The next section uses “broadcast” only for radio transmission, as the opposite of a stream. “Serial” meant a number or a port in earlier chapters. DRM is never written out, here or in an earlier chapter.

Old:

```text
and the broadcast freezes.
```

New:

```text
and the live stream freezes.
```

Old:

```text
It is like a serial in weekly parts with a contents page:
```

New:

```text
It is like a novel in weekly parts with a contents page:
```

Old:

```text
This is **DRM**, and the book
```

New:

```text
This is **DRM** (digital rights management), and the book
```

### Noticed, and better left alone

- `rtp`: RTCP is not written out in the text. The glossary entry says what it is for.
- `jitter-buffer`: “the WebRTC statistics interface” comes one section before WebRTC. The link shows what it is, and the next heading explains it.
- `adapt`, lab: “pin one rendition” is an idiom, but the choice “Pin 3 Mbit/s” shows at once what it does.
- `live`: “Whole segments are a bakery” is short to the point of a riddle, but the next sentence solves it.
- `ladder`: `BANDWIDTH` and `CODECS` are explained before the playlist that shows them. The section’s order still works, because the picture follows soon.
- `segments` says three times that a segment starts with a key frame (text, picture, source note). It is the third fault of the project, so repetition helps.
- `dash`, example: `type="static"` and `PT4.0S` are not explained. The section does not use them.
- `webrtc`: “The IETF” has not been introduced, although the reader has met many of its RFCs. The sentence says what it does here.
- Goals: “a DASH manifest” is the only place with the word “manifest”. The section calls it a list or MPD. This is one word for the lead to change if the goals are touched anyway.
- Project: “This Linux run” means the test run of the authors. Clear enough, because the next sentence says what was not run on a Mac.
- Project, live window: the extra line `#EXT-X-DISCONTINUITY` is only named in the answers. That is what the reader is asked to find.

## What the lead did with it

All corrections went in, with two changes in `streaming`:

- `webrtc`: “could overload your connection” instead of “could overload your upload”.
- Goals: “a DASH description (MPD)” instead of “a DASH manifest”.
