# Research brief: Sound: From Air to Numbers

**[TESTED]** means run by `sound-checks.py` (Python 3.12, Linux). No Mac or audio device was used: every Mac command and lab is **NOT RUN**. Sources read **28 December 2026** (UTC).

## 1. Identity

- **Job** R1. **ID** `sound`. **Title** Sound: From Air to Numbers.
- **Subtitle** Sample a wave, round it, store it, play it back, and know what was lost.
- **Part** `algo`, `file='0332-sound.gm'`, `after='codes'`. **Level** intermediate.
- **Needs** `formats`, `codes`, `py-basics`. **Time** **115 minutes**.
- **Rows** Audio (the heart: named twice), AC'97, Intel HD Audio (one section together).

### The time, by the formula in `tools/restructure.py`

200 words or 6 code lines a minute; `run` 0.5, `py` 12, `think` 5, `question` 1, `lab` 5. The `summary` field, terms, cards, project and text inside labs and practice count nothing.

Words are the reader text of section 4 as drafted. Code lines are the pictures and `run` blocks written out in `sound-checks.py`. Itemised as section words/code lines:

- opening 60/0; `waves` 215/7; `level` 204/3; `sampling` 189/11; `aliasing` 245/3; `bits` 259/20; `pcm` 183/7; `playback` 108/1; `path` 234/3; `pc-audio` 329/6; `smaller` 202/5; `mistakes` and closing paragraph 67/0.
- Total: 2,295 words (11.5 minutes) and 66 code lines (11.0).
- 3 `run` blocks 1.5; 5 labs 25; 3 `py` 36; 4 `think` 20; 10 questions 10.

Sum 115.0 **[TESTED]**, shown as 115 (the script rounds in fives). No split or merge. The project's 90 minutes are extra.

## 2. Already in the book

### Linked, not repeated

`formats#numbers`; `formats#chunks` and `formats#everyday` (RIFF, a real WAV byte by byte, `fmt-ex-wav`); `codes#lossy` and `codes#huffman`; `rf-physics#waves`; `machine` (DMA, interrupt); `system#ref-desktop` (card `cmd-say`, so no second one); `pr-game#sound` (oscillator and gain in a browser); `hdmi#control` (sound over HDMI, ARC, eARC); `hw-embedded#voltage`. The lab `hwemb-sample` in `hw-embedded#analyser` (samples per bit on a digital line) is a different question.

### Homes that meet this chapter

- `rf-physics#decibels` **is home** of the decibel and dBFS. `sound` uses both, links, and adds only the amplitude rule and peak against RMS. dBFS is not a new term.
- `sdr-basics#decimation` **is home** of the term `decimation` and of gaining bits by averaging. `sound` is home of 6.02 N + 1.76 and of filtering before thinning.
- `rf-physics#overload` **is home** of receiver overload and intermodulation. `sound` is home of converter bits and clipping.
- `opencv#image-resampling` keeps the picture case; `sound` is home of aliasing.

### Settled: sampling and `sdr-basics#rate`

**Recommendation: `sound` is the home of sampling, the sampling theorem, aliasing, the anti-alias filter and clipping.** It comes earlier and uses the simple case, one number per moment. `sdr-basics#rate` keeps what is only true of radio (with I/Q pairs the window is as wide as the whole sample rate), and no text is removed. `#direct` does teach folding with real samples; see open question 1.

The lead changes `chapters/ch_rf_03_sdr.py`:

1. `H2 'rate'`, end of the first paragraph (after "a real signal in a false place."), add: `[Sound](#sound/aliasing) shows why this happens with one number per sample, where the limit is half the rate.`
2. `H2 'direct'`, after "Everything above 14.4 MHz, half the rate, is mirrored below it [DS].", add: `This is [aliasing](#sound/aliasing) again.`
3. `H2 'gain'`: "are cut off" becomes `are cut off ([clipping](#sound/bits))`, so that the word is still explained where `#decimation` and `sdr-basics-ex-gain` use it.
4. Remove the glossary terms `alias (sampling)` and `clipping`; `sound` defines them.

Labs, exercises and IDs stay. **No locked box is touched.**

### Settled: WAV chunks

`formats` stays the home of RIFF, chunks and the WAV header. `sound` gives it two sentences and a link (in `pcm`). **No change to `formats`; no locked box.**

### Settled: lossy coding

`codes#lossy` stays home of the idea and the term; `sound` is home of how it works for ears. One change in `chapters/ch_found_03_codes.py`, at the end of the first paragraph of `H2 'lossy'`: `[Sound](#sound/smaller) shows what an ear does not notice.` No locked box is there.

### Left to neighbours

`video`: audio-video synchronisation, codecs in containers. `ble`: SBC, A2DP. `circuits`: loudspeaker, microphone and amplifier as electrical parts. `hardware`: plug and play.

## 3. After this chapter the reader can

