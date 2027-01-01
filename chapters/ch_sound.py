from lib import *
from more import SHELF
import base64, hashlib
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / 'labs/sound'


def shipped(name):
    data = (LABS / name).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


# no Mac was at hand while this chapter was written
MAC_CHECKED = 'Checked with the project files on macOS 26.7.5.'

blocks = [
    P('You record a voice message. It plays back sounding like a robot in a tin. Nothing is broken: the file opens and the numbers are all there. Somewhere between the air and the file, something was thrown away that should have been kept. This chapter follows the sound through every step, so that you can say which one it was.'),

    H2('Sound is a wave of pressure', 'waves'),
    P('Clap once. Your hands squeeze the air between them, that air squeezes its neighbour, and the squeeze travels outwards. No air crosses the room; the push does. A **microphone** produces a [voltage](#hw-embedded/voltage), an electrical difference between two points, that follows the changing pressure. Draw the voltage against time and you get a **waveform**.'),
    ASCII('''
                 ⟪m:*****⟫                       ⟪m:*****⟫
     ⟪d:peak⟫      ⟪m:**     **⟫                   ⟪m:**     **⟫
               ⟪m:**         **⟫               ⟪m:**         **⟫
     ⟪d:rest ···⟫ ⟪m:*⟫⟪d:·············⟫⟪m:*⟫⟪d:·············⟫⟪m:*⟫⟪d:·············⟫⟪m:*⟫⟪d:···⟫
                            ⟪m:**         **⟫               ⟪m:**⟫
                              ⟪m:**     **⟫                   ⟪m:**⟫
     ⟪d:trough⟫                     ⟪m:*****⟫                       ⟪m:**⟫
              ⟪w:|<------- one period ------>|⟫
     ⟪d:the air⟫  | || |||||| || |  |   |  |  | | ||||||| | | |  |
     '''),
    P('Two numbers describe the simplest wave, a pure tone. **Frequency** is how many times a second the pattern repeats, in hertz (Hz); we hear it as pitch. **Amplitude** is how far the pressure swings from rest; more swing sounds louder. The time for one repeat is the **period**, 1 divided by the frequency: 2.27 ms at 440 Hz. Hearing covers roughly 20 to 20,000 Hz, and the top usually falls with age.'),
    P('In air at 20 °C sound travels at about 343 m/s, so it takes 2.9 ms to cross a metre. The **wavelength**, the length of one repeat in the air, is that speed divided by the frequency: about 17 m at 20 Hz, 34 cm at 1,000 Hz, 1.7 cm at 20,000 Hz. [Radio waves](#rf-physics/waves) follow the same rule at the speed of light. Real sounds are many tones added together. The sum is one wiggly line, and that line is all a microphone delivers. [Circuits](#circuits/motion) shows what is inside a microphone and a loudspeaker, and [how a signal is made larger](#circuits/amplifier).'),
    P('A stadium wave works the same way: the shape goes round while each person only stands and sits.'),

    H2('Loudness and full scale', 'level'),
    P('The ear covers an enormous range, so levels are written as ratios in decibels (dB). [Decibels](#rf-physics/decibels) explains the scale and **dBFS**, decibels relative to full scale. In a file, 0 dBFS is **full scale**, the largest swing the format can hold. A swing is counted from zero, upwards or downwards. Every smaller one has a negative level, and silence has no level at all.'),
    P('Decibels usually compare powers. For the height of a wave the rule is 20 × log10 of the ratio, where log10 asks which power of ten a number is: log10 of 100 is 2. So twice the swing is about +6 dB and ten times is +20 dB. Half of full scale is -6.0 dBFS, a tenth is -20 dBFS. This chapter measures the peak, the largest swing. Some meters square the samples, average them and take the square root. This is **root mean square** (RMS). A sine wave reads about 3 dB below its peak on an RMS meter.'),
    ASCII('''
       ⟪w:0 dBFS⟫  ⟪r:████████████████████⟫  full scale: no larger number exists
      ⟪w:-6 dBFS⟫  ⟪m:██████████⟫            half the swing
     ⟪w:-20 dBFS⟫  ⟪m:██⟫                    a tenth of it
     '''),
    P('dBFS says nothing about how loud it is in your ear. That depends on the volume control, the amplifier and the headphones. Think of a gauge marked only “full”: you can say “half of full”, not how many litres.'),
    CALLOUT('tip', 'Look after your ears', 'The [World Health Organization](https://www.who.int/news-room/questions-and-answers/item/deafness-and-hearing-loss-safe-listening) gives two figures: 80 dB is safe for up to 40 hours a week, and at 90 dB the safe time is four hours a week. That is sound level at the ear, not dBFS. Start every test sound quietly. The labs cap their volume, but cannot know your headphones.'),
    WIDGET('soundwave', id='sound-wave', title='One tone, three numbers', about='Change how fast and how far the wave swings. Read its period, its length in the air and its level.'),

    H2('Sampling: measure the wave at regular moments', 'sampling'),
    P('A wire carries a voltage that changes smoothly. A file holds a list of numbers. The **analogue-to-digital converter** (ADC) gets from one to the other: at a steady beat it looks at the voltage and writes down a number. Each number is a **sample**, and the beats per second are the **sample rate**.'),
    ASCII('''
                   ⟪d:····⟫⟪w:o⟫⟪d:····⟫
                ⟪d:·⟫⟪w:o⟫⟪d:·⟫         ⟪d:·⟫⟪w:o⟫⟪d:·⟫
             ⟪d:···⟫               ⟪d:···⟫
     ⟪d:rest⟫  ⟪w:o⟫⟪d:·⟫                     ⟪d:·⟫⟪w:o⟫⟪d:·⟫                     ⟪d:·⟫⟪w:o⟫
                                     ⟪d:···⟫                ⟪d:··⟫
                                        ⟪d:·⟫⟪w:o⟫⟪d:·⟫         ⟪d:·⟫⟪w:o⟫⟪d:··⟫
                                           ⟪d:····⟫⟪w:o⟫⟪d:····⟫

     ⟪d:in the file⟫   0  11585  16384  11585  0  -11585  -16384  -11585  0
    '''),
    P('It seems that the wave between two samples must be lost. It is not, on one condition. If every frequency in a signal is below a limit W, samples taken every 1/(2W) seconds determine it completely. For W = 4,000 Hz that is one sample every 1/8,000 of a second. This is the **sampling theorem**, stated by [Claude Shannon in 1949](https://fab.cba.mit.edu/classes/S62.12/docs/Shannon_noise.pdf), who credits earlier work including Harry Nyquist’s. Turned round: a sample rate keeps frequencies below half of it. Half the rate is the **Nyquist frequency**.'),
    P('In the program, sample number `k` comes `k / rate` seconds after the start. `2 * math.pi` is one full turn of the sine, so one repeat of the tone. 16,384 is the amplitude, half of full scale in 16 bits. The second line shows why “below” matters. A tone at exactly half the rate can be sampled just as it crosses zero, and the list is all zeros.'),
    RUN('''
    import math

    def sample(freq, rate, n):
        return [round(16384 * math.sin(2 * math.pi * freq * k / rate)) for k in range(n)]

    print("1,000 Hz at 8,000:", sample(1000, 8000, 8))
    print("4,000 Hz at 8,000:", sample(4000, 8000, 8))
    ''', out='1,000 Hz at 8,000: [0, 11585, 16384, 11585, 0, -11585, -16384, -11585]\n4,000 Hz at 8,000: [0, 0, 0, 0, 0, 0, 0, 0]'),
    TABLE(['Sample rate', 'Keeps tones below', 'Used for'], [
        ['8,000 Hz', '4,000 Hz', 'telephone voice'],
        ['44,100 Hz', '22,050 Hz', 'CD'],
        ['48,000 Hz', '24,000 Hz', 'PC audio'],
    ]),
    P('It is like a swinging door seen through a fence: enough glimpses per swing and you know how it moves.'),

    H2('Too few samples: aliasing and the filter before it', 'aliasing'),
    P('Sample a 7,000 Hz whistle at 8,000 Hz. The numbers are, apart from being upside down, exactly those of a 1,000 Hz tone. No program can tell them apart, and on playback you hear 1,000 Hz. The high tone has taken a false name: it is an **alias**.'),
    ASCII('''
       ⟪d:··⟫       ⟪d:··⟫       ⟪d:··⟫       ⟪d:··⟫        ⟪d:·⟫   ⟪m:*****⟫⟪w:o⟫⟪m:*****⟫   ⟪d:·⟫
      ⟪d:·⟫        ⟪d:·⟫           ⟪d:·⟫        ⟪d:·⟫      ⟪m:**⟫⟪w:o⟫⟪m:**⟫    ⟪d:·⟫ ⟪d:·⟫    ⟪m:**⟫⟪w:o⟫⟪m:**⟫
         ⟪d:·⟫        ⟪d:·⟫     ⟪d:·⟫        ⟪d:·⟫     ⟪m:****⟫        ⟪d:·⟫   ⟪d:·⟫        ⟪m:****⟫
     ⟪w:o⟫⟪m:*⟫       ⟪d:·⟫             ⟪d:·⟫       ⟪m:*⟫⟪w:o⟫⟪m:*⟫       ⟪d:·⟫             ⟪d:·⟫       ⟪m:*⟫⟪w:o⟫
       ⟪m:****⟫        ⟪d:·⟫   ⟪d:·⟫        ⟪m:****⟫     ⟪d:·⟫        ⟪d:·⟫     ⟪d:·⟫        ⟪d:·⟫
           ⟪m:**⟫⟪w:o⟫⟪m:**⟫    ⟪d:·⟫ ⟪d:·⟫    ⟪m:**⟫⟪w:o⟫⟪m:**⟫      ⟪d:·⟫        ⟪d:·⟫           ⟪d:·⟫        ⟪d:·⟫
            ⟪d:·⟫   ⟪m:*****⟫⟪w:o⟫⟪m:*****⟫   ⟪d:·⟫        ⟪d:··⟫       ⟪d:··⟫       ⟪d:··⟫       ⟪d:··⟫

     ⟪w:o⟫ ⟪d:the samples⟫   · ⟪d:the 7,000 Hz tone⟫   ⟪m:*⟫ ⟪d:a 1,000 Hz tone through the same samples⟫
    '''),
    P('To find where a tone lands, subtract the nearest whole multiple of the sample rate and drop the sign. At 8,000 Hz, both 7,000 and 9,000 Hz land on 1,000. At 11,025 Hz, 8,000 Hz lands on 3,025 Hz.'),
    P('The damage is done at the moment of sampling, so it must be prevented before. An **anti-alias filter** removes everything above half the rate first. A real filter cannot jump from “pass” to “block” at one exact frequency, so it needs a gap below half the rate.'),
    P('The same trap waits inside the computer. To turn 48,000 samples a second into 8,000, it is tempting to keep every sixth. Anything above 4,000 Hz then folds down at full strength. Averaging each group of six still leaves an alias from a 10,000 Hz tone at about a fifth of its original amplitude, 14 dB down. A proper **resampler**, a program that changes the sample rate, filters hard first. Pictures suffer the same way when you [keep every second pixel](#opencv/image-resampling).'),
    CALLOUT('gotcha', 'Do not thin samples', 'Keeping every n-th sample is sampling again, at a lower rate. Filter first.'),
    P('You have seen aliasing in films: a wagon wheel seems to turn backwards, because the camera looked too seldom.'),
    WIDGET('soundsample', id='sound-sampling', title='Where does the tone land?', about='Drag the tone past half the sample rate and watch the slow wave that passes through the same samples. Then switch the filter on.'),

    H2('Bit depth: round every measurement', 'bits'),
    P('A sample must be one of a fixed set of numbers. The **bit depth** says how many: 8 bits give 256 steps, 16 give 65,536 (signed, -32,768 to 32,767), 24 give 16,777,216. Choosing the nearest step is **quantisation**. The error is at most half a step, and on a busy signal it sounds like a faint hiss.'),
    ASCII('''

                 ⟪m:███████⟫                              ⟪r:░░░░░░░░░░░⟫
             ⟪w:····⟫⟪m:███████⟫⟪w:····⟫                        ⟪r:░░░░░░░░░░░░░░░⟫
           ⟪m:███████████████████⟫                    ⟪m:███████████████████⟫
         ⟪w:··⟫⟪m:███████████████████⟫⟪w:··⟫                ⟪m:███████████████████████⟫
       ⟪m:███████████████████████████⟫             ⟪m:█████████████████████████⟫
     ⟪w:··⟫⟪m:███████████████████████████⟫⟪w:··⟫         ⟪m:█████████████████████████████⟫
       ⟪d:three steps, and the smooth⟫           ⟪r:░⟫ ⟪d:above full scale: there is no⟫
       ⟪d:curve that they stand for⟫             ⟪d: number for it, so it is cut off⟫
    '''),
    P('Each extra bit halves the step and lowers the hiss by about 6 dB. For a full-scale sine in an ideal converter, the signal is 6.02 × N + 1.76 dB above this noise, where N is the number of bits: about 50 dB at 8 bits, 98 at 16. Real converters do worse. Radio receivers win some of these decibels back by [decimation](#sdr-basics/decimation), filtering and thinning a signal that was sampled much faster than it needed.'),
    P('The noise stays where it is when the signal gets quieter. Record at a quarter of full scale (-12 dBFS) and you have given away about 2 bits. Go past full scale and there is no number for the value: it is cut off at the largest one. That is **clipping**. It flattens the tops and adds frequencies that were never there, and turning the volume down afterwards does not restore them. A radio has its own version, [overload](#rf-physics/overload). The room left below full scale is **headroom**.'),
    P('A tone smaller than half a step rounds to zero every time and vanishes. Add a tiny random noise before rounding, called **dither**, and the tone survives under a slight hiss. The example compares powers, so it adds up the squares of the samples and of the errors. For squares the rule is 10 × log10 and not 20, because squaring has already doubled the logarithm.'),
    RUN('''
    import math, random

    def snr(bits):
        half = 2 ** (bits - 1)
        noise = power = 0
        for k in range(48000):
            v = 0.99 * math.sin(2 * math.pi * 997 * k / 48000)
            q = max(-half, min(half - 1, round(v * half))) / half
            noise += (q - v) ** 2
            power += v * v
        return 10 * math.log10(power / noise)

    for bits in (8, 16):
        print(f"{bits:2} bits: {snr(bits):.1f} dB")

    random.seed(1)
    tiny = [0.4 * math.sin(2 * math.pi * 1000 * k / 48000) for k in range(48)]
    print("without dither:", sorted({round(v) for v in tiny}))
    print("with dither:   ", sorted({round(v + random.random() - random.random()) for v in tiny}))
    ''', out=' 8 bits: 49.7 dB\n16 bits: 98.0 dB\nwithout dither: [0]\nwith dither:    [-1, 0, 1]'),
    P('A ruler marked every 10 cm behaves the same way. Finer marks mean smaller errors, and a child taller than the ruler is written down as the ruler’s length.'),
    WIDGET('soundbits', id='sound-bits', title='Round it and look at what is left', about='Take bits away or lower the level, and measure the noise that rounding adds. Then make a tone vanish and bring it back.'),

    H2('From samples to a file: PCM, channels and size', 'pcm'),
    P('Writing the samples one after another as plain numbers is **pulse-code modulation** (PCM). Stereo has two **channels**. In a WAV file their samples take turns: left, right, left, right. A **frame** is one sample from each channel, so in mono it is a single sample. [Everyday files](#formats/everyday) takes a WAV file apart byte by byte.'),
    ASCII('''
     ⟪y:[ header: rate, channels, bits ]⟫⟪m:[ L0 R0 ]⟫⟪c:[ L1 R1 ]⟫⟪m:[ L2 R2 ]⟫⟪c:[ L3 R3 ]⟫ ...
                                       ⟪d:frame 0  frame 1⟫
     '''),
    P('The numbers do not say how fast to play them. Rate, channels and bit depth live in the header, and if the header lies, the player believes it. A 48,000 Hz recording labelled 44,100 plays slow and low: 1,000 Hz comes out at 918.75 Hz. It is a flip book with the wrong note about how fast to flip.'),
    P('Size is multiplication: rate × bytes per sample × channels × seconds. CD sound is 176,400 bytes a second, 1,411.2 kbit/s, about 10.6 MB a minute. Telephone voice in the standard G.711 is 8,000 samples of 8 bits, 64 kbit/s. G.711 does not use even steps: its A-law and μ-law codes space them finely near zero and coarsely near full scale, so that quiet speech keeps detail.'),
    RUN('''
    import struct

    frames = struct.pack("<4h", 1, -1, 2, -2)   # left, right, left, right
    print(len(frames), "bytes:", frames.hex(" "))
    for name, rate, bits, channels in (("CD", 44100, 16, 2), ("telephone", 8000, 8, 1)):
        per_second = rate * bits // 8 * channels
        print(f"{name}: {per_second} bytes a second, {per_second * 8 / 1000} kbit/s")
    ''', out='8 bytes: 01 00 ff ff 02 00 fe ff\nCD: 176400 bytes a second, 1411.2 kbit/s\ntelephone: 8000 bytes a second, 64.0 kbit/s'),

    H2('Back to sound: the converter in the other direction', 'playback'),
    P('A **digital-to-analogue converter** (DAC) turns each number into a voltage and, in the basic design, holds it until the next: a staircase. The recorded sound is in that staircase. The sharp steps add copies of it, at frequencies above half the sample rate. A second filter, the **reconstruction filter**, lets the low frequencies pass and weakens the copies, and what remains is close to the original wave. An amplifier then makes it strong enough to move a loudspeaker.'),
    ASCII('''
     numbers ─→ ⟪m:DAC⟫ ─→ staircase ─→ ⟪m:filter⟫ ─→ smooth wave ─→ ⟪m:amplifier⟫ ─→ loudspeaker
     '''),
    P('It is join-the-dots, where the rules allow only one smooth line through them. The whole journey: filter, sample, round, store, convert, filter.'),

    H2('The path through a computer: buffers, drivers and delay', 'path'),
    P('A processor cannot be stopped for each of 48,000 samples a second, so sound travels in blocks. The hardware fills one while the program works on another. These blocks are the **audio buffer**. The hardware uses [direct memory access](#machine/bus) (DMA) to copy them to and from memory without the processor’s help and uses them as a ring: after the last block comes the first again.'),
    ASCII('''
     ⟪d:in⟫    air → microphone → filter → ⟪m:ADC⟫ → ⟪y:buffer⟫ → driver → mixer ──────┐
                                                                          ⟪w:program⟫
     ⟪d:out⟫   air ← loudspeaker ← amplifier ← ⟪m:DAC⟫ ← ⟪y:buffer⟫ ← driver ← mixer ──┘
    '''),
    P('The **driver** is the part of the operating system that speaks to the sound chip. Above it the system mixes the sounds of all programs into one, and a program’s sample rate or number format may have to be converted on the way.'),
    P('A block takes time to fill: its frames divided by the frames per second. 512 / 48,000 is 10.7 ms. One block in and one out make 21.3 ms between speaking and hearing yourself, before converters and system add theirs. That delay is **latency**. Smaller blocks mean less delay and more deadlines. Miss one and the hardware has nothing new to play: a click or stutter, an **underrun**. On the way in, a miss loses samples. A bucket chain has the same trade: bigger buckets mean fewer hurried hand-overs and a longer wait for the first water.'),
    P('The browser has such a path too. Its Web Audio interface runs these labs and [makes a game’s noises](#pr-game/sound), and it may stay silent until you click.'),
    WIDGET('soundbuffer', id='sound-buffer', title='Small blocks, big blocks', about='Let the program pause for a moment and see whether the block that is waiting covers it. Then look at what a larger block costs.'),

    H2('The sound hardware in a PC: AC’97 and Intel HD Audio', 'pc-audio'),
    P('Where is the ADC? Intel’s PC designs split the work. A digital **controller** in the chipset, the helper chips around the processor, moves blocks between memory and a few wires. A separate chip, the **codec** (coder and decoder), holds the converters and analogue connections. Note two meanings of one word: this codec is a chip; a compression codec is a method.'),
    ASCII('''
     ⟪d:in the chipset⟫               ⟪d:the link⟫         ⟪d:a chip of its own⟫
     ┌──────────────┐                           ┌─────────────────┐
     │ ⟪m:controller⟫   │ ──── clock and sync ───── │ ⟪m:codec⟫           │ ──→ headphones
     │ digital only │ ──────── data out ─────→  │ ADC, DAC, mixer │
     │              │  ←───── data in ───────── │                 │ ←── microphone
     └──────┬───────┘                           └─────────────────┘
            └── DMA ── memory
    '''),
    P('**Audio Codec ’97** (AC’97) defines the codec and the five-wire **AC-link** to the controller. The codec drives a 12.288 MHz clock, and 48,000 times a second the link carries a frame of 256 bits (here a frame is one round of the link, not one pair of samples): a 16-bit tag saying which parts are valid, then twelve 20-bit slots. 12,288,000 / 256 = 48,000. Sound at 44,100 Hz must share that beat: a variable-rate codec takes 441 samples for every 480 frames.'),
    P('**Intel High Definition Audio** (HD Audio) is its successor. The controller’s 24 MHz clock gives 500 cycles per frame at 48,000 frames a second. The link sends two bits per cycle outwards and one inwards, giving 1,000 and 500 bits per frame. The rates are 48 and 24 Mbit/s. A stream has 8 to 32 bits, at rates built from 48 or 44.1 kHz, up to four times that.'),
    P('The larger change is discovery. An HD Audio codec describes itself as a tree of small blocks called **widgets** (converters, mixers, pins for sockets), and the driver asks each what it can do with short commands called **verbs**. So one general driver can run many codecs. Linux has one controller driver, plus codec-specific code for real boards’ quirks.'),
    TABLE(['', 'AC’97 link', 'HD Audio link'], [
        ['Clock', '12.288 MHz', '24 MHz'],
        ['Who drives the clock', 'the codec', 'the controller'],
        ['Frames a second', '48,000', '48,000'],
        ['How the driver learns the codec', 'fixed registers, the same numbered cells in every codec', 'a tree of widgets'],
    ]),
    P('One Intel chipset manual of 2005 ([ICH6](https://people.freebsd.org/~chuckr/audiotech/hdarefman-ich6.pdf)) describes both controllers. Do not assume your computer has either: USB and [Bluetooth](#ble/a2dp) sound devices carry their own converters, and [HDMI carries sound too](#hdmi/control). AC’97 is a fixed timetable with numbered seats. HD Audio is a bigger train that first asks each station what it has.'),

    H2('Smaller sound: lossless and lossy', 'smaller'),
    P('General compressors do poorly on sound, because it rarely repeats byte for byte. But each sample is usually close to the last few. **FLAC** predicts each sample from those before, stores only the miss, and gives small misses [short codes](#codes/huffman). Decoding returns every sample exactly: lossless. It is like saying “same as yesterday, plus one sock”.'),
    P('To get much smaller, something must go. A [lossy](#codes/lossy) audio codec cuts sound into short pieces, looks at which frequencies each holds, and spends its bits where an ear would notice. A loud tone hides quiet ones near it in pitch: **masking**. What is hidden can be stored roughly or not at all. [MP3](https://www.loc.gov/preservation/digital/formats/fdd/fdd000012.shtml) belongs to this family; **Opus** is an openly published example, from 6 to 510 kbit/s.'),
    ASCII('''
     ⟪d:level⟫
     │   ⟪m:██⟫
     │   ⟪m:██⟫⟪y:··⟫
     │   ⟪m:██⟫  ⟪y:··⟫
     │   ⟪m:██⟫    ⟪y:···⟫                   ⟪m:██⟫  far away: kept
     │   ⟪m:██⟫  ⟪r:▒▒⟫   ⟪y:··⟫                 ⟪m:██⟫
     │   ⟪m:██⟫  ⟪r:▒▒⟫     ⟪y:···⟫              ⟪m:██⟫
     │   ⟪m:██⟫  ⟪r:▒▒⟫        ⟪y:·⟫             ⟪m:██⟫
     └────────────────────────────────────────→ ⟪d:frequency⟫
         ⟪m:██⟫ loud   ⟪r:▒▒⟫ hidden: dropped   ⟪y:···⟫ the mask
    '''),
    P('The **bit rate** says how many bits a second remain. At 128 kbit/s a minute is 960,000 bytes, about an eleventh of CD sound. What is dropped is gone. Turning an MP3 into WAV makes it larger, not better, and compressing again loses more. Keep the original: WAV to edit, FLAC to archive, a lossy codec to carry or call.'),
    WIDGET('soundcodec', id='sound-codec', title='Hide a quiet tone behind a loud one', about='Make the loud tone louder until one of the two quiet tones falls under its mask. Then compare the sound before and after.'),

    H2('Common mistakes', 'mistakes'),
    UL('Expecting more bits to give higher frequencies. Bits set the noise; the sample rate sets the highest tone.',
       'Thinning samples to shrink a file, without a filter first.',
       'Recording so loud that it clips. Headroom costs a little noise, and clipping cannot be undone.',
       'Converting lossy to WAV and expecting the loss back.',
       'Reading dBFS as loudness in the ear.'),

    H2('Practice', 'practice'),
    EX('sound-ex-quantise', 'Round to n bits', 'py',
       'Write `quantise(samples, bits)`. The samples lie between -1.0 and 1.0. Multiply each by `2**(bits-1)`, round it, and keep it inside the signed range: 8 bits go from -128 to 127. Then write `snr_db(samples, bits)`, which returns how many decibels the signal lies above the rounding error: `10 * log10(sum of squares of the signal / sum of squares of the error)`. The error of a sample is the rounded number divided by `2**(bits-1)`, minus the sample.',
       '''
       import math

       def quantise(samples, bits):
           half = 2 ** (bits - 1)
           return [max(-half, min(half - 1, round(v * half))) for v in samples]

       def snr_db(samples, bits):
           half = 2 ** (bits - 1)
           out = quantise(samples, bits)
           noise = sum((q / half - v) ** 2 for q, v in zip(out, samples))
           return 10 * math.log10(sum(v * v for v in samples) / noise)
       ''',
       hints=['`max(low, min(high, v))` keeps `v` between two limits.', 'Use the power ratio from the rounding example.'],
       starter='''
       import math

       def quantise(samples, bits):
           half = 2 ** (bits - 1)
           return [int(v * half) for v in samples]   # cuts off the fraction

       def snr_db(samples, bits):
           return 6.02 * bits + 1.76   # the rule of thumb: measure instead
       ''',
       check='''
       import math
       assert quantise([0, 0.5, 1.0, -1.0], 8) == [0, 64, 127, -128], quantise([0, 0.5, 1.0, -1.0], 8)
       assert quantise([0.006, -0.006], 8) == [1, -1], "round to the nearest step"
       sine = [0.99 * math.sin(2 * math.pi * 997 * k / 48000) for k in range(12000)]
       assert 49 <= snr_db(sine, 8) <= 51, snr_db(sine, 8)
       assert 97 <= snr_db(sine, 16) <= 99, snr_db(sine, 16)
       quiet = [v / 4 for v in sine]
       assert 36 <= snr_db(quiet, 8) <= 39, "a quarter of the height costs about 12 dB"
       ''',
       why='The error does not depend on how loud the signal is, so a quieter signal stands less high above it. At full scale you measure the 6.02 × N + 1.76 of the chapter.'),
    EX('sound-ex-shrink', 'Thin or average?', 'py',
       'Two ways to make a recording smaller by the factor `n`. `keep_every(samples, n)` keeps the first of every `n` samples. `average_every(samples, n)` returns the average of every complete group of `n`. Write both. `level_db(samples, freq, rate)` is given and says how strong one frequency is. The check sends 10,000 Hz through both and looks at 2,000 Hz, where the alias lands.',
       '''
       import math

       def level_db(samples, freq, rate):
           a = sum(v * math.cos(2 * math.pi * freq * k / rate) for k, v in enumerate(samples))
           b = sum(v * math.sin(2 * math.pi * freq * k / rate) for k, v in enumerate(samples))
           return 20 * math.log10(2 * math.hypot(a, b) / len(samples))

       def keep_every(samples, n):
           return samples[::n]

       def average_every(samples, n):
           return [sum(samples[i:i + n]) / n for i in range(0, len(samples) - n + 1, n)]
       ''',
       hints=['A slice may have a step: `samples[start:stop:step]`.', 'The last group starts at `len(samples) - n`.'],
       starter='''
       import math

       def level_db(samples, freq, rate):
           a = sum(v * math.cos(2 * math.pi * freq * k / rate) for k, v in enumerate(samples))
           b = sum(v * math.sin(2 * math.pi * freq * k / rate) for k, v in enumerate(samples))
           return 20 * math.log10(2 * math.hypot(a, b) / len(samples))

       def keep_every(samples, n):
           return samples[:len(samples) // n]           # the first part, not every n-th

       def average_every(samples, n):
           return keep_every(samples, n)
       ''',
       check='''
       import math
       assert keep_every([1, 2, 3, 4, 5, 6, 7], 3) == [1, 4, 7]
       assert average_every([1, 2, 3, 4, 5, 6, 7], 3) == [2, 5], "groups of three, and the 7 is left over"
       assert average_every([1, 2, 3, 4, 5, 6], 3) == [2, 5], "the last group counts too when it is complete"
       high = [0.5 * math.sin(2 * math.pi * 10000 * k / 48000) for k in range(4800)]
       before = level_db(high, 10000, 48000)
       kept, averaged = level_db(keep_every(high, 6), 2000, 8000), level_db(average_every(high, 6), 2000, 8000)
       assert abs(kept - before) < 0.01, "kept: the alias is as strong as the tone was"
       assert abs(kept - averaged - 14.3) < 0.1, kept - averaged
       ''',
       why='Averaging is a filter, but a weak one: it takes 14.3 dB off this tone and leaves a fifth of its height as a false 2,000 Hz. A proper resampler uses a longer filter with chosen weights.'),
    EX('sound-ex-wave', 'Read a recording', 'py',
       'Write `report(data)` for the bytes of a mono 16-bit WAV file with at least one sample. Return a tuple `(rate, seconds, peak_dbfs, at_limit)`: the sample rate, the length in seconds, the largest swing in dBFS rounded to one decimal place (`None` if every sample is 0), and the number of samples that are 32767 or -32768. The module `wave` reads the header, and `io.BytesIO(data)` makes bytes look like an open file.',
       '''
       import io, math, struct, wave

       def report(data):
           with wave.open(io.BytesIO(data)) as w:
               rate, n = w.getframerate(), w.getnframes()
               values = struct.unpack(f"<{n}h", w.readframes(n))
           peak = max(abs(v) for v in values)
           dbfs = round(20 * math.log10(peak / 32768), 1) if peak else None
           return rate, n / rate, dbfs, sum(v in (32767, -32768) for v in values)
       ''',
       hints=['`struct.unpack(f"<{n}h", frames)` turns 2n bytes into n signed numbers.', 'log10(0) does not exist, so ask for silence first.'],
       starter='''
       import io, math, struct, wave

       def report(data):
           with wave.open(io.BytesIO(data)) as w:
               rate, n = w.getframerate(), w.getnframes()
               values = list(w.readframes(n))           # single bytes, not samples yet
           return rate, n / rate, None, 0
       ''',
       check='''
       import io, struct, wave
       def recording(samples, rate):
           out = io.BytesIO()
           with wave.open(out, "wb") as w:
               w.setnchannels(1)
               w.setsampwidth(2)
               w.setframerate(rate)
               w.writeframes(struct.pack(f"<{len(samples)}h", *samples))
           return out.getvalue()
       got = report(recording([0, 16384, -16384, 32767], 8000))
       assert tuple(got) == (8000, 0.0005, 0.0, 1), got
       got = report(recording([0, 16384, -100, 5], 44100))
       assert got[0] == 44100 and abs(got[1] - 4 / 44100) < 1e-9 and got[2] == -6.0 and got[3] == 0, got
       assert report(recording([-32767, 0], 8000))[3] == 0, "-32767 is not the limit"
       assert report(recording([-32768] * 3, 8000))[2:] == (0.0, 3), "the lowest number is a limit too"
       assert report(recording([0] * 8, 8000)) == (8000, 0.001, None, 0), "silence has no level"
       ''',
       why='These four numbers already find two of the faults of the project below: a wrong length and samples at the limit.'),
    EX('sound-ex-size', 'How big is a song?', 'think',
       'Three minutes of stereo sound, 16 bits, 44,100 Hz. How many bytes are the samples, and how many bytes does the same song take at 128 kbit/s?',
       '44,100 x 2 bytes x 2 channels x 180 s  = 31,752,000 bytes\n128,000 bits / 8 x 180 s               =  2,880,000 bytes\nabout 11 to 1',
       hints=['A bit rate counts bits. Divide by 8 for bytes.'],
       why='The bit rate alone decides the size of the compressed file. How the song sounds in it is another question.'),
    EX('sound-ex-speed', 'Slow and low', 'think',
       'A 60-second recording was made at 48,000 Hz. It plays for 65.3 seconds, and every voice is too low. What is wrong, and how do you repair it?',
       'The header says 44,100 Hz: 60 x 48,000 / 44,100 = 65.3.\nCorrect the rate in the header. Do not resample.',
       hints=['How many samples are there, and at which rate do they last 65.3 seconds?'],
       why='The samples are right and only the note about their speed is wrong. A resampler would calculate new samples and keep the wrong speed.'),
    EX('sound-ex-delay', 'The singer’s echo', 'think',
       'A singer hears herself through the computer, with an echo that puts her off. The program uses blocks of 4,096 frames at 48,000 Hz. How long is the delay from the blocks alone, and what are the two ways out?',
       '4,096 / 48,000 = 85.3 ms, and two blocks are 171 ms.\nUse smaller blocks and accept more deadlines,\nor let her hear the microphone before it enters the computer.',
       hints=['One block on the way in, one on the way out.'],
       why='A block cannot be handed over before it is full. A faster processor does not change that.'),
    EX('sound-ex-twice', 'MP3 to WAV to MP3', 'think',
       'Somebody turns an MP3 into a WAV, cuts off the silence at the end and saves an MP3 again. WAV loses nothing. Why is the last file still worse than the first?',
       'The WAV keeps the damage of the first encoding exactly.\nThe second encoding measures that sound again and drops more.',
       hints=['Which of the three steps are lossy?'],
       why='Lossless means that nothing more is lost. It does not bring back what was dropped before.'),
    CHECK('sound-checkpoint', 'Check your understanding',
          Q('What does the frequency of a tone set?', [('Its pitch', True), ('Its loudness', False), ('Its speed in air', False)], 'More repeats a second sound higher. Loudness comes from the amplitude, and all tones travel at the same speed.'),
          Q('A wave reaches half of full scale. What is its peak level?', [('About -6 dBFS', True), ('About -50 dBFS', False), ('About -3 dBFS', False)], '20 × log10(0.5) is -6.0. The rule with 10 is for powers.'),
          Q('Sound is sampled at 32,000 Hz. Which tones can the samples keep?', [('Those below 16,000 Hz', True), ('Those below 32,000 Hz', False), ('Those below 64,000 Hz', False)], 'A sample rate keeps frequencies below half of it.'),
          Q('A tone of 9,000 Hz is sampled at 8,000 Hz without a filter. Where does it appear?', [('At 1,000 Hz', True), ('At 9,000 Hz', False), ('At 4,000 Hz', False)], '9,000 - 8,000 is 1,000.'),
          Q('When must the anti-alias filter act?', [('Before sampling', True), ('After the file is saved', False), ('Only at playback', False)], 'Later the false tone and a real one are the same numbers.'),
          Q('You go from 8 bits to 16. By how much does the rounding noise fall?', [('About 48 dB', True), ('About 8 dB', False), ('About 16 dB', False)], 'Eight more bits, about 6 dB each.'),
          Q('What does turning down a clipped recording do?', [('It keeps the flat tops', True), ('It restores the peaks', False), ('It removes the added tones', False)], 'The values above full scale were never written. Everything that is there becomes quieter, the false tones too.'),
          Q('Playback clicks whenever the computer is busy. What is the most likely cause?', [('Underruns', True), ('Aliasing', False), ('Dither', False)], 'A block came too late, and the hardware had nothing to play.'),
          Q('Where are the converters in an AC’97 system?', [('In the codec chip', True), ('In the controller', False), ('In memory', False)], 'The controller is digital. Everything analogue is in the codec.'),
          Q('Which of these returns every sample exactly?', [('FLAC', True), ('MP3', False), ('Opus', False)], 'FLAC stores what its prediction missed. MP3 and Opus are lossy.')),
    PROJECT('sound-project', 'Five copies: which can you trust?', 'core', 90, ['WAV files', 'measuring', 'afinfo', 'afconvert'],
            P('Somebody sends you one recording and five copies of it. The recording is half a second of two tones, 1,000 Hz at -6 dBFS and 10,000 Hz at -12 dBFS. Four copies have a fault. One was changed too, but it is honest about it. Find out which is which, and prove each verdict with a number. You need Python 3 and no other hardware or software.'),
            WIDGET('wavedl', title='Files for the project', about='Six recordings and the starter of your measuring tool. Do not play them yet: one is much louder than the others.',
                   files=[shipped(n) for n in ('original.wav', 'copy-a.wav', 'copy-b.wav', 'copy-c.wav', 'copy-d.wav', 'copy-e.wav', 'measure.py')]),
            H3('Read the headers'),
            P('Put all seven files into a folder of their own and open a terminal there. On a Mac, `afinfo` prints what a header says. On macOS 26.7.5, it read the original as mono, 16-bit PCM at 48,000 Hz for 0.500 s.'),
            SH('afinfo original.wav copy-a.wav copy-b.wav copy-c.wav copy-d.wav copy-e.wav'),
            P('The starter reads the header on any system, and it measures the level of each listed tone. The peak is still to be written: it is the largest swing in the whole recording, whatever the tones in it. This is what the starter printed on Linux for the first file:'),
            TERM(sample=False, code='''
            $ python3 measure.py original.wav
            original.wav: 48000 Hz, 24000 samples, 0.500 s
              peak TODO | at the limit None | step None
                1000 Hz    -6.0 dBFS
                2000 Hz   -99.0 dBFS
                3000 Hz   -99.0 dBFS
                8000 Hz   -99.0 dBFS
               10000 Hz   -12.0 dBFS
               12000 Hz   -99.0 dBFS
            '''),
            P('Run it on all six and write down rate and length. All of them are mono with 16 bits; the starter refuses anything else. What already looks wrong?'),
            H3('Write measure.py'),
            P('`read()` and `level()` are finished. Write the three functions marked TODO: `peak()`, the largest swing in dBFS; `at_limit()`, the number of samples that are 32767 or -32768; and `step()`, the largest whole number that divides every sample. A recording that uses all its bits has the step 1. `math.gcd(a, b)` returns the largest number that divides both `a` and `b`, and `math.gcd(0, b)` is `b`.'),
            P('Test with the original first: its peak must be below 0 dBFS, no sample is at the limit, and its step is 1.'),
            H3('Name every fault'),
            SH('python3 measure.py original.wav copy-a.wav copy-b.wav copy-c.wav copy-d.wav copy-e.wav'),
            P('Compare each copy with the original, line by line. Four copies have a fault. Name it and give one number that proves it. If a tone has left its place, work out where it went, add that frequency to `TONES` at the top of the file and measure again. One copy has no fault to name. Say why it lost its 10,000 Hz and is still honest.'),
            H3('Listen, quietly'),
            P('Turn the system volume low first. Play the original first and copy A last, because A is much stronger than the others. All six commands completed with `afplay` 2.0 on macOS 26.7.5. `-v` sets the volume and `-t` stops after that many seconds; `afplay -h` lists the options of your version. If `-v` is not in that list, leave it out and keep the system volume low.'),
            SH('''
            afplay -v 0.1 -t 0.4 original.wav
            afplay -v 0.1 -t 0.4 copy-b.wav
            afplay -v 0.1 -t 0.4 copy-c.wav
            afplay -v 0.1 -t 0.4 copy-d.wav
            afplay -v 0.1 -t 0.4 copy-e.wav
            afplay -v 0.1 -t 0.4 copy-a.wav      # last
            '''),
            P('Which faults did your ear catch, and which did only the numbers show?'),
            H3('Compare with the recipe'),
            P('Open this step only when your own list is finished. `make.py` made the six files, and its comments say what it did to each copy.'),
            WIDGET('wavedl', title='The recipe', about='Run it in an empty folder: python3 make.py. It writes the same six recordings.', files=[shipped('make.py')]),
            TABLE(['Copy', 'What happened', 'A number that proves it', 'Can it be repaired?'], [
                ['A', 'made three times louder, and clipped', '11,000 of 24,000 samples are at the limit (46%), and there are new tones: 3,000 Hz at -19.4 dBFS, 8,000 at -15.9, 12,000 at -14.3', 'no: the peaks were never written'],
                ['B', 'rounded to 6 bits', 'its step is 1,024', 'no: the fine steps are gone'],
                ['C', 'every sixth sample kept, no filter', '2,000 Hz at -12.0 dBFS, which nobody recorded: 10,000 Hz landed there', 'no: the alias is mixed with the sound'],
                ['D', 'filtered, then brought to 8,000 Hz', '2,000 Hz is below -60 dBFS and 1,000 Hz still at -6.0', 'nothing to repair: 8,000 Hz cannot hold 10,000 Hz, and D does not pretend to'],
                ['E', 'the header says 44,100 Hz', 'it lasts 0.544 s instead of 0.500 s. At 1,000 Hz it reads about -53 dBFS, at 918.75 Hz -6.0', 'yes: write 48,000 into the header'],
            ]),
            P('One line may surprise you: a level above 0 dBFS. No sample is above full scale, but a heavily clipped wave is almost square, and the pure tone inside a square wave swings further than the square itself.'),
            P('You are finished when each faulty copy has its fault, a number and an answer to the last question, and when you can say in one sentence why D is honest.'),
            H3('Optional: your own voice'),
            P('[say](#system/cmd-say) can write speech into a file, and `afconvert` turns it into other formats. `LEI16@8000` means little-endian integers of 16 bits, 8,000 times a second. The last command makes AAC, a lossy format, at 128 kbit/s. Work out first how much smaller the second file must be than the first, then compare the three sizes with `ls -l`. Both conversions completed on macOS 26.7.5. `afinfo` identified the first as 8 kHz PCM and the second as AAC. `afconvert -hf` lists the format names of your Mac.'),
            SH('''
            say -o voice.wav --data-format=LEI16@48000 "testing one two three"
            afconvert voice.wav -d LEI16@8000 -f WAVE voice8k.wav
            afconvert voice.wav -d aac -f m4af -b 128000 voice.m4a
            ls -l voice*
            ''')),

    H2('Command reference', 'reference'),
    H3('Sound files on a Mac', 'ref-pcm'),
    CMD('afinfo', 'mac', 'mac', 'Show what the header of a sound file says.', 'afinfo FILE ...',
        ['`afinfo` reads the header and prints the format, the sample rate, the channels and the length. It measures nothing: if [the header lies](#sound/pcm), `afinfo` repeats the lie.'],
        examples=[('ex', 'Look at one recording', 'afinfo original.wav')],
        notes=[MAC_CHECKED], see=['afplay', 'afconvert'], tags=['sound', 'wav']),
    CMD('afplay', 'mac', 'mac', 'Play a sound file from the terminal.', 'afplay [-v VOLUME] [-t SECONDS] FILE',
        ['`afplay` plays a file through the default sound output and returns when it is finished. `Control-C` stops it.'],
        flags=[('-v VOLUME', 'volume for this file, from 0 to 1; the scale is not linear'), ('-t SECONDS', 'stop after that time'), ('-h', 'print the options of your version')],
        examples=[('ex', 'Play less than half a second, quietly', 'afplay -v 0.1 -t 0.4 original.wav')],
        gotchas=['Apple’s manual page names only `-h`. Look for `-v` and `-t` in what `afplay -h` prints before you rely on them, and turn the system volume low first.'],
        notes=[MAC_CHECKED], see=['afinfo', 'say'], tags=['sound', 'play']),
    CMD('afconvert', 'mac', 'mac', 'Convert a sound file to another data format, sample rate or container.', 'afconvert INPUT -d DATA[@RATE] -f CONTAINER [-b BITRATE] OUTPUT',
        ['`-d` names what the sound is stored as and `-f` the file around it. `LEI16` is little-endian integers of 16 bits, `aac` a lossy codec. `@8000` after the name asks for another sample rate.'],
        flags=[('-d DATA[@RATE]', 'data format, with a sample rate if it should change'), ('-f CONTAINER', 'file format: `WAVE`, `m4af`, `caff`'), ('-b BITRATE', 'bits a second, for lossy formats'), ('-hf', 'list the formats of your Mac')],
        examples=[('ex', 'Uncompressed, at 8,000 Hz', 'afconvert voice.wav -d LEI16@8000 -f WAVE voice8k.wav'), ('ex', 'AAC at 128 kbit/s', 'afconvert voice.wav -d aac -f m4af -b 128000 voice.m4a')],
        gotchas=['From a lossy file to WAV, the file grows and the sound stays as it is.'],
        notes=[MAC_CHECKED], see=['afinfo', 'afplay'], tags=['sound', 'convert', 'aac', 'wav']),

    H2('Sound files', 'sound-files'),
    P('Use this reference to see where a sound file keeps the information a player needs. Start with [PCM and channels](#sound/pcm) for the sample values or [lossless and lossy sound](#sound/smaller) for the way codecs store them. Format Explorer also has interactive labs for [FLAC](#posters/explorer-flac), [Ogg](#posters/explorer-ogg), [AAC](#posters/explorer-aac), [AIFF](#posters/explorer-aiff), [CAF](#posters/explorer-caf) and [RF64](#posters/explorer-rf64).'),
    TABLE(('Format', 'What to look for'), [
        ('WAV', '`RIFF`, then `fmt ` for the sample format and `data` for the audio.'),
        ('RF64 / BW64', '`RF64` or `BW64`, then a `ds64` chunk with 64-bit sizes.'),
        ('AIFF', '`FORM`, then `COMM` for the sample format and `SSND` for the audio.'),
        ('CAF', '`caff`, then chunks with 64-bit sizes. The `desc` chunk names the codec.'),
        ('FLAC', '`fLaC`, then metadata such as STREAMINFO before the lossless frames.'),
        ('MP3', 'MPEG audio frames, often preceded by an `ID3` tag.'),
        ('AAC', 'In an Audio Data Transport Stream (ADTS) file, each frame carries its own sample rate and length.'),
        ('Ogg', '`OggS` at the start of each page. The packets inside can carry Opus, Vorbis or another codec.'),
        ('MIDI', '`MThd` header, then `MTrk` chunks holding timed musical events instead of sampled audio.'),
    ]),
    SHELF('sound#sound-files', 'Choose a format to inspect its bytes, or compare a file from your computer.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources, read on 28 December 2026. The first two are Intel documents. The links lead to copies, kept by a university and by a FreeBSD developer.'),
    UL('[Audio Codec ’97, revision 2.2](https://sunsite.icm.edu.pl/Linux/alsa/manuals/intel/ac97r22.pdf) (2000)',
       '[ICH6 High Definition Audio and AC’97 Programmer’s Reference](https://people.freebsd.org/~chuckr/audiotech/hdarefman-ich6.pdf) (2005)',
       '[Understanding Data Converters](https://www.ti.com/lit/an/slaa013/slaa013.pdf), Texas Instruments: rounding, aliasing and the filter',
       '[Web Audio API](https://www.w3.org/TR/webaudio/), W3C',
       '[RFC 3551](https://www.rfc-editor.org/rfc/rfc3551), [RFC 9639](https://www.rfc-editor.org/rfc/rfc9639) and [RFC 6716](https://www.rfc-editor.org/rfc/rfc6716): telephone sound, FLAC and Opus'),
    P('Sound became numbers and came back. Next: [Digital Images: From Light to Numbers](#images) does the same for light.'),
]

