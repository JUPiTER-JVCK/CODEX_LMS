# Research brief: Video: Frames and Codecs

Job R3. Sources read **28 December 2026** (UTC). **[TESTED]** means `video-checks.py` computes it, or a run on the Linux research machine (Python 3.12, ffmpeg 6.1.1) showed it. No Mac was used: every Mac step is **NOT RUN**. The labs are not built.

## 1. Identity

- **ID** `video`. **Title** Video: Frames and Codecs. **Subtitle** Still pictures, a clock, and the art of not storing them.
- **Part** `algo`, `file='0336-video.gm'`, `after='images'`, directly before `machine`. **Level** intermediate.
- **Needs** `images`, `sound`, `codes`.
- **Time** **120 minutes**; the project's 90 minutes are outside it.
- **Rows** Video, Analog video, Frame rate, Transmission bit rate, Audio and video synchronization, Video coding formats, Encoder, Video codec, Uncompressed video.

Formula of `tools/restructure.py`: 200 words or 6 non-empty code lines a minute, `run` 0.5, lab 5, `py` 12, `think` 5, question 1.

| Item | Amount | Minutes |
| --- | --- | --- |
| Words drafted below | about 2,500 | 12.5 |
| Code lines printed below, pictures included | about 50 | 8 |
| `run` blocks | 6 | 3 |
| Labs | 5 | 25 |
| `py` exercises | 3 | 36 |
| `think` exercises | 4 | 20 |
| Checkpoint questions | 10 | 10 |

The checks file counts words and lines from section 4 itself: 115, shown in fives as 115. The finished chapter adds lab lead-ins and sentences around the output, about 800 words and 4 minutes: **about 120** **[TESTED]**. No merge or split.

### Words by section

`video-checks.py` prints the exact table (words, code lines, run blocks for each section). Labs sit in `frames`, `interlace`, `key-frames`, `quality` and `sync`; the other practice sits in `practice`.

## 2. Already in the book