1. Say what frequency, amplitude and wavelength are, and read a level in dBFS.
2. Choose a sample rate and bit depth, and work out the size of uncompressed sound.
3. Predict where a too-high tone lands, and why a filter must come before the converter.
4. Recognise clipping, coarse rounding, aliasing and a wrong sample rate in a file.
5. Follow sound from microphone to loudspeaker and say where delay and gaps come from.
6. Say how AC'97 and HD Audio split controller and codec.
7. Choose between uncompressed, lossless and lossy.

**Opening situation.** "You record a voice message. It plays back sounding like a robot in a tin. Nothing is broken: the file opens and the numbers are all there. Somewhere between the air and the file, something was thrown away that should have been kept. This chapter follows the sound through every step, so that you can say which one it was."

## 4. Sections

Glossary terms are bold where first explained. No sound starts by itself. Pictures and `run` blocks are in `sound-checks.py`.

### `waves` - Sound is a wave of pressure

**Draft.** Clap once. Your hands squeeze the air between them, that air squeezes its neighbour, and the squeeze travels outwards. No air crosses the room; the push does. A **microphone** turns the changing pressure at one spot into a changing voltage. Draw it against time and you get a **waveform**.

Two numbers describe the simplest wave, a pure tone. **Frequency** is how many times a second the pattern repeats, in hertz (Hz); we hear it as pitch. **Amplitude** is how far the pressure swings from rest; more swing sounds louder. The time for one repeat is the **period**, 1 divided by the frequency: 2.27 ms at 440 Hz. Hearing covers roughly 20 to 20,000 Hz, and the top usually falls with age.

In air at 20 °C sound travels at about 343 m/s, so it takes 2.9 ms to cross a metre. The wavelength, the length of one repeat in the air, is that speed divided by the frequency: about 17 m at 20 Hz, 34 cm at 1,000 Hz, 1.7 cm at 20,000 Hz. Real sounds are many tones added together. The sum is one wiggly line, and that line is all a microphone delivers.

**Analogy.** A stadium wave: the shape goes round while each person only stands and sits.

**Picture.** A sine with rest, peak and period marked, over a row of air particles bunched and spread.

**Claims.** Pressure wave, period, wavelength, hearing range and age [SOURCE 1]. 343 m/s [SOURCE 2]. Arithmetic [TESTED].

### `level` - Loudness and full scale