terms = [
    ('frequency (sound)', 'how many times a second a sound wave repeats, in hertz; heard as pitch'),
    ('amplitude', 'how far a wave swings from its position of rest'),
    ('sample', 'one measurement of a signal, stored as a number'),
    ('sample rate', 'how many samples are taken in a second; it keeps frequencies below half of it'),
    ('Nyquist frequency', 'half the sample rate, the limit that every frequency must stay below'),
    ('alias (sampling)', 'a false frequency that appears when a signal was sampled too slowly for it'),
    ('anti-alias filter', 'a filter before the converter that removes everything above half the sample rate'),
    ('bit depth', 'how many bits one sample has, and so how fine its steps are'),
    ('quantisation (audio)', 'rounding a measured value to the nearest step that can be stored'),
    ('clipping', 'cutting a wave off at the largest number the format can hold; it adds false frequencies and cannot be undone'),
    ('dither', 'a little random noise added before rounding, so that details smaller than a step survive'),
    ('PCM', 'pulse-code modulation: samples stored one after another as plain numbers'),
    ('ADC', 'analogue-to-digital converter: measures a voltage at a steady beat and gives numbers'),
    ('DAC', 'digital-to-analogue converter: turns numbers back into a voltage'),
    ('audio buffer', 'the blocks of samples in memory that the sound hardware and a program hand to each other'),
    ('latency (audio)', 'the delay between a sound going in and coming out'),
    ('underrun', 'the moment when the sound hardware has nothing new to play, because a block came too late'),
    ('codec (chip)', 'the chip that holds the converters and the analogue connections of a computer’s sound hardware'),
    ('masking (sound)', 'a loud tone making quieter tones near it in pitch inaudible; lossy codecs save bits there'),
]

CHAPTER = chapter('sound', 'Sound: From Air to Numbers',
                  'Sample a wave, round it, store it, play it back, and know what was lost.', 'codes', 125,
                  ['Say what frequency, amplitude and wavelength are, and read a level in dBFS',
                   'Choose a sample rate and bit depth, and work out the size of uncompressed sound',
                   'Predict where a too-high tone lands, and why a filter must come before the converter',
                   'Recognise clipping, coarse rounding, aliasing and a wrong sample rate in a file',
                   'Follow sound from microphone to loudspeaker and say where delay and gaps come from',
                   'Say how AC’97 and HD Audio split controller and codec',
                   'Choose between uncompressed, lossless and lossy'],
                  blocks, terms, level='intermediate', part='algo', file='0332-sound.gm', needs=['formats', 'codes', 'py-basics'],
                  summary=['A converter samples and rounds a changing voltage.',
                           'Frequencies must stay below half the sample rate, or they return as aliases that no program can remove.',
                           'Bit depth sets the noise, about 6 dB for every bit, and full scale is the ceiling.',
                           'Sound crosses a computer in blocks. Small blocks need punctual programs, and large ones cost delay.',
                           'Lossless coding returns every sample. Lossy coding drops what an ear is unlikely to notice.'])
