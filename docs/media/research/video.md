# Research brief: Video: Frames and Codecs

Job R3, **28 December 2026**. **[TESTED]**: `video-checks.py`, on Linux with ffmpeg 6.1.1. Mac steps are **NOT RUN**; no lab is built.

## 1. Identity

- **ID** `video`. **Title** Video: Frames and Codecs. **Subtitle** Still pictures, a clock, and the art of not storing them.
- **Part** `algo`, `file='0336-video.gm'`, `after='images'`, before `machine`. **Level** intermediate. **Needs** `images`, `sound`, `codes`.
- **Time** **115 minutes**, plus 90 for the project.

`minutes()` on section 4, lab introductions and pictures included: 114.4, shown in fives as **115 minutes**.

Words/code lines/`run` blocks, then minutes: opening 69/0/0 0.3; frames 277/5/1+lab 7.7; interlace 189/4/0+lab 6.6; analog 211/8/1 2.9; raw 95/5/1 1.8; bit-rate 209/7/1 2.7; codecs 226/2/0 1.5; containers 154/4/0 1.4; key-frames 225/7/1+lab 7.8; quality 199/0/0+lab 6.0; timestamps 198/4/1 2.2; sync 219/3/0+lab 6.6; mistakes 59/0/0 0.3; practice 3/0/0+practice items 66.0; real 43/1/0 0.4; glossary-and-next-steps 41/0/0 0.2.

**Total** 2417/50/6 + 5 labs, 3 py, 4 think, 10 questions = **114.4**.

## 2. Already in the book