**Draft.** The ear covers an enormous range, so levels are written as ratios in decibels (dB). [Decibels](#rf-physics/decibels) explains the scale and **dBFS**: in a file, 0 dBFS is **full scale**, the largest number the format holds, and every other level is negative.

That section counts power. For the height of a wave the rule is 20 × log10 of the ratio, so twice the swing is about +6 dB and ten times is +20 dB. Half of full scale is -6.0 dBFS, a tenth is -20 dBFS. This chapter measures the peak, the largest swing. Some meters average instead (RMS), which reads a pure tone about 3 dB lower.

dBFS says nothing about how loud it is in your ear. That depends on the volume control, the amplifier and the headphones.

**Box (`tip`): Look after your ears.** The World Health Organization's guidance: 80 dB is safe for up to 40 hours a week; at 90 dB the safe time is four hours a week. That is sound level at the ear, not dBFS. Start every test sound quietly. The labs cap their volume, but cannot know your headphones.

**Analogy.** A gauge marked only "full": you can say "half of full", not how many litres.

**Picture.** A vertical meter: 0 at the top, marks at -6 and -20.

**Claims.** 20 log for amplitudes, 10 log for powers [SOURCE 3]. WHO figures and standard [SOURCE 4, SOURCE 5]. Levels [TESTED].

### `sampling` - Sampling: measure the wave at regular moments

**Draft.** A wire carries a voltage that changes smoothly. A file holds a list of numbers. The **analogue-to-digital converter** (ADC) gets from one to the other: at a steady beat it looks at the voltage and writes down a number. Each number is a **sample**, and the beats per second are the **sample rate**.

It seems that the wave between two samples must be lost. It is not, on one condition. If every frequency in a signal is below a limit W, samples taken every 1/(2W) seconds determine it completely. This is the **sampling theorem**, stated by Claude Shannon in 1949, who credits earlier work including Harry Nyquist's. Turned round: a sample rate keeps frequencies below half of it. Half the rate is the **Nyquist frequency**.

"Below" matters. A tone at exactly half the rate can be sampled just as it crosses zero, and the list is all zeros.

Table (sample rate; keeps tones below; used for):
- 8,000 Hz; 4,000 Hz; telephone voice
- 44,100 Hz; 22,050 Hz; CD
- 48,000 Hz; 24,000 Hz; PC audio

**Analogy.** A swinging door seen through a fence: enough glimpses per swing and you know how it moves.

**Picture.** A smooth wave with equally spaced stems; underneath, the list of heights.

**Run.** Eight 16-bit samples of 1,000 Hz at 8,000 Hz, half of full scale; then a 4,000 Hz sine, which prints zeros.

**Claims.** Theorem and its credits [SOURCE 6]; "at least twice" form [SOURCE 9]. Telephone rate [SOURCE 8]; CD 44,100 [SOURCE 21]; 48,000 frame rate [SOURCE 11]. Output and table arithmetic [TESTED].

### `aliasing` - Too few samples: aliasing and the filter before it

**Draft.** Sample a 7,000 Hz whistle at 8,000 Hz. The numbers are, apart from being upside down, exactly those of a 1,000 Hz tone. No program can tell them apart, and on playback you hear 1,000 Hz. The high tone has taken a false name: it is an **alias**.

To find where a tone lands, subtract the nearest whole multiple of the sample rate and drop the sign. At 8,000 Hz, both 7,000 and 9,000 Hz land on 1,000. At 11,025 Hz, 8,000 Hz lands on 3,025 Hz.

The damage is done at the moment of sampling, so it must be prevented before. An **anti-alias filter** removes everything above half the rate first. A real filter cannot jump from "pass" to "block" at one exact frequency, so it needs a gap below half the rate.

The same trap waits inside the computer. To turn 48,000 samples a second into 8,000, it is tempting to keep every sixth. Anything above 4,000 Hz then folds down at full strength. Averaging each group of six helps less than you hope: a 10,000 Hz tone comes through only 14 dB quieter. A proper **resampler** filters hard first. Pictures suffer the same way when you [keep every second pixel](#opencv/image-resampling).

**Box (`gotcha`): Do not thin samples.** Keeping every n-th sample is sampling again, at a lower rate. Filter first.

**Analogy.** A wagon wheel in a film that seems to turn backwards: the camera looked too seldom.

**Picture.** The same dots with a fast wave (7,000 Hz) and a slow one (1,000 Hz) passing through them.

**Claims.** Aliasing, filter before sampling, transition band [SOURCE 9]. Alias figures and 14 dB [TESTED].

### `bits` - Bit depth: round every measurement

**Draft.** A sample must be one of a fixed set of numbers. The **bit depth** says how many: 8 bits give 256 steps, 16 give 65,536 (signed, -32,768 to 32,767), 24 give 16,777,216. Choosing the nearest step is **quantisation**. The error is at most half a step, and on a busy signal it sounds like a faint hiss.

Each extra bit halves the step and lowers the hiss by about 6 dB. For a full-scale sine in an ideal converter, the signal is 6.02 × N + 1.76 dB above this noise: about 50 dB at 8 bits, 98 at 16. Real converters do worse. Radio receivers win some of it back by [decimation](#sdr-basics/decimation).

The noise stays where it is when the signal gets quieter. Record at a quarter of full scale (-12 dBFS) and you have given away about 2 bits. Go past full scale and there is no number for the value: it is cut off at the largest one. That is **clipping**. It flattens the tops and adds frequencies that were never there, and turning the volume down afterwards does not restore them. A radio has its own version, [overload](#rf-physics/overload). The room left below full scale is **headroom**.

A tone smaller than half a step rounds to zero every time and vanishes. Add a tiny random noise before rounding, called **dither**, and the tone survives under a slight hiss.

**Analogy.** A ruler marked every 10 cm: finer marks, smaller errors; a child taller than the ruler is written down as the ruler's length.

**Picture.** A staircase over a smooth curve, and a top cut flat.

**Run.** Measure a sine at 8 and 16 bits (49.7 and 98.0 dB); then a tone of 0.4 step with and without dither.

**Claims.** Error within half a step; 6.02N + 1.76 [SOURCE 9]. Steps, measured ratios, 2 bits, dither, clipping's added tone [TESTED].

**Lab** `lab-sound-bits`; `lab-sound-wave` follows `level`, `lab-sound-sampling` follows `aliasing`.

### `pcm` - From samples to a file: PCM, channels and size

**Draft.** Writing the samples one after another as plain numbers is **pulse-code modulation** (PCM). Stereo has two **channels**, and in a WAV file their samples take turns: left, right, left, right. One pair is a **frame**. A WAV file is these numbers behind a short header. [Everyday files](#formats/everyday) takes one apart byte by byte.

The numbers do not say how fast to play them. Rate, channels and bit depth live in the header, and if the header lies, the player believes it. A 48,000 Hz recording labelled 44,100 plays slow and low: 1,000 Hz comes out at 918.75 Hz.

Size is multiplication: rate × bytes per sample × channels × seconds. CD sound is 176,400 bytes a second, 1,411.2 kbit/s, about 10.6 MB a minute. Telephone voice in G.711 is 8,000 samples of 8 bits, 64 kbit/s. G.711 does not use even steps: its A-law and μ-law codes space them finely near zero and coarsely near full scale, so that quiet speech keeps detail.

**Analogy.** A flip book without a note saying how fast to flip.

**Picture.** `[L0 R0][L1 R1][L2 R2]` behind a header box.

**Run.** Two stereo frames with `struct.pack`; the sizes above.

**Claims.** `wave` handles PCM WAV [SOURCE 19]. Interleaved, left before right [SOURCE 16]. CD parameters [SOURCE 21]; G.711's title [SOURCE 7]; 8 bits, 8,000 Hz, A-law and μ-law [SOURCE 8]. Sizes, 918.75 [TESTED].

### `playback` - Back to sound: the converter in the other direction

**Draft.** A **digital-to-analogue converter** (DAC) turns each number into a voltage and, in the basic design, holds it until the next: a staircase. The recorded sound is in that staircase, but so are copies of it at frequencies above half the sample rate, which the sharp steps bring with them. A second low-pass filter, the **reconstruction filter**, weakens the copies, and what remains is close to the original wave. An amplifier then makes it strong enough to move a loudspeaker. The whole journey: filter, sample, round, store, convert, filter.

**Analogy.** Join-the-dots, where the rules allow only one smooth line through them.

**Picture.** Numbers, DAC, staircase, filter, smooth wave, speaker.

**Claims.** A band-limited signal is rebuilt from its samples [SOURCE 6]. A DAC holds each value, the extra frequencies, and the low-pass filter that reduces them [SOURCE 10].

### `path` - The path through a computer: buffers, drivers and delay

**Draft.** A processor cannot be stopped for each of 48,000 samples a second, so sound travels in blocks. The hardware fills one while the program works on another: an **audio buffer**, copied by the hardware itself ([DMA](#machine)) and used as a ring.

The way in: air, microphone, preamplifier and filter, ADC, buffer, driver, system mixer, program. The way out runs back: mixer, driver, buffer, DAC, filter and amplifier, speaker. The **driver** is the part of the operating system that speaks to the sound chip. Above it the system mixes the sounds of all programs into one, and a program's sample rate or number format may have to be converted on the way.

A block takes time to fill: 512 frames at 48,000 Hz are 10.7 ms. One block in and one out make 21.3 ms between speaking and hearing yourself, before converters and system add theirs. That delay is **latency**. Smaller blocks mean less delay and more deadlines. Miss one and the hardware has nothing new to play: a click or stutter, an **underrun**. On the way in, a miss loses samples.

The browser has such a path too. Its Web Audio interface runs these labs and [makes a game's noises](#pr-game/sound), and it may stay silent until you click.

**Analogy.** A bucket chain: bigger buckets mean fewer hurried hand-overs and a longer wait for the first water.

**Picture.** The two chains above, meeting at the program.

**Claims.** Ring of buffers, DMA, software must keep up [SOURCE 12]. Mixing and conversion, shown for Windows [SOURCE 14, SOURCE 15]. Web Audio resamples decoded audio to the context rate [SOURCE 17]; autoplay needs a gesture where blocked [SOURCE 17, SOURCE 18]. Delays [TESTED].

**Lab** `lab-sound-buffer`.

### `pc-audio` - The sound hardware in a PC: AC'97 and Intel HD Audio

**Draft.** Where is the ADC? Intel's PC designs split the work. A digital **controller** in the chipset moves blocks between memory and a few wires. A separate chip, the **codec** (coder and decoder), holds the converters and analogue connections. Note two meanings of one word: this codec is a chip; a compression codec is a method.

**Audio Codec '97** (AC'97) defines the codec and the five-wire **AC-link** to the controller. The codec drives a 12.288 MHz clock, and 48,000 times a second the link carries a frame of 256 bits: a 16-bit tag saying which parts are valid, then twelve 20-bit slots. 12,288,000 / 256 = 48,000. Sound at 44,100 Hz must share that beat: a variable-rate codec takes 441 samples for every 480 frames.

**Intel High Definition Audio** (HD Audio) is its successor. The controller drives a 24 MHz clock, still in 48 kHz frames, with 1,000 bits per frame outwards and 500 inwards: 48 and 24 Mbit/s. A stream has 8 to 32 bits, at rates built from 48 or 44.1 kHz, up to four times that. The larger change is discovery. An HD Audio codec describes itself as a tree of small blocks called **widgets** (converters, mixers, pins for sockets), and the driver asks each what it can do with short commands called **verbs**. So one general driver can run many codecs. Linux has one controller driver, plus codec-specific code for real boards' quirks.

Table (AC'97 link; HD Audio link):
- Clock: 12.288 MHz; 24 MHz
- Who drives the clock: the codec; the controller
- Frames a second: 48,000; 48,000
- How the driver learns the codec: fixed registers; a tree of widgets

One Intel chipset manual of 2005 (ICH6) describes both controllers. Do not assume your computer has either: USB and Bluetooth sound devices carry their own converters. [HDMI carries sound too](#hdmi/control).

**Analogy.** AC'97 is a fixed timetable with numbered seats; HD Audio is a bigger train that first asks each station what it has.

**Picture.** Memory, DMA, [controller: digital only], link, [codec: ADC, DAC, mixer], sockets.

**Claims.** AC'97 split, wires, clock, frame, slots, 441 per 480, registers [SOURCE 11]. Successor [SOURCE 13]. HD Audio controller, link, codec, widgets, verbs, discovery, formats, ICH6; 24 MHz, 1,000 and 500 bits in registers 6.2.4 and 6.2.5 [SOURCE 12]. Linux [SOURCE 20]. Arithmetic [TESTED].

### `smaller` - Smaller sound: lossless and lossy

**Draft.** General compressors do poorly on sound, because it rarely repeats byte for byte. But each sample is usually close to the last few. **FLAC** predicts each sample from those before, stores only the miss, and gives small misses short codes (Rice coding, a cousin of [Huffman's](#codes/huffman)). Decoding returns every sample exactly: lossless.

To get much smaller, something must go. A **lossy** audio codec cuts sound into short frames, looks at which frequencies each holds, and spends its bits where an ear would notice. A loud tone hides quiet ones near it in pitch: **masking**. What is hidden can be stored roughly or not at all. MP3 belongs to this family; **Opus** is an openly published example, from 6 to 510 kbit/s.

The **bit rate** says how many bits a second remain. At 128 kbit/s a minute is 960,000 bytes, about an eleventh of CD sound. What is dropped is gone. Turning an MP3 into WAV makes it larger, not better, and compressing again loses more. Keep the original: WAV to edit, FLAC to archive, a lossy codec to carry or call.

**Analogy.** "Same as yesterday, plus one sock" is lossless; leaving behind what you never wear is lossy.

**Picture.** A tall spectrum bar, a mask line sloping away, small bars under it.

**Claims.** FLAC prediction, Rice coding, lossless [SOURCE 21]. Opus is lossy, its range [SOURCE 22]. Masking [SOURCE 23]. MP3 is perceptual and discards or coarsens what is less audible [SOURCE 24]. 960,000 and 11 [TESTED].

**Lab** `lab-sound-codec`.

### `mistakes` - Common mistakes

More bits do not give higher frequencies. Thinning samples to shrink a file. Recording so loud that it clips. Converting lossy to WAV and expecting the loss back. Reading dBFS as loudness in the ear.

### In short (the `summary` field)

A converter samples and rounds a changing voltage. Frequencies must stay below half the rate or they return as aliases. Bit depth sets the noise, full scale the ceiling. Blocks cost delay. Lossy coding drops what an ear is unlikely to notice.

## 5. Labs

Widgets in `src/ws-sound.js`, on `window.__v3lab`. **The evidence is drawn and written; sound is extra.** Each picture has a text equivalent. Nothing plays until **Play** is pressed. The click creates the `AudioContext`; gain is capped at 0.1 of full scale with no control to raise it; 10 ms fades; stops after 1.5 s; a **Stop** button; played tones limited to 50-8,000 Hz; on screen "Start with your volume low." An alias is played as the computed low tone, not left to the browser.

### `lab-sound-wave` (`soundwave`)

- **Evidence:** 10 ms of waveform; period, wavelength in air, peak in dBFS.
- **Controls:** frequency 100-4,000 Hz; amplitude 0.10-1.00.
- **Question:** "Amplitude 0.5 reads -6.0 dBFS. Which amplitude would read -24.1 dBFS?" (below the slider's range)
- **Right:** 0.0625.
- **0.125:** "That is three halvings, -18 dB. You need one more."
- **0.25:** "Two halvings, -12 dB. Each is worth 6 dB."
- **0.02:** "Level is 20 × log10 of amplitude. 0.02 is about -34 dB."

### `lab-sound-sampling` (`soundsample`)

- **Evidence:** true tone as a faint line, samples as dots, the lowest-frequency sine through the dots in bold, both frequencies in text.
- **Controls:** tone 100-12,000 Hz; rate 8,000, 16,000 or 48,000; "filter before sampling" (ideal: a tone at or above half the rate gives a flat line).
- **Question:** "A converter runs at 11,025 samples a second with no filter. Where does a 10,000 Hz tone land?" (rate not offered)
- **Right:** 1,025 Hz.
- **5,512.5 Hz:** "That is the limit, half the rate. Subtract the sample rate and drop the sign."
- **4,487.5 Hz:** "You subtracted half the rate. Subtract the whole rate."
- **10,000 Hz:** "Nothing at this rate stays above 5,512.5 Hz."

### `lab-sound-bits` (`soundbits`)

- **Evidence:** wave, rounded staircase, magnified error, measured signal-to-noise ratio, and the span used: highest step minus lowest plus 1, with its log2 as bits.
- **Controls:** bits 2-16; level 0, -6, -12, -24 dBFS; dither.
- **Question:** "A recording is stored in 16 bits but never goes above -36 dBFS. About how many bits does the signal itself use?" (level not offered)
- **Right:** 10.
- **16:** "That is the size of the container. The top steps are never used."
- **6:** "That is the number left unused."
- **4:** "A bit is worth about 6 dB, not 3."

### `lab-sound-buffer` (`soundbuffer`)

Model: one block captured, one queued. Latency is two blocks; a pause longer than a block leaves a gap of pause minus block.

- **Evidence:** timeline of blocks filled and played, gap and two-block delay drawn and written.
- **Controls:** 64-4,096 frames; 44,100 or 48,000 Hz; a pause of 0-50 ms.
- **Question:** "A device records and plays 256-frame blocks at 96,000 Hz. How long do the two blocks alone hold the sound?" (rate not offered)
- **Right:** 5.3 ms.
- **2.7 ms:** "That is one block. There is one each way."
- **10.7 ms:** "That is at 48,000 Hz. At twice the rate a block lasts half as long."
- **512 ms:** "512 counts frames. Divide by the rate."

### `lab-sound-codec` (`soundcodec`)

An **invented teaching rule**, labelled as such, not the MP3 model: under a loud tone at frequency fm and level L, the mask at f is `L - 20 - 60 × |log2(f / fm)|` dBFS; a quieter tone below it is dropped.

- **Evidence:** bars for 1,000 Hz at -6, 1,100 at -40 and 3,000 at -30 dBFS; the mask line; dropped bars hatched and listed; waveform before, after and difference.
- **Controls:** loud tone -6 to -40 dBFS, or off.
- **Question:** "With the loud tone at -6 dBFS, which of these new tones would be dropped?"
- **Right:** 950 Hz at -35 dBFS.
- **900 Hz at -20:** "Close in pitch, but above the mask there (about -35 dBFS)."
- **2,000 Hz at -50:** "An octave away the mask has fallen to -86 dBFS. Quiet alone is not enough."
- **600 Hz at -45:** "Quieter, but too far in pitch: the mask there is about -70 dBFS."

## 6. Project

`sound-project`, **"Five copies: which can you trust?"** Core, 90 minutes. Skills: WAV files, measuring, `afinfo`, `afconvert`.

**Supplied** in `labs/sound/`, made by a deterministic `make.py`, which the reader gets only at the end: `original.wav` (0.5 s, 48 kHz, 16-bit mono; 1,000 Hz at -6 dBFS plus 10,000 Hz at -12) and `copy-a.wav` to `copy-e.wav`. No hardware.

- **A**, three times louder and clipped: 11,000 of 24,000 samples at the limit; new tones at 3,000 Hz (-19.4 dBFS), 8,000 (-15.9), 12,000 (-14.3).
- **B**, rounded to 6 bits: the largest step dividing every sample is 1,024 (elsewhere 1); signal to noise 33.1 dB.
- **C**, 8 kHz by keeping every sixth sample: a 2,000 Hz tone at -12.0 dBFS that was never recorded.
- **D**, filtered, then 8 kHz, honest: 2,000 Hz below -60 dBFS; 1,000 Hz still -6.0.
- **E**, header says 44,100 Hz: lasts 0.544 s, not 0.500 s; 1,000 Hz reads -53 dBFS, but 918.75 Hz reads -6.0.

All [TESTED].

**Steps.**

1. `afinfo` on all six (or Python `wave`): rate, bits, channels, duration. What already looks wrong?
2. Write `measure.py` (`wave`, `struct`, `math`): peak in dBFS; samples at the limit; the largest step that divides every sample (`math.gcd`); the level at 1,000, 2,000, 3,000, 8,000, 10,000 and 12,000 Hz, those below half the file's rate (the starter gives that function).
3. Name the fault in A, B, C and E, each with one number. If a tone has left its place, work out where it went. Say why D lost 10,000 Hz and is still not faulty.
4. Listen. Turn the system volume low first. Original first, copy A last: it is much stronger (46% of its samples are at the limit; RMS 6.3 dB up). **NOT RUN:**

   ```bash
   afplay -v 0.1 -t 0.4 original.wav
   afplay -v 0.1 -t 0.4 copy-b.wav
   afplay -v 0.1 -t 0.4 copy-a.wav   # last
   ```

   Apple's manual page lists only `-h`; `-v` and `-t` come from help output quoted by a user, with no official range. The builder checks on a Mac that 0.1 is quiet. Which faults did your ear catch, and which only the numbers?
5. Optional, **NOT RUN**:

   ```bash
   say -o voice.wav --data-format=LEI16@48000 "testing one two three"
   afconvert voice.wav -d LEI16@8000 -f WAVE voice8k.wav
   afconvert voice.wav -d aac -f m4af -b 128000 voice.m4a
   ```

   Compare the three sizes. Apple's document shows `-d`, `-f` and `-b` for AAC; the names `LEI16` and `WAVE` for `afconvert` are [UNVERIFIED] (check `afconvert -hf`).

Steps 2 and 3 need only Python 3. **Finished when** each copy has its fault, number and whether it can be repaired (E can, by the header; A, B, C cannot).

## 7. Practice

### Exercises

**`sound-ex-quantise`** (py) "Round to n bits": `quantise(samples, bits)` (samples -1.0 to 1.0; times `2**(bits-1)`, round, stay in the signed range) and `snr_db(samples, bits)`.

```python
import math

def quantise(samples, bits):
    half = 2 ** (bits - 1)
    return [max(-half, min(half - 1, round(v * half))) for v in samples]

def snr_db(samples, bits):
    half = 2 ** (bits - 1)
    out = quantise(samples, bits)
    noise = sum((q / half - v) ** 2 for q, v in zip(out, samples))
    return 10 * math.log10(sum(v * v for v in samples) / noise)
```
Checks: `quantise([0, 0.5, 1.0, -1.0], 8) == [0, 64, 127, -128]`; a 997 Hz sine of amplitude 0.99 gives 49-51 dB at 8 bits, 97-99 at 16.

**`sound-ex-shrink`** (py) "Thin or average?" The starter gives `level_db(samples, freq, rate)`.

```python
def keep_every(samples, n):
    return samples[::n]

def average_every(samples, n):
    return [sum(samples[i:i + n]) / n for i in range(0, len(samples) - n + 1, n)]
```
Check: 10,000 Hz at 48,000, n = 6, appears at 2,000 Hz: same level from the first, 14.3 dB lower from the second.

**`sound-ex-wave`** (py) "Read a recording": from the bytes of a mono 16-bit WAV return `(rate, seconds, peak_dbfs, at_limit)`.

```python
import io, math, struct, wave

def report(data):
    with wave.open(io.BytesIO(data)) as w:
        rate, n = w.getframerate(), w.getnframes()
        values = struct.unpack(f"<{n}h", w.readframes(n))
    peak = max(abs(v) for v in values)
    dbfs = round(20 * math.log10(peak / 32768), 1) if peak else None
    return rate, n / rate, dbfs, sum(v in (32767, -32768) for v in values)
```
Check: `[0, 16384, -16384, 32767]` at 8,000 Hz gives `(8000, 0.0005, 0.0, 1)`.

**`sound-ex-size`** (think) Three minutes of stereo 16-bit 44,100 Hz, and at 128 kbit/s? 31,752,000 bytes; 2,880,000 bytes; about 11 to 1.

**`sound-ex-speed`** (think) A 60-second recording made at 48,000 Hz plays for 65.3 seconds, low. Why? The stated rate is 44,100: correct it, do not resample.

**`sound-ex-delay`** (think) A singer hears an echo through 4,096-frame blocks at 48,000 Hz. Each is 85.3 ms, two are 171 ms: use smaller blocks and accept more deadlines, or monitor before the computer.

**`sound-ex-twice`** (think) MP3 to WAV to MP3: why is the last worse, though WAV is lossless? The WAV keeps the damage exactly; the second encoding drops more.

### Checkpoint `sound-checkpoint`

Right answer first; any sentence after them is the reason shown.

1. What does frequency set? Pitch / loudness / speed in air.
2. Half of full scale is about: -6 dBFS / -50 / -3.
3. 32,000 Hz sampling keeps tones below: 16,000 / 32,000 / 64,000 Hz.
4. 9,000 Hz sampled at 8,000 appears at: 1,000 / 9,000 / 4,000 Hz. 9,000 - 8,000.
5. The anti-alias filter must act: before sampling / after saving / only at playback. Later the tones are the same numbers.
6. Eight more bits lower rounding noise by about: 48 / 8 / 16 dB.
7. Turning down a clipped file: keeps the flat tops / restores the peaks / removes the added tones. The values were never written.
8. Clicks under heavy load are most likely: underruns / aliasing / dither. A block came late.
9. In AC'97 the converters are in: the codec chip / the controller / memory. The controller is digital.
10. Returns every sample exactly: FLAC / MP3 / Opus.

### Glossary terms

frequency (sound), amplitude, sample, sample rate, Nyquist frequency, alias (sampling), anti-alias filter, bit depth, quantisation (audio), clipping, dither, PCM, ADC, DAC, audio buffer, latency (audio), underrun, codec (chip), masking.

## 8. Build spec

### Files to create

`chapters/ch_sound.py`; `src/ws-sound.js`; `src/ws-9-art-sound.js` (a wave becoming dots, then steps); `src/sound.add.css`; `labs/sound/` (`make.py`, six WAVs, `measure.py` starter); `test/sound.py`.

Lab IDs: `lab-sound-wave`, `lab-sound-sampling`, `lab-sound-bits`, `lab-sound-buffer`, `lab-sound-codec`. No `sound` lab or exercise ID exists today. The lead confirms with `test/links.py` that the chapter ID and section `pr-game/sound` do not collide.

Command reference cards (`cat` `mac`): `afinfo`, `afplay` (`-v`, `-t`), `afconvert`. The builder checks each option on a Mac or marks it not run.

### Links

**Out:** those in the drafts, and `codes/lossy`, `rf-physics/waves`, `system/cmd-say`, `hw-embedded/voltage`.

**Closing paragraph:** "Sound became numbers and came back. All the while something did the arithmetic. Next: [Inside the Machine: From One Switch to a Program](#machine) builds it from one kind of switch."

**Links to add later:** `images` (then the next chapter), `video`, `ble`, `circuits`, `hardware`.

### Exact changes the lead makes

1. `data/placements.json`: `move` gains `"sound": {"part": "algo", "file": "0332", "section": ""}`; `sections` "Representing data" becomes `["formats", "codes", "sound"]`; `art` gains `"sound": "A smooth wave, the moments it was measured, and the list of numbers that is left. All a file knows about the sound is in that list."`
2. `chapters/ch_found_03_codes.py`, `glossary-and-next-steps`: replace the first two sentences with `You have seen what can be done with bytes that somebody else made. Next: [Sound: From Air to Numbers](#sound) shows how a wave in the air becomes such bytes.` Keep the sentence on [How Networks Work](#networks).
3. `chapters/ch_found_02_machine.py`, first sentence: "The last chapter showed how bits are written so that they take less space, or so that damage can be noticed." becomes `[Codes](#codes) showed how bits are written so that they take less space, or so that damage can be noticed.` This stays true when `images` and `video` are inserted. No other opener nearby changes.
4. The `lossy` sentence in `codes` (section 2).
5. `chapters/ch_rf_03_sdr.py`: the four edits (section 2); in `H3 'decimation'`, after "the rounding noise" add `([why](#sound/bits))`.
6. `ch_rf_00_physics.py`, `H2 'overload'`, after "about 6 dB per bit.": `([why](#sound/bits))`. `ch_data_05_opencv.py`, `H2 'image-resampling'`, after "This is aliasing.": `([why](#sound/aliasing))`. No locked box is touched by 3 to 6.
7. Usual records: `dist/`, generated tables, counts.

## 9. Open questions for Gotti

1. Should `sound` be home of sampling, aliasing and clipping? Then `sdr-basics#direct`, `rffold`, `sdr-basics-ex-fold` and one checkpoint question still teach folding: an exception to "one concept, one home", because IDs are permanent.
2. AC'97 and most of HD Audio are cited from copies of Intel documents on university and project servers, because intel.com refused the full specification. Acceptable? The book ships none of them.
3. The six WAV files are 208 KB, or 278 KB as base64, the book's form for downloads. Acceptable, or generate them in the reader?
4. Can you run the project commands on your Mac and paste the output?

## 10. Sources

Not used: `analog.com`, `intel.com`, `osmocom.org`, `cdc.gov`, `ncbi.nlm.nih.gov` (refused); `openstax.org` (forbids AI ingestion); `ss64.com`, `ccrma.stanford.edu` (`robots.txt` bars this agent).

1. https://www.sfu.ca/sonic-studio-webdav/handbook/Sound_Wave.html and, in the same folder, `Period.html`, `Wavelength.html`, `Frequency.html` (Truax, Handbook for Acoustic Ecology)
2. https://www.npl.co.uk/getattachment/19d0d4d3-5bd9-47d9-b392-01be4c8e453d/Speed-of-Sound-Toilet-Roll-Report.pdf?lang=en-GB
3. https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-8
4. https://www.who.int/news-room/questions-and-answers/item/deafness-and-hearing-loss-safe-listening
5. https://www.itu.int/dms_pubrec/itu-t/rec/h/T-REC-H.870-202203-I!!SUM-HTM-E.htm
6. https://fab.cba.mit.edu/classes/S62.12/docs/Shannon_noise.pdf (Shannon 1949, Theorem 1)
7. https://www.itu.int/rec/T-REC-G.711 (ITU-T G.711, title page)
8. https://www.rfc-editor.org/rfc/rfc3551 (section 4.5.14 and the payload table)
9. https://www.ti.com/lit/an/slaa013/slaa013.pdf (TI, Understanding Data Converters, 1995)
10. https://www.ti.com/lit/an/slaa523a/slaa523a.pdf (TI, High Speed Digital-to-Analog Converters Basics, sections 3 and 4)
11. https://sunsite.icm.edu.pl/Linux/alsa/manuals/intel/ac97r22.pdf (Intel, AC'97 revision 2.2, 2000; mirror)
12. https://people.freebsd.org/~chuckr/audiotech/hdarefman-ich6.pdf (Intel, ICH6 HD Audio / AC'97 Programmer's Reference, 2005; mirror)
13. https://learn.microsoft.com/en-us/windows-hardware/drivers/audio/intel-s-hd-audio-architecture
14. https://learn.microsoft.com/en-us/windows/win32/coreaudio/user-mode-audio-components
15. https://learn.microsoft.com/en-us/windows/win32/coreaudio/device-formats
16. https://learn.microsoft.com/en-us/previous-versions/windows/hardware/design/dn653308(v=vs.85)
17. https://www.w3.org/TR/webaudio/ (W3C Web Audio API 1.1, Working Draft 22 September 2026)
18. https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay
19. https://docs.python.org/3.12/library/wave.html
20. https://raw.githubusercontent.com/torvalds/linux/master/Documentation/sound/hd-audio/notes.rst
21. https://www.rfc-editor.org/rfc/rfc9639 (FLAC; CD parameters in its introduction)
22. https://www.rfc-editor.org/rfc/rfc6716
23. https://ocw.mit.edu/courses/hst-723j-neural-coding-and-perception-of-sound-spring-2005/d1ce2dcf32d32c3faafbd1fdd22262cb_maskinglabhndout.pdf
24. https://www.loc.gov/preservation/digital/formats/fdd/fdd000012.shtml
25. https://www.apple.com/apple-music/apple-digital-masters/docs/apple-digital-masters.pdf
26. https://www.unix.com/man-page/osx/1/say/ , also `.../afinfo/`, `afplay/`, `afconvert/` (Apple manual pages)
27. https://www.unix.com/os-x-apple-/267933-osx-afplay-command-line-audio-player-_manual_.html (forum, third party)