| Home | What it teaches | What `video` does |
| --- | --- | --- |
| [formats#everyday](#formats/everyday) | MP4 boxes, `moov`, `mdat`, fast start; its lab already names `avc1`, `stts`, `stsz`, `stss` (key frames) on a one-second clip | links; reuses that clip's numbers |
| [formats#jpeg](#formats/jpeg) | YCbCr, 4:2:0, blocks, DCT, quantisation | links |
| [codes#lossy](#codes/lossy) | three sentences and the lab `interframe`: block matching, motion vectors, P-frames, residual | becomes the home of prediction; does **not** rebuild that lab |
| [codes#huffman](#codes/huffman) | short codes; Reed-Solomon in the same chapter | links |
| [hdmi#timing](#hdmi/timing), [#chroma](#hdmi/chroma) | blanking, pixel clock, TMDS 8b/10b, payload 11.944 Gbit/s, subsampling, HDR video | links; uses the figures |
| [networks#performance](#networks/performance) | bandwidth, throughput, goodput, jitter | links |
| [rfdev-alfa#phy](#rfdev-alfa/phy) | a link rate built from coding rate and symbol time | links |
| [opencv](#opencv/pixels) | frames as arrays; `VideoCapture` | nothing repeated |
| `images`, `sound` | grid, transfer function, colour; sampling, lossy audio, bit rate of sound | links |

**`video` becomes the home of:** frame and frame rate, motion portrayal, interlacing, analogue video as history, uncompressed data rate, gross against net bit rate, video coding format against codec against container, encoder against decoder, key frames and prediction, quality against size, presentation timestamps and lip sync.

A search of every chapter found no other teaching of these. `css` mentions "full frame rate" and `@keyframes` (a different "key frame"); `net-reach` and `tcp` mention video calls only as an example.

**Neighbours, one sentence each, not linked:** `streaming` (segments, HLS, DASH, RTP, buffering, live latency), `screens` (what a panel does between frames, HDTV formats, resolution, aspect ratio), `ble` (Bluetooth video).

## 3. After this chapter the reader can

1. Turn a frame rate and a shutter time into frame duration, jump and blur.
2. Say what a field is and why woven fields comb.
3. Say how composite, component and VGA carried a picture.
4. Work out the data rate of uncompressed video, and tell gross from net bit rate.
5. Separate coding format, encoder, decoder and container.
6. Say which frames a decoder needs to show one frame.
7. Predict what happens to size and quality at a fixed quality or a fixed bit rate.
8. Read timestamps and judge a lip-sync error.

## 4. Sections

Put each term in bold where first explained. Nothing moves or sounds by itself.

### Opening (no ID)

**Draft.** A phone films one minute of its garden. Written out pixel by pixel, that minute would be several gigabytes. The file is a tiny fraction of that, and it plays with the bark exactly on the dog's open mouth. [Digital Images](#images) made one picture out of numbers, and [Sound](#sound) did the same for air. This chapter puts pictures in a row, throws most of the numbers away, and keeps the row on time.

### `frames` - Frames and frame rate: motion from still pictures

**Draft.** **Video** is a series of still pictures, shown one after another. Each picture is a **frame**, and the number of frames a second is the **frame rate**. At 25 frames a second each one lasts 40 ms.

The international rules for ultra-high definition list 24, 25, 30, 50, 60, 100 and 120 frames a second, and three rates divided by 1.001. Film production uses 24. Broadcasting grew up as two families, around 50 and around 60.

Three things can go wrong with motion. **Flicker**: a large area visibly blinks because pictures arrive too seldom. **Jerkiness**: a moving thing jumps from place to place. **Motion blur**: the camera's shutter stays open while the thing moves, so it is smeared. An object at 960 pixels a second moves 40 pixels between frames at 24 frames a second, and 20 at 48. With the shutter open for half of each frame, the smear is half the jump. More frames shrink both. A shorter shutter shrinks the smear and leaves the jump, so the motion can look more like a row of separate pictures.

Old rates have to be fitted to new ones. A 24-frame film shown in a 60 system is spread over fields (the next section), three, then two, then three: the **3:2 pull-down**. In a 25 system it is often just played 4% fast, so a two-hour film ends after 115.2 minutes.

```python
film = "ABCD"                      # four film frames
fields = "".join(f * (3 if i % 2 == 0 else 2) for i, f in enumerate(film))
print(fields, len(fields))
print(24 * len(fields) / len(film), "fields a second")
print(round(2 * 60 * 24 / 25, 1), "minutes")
```

```output
AAABBCCCDD 10
60.0 fields a second
115.2 minutes
```

**Analogy.** A flip book: flip slowly and you see drawings, flip fast and you see a runner.

**Picture.** A ball at the same speed, filmed twice: four sharp balls far apart, and eight smeared balls close together.

**Claims.** Flicker, blur, jerkiness and their dependence on speed and shutter [SOURCE 1]. Rate list [SOURCE 2]. 24-frame production, 3:2 pull-down, faster playback at 25 [SOURCE 3]. Arithmetic and output [TESTED].

### `interlace` - Interlacing: half a picture at a time

**Draft.** A picture tube needed 50 or 60 refreshes a second to hide flicker, and sending that many whole pictures cost too much. The answer was **interlacing**. Send the odd lines, then the even lines. Each half is a **field**, and two fields make one frame. So a "50i" signal carries 50 fields, or 25 frames, a second. Sending whole pictures is **progressive** scanning.

```ascii
line 0  ████......      field A (time 0): even lines
line 1  ..████....      field B (20 ms later): odd lines
line 2  ████......
line 3  ..████....
```

The catch is in the second line of that picture. The two fields were captured at different moments. Put them together as they are, called **weave**, and a moving edge turns into a comb. Fill each missing line from the lines above and below instead, called **bob**, and the comb goes, but fine horizontal detail goes with it. Converting interlaced video for a progressive screen is **deinterlacing**. Better methods look for motion and choose region by region.

**Analogy.** Two people paint alternate fence boards from the same photograph of a walking cat, one a moment later than the other.

**Picture.** The weave, bob and blend results side by side.

**Claims.** Field and frame, capture at different times [SOURCE 7]. Interlace ratio 2:1 [SOURCE 4]. Flicker on picture tubes as the reason [SOURCE 3]. Weave and bob [SOURCE 11, SOURCE 12]. The cost argument is the usual account and is not needed by any practice [UNVERIFIED].

### `analog` - Analogue video: before the numbers

**Draft.** Before video was numbers, a camera scanned the scene line by line and sent a voltage that followed the brightness. Pulses in the same signal told the receiver where each line and each field began. **Blanking**, the pause between lines and between frames, survives in [HDMI timing](#hdmi/timing).

**Composite video** puts everything in one signal: brightness, two colour-difference signals carried on a higher frequency, and the sync pulses. In the United States system colour had to fit a signal designed for black and white. The rules tied the line and field rates to the colour frequency, and the field rate came out at 59.94 instead of 60. That is where 29.97 frames a second comes from.

```python
colour = 63 / 88 * 5_000_000       # colour frequency, Hz
line = colour * 2 / 455            # lines a second
field = line * 2 / 525             # fields a second
print(round(line, 3), round(field, 4), round(field / 2, 5))
print(round(30000 / 1001, 5))
```

```output
15734.266 59.9401 29.97003
29.97003
```

**Component video** keeps brightness and the two colour differences on three separate wires. **VGA**, the old computer monitor connector, sends red, green and blue as three analogue voltages, with two more wires for horizontal and vertical sync. Fewer mixed signals mean less colour bleeding into detail.

Digital television began by sampling these voltages. ITU-R BT.601 takes 13.5 million brightness samples a second and keeps 720 of them on each line, for both the 525-line and the 625-line families.

**Analogy.** Composite is a soup: everything arrives, and you must strain it apart. Component is the same food on three plates.

**Picture.** One scan line as a voltage trace: sync pulse, short colour burst, picture, next pulse.

**Claims.** 525 lines, 2:1, rates, luminance plus two chrominance components [SOURCE 4]; the rules were in force on 1 January 2024 and have since been removed. VGA signals [SOURCE 6]. 13.5 MHz and 720 [SOURCE 5]. Component coding [SOURCE 5]. The picture's colour burst is drawing detail: builder omits it unless sourced [UNVERIFIED]. Output [TESTED].

### `raw` - Uncompressed video: count the bytes

**Draft.** **Uncompressed video** stores every sample of every frame. The sum is a multiplication: width × height × bits per pixel × frames a second. Bits per pixel depend on [chroma subsampling](#hdmi/chroma). With 8-bit values, 4:4:4 needs 24, 4:2:2 needs 16 and 4:2:0 needs 12. So a 1920 × 1080 frame in 4:2:0 is 3,110,400 bytes.

```python
for w, h, fps in (1280, 720, 25), (1920, 1080, 25), (3840, 2160, 60):
    bps = w * h * 12 * fps          # 8-bit 4:2:0
    print(f"{w}x{h} at {fps}: {bps / 1e6:.0f} Mbit/s, {bps * 60 / 8 / 1e9:.1f} GB a minute")
```

```output
1280x720 at 25: 276 Mbit/s, 2.1 GB a minute
1920x1080 at 25: 622 Mbit/s, 4.7 GB a minute
3840x2160 at 60: 5972 Mbit/s, 44.8 GB a minute
```

Cameras, editing desks and display cables do work with uncompressed or lightly compressed pictures, because decoding and re-encoding costs time and quality. Storage and broadcasting cannot afford to.

**Analogy.** Posting a film as one photograph per envelope, 25 envelopes a second.

**Picture.** Three bars to scale: raw 1080p, a broadcast channel, a phone recording (label the last two "compressed").

**Claims.** Arithmetic and output [TESTED]. Bits per pixel follow from the subsampling in `hdmi` [TESTED].

### `bit-rate` - Gross and net: what a link sends and what it delivers

**Draft.** A **bit rate** is bits per second. For anything sent over a cable or a radio there are two. The **gross bit rate** counts every bit on the link. Some of those bits are there to keep the receiver in step or to repair errors. What is left for your data is the **net bit rate**.

You have met one case. For 4K at 60 Hz, [HDMI](#hdmi/timing) puts 17.82 Gbit/s on the wire. Its line code sends 10 bits for every 8, leaving 14.256. Blanking takes part of that, and the visible picture is 11.944.

Terrestrial digital television (DVB-T) spends more on repair, because radio is noisy. It uses two error-correcting codes, one inside the other. One common setting:

```python
carriers, bits, symbol = 6048, 6, 896e-6 * (1 + 1 / 32)   # data carriers, bits each, seconds
gross = carriers * bits / symbol
net = gross * 7 / 8 * 188 / 204                            # inner code, then Reed-Solomon
print(round(gross / 1e6, 2), round(net / 1e6, 2))
```

```output
39.27 31.67
```

31.67 Mbit/s is the figure in the standard's own table. Uncompressed 1920 × 1080 at 25 frames needs 622. One picture alone would have to shrink twenty times.

Above the net rate there are still packet headers and pauses; [throughput and goodput](#networks/performance) take over there. A video file also states a bit rate. It is an average: size in bits divided by duration. A moment of it can be far higher.

**Analogy.** A lorry's gross weight includes the lorry and the packing; you paid for the net.

**Picture.** One bar cut into picture data, blanking or headers, error correction, line code.

**Claims.** HDMI figures from `hdmi#timing` and arithmetic [TESTED]. DVB-T carriers, symbol time, codes, "net bit rates are given after the Reed-Solomon decoder", 31.67 [SOURCE 13]. Gross 39.27 is computed here from data carriers only [TESTED].

### `codecs` - Coding formats, encoders and decoders

**Draft.** A **video coding format** is a written agreement about what the compressed bits mean. H.264 (first published 2003), H.265, also called HEVC (2013), and AV1 are three.

An **encoder** turns pictures into such bits. A **decoder** turns the bits back into pictures. A **codec** is the pair, or the program or circuit that does the job. (In [Sound](#sound), "codec" was also a chip.)

The surprise is what the agreement leaves out. The H.264 text says how to decode. It does not say how to encode: which earlier block to copy, or how coarsely to round, is the encoder's choice. So two encoders can both write correct H.264 and give very different pictures at the same size. A decoder cannot tell which one it is reading.

| Format | Published by | Largest block it starts from |
| --- | --- | --- |
| H.264 | ITU-T and ISO/IEC | 16 × 16 |
| H.265 (HEVC) | ITU-T and ISO/IEC | 64 × 64 |
| AV1 | Alliance for Open Media | 128 × 128 |

Newer formats mostly offer more choices to the encoder: bigger blocks for flat sky, more ways to predict. That usually buys smaller files with more computing.

Formats can be covered by patents. The H.264 text itself warns that implementing it may require them, and Via LA says it offers a licence for a pool of AVC (H.264) patents. The Alliance for Open Media publishes its own patent licence for AV1, royalty-free with conditions. Those are the owners' statements as read in December 2026. This book gives no legal advice.

**Analogy.** Sheet music fixes what the notes mean; it does not make every orchestra equally good at arranging a tune.

**Picture.** Pictures → encoder (many boxes, "free to choose") → one bit stream → decoder (one box, "fixed").

**Claims.** Encoder "not specified" [SOURCE 7, SOURCE 8]. AV1 defines bitstream and decoding [SOURCE 9]. Block sizes [SOURCE 7, 8, 9]; for H.265 the 64 is the limit of its profiles. "Usually buys smaller files" is a general statement, no figure [UNVERIFIED, used by no practice]. Patents [SOURCE 7, 21, 22].

### `containers` - A container is not a codec

**Draft.** A video file is a parcel. The **container** says what is inside and where: which tracks (picture, sound, subtitles), which coding format each uses, how large each sample is and when to show it. A **sample** here is one encoded frame or one block of sound. MP4 and QuickTime's `.mov` are containers built from boxes, which [Everyday files](#formats/everyday) takes apart. Matroska (`.mkv`) is another, and WebM is built on it.

So `.mp4` does not say which codec is inside. An MP4 can hold H.264 (marked `avc1`), H.265 (`hvc1`) or AV1 (`av01`). Renaming a file changes neither. Moving the same samples into another container, **remuxing**, loses nothing. **Transcoding** decodes and encodes again, and a lossy encoder loses a little more each time.

```ascii
clip.mp4
 ├─ moov : index   track 1: avc1, sizes, times, key frames
 │                 track 2: mp4a, sizes, times
 └─ mdat : data    [v][v][a][v][v][a] ...
```

**Analogy.** A lunch box does not tell you the recipe.

**Claims.** Boxes and marks [SOURCE 16] and `formats`; `av01` [SOURCE 10]; Matroska [SOURCE 14]; WebM [SOURCE 15]. Remux keeps samples identical [TESTED, project copy E].

### `key-frames` - Key frames and prediction

**Draft.** Neighbouring frames are nearly the same, so an encoder predicts and stores only the miss. [Lossy compression](#codes/lossy) has a lab that shows the search: cut the frame into blocks, find where each block was before, store that offset (a **motion vector**) and the small leftover (the **residual**). The residual is transformed and rounded as in [JPEG](#formats/jpeg).

A part of a picture coded on its own is **intra**; one predicted from another picture is **inter**. In the usual names:

- An **I-frame** uses only itself.
- A **P-frame** predicts from pictures decoded before it, and may still code a difficult block on its own.
- A **B-frame** may predict from two pictures, often one before and one after it in time.

A **key frame** is one where a decoder can start. Everything from one key frame to the next is a **group of pictures**. To show a frame you must decode the chain that leads to it. That is why jumping into a film takes a moment, and why one damaged packet can smear the picture until the next key frame. Frequent key frames mean quick jumps and quick recovery, and a bigger file.

```ascii
show order    I   B   B   P   B   B   P
              ▲___┘   └___▲___┘   └___▲
decode order  I   P   B   B   P   B   B
```

The encoder's search, in one line of pixels:

```python
prev = [0, 0, 9, 7, 5, 0, 0, 0, 0, 0, 0, 0]
cur  = [0, 0, 0, 0, 9, 7, 5, 0, 0, 0, 0, 0]     # the shape moved 2 to the right
def miss(v): return sum(abs(cur[i] - prev[i - v]) for i in range(4, 8))
print(min(range(-3, 4), key=miss), [miss(v) for v in range(-3, 4)])
```

```output
2 [21, 21, 21, 15, 16, 0, 16]
```

**Analogy.** "Same as yesterday, but the chair moved left" works until you lose yesterday.

**Picture.** A row of frames with arrows back to what each needs.

**Claims.** I, P, B, IDR, motion vector, residual, decode order [SOURCE 7]. Key frame as a starting point [SOURCE 16]. A B-picture may use any two earlier-decoded pictures; "before and after" is the common case [SOURCE 7]. Output [TESTED].

### `quality` - Quality against size

**Draft.** Where is information lost? Mostly in one step: dividing by a step size and rounding. In H.264 the **quantisation parameter** sets that step. A small step keeps detail and costs bits. A large one leaves mostly zeros, and in the end you see blocks and smeared texture.

An encoder is told what to hold steady.

- **Constant quality.** Keep the rounding about the same and let the size follow the scene. A still wall costs little; confetti costs a lot. The `x264` encoder calls its version **CRF**.
- **Target bit rate.** Keep the size about the same and let the quality follow the scene. This suits a link with a fixed net rate.

Size then follows from one multiplication: average bit rate × duration. A 90-minute film at 4 Mbit/s is 2.7 GB, whatever its width and height. More pixels or more frames at the same rate leave fewer bits for each.

Encoding can also be done in two passes: look through the whole film first, then spend bits where they are needed.

**Analogy.** A removal van: fix the care taken and the number of trips varies, or fix the trips and the care varies.

**Picture.** Two graphs over the same clip: flat quality with a spiky size, and the reverse.

**Claims.** Quantisation in the transform domain, quantisation parameter [SOURCE 7]. CRF and average bit rate options [SOURCE 17]. 2.7 GB [TESTED]. Two passes [SOURCE 17].

### `timestamps` - Time in a file: stamps and decode order

**Draft.** A file does not rely on "play them one after another". It counts time in ticks, a **time scale** of so many to the second, and gives each sample a duration. Add the durations and you have when each sample is decoded. If B-frames make the stored order differ from the show order, a second table says how much later each one is shown. That time is the **presentation timestamp**. An **edit list** can hold a whole track back.

The one-second clip in [Everyday files](#formats/everyday) has eight frames. Here are their show times and sizes, in the order stored:

```python
shown = [0, 500, 250, 125, 375, 625, 750, 875]      # milliseconds, in stored order
size  = [1237, 57, 48, 38, 40, 41, 29, 37]          # bytes
for t, number, s in sorted(zip(shown, range(1, 9), size)):
    print(f"{t:3} ms  stored as number {number}  {s:4} bytes")
print(sum(size), "bytes instead of", 96 * 64 * 3 // 2 * 8)
```

```output
  0 ms  stored as number 1  1237 bytes
125 ms  stored as number 4    38 bytes
250 ms  stored as number 3    48 bytes
375 ms  stored as number 5    40 bytes
500 ms  stored as number 2    57 bytes
625 ms  stored as number 6    41 bytes
750 ms  stored as number 7    29 bytes
875 ms  stored as number 8    37 bytes
1527 bytes instead of 73728
```

One frame is large and the rest are tiny. Be fair to the large one: 691 of its 1,237 bytes are a note in which the encoder wrote its own settings. The picture itself is 546 bytes, against 9,216 uncompressed.

Frames do not all have to last equally long. A file with **variable frame rate** gives them different durations, and its "frames per second" is only an average.

**Analogy.** A recipe printed in the order you shop, with the serving time written beside each dish.

**Picture.** Two rows, stored and shown, joined by crossing lines.

**Claims.** Time scale, durations, composition offsets, edit list [SOURCE 16]. Decode order against output order [SOURCE 7]. All figures read from the book's `sunrise.mp4` [TESTED].

### `sync` - Keeping sound and picture together

**Draft.** Picture and sound are separate tracks on separate hardware. They stay together only because both carry times on one timeline. A player usually follows the sound's clock and shows each frame when its time comes, since a repeated or dropped frame is less obvious than a gap in sound.

Two things break **lip sync**. A fixed delay: one path takes longer, such as heavy picture processing or a long [audio buffer](#sound). Or drift: two devices record with clocks that do not quite agree, and the gap grows all the time.

Viewers are not equally strict in both directions. In ITU tests an error was noticed at about 45 ms when the sound came early and 125 ms when it came late; it stopped being acceptable at about 90 ms and 185 ms. Late sound is what nature does: at 343 m/s it takes about 3 ms for every metre. Broadcasters aim tighter: the European Broadcasting Union recommends, end to end, no more than 40 ms early or 60 ms late.

To fix a fixed delay, delay whichever arrives first. To fix drift, stretch or resample one track; moving its start repairs one moment only.

**Analogy.** Two clocks set at noon. One offset is a clock set wrong; drift is a clock that runs fast.

**Picture.** A timeline with a window around zero, wider on the "late" side.

**Claims.** 45/125/90/185 ms [SOURCE 19]. EBU 40/60 ms [SOURCE 20]. Audio as the usual master clock [SOURCE 18]; the reason given is the usual explanation [UNVERIFIED, used by no practice]. Speed of sound from `sound#waves`.

### `mistakes` - Common mistakes

**Draft.** Reading `.mp4` as the name of a codec. Comparing file sizes without comparing durations and frame rates. Expecting a higher bit rate on a second encoding to bring detail back. Using the gross rate to plan what will fit. Cutting a file between key frames without re-encoding and expecting it to start cleanly. Fixing drift by shifting the start.

### `practice` - Practice

The exercises, checkpoint and project of sections 6 and 7.

### `real` - See it for real

**Draft.** Choose a film you made yourself. These only read it.

```ascii
mdls -name kMDItemCodecs -name kMDItemDurationSeconds -name kMDItemVideoBitRate -name kMDItemPixelWidth clip.mov
```

In QuickTime Player, open the file and choose Window, then Show Movie Inspector (Command-I). Divide the video bit rate into the uncompressed figure for that size. That is your compression ratio.

**Claims.** Inspector [SOURCE 23]; `mdls` keys [SOURCE 24]. **NOT RUN.**

### `glossary-and-next-steps` - Key terms and what comes next

**Draft.** In short: video is frames on a clock. Uncompressed, it is too large to keep, so encoders predict each frame from others and round what is left. The container holds the result with its times. Gross rates promise more than a link delivers, and lip sync is a matter of timestamps.

Sound and pictures are numbers, and a clock keeps them together. Something did all that arithmetic. Next: [Inside the Machine: From One Switch to a Program](#machine) builds it from one kind of switch.

**Terms.** frame (video), frame rate, field, interlacing, composite video, component video, uncompressed video, gross bit rate, net bit rate, video coding format, encoder, decoder, video codec, container format, remuxing, key frame, group of pictures, I-frame, P-frame, B-frame, motion vector, presentation timestamp, lip sync.

## 5. Labs

One widget each in `src/ws-video.js`, on `window.__v3lab`. Offline, synthetic data computed in the page, keyboard, 390 px, light and dark. Each drawing has a text equivalent. No sound and nothing that flashes. Choices are shuffled.

### `lab-video-motion` (`vidmotion`), in `frames`

- **Evidence:** one second as a still strip with every captured position; frame time, jump and blur in pixels. An optional Play button moves a dot; with reduced motion it is absent and the strip says the same.
- **Controls:** 12, 24 or 48 frames a second; 240 or 960 px/s; shutter open half or all of the frame time. Jump = speed / rate; blur = speed × open time.
- **Question:** "An object moves at 600 px/s, filmed at 25 frames a second with the shutter open half of each frame. How long is the smear in one frame?"
- **Right:** 12 px.
- **24 px:** "That is the jump between frames. The shutter was open for only half of it."
- **6 px:** "Half once, not twice: 600 × 0.02 s."
- **0 px:** "The object moves while the shutter is open, so the frame records a smear."

### `lab-video-fields` (`vidfields`), in `interlace`

- **Model:** 32 × 16 grid; a vertical bar 6 wide and a one-row horizontal line on row 11. Field A takes even rows at time 0, field B odd rows 20 ms later. Weave interleaves. Bob (field A only) fills each odd row with the rounded-down mean of the rows above and below (the last copies the one above). Blend averages each woven row with the next.
- **Evidence:** the grid with row parity marked; offset between the bar on even and odd rows; whether the thin line survives.
- **Controls:** bar speed 0, 1, 2 or 4 columns per field; weave, bob or blend.
- **Question:** "A car crosses 500 pixels a second in 50-field video. After weaving, how far apart are its edge on one line and on the next?"
- **Right:** 10 px.
- **20 px:** "That is the distance in one frame time. Neighbouring lines are one field apart."
- **0 px:** "Weave puts the lines back in place, not back in time."
- **500 px:** "That is a whole second of travel."

### `lab-video-gop` (`vidgop`), in `key-frames`

- **Model:** 24 frames. Key frame every 4, 12 or 24. With B-frames on, inside a group positions 0, 3, 6, … and the group's last frame are I or P, the others B using the nearest I or P on each side; nothing uses a B. **Invented** sizes, labelled: I 100, P 30, B 15 units.
- **Evidence:** typed frames with arrows, total size, stored order, frames decoded to show the chosen one, frames spoiled by the lost one.
- **Controls:** key interval; B-frames on or off; "show frame" 0 to 23; "lose frame" none or 0 to 23.
- **Question:** "A file has a key frame every 120 frames, starting at frame 0, and only P-frames between. How many frames must be decoded to show frame 250?"
- **Right:** 11.
- **251:** "No need to start at the beginning. Start at the last key frame."
- **10:** "Frames 240 to 250 include both ends."
- **131:** "There is another key frame at 240."

### `lab-video-quality` (`vidsize`), in `quality`

- **Model:** a toy codec, labelled as such, on twelve 32 × 24 grey frames; the exact scene and rules are `toy_frame()` and `toy_code()` in `video-checks.py`: frames 0-3 still, 4-7 a bright square moving, 8 a cut to a new still scene. Each frame is the rounded difference from the last decoded frame; a 4 × 4 block of zeros costs one bit; no motion search.
- **Evidence:** bytes and mean error for each frame as bars; original and decoded thumbnails of a chosen frame.
- **Controls:** fixed step 4, 16 or 64; or a budget of 100, 250 or 500 bytes a frame (smallest step that fits); frame to view. With step 16: still frames 6 bytes, the cut 628, error about 4. With 250 bytes: the cut's error jumps to 31.2 and sharpens over the next frames [TESTED].
- **Question:** "Snow starts to fall in front of a still house. The encoder holds quality constant. Compared with the house alone, what happens?"
- **Right:** "The bit rate rises a lot; the quality stays about the same."
- **Bit rate the same, picture worse:** "That is what holding the bit rate does."
- **Almost no change, the house is still:** "Every flake that moved is a new difference to store."
- **Bit rate falls, snow hides detail:** "The encoder is not your eye. It has to store the flakes."

### `lab-video-sync` (`vidsync`), in `sync`

- **Evidence:** picture and sound ticks on one timeline; the gap in ms and in frames at 25 a second; "early" or "late"; BT.1359 verdict in words.
- **Controls:** starting offset 200 ms early, 100 early, 0, 40 late or 100 late; sound clock fast by 50, 200 or 1,000 parts in a million; 1, 10 or 60 minutes in. Gap (late positive) = start + ppm × time.
- **Question:** "A recorder's sound clock runs 100 parts in a million fast. It starts in step, and playback uses the nominal rate. After 40 minutes, where is the sound?"
- **Right:** 240 ms late.
- **240 ms early:** "A fast clock makes too many samples. Playing them takes longer."
- **24 ms late:** "One part in ten thousand of 2,400 s is 0.24 s."
- **Still in step:** "The file trusts the clock that was wrong."

## 6. Project: `video-project`, "Six copies of one clip: what was done to each?"

Core, 90 minutes. Skills: MP4 boxes, timestamps, hashing, `mdls`, QuickTime Player.

**Supplied** in `labs/video/`: `original.mov` (160 × 120, 24 frames a second, 3 s, H.264 with 16-bit mono PCM sound; a square turns white and a beep starts at 1 s and at 2 s) and `a.mov` to `e.mov`. All synthetic, made by `make.py` (copy `make()` from the checks file), which needs ffmpeg with `libx264` once, at build time. The reader needs no ffmpeg. About 386 KB in all. Start with the volume low.

| Copy | What was done | Evidence [TESTED] |
| --- | --- | --- |
| original | | 72 frames, 3 key frames, 17,809 video bytes, beep at 1.000 s |
| A | 9 frames dropped, times kept | 63 frames; durations of 1/24 and 1/12 s; average 21 |
| B | one key frame only | 1 key frame; 11,810 bytes; frame 71 needs 72 decodes, not 24 |
| C | sound track held back | empty edit of 0.5 s; beep at 1.500 s, square still at 1 s |
| D | squeezed | 3,972 video bytes; fine texture gone |
| E | index moved to the front | `moov` before `mdat`; every video sample identical. Nothing is wrong |

**Steps** (the project's `H3`s):

1. **Collect.** `shasum -a 256 *.mov`, `ls -l`.
2. **Look and listen.** Play all six. Note what your eyes and ears catch. Open the Movie Inspector and run the `mdls` line (both NOT RUN).
3. **Measure.** Complete `facts.py`. The starter gives the box walker (`boxes`, `find`, `table` from the checks file). The reader reads `stts` (frames, durations), `stss` (key frames), `stsz` (bytes), `elst` (delay) and the first loud PCM sample, and hashes the video samples.
4. **Name each fault** with one number, and say what the eye would have missed.
5. **Repair C.** In a copy, find the audio track's `elst` entry whose media time is -1 and write zero over its 4-byte duration. Measure again: beep at 1.000 s [TESTED with the script and ffmpeg 6.1.1; QuickTime NOT RUN].
6. **Report**, including which faults cannot be repaired (A and D: the information is gone; B only by encoding again).

Optional, NOT RUN: `avconvert --source original.mov --preset PresetLowQuality --output small.mov`, then measure it.

Without a Mac, steps 1 (another hash tool), 3, 4 and 5 run on any Python 3. **Pass:** all six measured, five findings and E cleared, C repaired.

## 7. Practice

### Exercises

**`video-ex-raw`** (py) "Count the bits": `bits_per_second(w, h, fps, sampling, depth)`.

```solution
def bits_per_second(w, h, fps, sampling, depth):
    return round(w * h * {"4:4:4": 3, "4:2:2": 2, "4:2:0": 1.5}[sampling] * depth * fps)
```

Checks: (1920, 1080, 25, "4:2:0", 8) is 622,080,000; (1920, 1080, 30, "4:2:2", 10) is 1,244,160,000.

**`video-ex-search`** (py) "Find where it went": `best_shift(prev, cur, start, size, reach)`.

```solution
def best_shift(prev, cur, start, size, reach):
    def miss(v):
        return sum(abs(cur[i] - prev[i - v]) for i in range(start, start + size))
    fits = [v for v in range(-reach, reach + 1) if 0 <= start - v and start - v + size <= len(prev)]
    return min(fits, key=lambda v: (miss(v), abs(v)))
```

Checks: the run block's lists give 2; equal lists give 0.

**`video-ex-times`** (py) "When is each frame shown?": `shown(durations, offsets, start, scale)` returns seconds in stored order.

```solution
def shown(durations, offsets, start, scale):
    t, out = 0, []
    for d, o in zip(durations, offsets):
        out.append((t + o - start) / scale)
        t += d
    return out
```

Check: `[2048] * 8`, `[4096, 10240, 4096, 0, 2048, 4096, 4096, 4096]`, 4096, 16384 gives the run block's times.

**`video-ex-jump`** (think) Jumping around one file is slow, another instant. Both use H.264. Why? *Key frames are far apart in the slow one.*

**`video-ex-rename`** (think) A player refuses `clip.mov`; a friend renames it `clip.mp4`. Will it help? *The codec inside is unchanged. Find which codec it is first; transcode if need be.*

**`video-ex-channel`** (think) How many 8 Mbit/s programmes fit in 31.67 Mbit/s, and why not use 39.27? *Three; the difference is error correction.*

**`video-ex-late`** (think) A television's picture processing adds 100 ms; sound goes straight to a soundbar. Fix? *Sound is 100 ms early: delay the sound, or switch the processing off.*

### Checkpoint `video-check` (right answer first)

1. At 25 frames a second a frame lasts: 40 ms / 25 ms / 4 ms.
2. A field is: every other line of a picture / half the width / one colour.
3. Composite video carries: brightness, colour and sync in one signal / three colours on three wires / numbers.
4. 8-bit 4:2:0 uses per pixel: 12 bits / 24 / 8.
5. The net bit rate is: what remains for data after line code and error correction / every bit sent / the file size.
6. The H.264 standard fixes: how to decode the bits / how to search for motion / how good a picture looks.
7. MP4 is: a container / a codec / a resolution.
8. A decoder can start at: a key frame / any P-frame / any B-frame.
9. At constant quality a busier scene: raises the bit rate / lowers the frame rate / changes nothing.
10. Viewers notice sooner: sound early / sound late / both the same.

## 8. Build spec

**Create:** `chapters/ch_video.py` (`part='algo'`, `file='0336-video.gm'`, `after='images'`, `needs=['images','sound','codes']`), `src/ws-video.js`, `src/ws-9-art-video.js` (a strip of frames, one whole and the rest as small arrows), `src/video.add.css`, `labs/video/` (`make.py`, six `.mov`, `facts.py` starter), `test/video.py`. Ship the files through the existing `wavedl` widget.

**New IDs:** sections `frames`, `interlace`, `analog`, `raw`, `bit-rate`, `codecs`, `containers`, `key-frames`, `quality`, `timestamps`, `sync`, `mistakes`, `practice`, `real`, `glossary-and-next-steps`; labs `lab-video-motion`, `-fields`, `-gop`, `-quality`, `-sync`; `video-ex-raw`, `-search`, `-times`, `-jump`, `-rename`, `-channel`, `-late`; `video-check`; `video-project`.

**Links out:** `images`, `sound`, `formats`, `codes`, `hdmi`, `networks`, `machine`. Link `#images` and `#sound` without section IDs until those chapters are built.

**Links to add later:** `streaming` (from `containers` and `bit-rate`), `screens` (from `interlace` and `raw`), `ble`.

**Exact changes the lead makes** (same commit):

1. `data/placements.json`: add `video` to `move` (`{"part": "algo", "file": "0336", "section": ""}`) and to "Representing data" after `images`. `art` caption: "One whole picture, then mostly notes about what moved."
2. `images`, closing paragraph: replace its two sentences after "Next:" (the `machine` link) with `Next: [Video: Frames and Codecs](#video) puts such pictures one after another and gives them a clock.` This replaces "`images` closes on `machine`" in item 2 of images.md.
3. `chapters/ch_found_02_machine.py`, opening: no further change. images.md item 9 and the sound review already require `[Codes](#codes) showed how bits are written so that they take less space, or so that damage can be noticed.` If neither has landed, apply exactly that as the first sentence.
4. `chapters/ch_found_03_codes.py`, `#lossy`, after "The player has to go back to the last complete picture.": add `[Video](#video/key-frames) says which pictures those are.`
5. `chapters/ch_found_hdmi.py`, `#timing`, after "The payload is not the cable rate.": add `[Video](#video/raw) does this sum for any picture and frame rate.`
6. `data/base/networks.json`, `#performance`, after "**Goodput** is the useful part after overhead.": add `One layer down, a link has a [gross and a net bit rate](#video/bit-rate).`
7. `chapters/ch_found_formats.py`, `#everyday`, end of the MP4 bullet: add `[Video](#video/timestamps) reads the times in its index.`
8. Usual records: `dist/`, generated tables, counts.

No locked box changes. No chapter loses text.

**Possible erratum** (for `docs/restructure/errata.md`): the vendored lab `interframe` says that when a block finds no match the encoder codes an I-frame. H.264 also lets a P-frame code single blocks on their own [SOURCE 7]. It is "may", not "must".

## 9. Open questions for Gotti

1. `codes#lossy` keeps its motion lab and three sentences, and `video` explains prediction again in words, so the two-sentence rule is bent. Accept?
2. The six `.mov` files add about 515 KB to the built page (base64). Accept, or shorten the sound to 2 s?
3. Will you run `mdls`, the Movie Inspector, `avconvert` and the repaired C in QuickTime once on your Mac before release?
4. Approve the four added link sentences (section 8, items 4 to 7)?

## 10. Sources

All read 28 December 2026. Refused: `www.fcc.gov` (403); `support.apple.com` answered 429 for the QuickTime keyboard-shortcut page, which is therefore not used.

1. ITU-R BT.2246-7: https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BT.2246-7-2020-PDF-E.pdf
2. ITU-R BT.2020-2: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2020-2-201510-I!!PDF-E.pdf
3. ITU-R BT.709-6: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.709-6-201506-I!!PDF-E.pdf
4. US rules, 47 CFR 73.682, as on 1 January 2024: https://www.ecfr.gov/api/renderer/v1/content/enhanced/2024-01-01/title-47?part=73&section=73.682
5. ITU-R BT.601-7: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.601-7-201103-I!!PDF-E.pdf
6. Raspberry Pi, Hardware design with RP2040 (VGA example): https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf
7. ITU-T H.264 (06/2026): https://www.itu.int/rec/T-REC-H.264
8. ITU-T H.265 (01/2026): https://www.itu.int/rec/T-REC-H.265
9. AV1 Bitstream and Decoding Process Specification: https://aomediacodec.github.io/av1-spec/av1-spec.pdf
10. AV1 in ISO Base Media: https://aomediacodec.github.io/av1-isobmff/
11. Microsoft, VMRDeinterlacePrefs: https://learn.microsoft.com/en-us/windows/win32/api/strmif/ne-strmif-vmrdeinterlaceprefs
12. Microsoft, D3D11 video processor capabilities: https://learn.microsoft.com/en-us/windows/win32/api/d3d11/ne-d3d11-d3d11_video_processor_processor_caps
13. ETSI EN 300 744 V1.6.1: https://www.etsi.org/deliver/etsi_en/300700_300799/300744/01.06.01_60/en_300744v010601p.pdf
14. RFC 9559, Matroska: https://www.rfc-editor.org/rfc/rfc9559.txt
15. WebM Project: https://www.webmproject.org/about/
16. Apple, QuickTime File Format (time-to-sample, sync sample, composition offset and edit list atoms): https://developer.apple.com/documentation/quicktime-file-format
17. FFmpeg codecs, `libx264`: https://ffmpeg.org/ffmpeg-codecs.html
18. FFplay documentation: https://ffmpeg.org/ffplay.html
19. ITU-R BT.1359-1: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf
20. EBU R37: https://tech.ebu.ch/docs/r/r037.pdf
21. Alliance for Open Media Patent License 1.0: https://aomedia.org/license/patent-license/
22. Via LA, AVC/H.264: https://www.via-la.com/licensing-2/avc-h-264/
23. Apple, QuickTime Player, view information about a file: https://support.apple.com/guide/quicktime-player/view-information-about-a-movie-file-qtp65619118c/mac
24. Apple, `kMDItemCodecs` and neighbours: https://developer.apple.com/documentation/coreservices/kmditemcodecs
25. `avconvert` manual (third-party copy): https://keith.github.io/xcode-man-pages/avconvert.1.html