| Home | Linked, not repeated |
| --- | --- |
| [formats#everyday](#formats/everyday), [#jpeg](#formats/jpeg) | MP4 boxes, fast start; DCT, quantisation |
| [codes#lossy](#codes/lossy) | lab `interframe`, block matching: **not rebuilt** |
| [codes#huffman](#codes/huffman), [#repair](#codes/repair) | short codes; error-correcting codes |
| [hdmi#timing](#hdmi/timing), [#chroma](#hdmi/chroma) | blanking, payload, subsampling, HDR video |
| [networks#performance](#networks/performance) | throughput, goodput |
| [rfdev-alfa#phy](#rfdev-alfa/phy) | carriers × bits × coding rate ÷ symbol time |
| [rf-capstone#timeline](#rf-capstone/timeline) | offset against drift; owns `clock drift` |
| `images`, `sound` | grid; [sampling](#sound/sampling), [lossy audio](#sound/smaller), [buffers](#sound/path) |
| `screens` | resolution, aspect, HDTV, refresh rate, 1080i |

**`video` becomes the home of** frame rate and motion, interlacing, analogue video, uncompressed rate, gross and net bit rate, codec against container, key frames and prediction, quality against size, timestamps and lip sync. A search of every chapter found shared ground where this table says, and no other teaching.

**Neighbours:** `streaming` and `ble` get one unlinked sentence each.

## 3. After this chapter the reader can

Work out motion and data rates; explain combing, key frames and analogue connectors; separate gross from net, codec from container; predict size against quality; read timestamps; judge lip sync.

## 4. Sections

Bold each term.

### Opening (no ID)

**Draft.** A phone films one minute of its garden. Written out pixel by pixel, that would be several gigabytes. The file is a tiny fraction of that, and the bark lands on the dog's open mouth. [Digital Images](#images) made one picture out of numbers, and [Sound](#sound) did the same for air. This chapter puts pictures in a row, throws most of the numbers away, and keeps the row on time.

### `frames` - Frames and frame rate: motion from still pictures

**Draft.** **Video** is a series of still pictures, shown one after another. Each picture is a **frame**, and the number of frames a second is the **frame rate**. At 25 frames a second each one lasts 40 ms.

The international rules for ultra-high definition list 24, 25, 30, 50, 60, 100 and 120 frames a second, and four of them divided by 1.001 (24, 30, 60 and 120). Film production uses 24. Broadcasting grew up as two families, around 50 and around 60.

Three things can go wrong with motion. **Flicker**: a large area visibly blinks because pictures arrive too seldom. **Jerkiness**: a moving thing jumps from place to place. **Motion blur**: the camera's shutter stays open while the thing moves, so it is smeared. An object at 960 pixels a second moves 40 pixels between frames at 24 frames a second, and 20 at 48. With the shutter open for half of each frame, the smear is half the jump. More frames shrink both. A shorter shutter shrinks the smear and leaves the jump. A screen adds [a smear of its own](#screens/refresh).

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

**Before the lab.** It films a moving object for one second. Change rate, speed and shutter, and compare jump with smear.

**Analogy.** A flip book: flip slowly and you see drawings, flip fast and you see a runner.

**Picture.** Lab.

**Claims.** Motion faults [SOURCE 1]; rates [SOURCE 2]; pull-down [SOURCE 3]; [TESTED].

### `interlace` - Interlacing: half a picture at a time

**Draft.** A picture tube flickered unless it was redrawn 50 or 60 times a second. **Interlacing** reaches that rate with half the data: send the even lines, then the odd lines. Each half is a **field**, and two fields make one frame, so 50 fields carry 25 frames a second. Sending whole pictures is **progressive** scanning.

```ascii
line 0  ████......      field A (time 0): even lines
line 1  ..████....      field B (20 ms later): odd lines
line 2  ████......
line 3  ..████....
```

The catch is in the second line of that picture. The two fields were captured at different moments. Put them together as they are, called **weave**, and a moving edge turns into a comb. Fill each missing line from the lines above and below instead, called **bob**, and the comb goes, but fine horizontal detail goes with it. Converting interlaced video for a progressive screen is **deinterlacing**. A third way, **blend**, averages neighbouring lines and leaves a double image. [Television formats](#screens/tv-names) names the 1080i and 1080p pictures.

**Before the lab.** It builds a picture from two fields of a moving bar. Change the speed and the method.

**Analogy.** Two people paint alternate fence boards from the same photograph of a walking cat, one a moment later than the other.

**Picture.** Above.

**Claims.** Fields [SOURCE 7]; 2:1 [SOURCE 4]; flicker [SOURCE 3]; weave, bob [SOURCE 11, 12].

### `analog` - Analogue video: before the numbers

**Draft.** Before video was numbers, a camera scanned the scene line by line and sent a voltage that followed the brightness. Pulses in the same signal told the receiver where each line and each field began. **Blanking**, the pause between lines and between frames, survives in [HDMI timing](#hdmi/timing).

**Composite video** puts everything in one signal: brightness, two colour-difference signals carried on a higher frequency, and the sync pulses. In the United States system colour had to fit a signal designed for black and white. The rules tied the line and field rates to the colour frequency, and the field rate came out at 59.94 instead of 60. That is where 29.97 frames a second comes from.

```python
colour = 63 / 88 * 5_000_000       # colour frequency, Hz
line = colour * 2 / 455            # lines a second
field = line * 2 / 525             # fields a second
print(round(line, 3), round(field, 4), round(field / 2, 5))
```

```output
15734.266 59.9401 29.97003
```

**Component video** keeps brightness and the two colour differences as three separate signals. **VGA**, the old computer monitor connector, sends red, green and blue as three analogue voltages, with two more wires for horizontal and vertical sync.

Digital television began by [sampling](#sound/sampling) these voltages. ITU-R BT.601 takes 13.5 million brightness samples a second and keeps 720 of them on each line, for both the 525-line and the 625-line families.

**Analogy.** Composite is a soup: everything arrives, and you must strain it apart. Component is the same food on three plates.

**Picture.**

```ascii
            ╱╲     ╱‾‾╲      picture: the voltage is the brightness
 blank ─┐ ┌╯  ╲___╱    ╲┐ ┌─ blank
        └─┘             └─┘
        sync            sync
```

**Claims.** [SOURCE 4] (since removed); VGA [SOURCE 6]; 13.5 MHz, components [SOURCE 5]; [TESTED].

### `raw` - Uncompressed video: count the bytes

**Draft.** **Uncompressed video** stores every sample of every frame. The sum is a multiplication: width × height × bits per pixel × frames a second. Bits per pixel depend on how much colour is kept, as in [JPEG](#formats/jpeg). With 8-bit values, colour for every pixel (4:4:4) needs 24, for every second pixel across (4:2:2) 16, and for one in each 2 × 2 square (4:2:0) 12; [HDMI](#hdmi/chroma) explains the names. So a 1920 × 1080 frame in 4:2:0 is 3,110,400 bytes.

```python
for w, h, fps in (1920, 1080, 25), (3840, 2160, 60):
    bps = w * h * 12 * fps          # 8-bit 4:2:0
    print(f"{w}x{h} at {fps}: {bps / 1e6:.0f} Mbit/s, {bps * 60 / 8 / 1e9:.1f} GB a minute")
```

```output
1920x1080 at 25: 622 Mbit/s, 4.7 GB a minute
3840x2160 at 60: 5972 Mbit/s, 44.8 GB a minute
```

**Analogy.** Posting a film as one photograph per envelope.

**Picture.**

```ascii
1080p25 uncompressed, 622 Mbit/s  ████████████████████████████████████████
one programme sent at 8 Mbit/s    ▌
```

**Claims.** [TESTED].

### `bit-rate` - Gross and net: what a link sends and what it delivers

**Draft.** A **bit rate** is bits per second. For anything sent over a cable or a radio there are two. The **gross bit rate** counts every bit on the link. Some of those bits are there to keep the receiver in step or to repair errors. What is left for your data is the **net bit rate**.

Take 4K at 60 Hz over [HDMI](#hdmi/timing), a later chapter. The wire carries 17.82 Gbit/s. The line code sends 10 bits for every 8, leaving 14.256. Blanking takes part of that, and the visible picture is 11.944.

Terrestrial digital television (DVB-T) spends more on repair, because radio is noisy. It uses two [error-correcting codes](#codes/repair), one inside the other. The fastest setting of an 8 MHz channel:

```python
carriers, bits, symbol = 6048, 6, 896e-6 * (1 + 1 / 32)   # data carriers, bits each, seconds
gross = carriers * bits / symbol
net = gross * 7 / 8 * 188 / 204                            # inner code, then Reed-Solomon
print(round(gross / 1e6, 2), round(net / 1e6, 2))
```

```output
39.27 31.67
```

The standard's own table says 31.67. [Wi-Fi link rates](#rfdev-alfa/phy) follow the same formula. Uncompressed 1920 × 1080 at 25 frames needs 622, twenty times more.

Above the net rate there are still packet headers and pauses; [How Networks Work](#networks/performance) calls what is left throughput and goodput. A file's stated bit rate is an average: size in bits over duration.

**Analogy.** A lorry's gross weight includes the lorry and the packing; you paid for the net.

**Picture.**

```ascii
├──────────── 17.82 Gbit/s gross, HDMI 4K60 ────────────┤
│ picture 11.944          │ blanking 2.312 │ code 3.564 │
├─────── 14.256 after the line code ───────┤
```

**Claims.** HDMI from `hdmi#timing`; DVB-T [SOURCE 13]; gross from data carriers [TESTED].

### `codecs` - Coding formats, encoders and decoders

**Draft.** A **video coding format** is a written agreement about what the compressed bits mean. H.264 (first published 2003), H.265, also called HEVC (2013), and AV1 are three.

An **encoder** turns pictures into such bits. A **decoder** turns the bits back into pictures. A **codec** is the pair, or the program or circuit that does the job.

The surprise is what the agreement leaves out. The H.264 text says how to decode. It does not say how to encode: which earlier block to copy, or how coarsely to round, is the encoder's choice. So two encoders can both write correct H.264 and give very different pictures at the same size.

| Format | Largest starting block |
| --- | --- |
| H.264 | 16 × 16 |
| H.265 | 64 × 64 |
| AV1 | 128 × 128 |

Later formats let a block be larger, which suits flat sky.

Formats can be covered by patents. The H.264 text warns that implementing it may require them; Via LA says it licenses a pool of H.264 patents; the Alliance for Open Media publishes a royalty-free patent licence for AV1, with conditions. These are their statements in December 2026, not legal advice.

Bluetooth has a profile of its own for sending video.

**Analogy.** Sheet music fixes what the notes mean; it does not make every orchestra equally good at arranging a tune.

**Picture.**

```ascii
pictures ─▶ ENCODER ──────▶ bit stream ─▶ DECODER ─▶ pictures
            free to choose                fixed by the standard
```

**Claims.** Dates, encoder unspecified [SOURCE 7, 8]; AV1 [SOURCE 9]; block sizes [SOURCE 7, 8, 9]; patents [SOURCE 7, 21, 22]; video profile [SOURCE 27].

### `containers` - A container is not a codec

**Draft.** A video file is a parcel. The **container** says what is inside and where: which tracks (picture, sound, subtitles), which coding format each uses, how large each sample is and when to show it. A **sample** here is one encoded frame or one block of sound. MP4 and QuickTime's `.mov` are containers built from boxes, which [Everyday files](#formats/everyday) takes apart. Matroska (`.mkv`) is another, and WebM is built on it.

So `.mp4` does not say which codec is inside. An MP4 can hold H.264 (marked `avc1`), H.265 (`hvc1`) or AV1 (`av01`). Renaming a file changes neither. Moving the same samples into another container, **remuxing**, loses nothing. **Transcoding** decodes and encodes again, and a lossy encoder loses a little more each time. Sending such a file while it is being watched, called streaming, has problems of its own.

```ascii
clip.mp4
 ├─ moov : index   track 1: avc1, sizes, times, key frames
 │                 track 2: mp4a, sizes, times
 └─ mdat : data    [v][v][a][v][v][a] ...
```

**Analogy.** A lunch box does not tell you the recipe.

**Claims.** Boxes [SOURCE 16]; codes [SOURCE 26, 10]; Matroska, WebM [SOURCE 14, 15]; remux [TESTED].

### `key-frames` - Key frames and prediction

**Draft.** Neighbouring frames are nearly the same, so an encoder predicts and stores only the miss. [Lossy compression](#codes/lossy) has a lab that shows the search: cut the frame into blocks, find where each block was before, store that offset (a **motion vector**) and the small leftover (the **residual**). The residual is transformed and rounded as in [JPEG](#formats/jpeg).

A part coded on its own is **intra**; one predicted from another picture is **inter**.

- An **I-frame** uses only itself.
- A **P-frame** predicts from pictures decoded before it, and may still code a difficult block on its own.
- A **B-frame** may predict from two pictures, often one before and one after it in time.

A **key frame** is one where a decoder can start. Everything from one key frame to the next is a **group of pictures**. To show a frame you must decode the chain that leads to it. The encoder chooses where a key frame goes, at a fixed spacing or at a cut. Frequent key frames mean quick jumps and quick recovery from damage, and a bigger file.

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
2 [21, 21, 21, 16, 9, 0, 18]
```

**Before the lab.** It shows 24 frames and what each needs. Place the key frames, then show one and lose one.

**Analogy.** "Same as yesterday, but the chair moved left" works until you lose yesterday.

**Picture.** Above.

**Claims.** Frame types, order [SOURCE 7]; key frame [SOURCE 16]; spacing and cut settings [SOURCE 17]; [TESTED].

### `quality` - Quality against size

**Draft.** Where is information lost? Mostly in one step: dividing by a step size and rounding. In H.264 the **quantisation parameter** sets that step. A small step keeps detail and costs bits. A large one leaves mostly zeros, and in the end you see blocks and smeared texture.

An encoder is told what to hold steady.

- **Constant quality.** Keep the rounding about the same and let the size follow the scene. A still wall costs little; confetti costs a lot. The `x264` encoder calls its version **CRF**.
- **Target bit rate.** Keep the size about the same and let the quality follow the scene. This suits a link with a fixed net rate.

Size then follows from one multiplication: average bit rate × duration. A 90-minute film at 4 Mbit/s is 2.7 GB, whatever its width and height. More pixels or more frames at the same rate leave fewer bits for each.

**Before the lab.** A toy codec, far simpler than H.264. Fix its rounding step or its bytes per frame, and compare size with error.

**Analogy.** A removal van: fix the care taken and the number of trips varies, or fix the trips and the care varies.

**Picture.** Lab.

**Claims.** Quantisation parameter [SOURCE 7]; CRF, bit rate [SOURCE 17]; [TESTED].

### `timestamps` - Time in a file: stamps and decode order

**Draft.** A file counts time in ticks, a **time scale** of so many to the second, and gives each sample a duration. Add the durations and you have when each sample is decoded. If B-frames make the stored order differ from the show order, a second table says how much later each one is shown. That time is the **presentation timestamp**. An **edit list** can hold a whole track back. It also names the media time at which showing begins, and that is subtracted.

The one-second clip in [Everyday files](#formats/everyday) has eight frames. Numbered as stored, this is the order they are shown in:

```python
shown = [0, 500, 250, 125, 375, 625, 750, 875]      # show times in ms, in stored order
size  = [1237, 57, 48, 38, 40, 41, 29, 37]          # bytes, in stored order
print(*[number for _, number in sorted(zip(shown, range(1, 9)))])
print(sum(size), "bytes instead of", 96 * 64 * 3 // 2 * 8)
```

```output
1 4 3 5 2 6 7 8
1527 bytes instead of 73728
```

The first frame is large and the rest are 29 to 57 bytes. To be fair, 691 of its 1,237 bytes are a note in which the encoder wrote its own settings. The picture itself is 546 bytes, against 9,216 uncompressed.

Frames do not all have to last equally long. A file with **variable frame rate** gives them different durations, and its "frames per second" is only an average.

**Analogy.** A recipe printed in the order you shop, with the serving time written beside each dish.

**Picture.** The run block.

**Claims.** Time fields [SOURCE 16]; two orders [SOURCE 7]; the book's `sunrise.mp4` [TESTED].

### `sync` - Keeping sound and picture together

**Draft.** Picture and sound are separate tracks on separate hardware. They stay together only because both carry times on one timeline. A player usually follows the sound's clock and shows each frame when its time comes.

Two things break **lip sync**. A fixed delay: one path takes longer, such as heavy picture processing or a long [audio buffer](#sound/path). Or drift: two devices record with clocks that do not quite agree, and the gap grows all the time. [One timeline from three clocks](#rf-capstone/timeline) measures both.

Viewers are not equally strict in both directions. In ITU tests an error was noticed at about 45 ms when the sound came early and 125 ms when it came late; it stopped being acceptable at about 90 ms and 185 ms. Late sound is what nature does: at 343 m/s it takes about 3 ms for every metre. Broadcasters aim tighter: the European Broadcasting Union recommends, end to end, no more than 40 ms early or 60 ms late.

Cure a fixed delay by delaying whichever arrives first. Drift needs one track stretched or resampled.

**Before the lab.** Set a starting offset and a fast sound clock, then move along the recording.

**Analogy.** Two clocks set at noon. One offset is a clock set wrong; drift is a clock that runs fast.

**Picture.**

```ascii
sound early (ms)                                   sound late
  90 ──────── 45 ────── 0 ───────────────── 125 ──────── 185
  too much    noticed                       noticed      too much
```

**Claims.** Thresholds [SOURCE 19]; EBU [SOURCE 20]; master clock [SOURCE 18]; 343 m/s from `sound#waves`.

### `mistakes` - Common mistakes

**Draft.** Reading `.mp4` as the name of a codec. Comparing file sizes without comparing durations and frame rates. Expecting a second, higher-rate encoding to bring detail back. Using the gross rate to plan what will fit. Cutting a file between key frames without re-encoding and expecting it to start cleanly. Fixing drift by shifting the start.

### `practice` - Practice

Sections 6 and 7.

### `real` - See it for real

**Draft.** On a film of your own; these only read it.

```sh
mdls -name kMDItemCodecs -name kMDItemDurationSeconds -name kMDItemVideoBitRate -name kMDItemPixelWidth clip.mov
```

In QuickTime Player, choose Window, then Show Movie Inspector (Command-I). Divide the video bit rate into the uncompressed figure for that size. That is your compression ratio.

**Claims.** [SOURCE 23, 24]. **NOT RUN.**

### `glossary-and-next-steps` - Key terms and what comes next

**Draft.** In short: video is frames on a clock, too large to keep whole, so encoders predict and round. The container keeps the times.

Sound and pictures are numbers, and a clock keeps them together. Something did all that arithmetic. Next: [Inside the Machine: From One Switch to a Program](#machine) builds it from one kind of switch.

**Terms.** frame (video), frame rate, field (video), interlacing, composite video, component video, uncompressed video, gross bit rate, net bit rate, video coding format, encoder, decoder, video codec, container format, remuxing, key frame, group of pictures, I-frame, P-frame, B-frame, motion vector, presentation timestamp, lip sync.

## 5. Labs

On `window.__v3lab`: offline, synthetic, keyboard, no sound, 390 px, both themes, text alternatives, no flashing, shuffled; `docs/ui/STYLE.md`.

### `lab-video-motion` (`vidmotion`), in `frames`

- **Evidence:** positions, jump = speed / rate, blur = speed × open time. A Play button, absent with reduced motion.
- **Controls:** 12, 24 or 48 frames a second; 240 or 960 px/s; shutter open half or all of the frame time.
- **Question:** "An object moves at 600 px/s, filmed at 25 frames a second, shutter open half of each frame. How long is the smear?"
- **Right:** 12 px.
- **24 px:** "That is the jump. The shutter was open for half of it."
- **6 px:** "Halve once, not twice."
- **0 px:** "It moves while the shutter is open."

### `lab-video-fields` (`vidfields`), in `interlace`

- **Model:** 32 × 16, a bar 6 wide, a line on row 11; exactly `field_frame()` in the checks file.
- **Evidence:** the grid, the bar's offset between rows, the thin line. Bob shows two stills side by side, one per field: only one keeps the line.
- **Controls:** 0, 1, 2 or 4 columns per field; weave, bob, blend.
- **Question:** "A car crosses 500 pixels a second in 50-field video. After weaving, how far apart is its edge on one line and the next?"
- **Right:** 10 px.
- **20 px:** "Neighbouring lines are one field apart, not one frame."
- **0 px:** "Weave restores place, not time."
- **500 px:** "That is a whole second of travel."

### `lab-video-gop` (`vidgop`), in `key-frames`

- **Model:** 24 frames, exactly `gop_types()` and `gop_refs()`; nothing uses a B. **Invented** sizes, labelled: I 100, P 30, B 15.
- **Evidence:** arrows, total size, stored order, frames decoded and spoiled.
- **Controls:** key frame every 4, 12 or 24; B-frames on or off; show frame 0 to 23; lose none or 0 to 23.
- **Question:** "A file has a key frame every 90 frames from frame 0, and only P-frames between. How many frames are decoded to show frame 250?"
- **Right:** 71.
- **251:** "Start at the last key frame."
- **70:** "Count both ends."
- **161:** "A later key frame is at 180."

### `lab-video-quality` (`vidsize`), in `quality`

- **Model:** a labelled toy codec, `toy_frame()` and `toy_code()`, on twelve grey frames: still, a square moving, a cut, still.
- **Evidence:** bytes and mean error per frame; original and decoded thumbnails.
- **Controls:** fixed step 4, 16 or 64, or at most 150, 250 or 500 bytes a frame; frame shown. With step 16 still frames take 6 bytes, the cut 628, error about 4. With 250 bytes the cut's error jumps to 31.2, then falls. At 150 the still frames never recover (error about 30 to 32), and the lab says why: a finer step for the whole picture costs too much, and this toy cannot mend part of it [TESTED].
- **Question:** "Snow starts to fall before a still house. The encoder holds quality constant. What happens?"
- **Right:** "The bit rate rises a lot; quality stays about the same."
- **Same bit rate, worse picture:** "That is what holding the bit rate does."
- **Almost no change:** "Every moving flake is a new difference."
- **The bit rate falls:** "The encoder has to store the flakes."

### `lab-video-sync` (`vidsync`), in `sync`

- **Evidence:** both tracks' ticks; gap in ms and 25 fps frames; early or late; BT.1359 verdict.
- **Controls:** start 200 early, 100 early, 0, 40 late or 100 late (ms); sound clock fast by 50, 200 or 1,000 parts in a million; 1, 10 or 60 minutes. Gap = start + drift.
- **Question:** "A recorder's sound clock runs 100 parts in a million fast. It starts in step, and playback uses the nominal rate. After 40 minutes, where is the sound?"
- **Right:** 240 ms late.
- **240 ms early:** "Too many samples take longer to play."
- **24 ms late:** "One part in ten thousand of 2,400 s is 0.24 s."
- **Still in step:** "The file trusts the clock that was wrong."

## 6. Project: `video-project`, "Six copies of one clip: what was done to each?"

Core, 90 minutes: boxes, timestamps, hashing.

**Supplied** through `wavedl`, all synthetic: `facts.py` starter and `clips.zip` (`original.mov`, `a.mov` to `e.mov`; 3 s, 24 frames a second, H.264 and 16-bit mono PCM; a square turns white and a beep sounds at 1 s and 2 s in the original). About 83 KB, 111 KB as base64. On a Mac, double-click the zip in Finder: the files appear beside it, nothing to install [SOURCE 28]. Play quietly first.

**Steps** (`H3`s, closed until opened):

1. **Collect.** Unzip; `shasum -a 256 *.mov`.
2. **Play** all six and note what you catch. Try `real`'s two tools (NOT RUN).
3. **Measure.** Complete `facts.py`. The starter gives `boxes`, `find`, `u32`, `table`, `kind`, `scale`, `sizes`, `edits` (signed) and `chunks`. Read:
   - whether `moov` comes before `mdat`;
   - in each `trak`: `mdia/hdlr` (picture or sound), `mdia/mdhd` (ticks a second);
   - in `mdia/minf/stbl`: `stts` (frames, durations), `stss` (key frames, counted from 1), `stsz` (bytes), `stco` and `stsc` (where the samples lie);
   - `edts/elst`: duration, then media time. Media time -1 is an empty stretch; durations here count in the ticks of `moov/mvhd`.

   Hash the video samples. Sound samples are 16-bit little-endian; "loud" means above 1,000. Add the empty stretch to the time of the first loud one.
4. **Name each fault** with one number; say what the eye missed.
5. **Repair C.** In a copy, write zero over the 4-byte duration of the sound track's empty `elst` entry: the beep returns to 1.000 s. If QuickTime dislikes that, instead set the number of entries to 1 and copy the second entry over the first [both TESTED with ffmpeg 6.1.1; QuickTime NOT RUN].
6. **Report**, with what cannot be repaired.
7. **Compare**, the only place with: these figures, `solve()` as `facts.py`, `make()` as `make.py`.

Original: 72 frames, 3 key frames, 17,809 video bytes, beep at 1.000 s.

| Copy | Done to it | Evidence [TESTED] |
| --- | --- | --- |
| A | 9 frames dropped, times kept | 63 frames; durations 1/24 and 1/12 s; average 21 |
| B | one key frame only | 11,810 bytes; the last frame needs 72 decodes, not 24 |
| C | sound held back | empty edit of 0.5 s; beep at 1.500 s |
| D | squeezed | 3,972 video bytes; fine texture gone |
| E | index moved to the front | `moov` first; video samples identical; nothing wrong |

Optional, NOT RUN: `avconvert --source original.mov --preset PresetLowQuality --output small.mov`, then measure it [SOURCE 25]. Steps 3 to 5 need only Python 3. **Pass:** six measured, five findings, E cleared, C repaired.

## 7. Practice

### Exercises

**`video-ex-raw`** (py) "Count the bits": `bits_per_second(w, h, fps, sampling, depth)`, rounded to whole bits.

```solution
def bits_per_second(w, h, fps, sampling, depth):
    return round(w * h * {"4:4:4": 3, "4:2:2": 2, "4:2:0": 1.5}[sampling] * depth * fps)
```

Checks: (1920, 1080, 25, "4:2:0", 8) is 622,080,000; (1920, 1080, 30, "4:2:2", 10) is 1,244,160,000; (1280, 720, 50, "4:4:4", 8) is 1,105,920,000; (720, 480, 30000/1001, "4:2:2", 8) is 165,722,278.

**`video-ex-search`** (py) "Find where it went": `best_shift(prev, cur, start, size, reach)`: the shift from -reach to reach with the smallest sum of absolute differences. A shift is skipped when the earlier block would leave the list.

```solution
def best_shift(prev, cur, start, size, reach):
    def miss(v):
        return sum(abs(cur[i] - prev[i - v]) for i in range(start, start + size))
    fits = [v for v in range(-reach, reach + 1) if 0 <= start - v and start - v + size <= len(prev)]
    return min(fits, key=lambda v: (miss(v), abs(v)))
```

Checks: the run block's lists give 2, swapped, from position 2, it gives -2; equal lists give 0; `([5,1,9,3,0,1,0,2], [7,6,2,2,8,9,2,7], 0, 3, 1)` gives -1; `([1,2,3,0,0,0,0,0], [0,1,2,3,9,9,9,9], 1, 3, 1)` gives 1.

**`video-ex-times`** (py) "When is each frame shown?": `shown(durations, offsets, start, scale)`, in seconds, in stored order.

```solution
def shown(durations, offsets, start, scale):
    t, out = 0, []
    for d, o in zip(durations, offsets):
        out.append((t + o - start) / scale)
        t += d
    return out
```

Checks: `[2048] * 8`, `[4096, 10240, 4096, 0, 2048, 4096, 4096, 4096]`, 4096, 16384 gives the run block's times; `[1024, 3072, 1024]`, `[0, 1024, 0]`, 0, 1024 gives 0, 2 and 4; `[1024]*3`, `[2048, 3072, 1024]`, 1024, 1024 gives 1, 3 and 2.

**`video-ex-jump`** (think) Why is jumping slow in one file, instant in another? *Key frames far apart.*

**`video-ex-rename`** (think) A player refuses `clip.mov`; a friend renames it `clip.mp4`. Will it help? *No: same codec inside. Transcode if need be.*

**`video-ex-channel`** (think) How many 8 Mbit/s programmes fit in 31.67 Mbit/s, and why not use 39.27? *Three; the difference is error correction.*

**`video-ex-late`** (think) A television's picture processing adds 100 ms; sound goes straight to a soundbar. Fix? *Sound is 100 ms early: delay it, or switch the processing off.*

### Checkpoint `video-check` (right answer first)

1. At 25 frames a second a frame lasts: 40 ms / 25 ms / 4 ms.
2. A field is: every other line of a picture / half its width / one colour.
3. Composite video carries: everything in one signal / three colours on three wires / numbers.
4. 8-bit 4:2:0 uses per pixel: 12 bits / 24 / 8.
5. The net bit rate is: what is left for data / every bit sent / the file size.
6. The H.264 standard fixes: how to decode the bits / how to search for motion / how good a picture looks.
7. MP4 is: a container / a codec / a resolution.
8. A decoder can start at: a key frame / any P-frame / any B-frame.
9. At constant quality a busier scene: raises the bit rate / lowers the frame rate / changes nothing.
10. Viewers notice sooner: sound early / sound late / both the same.

## 8. Build spec

**Create:** `chapters/ch_video.py`, `src/ws-video.js`, `src/ws-9-art-video.js` (opening only; `ascii` fences are `ASCII(...)`), `src/video.add.css`, `labs/video/`, `test/video.py`.

**Links out:** section 2's homes, `machine`; `images` without sections. **Later:** `streaming` (from `containers`), `ble` (from `codecs`).

**Lead changes** (same commit):

1. `data/placements.json`, merge in:
```json
{"move": {"video": {"part": "algo", "file": "0336", "section": ""}},
 "sections": {"Representing data": ["formats", "codes", "sound", "images", "video"]},
 "art": {"video": "One whole picture, then mostly notes about what moved."}}
```
2. `images`, closing, after "Next:": replace `Something did all that arithmetic. [Inside the Machine](#machine) builds it from one kind of switch.` with `[Video: Frames and Codecs](#video) puts such pictures one after another and gives them a clock.` (Supersedes images.md, section 8, item 2.)
3. `machine`, opening: nothing; `sound.md`, section 8, item 3 stays true.
4. `chapters/ch_found_03_codes.py`, `#lossy`, after "The player has to go back to the last complete picture.": add `A real encoder stores a new object as a few blocks of their own inside the P-frame, and usually starts a fresh complete picture only at a cut. [Video](#video/key-frames) says which pictures a player can start from.`
5. `chapters/ch_found_hdmi.py`, `#timing`, after "The payload is not the cable rate.": add `[Video](#video/raw) does this sum for any picture and frame rate.`
6. `data/base/networks.json`, `#performance`, after "**Goodput** is the useful part after overhead.": add `One layer down, a link has a [gross and a net bit rate](#video/bit-rate).`
7. `chapters/ch_found_formats.py`, `#everyday`, end of the MP4 bullet: add `[Video](#video/timestamps) reads the times in its index.`
8. `screens`: in `tv-names`, after "one after the other." add `[Video](#video/interlace) shows what that does to a moving edge.`; in `refresh`, after "when the content also changes 120 times a second." add `[Video](#video/frames) treats the content's side.`
9. `dist/`, tables, counts. No locked box changes.

**Only if Gotti says yes.** `interframe` says a new object brings an I-frame; a P-frame may code those blocks on their own [SOURCE 7]. In `packages/apex/vendor/src/web/MotionCompSection.tsx`:

- Line 89, old: `It breaks on scene cuts and new objects: no block matches, the residual explodes, and the encoder codes a fresh full I-frame instead.`
- Line 98, old: `It breaks at scene cuts and new objects: no block matches, the residual explodes, and the encoder gives up and codes a fresh I-frame.`
- Lines 89 and 98, new: `A new object has no match, so a real encoder stores those blocks on their own inside the P-frame. At a cut it usually writes a fresh I-frame.`
- Line 90, old: `That spike is when the encoder reaches for an I-frame.` New: `A real encoder stores such blocks on their own, inside the P-frame.`
- Line 159, old: `⚠ a block with no good match (new object or cut) → the encoder codes a fresh I-frame` New: `⚠ no good match: a real encoder stores this block on its own, inside the P-frame`

Then run `npm run apex`, and record the correction in `packages/apex/vendor.mjs`, which would otherwise overwrite it.

## 9. Open questions for Gotti

1. Correct lab `interframe` (section 8)?
2. `codes#lossy` keeps its motion lab: accept this exception to the two-sentence rule?
3. Run the Mac steps once before release?
4. Approve the link sentences (section 8, items 4 to 8)?

## 10. Sources

Read 28 December 2026. Refused: `www.fcc.gov` (403); `support.apple.com` (429, one unused page).

1. BT.2246-7: https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BT.2246-7-2020-PDF-E.pdf
2. BT.2020-2: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2020-2-201510-I!!PDF-E.pdf
3. BT.709-6: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.709-6-201506-I!!PDF-E.pdf
4. 47 CFR 73.682, 1 January 2024: https://www.ecfr.gov/api/renderer/v1/content/enhanced/2024-01-01/title-47?part=73&section=73.682
5. BT.601-7: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.601-7-201103-I!!PDF-E.pdf
6. RP2040 hardware design: https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf
7. ITU-T H.264 (06/2026): https://www.itu.int/rec/T-REC-H.264
8. ITU-T H.265 (01/2026): https://www.itu.int/rec/T-REC-H.265
9. AV1 specification: https://aomediacodec.github.io/av1-spec/av1-spec.pdf
10. AV1 in ISO Base Media: https://aomediacodec.github.io/av1-isobmff/
11. Microsoft, VMRDeinterlacePrefs: https://learn.microsoft.com/en-us/windows/win32/api/strmif/ne-strmif-vmrdeinterlaceprefs
12. Microsoft, D3D11 capabilities: https://learn.microsoft.com/en-us/windows/win32/api/d3d11/ne-d3d11-d3d11_video_processor_processor_caps
13. ETSI EN 300 744 V1.6.1: https://www.etsi.org/deliver/etsi_en/300700_300799/300744/01.06.01_60/en_300744v010601p.pdf
14. RFC 9559, Matroska: https://www.rfc-editor.org/rfc/rfc9559.txt
15. WebM Project: https://www.webmproject.org/about/
16. Apple, QuickTime File Format: https://developer.apple.com/documentation/quicktime-file-format
17. FFmpeg codecs, `libx264`: https://ffmpeg.org/ffmpeg-codecs.html
18. FFplay documentation: https://ffmpeg.org/ffplay.html
19. BT.1359-1: https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf
20. EBU R37: https://tech.ebu.ch/docs/r/r037.pdf
21. AOM Patent License 1.0: https://aomedia.org/license/patent-license/
22. Via LA, AVC/H.264: https://www.via-la.com/licensing-programs/avc-h-264/
23. Apple guide: https://support.apple.com/guide/quicktime-player/view-information-about-a-movie-file-qtp65619118c/mac
24. Apple, `kMDItemCodecs`: https://developer.apple.com/documentation/coreservices/kmditemcodecs
25. `avconvert`, third-party copy: https://keith.github.io/xcode-man-pages/avconvert.1.html
26. MP4RA codecs: https://mp4ra.org/registered-types/codecs
27. Bluetooth SIG, VDP 1.1: https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/vdp_v1-1_1767010666/VDP_v1.0/out/en/index-en.html
28. Apple, Mac zip guide: https://support.apple.com/guide/mac-help/zip-and-unzip-files-and-folders-on-mac-mchlp2528/mac
