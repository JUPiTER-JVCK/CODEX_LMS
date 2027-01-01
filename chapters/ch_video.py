from lib import *
from more import SHELF
import base64
import hashlib
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / 'labs/video'


def shipped(name):
    data = (LABS / name).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


blocks = [
    P("A phone films one minute of its garden. Written out pixel by pixel, that would be several gigabytes. The file is a tiny fraction of that, and the bark lands on the dog's open mouth. [Digital Images](#images) made one picture out of numbers, and [Sound](#sound) did the same for air. This chapter puts pictures in a row, throws most of the numbers away, and keeps the row on time."),

    H2('Frames and frame rate: motion from still pictures', 'frames'),
    P('**Video** is a series of still pictures, shown one after another. Each picture is a **frame**, and the number of frames a second is the **frame rate**. At 25 frames a second each one lasts 40 ms. Think of a flip book: flip slowly and you see drawings, flip fast and you see a runner.'),
    P('The international rules for ultra-high definition list 24, 25, 30, 50, 60, 100 and 120 frames a second, and four of them divided by 1.001 (24, 30, 60 and 120). 60 ÷ 1.001 is the 59.94 of [Analogue video](#video/analog). Film production commonly uses 24 frames a second. Broadcasting has two families of rates, around 50 and around 60 a second.'),
    P('A large area visibly blinking is **flicker**. When a moving thing jumps from place to place, you see **jerkiness**. **Motion blur** is the smear left when the subject moves during the time the camera shutter is open. An object at 960 pixels a second jumps 40 pixels between frames at 24 frames a second. Doubling the frame rate cuts that jump to 20 pixels. With the shutter open for half of each frame, the smear is half the jump. More frames shrink both. A shorter shutter shrinks the smear and leaves the jump. A screen can add [a smear of its own](#screens/refresh). In [PCM sound](#sound/pcm), a frame is something else: one sample from each channel.'),
    P('Old rates have to be fitted to new ones. Some television systems send 60 half-pictures a second, called fields (the next section explains them). There, the first picture of a 24-frame film fills three fields, the next one two, then three again. This is **3:2 pull-down**. A system that shows 25 frames a second can play it at 25, about 4% fast. A two-hour film then ends after 115.2 minutes.'),
    RUN('''
    film = "ABCD"                      # four film frames
    fields = "".join(f * (3 if i % 2 == 0 else 2) for i, f in enumerate(film))
    print(fields, len(fields))
    print(24 * len(fields) / len(film), "fields a second")
    print(round(2 * 60 * 24 / 25, 1), "minutes")
    ''', out='AAABBCCCDD 10\n60.0 fields a second\n115.2 minutes'),
    WIDGET('vidmotion', id='video-motion', title='Jump and smear', about='It films a moving object for one second. Change rate, speed and shutter, and compare jump with smear.'),
    P('The motion terms come from [ITU-R BT.2246](https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-BT.2246-7-2020-PDF-E.pdf), the UHD rates from [BT.2020](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2020-2-201510-I!!PDF-E.pdf), and the conversion example from [BT.709](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.709-6-201506-I!!PDF-E.pdf).'),

    H2('Interlacing: half a picture at a time', 'interlace'),
    P('A picture tube (an old television screen) flickered unless it was redrawn 50 or 60 times a second. **Interlacing** reaches that rate with half the data: send the even lines, then the odd lines. Each half is a **field**, and two fields make one frame, so 50 fields carry 25 frames a second. Sending whole pictures is **progressive** scanning.'),
    P('The two fields were captured at different moments. The lab below shows what happens to the edge of a moving bar. Put them together as they are, called **weave**, and a moving edge turns into a comb. Fill each missing line from the lines above and below instead, called **bob**, and the comb disappears, but detail one line high is lost too. Converting interlaced video for a progressive screen is **deinterlacing**. A third way, **blend**, averages neighbouring lines and leaves a double image. [Television formats](#screens/tv-names) names the 1080i and 1080p pictures.'),
    WIDGET('vidfields', id='video-fields', title='Two fields of a moving bar', about='It builds a picture from two fields of a moving bar. Change the speed and the method.'),
    P('Imagine painting alternate fence boards from two photographs of a walking cat, taken a moment apart. The cat’s outline will step sideways at every board.'),
    P('Microsoft documents [weave and bob](https://learn.microsoft.com/en-us/windows/win32/api/strmif/ne-strmif-vmrdeinterlaceprefs) and the [blend method](https://learn.microsoft.com/en-us/windows/win32/api/d3d11/ne-d3d11-d3d11_video_processor_processor_caps).'),

    H2('Analogue video: before the numbers', 'analog'),
    P('Before video was numbers, a camera scanned the scene line by line and sent a voltage that followed the brightness. Pulses in the same signal told the receiver where each line and each field began. **Blanking**, the pause between lines and between frames, survives in [HDMI timing](#hdmi/timing).'),
    P('**Composite video** puts everything in one signal: brightness, two colour-difference signals (like Cb and Cr in [JPEG](#images/jpeg)) carried on a higher frequency, and the sync pulses. In the United States, colour had to fit a signal designed for black and white. The rules tied the line and field rates to the colour frequency, and the field rate came out at 59.94 instead of 60. That is where 29.97 frames a second comes from.'),
    RUN('''
    colour = 63 / 88 * 5_000_000       # colour frequency, Hz
    line = colour * 2 / 455            # lines a second (227.5 waves each)
    field = line * 2 / 525             # fields a second (262.5 lines each)
    print(round(line, 3), round(field, 4), round(field / 2, 5))
    ''', out='15734.266 59.9401 29.97003'),
    P('**Component video** keeps brightness and the two colour differences as three separate signals. **VGA**, the old computer monitor connector, sends red, green and blue as three analogue voltages, with two more wires for horizontal and vertical sync. Composite is a soup: everything arrives together, and you must strain it apart. Component is the same food on three plates.'),
    P('Digital television began by [sampling](#sound/sampling) these voltages. ITU-R BT.601 takes 13.5 million brightness samples a second and keeps 720 of them on each line, for both the 525-line and the 625-line families.'),
    ASCII('''
                ╱╲     ╱‾‾╲      picture
     blank ─┐ ┌╯  ╲___╱    ╲┐ ┌─ blank
            └─┘             └─┘
            sync            sync
     Between pulses, voltage is brightness.
    '''),
    P('The historical timing is from [47 CFR 73.682, January 2024](https://www.ecfr.gov/api/renderer/v1/content/enhanced/2024-01-01/title-47?part=73&section=73.682). [ITU-R BT.601](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.601-7-201103-I!!PDF-E.pdf) specifies digital sampling. The [RP2040 hardware guide](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf) shows wiring for VGA.'),

    H2('Uncompressed video: count the bytes', 'raw'),
    P('**Uncompressed video** stores every sample of every frame, like posting a film as one photograph per envelope. The sum is a multiplication: width × height × bits per pixel × frames a second. Bits per pixel depend on how much colour is kept, as in [JPEG](#images/jpeg). With 8-bit values, full colour sampling (4:4:4) needs 24 bits per pixel. Sampling colour every second pixel across (4:2:2) needs 16. One pair of colour values per two-by-two block (4:2:0) needs 12. [HDMI chroma](#hdmi/chroma) explains the names. So a 1920 × 1080 frame in 4:2:0 is 3,110,400 bytes.'),
    RUN('''
    for w, h, fps in (1920, 1080, 25), (3840, 2160, 60):
        bps = w * h * 12 * fps          # 8-bit 4:2:0
        print(f"{w}x{h} at {fps}: {bps / 1e6:.0f} Mbit/s, {bps * 60 / 8 / 1e9:.1f} GB a minute")
    ''', out='1920x1080 at 25: 622 Mbit/s, 4.7 GB a minute\n3840x2160 at 60: 5972 Mbit/s, 44.8 GB a minute'),
    ASCII('''
    1080p25 raw, 622 Mbit/s
    ███████████████████████████████████████
    One programme sent at 8 Mbit/s
    ▌
    '''),

    H2('Gross and net: what a link sends and what it delivers', 'bit-rate'),
    P('A **bit rate** is bits per second. For anything sent over a cable or a radio there are two. The **gross bit rate** counts every bit on the link. Some of those bits are there to keep the receiver in step or to repair errors. What is left for your data is the **net bit rate**. In the same way, a lorry’s gross weight includes the lorry and the packing. You paid for the net.'),
    P('Take 4K (3840 × 2160) at 60 Hz over [HDMI](#hdmi/timing), a later chapter. The wire carries 17.82 Gbit/s. The line code, which keeps the receiver in step, sends 10 bits for every 8, leaving 14.256 Gbit/s. After blanking, the visible picture takes 11.944 Gbit/s.'),
    P('Terrestrial digital television (DVB-T) spends more on repair, because radio is noisy. It uses two [error-correcting codes](#codes/repair), one inside the other. The fastest setting of an 8 MHz channel:'),
    RUN('''
    # 6,048 radio waves side by side (carriers), 6 bits on each, every 924 µs
    carriers, bits, symbol = 6048, 6, 896e-6 * (1 + 1 / 32)
    gross = carriers * bits / symbol
    # inner code: 7 of 8 bits are data. Reed-Solomon: 188 of 204 bytes
    net = gross * 7 / 8 * 188 / 204
    print(round(gross / 1e6, 2), round(net / 1e6, 2))
    ''', out='39.27 31.67'),
    P("The standard's own table says 31.67. [Wi-Fi link rates](#rfdev-alfa/phy) follow the same formula. Uncompressed 1920 × 1080 at 25 frames needs 622 Mbit/s, about twenty times as much."),
    P("Packet headers and pauses further reduce what reaches the application. [How Networks Work](#networks/performance) distinguishes throughput from goodput. A file's stated bit rate is an average: size in bits over duration."),
    ASCII('''
    HDMI 4K60, gross 17.82 Gbit/s
    ⟪m:████████████████████████⟫⟪c:▓▓▓▓▓⟫⟪y:░░░░░░░⟫
    ⟪m:█⟫ picture 11.944    ⟪c:▓⟫ blanking 2.312
    ⟪y:░⟫ line code 3.564   without it 14.256
    '''),
    P('See [ETSI EN 300 744](https://www.etsi.org/deliver/etsi_en/300700_300799/300744/01.06.01_60/en_300744v010601p.pdf) for the DVB-T modes and net rates.'),

    H2('Coding formats, encoders and decoders', 'codecs'),
    P('A **video coding format** is a written agreement about what the compressed bits mean. H.264 (first published 2003), H.265, also called HEVC (2013), and AV1 are three.'),
    P('An **encoder** turns pictures into such bits. A **decoder** turns the bits back into pictures. A **codec** is the pair, or the program or circuit that does the job. ([Sound](#sound/pc-audio) has a chip of that name.)'),
    P("The surprise is what the agreement leaves out. The H.264 text says how to decode. It does not say how to encode: which earlier block to copy, or how coarsely to round, is the encoder's choice. So two encoders can both write correct H.264 and give very different pictures at the same size. Sheet music works like that too: it fixes what the notes mean, not how well a tune is arranged."),
    TABLE(['Format', 'Largest starting block'], [['H.264', '16 × 16'], ['H.265', '64 × 64'], ['AV1', '128 × 128']]),
    P('Later formats let a block be larger, which suits flat sky.'),
    P('Formats can be covered by patents. The H.264 text warns that implementing it may require them. Via LA says it licenses a pool of H.264 patents. The Alliance for Open Media publishes a royalty-free patent licence for AV1, with conditions. These are their own statements in December 2026, not legal advice.'),
    P('[Bluetooth](#ble/a2dp) has its own [Video Distribution Profile](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/vdp_v1-1_1767010666/VDP_v1.0/out/en/index-en.html) for sending video.'),
    ASCII('''
    pictures → encoder → coded bits
               makes choices
    coded bits → decoder → pictures
                 follows the rules
    '''),
    P('The specifications are [H.264](https://www.itu.int/rec/T-REC-H.264), [H.265](https://www.itu.int/rec/T-REC-H.265) and [AV1](https://aomediacodec.github.io/av1-spec/av1-spec.pdf). See the [Via LA licensing programme](https://www.via-la.com/licensing-programs/avc-h-264/) and the [AV1 patent licence](https://aomedia.org/license/patent-license/).'),

    H2('Containers: tracks, formats and timing', 'containers'),
    P("A video file is a parcel. The **container** says what is inside and where: which tracks (picture, sound, subtitles), which coding format each uses, how large each sample is and when to show it. A **sample** here is one encoded frame or one block of sound. MP4 and QuickTime's `.mov` are containers built from boxes, which [Everyday files](#formats/everyday) takes apart. Matroska (`.mkv`) is another, and WebM is built on it."),
    P('So `.mp4` does not say which codec is inside. A lunch box does not tell you the recipe. An MP4 can hold H.264 (marked `avc1`), H.265 (`hvc1`) or AV1 (`av01`). Renaming a file changes neither codec nor container. Moving the same samples into another container, **remuxing**, loses nothing. **Transcoding** decodes and encodes again, and a lossy encoder loses a little more each time. Sending such a file while it is being watched, called [streaming](#streaming), has problems of its own.'),
    ASCII('''
    clip.mp4
     ├─ moov   1: avc1, sizes, times, keys
     │         2: mp4a, sizes, times
     └─ mdat   [v][v][a][v][v][a] …
    '''),
    P('Apple describes the [QuickTime File Format](https://developer.apple.com/documentation/quicktime-file-format). The [MP4 Registration Authority](https://mp4ra.org/registered-types/codecs) lists the codec marks, and the [WebM Project](https://www.webmproject.org/about/) describes its use of Matroska, which is specified in [RFC 9559](https://www.rfc-editor.org/rfc/rfc9559).'),

    H2('Key frames and prediction', 'key-frames'),
    P('Neighbouring frames are nearly the same, so an encoder predicts and stores only the miss (its error). [Lossy compression](#codes/lossy) has a lab that shows the search: cut the frame into blocks, find where each block was before, store that offset (a **motion vector**) and the small leftover (the **residual**). The residual is transformed and rounded as in [JPEG](#images/jpeg).'),
    P('An **intra** block is coded on its own. An **inter** block is predicted from another picture.'),
    UL('An **I-frame** uses only itself.',
       'A **P-frame** can predict from pictures decoded before it, and may still code a difficult block on its own.',
       'A **B-frame** may predict from two pictures, often one before and one after it in time.'),
    P('A **key frame** is one where a decoder can start. A **group of pictures** runs from one key frame up to the next. In a closed group, no picture needs one from outside the group. The lab below uses closed groups, so its I-frames are key frames. To show a frame you must decode the chain that leads to it. The encoder chooses where a key frame goes, at a fixed spacing or at a cut. “Same as yesterday, but the chair moved left” works until you lose yesterday. Frequent key frames mean quick jumps and quick recovery from damage, and a bigger file.'),
    ASCII('''
    show order    I   B   B   P   B   B   P
                  ▲___┘   └___▲___┘   └___▲
    decode order  I   P   B   B   P   B   B
    '''),
    P("The encoder's search, in one line of pixels:"),
    RUN('''
    prev = [0, 0, 9, 7, 5, 0, 0, 0, 0, 0, 0, 0]
    cur  = [0, 0, 0, 0, 9, 7, 5, 0, 0, 0, 0, 0]     # the shape moved 2 to the right
    def miss(v): return sum(abs(cur[i] - prev[i - v]) for i in range(4, 8))
    print(min(range(-3, 4), key=miss), [miss(v) for v in range(-3, 4)])
    ''', out='2 [21, 21, 21, 16, 9, 0, 18]'),
    WIDGET('vidgop', id='video-gop', title='Follow the references', about='It shows 24 frames and what each needs. Place the key frames, then show one and lose one.'),
    P('The [FFmpeg documentation for libx264](https://ffmpeg.org/ffmpeg-codecs.html) describes the spacing and scene-cut settings.'),

    H2('Quality against size', 'quality'),
    P('Where is information lost? Mostly in one step: dividing by a step size and rounding. In H.264 the **quantisation parameter** sets that step. A small step keeps detail and costs bits. A large one leaves mostly zeros, and in the end you see blocks and smeared texture.'),
    P('An encoder is told what to hold steady. It is like moving house with a van. Always pack with the same care, and the number of trips varies. Allow only three trips, and the care varies.'),
    UL('**Constant quality.** Keep the rounding about the same and let the size follow the scene. A still wall costs little. Confetti costs a lot. The `x264` encoder calls its version **CRF**.',
       '**Target bit rate.** Keep the size about the same and let the quality follow the scene. This suits a link with a fixed net rate.'),
    P('Size then follows from one multiplication: average bit rate × duration. A 90-minute film at 4 Mbit/s is 2.7 GB, whatever its width and height. More pixels or more frames at the same rate leave fewer bits for each.'),
    WIDGET('vidsize', id='video-quality', title='Spend bytes or lose detail', about='A toy codec, far simpler than H.264. Fix its rounding step or its bytes per frame, and compare size with error.'),
    P('See the [H.264 specification](https://www.itu.int/rec/T-REC-H.264) for quantisation and the [FFmpeg documentation](https://ffmpeg.org/ffmpeg-codecs.html) for the libx264 quality and rate settings.'),

    H2('Time in a file: stamps and decode order', 'timestamps'),
    P('A file counts time in ticks. Its **time scale** says how many make a second. Each sample has a duration in ticks. Add up the durations before a sample to know when it is decoded. If B-frames make the stored order differ from the show order, a second table says how much later each one is shown. That time is the **presentation timestamp**. Think of a recipe printed in the order you shop, with the serving time written beside each dish. An **edit list** can hold a whole track back. It also names the time inside the track at which showing begins. Subtract that from every show time.'),
    P('The one-second clip in [Everyday files](#formats/everyday) has eight frames. Numbered as stored, this is the order they are shown in:'),
    RUN('''
    shown = [0, 500, 250, 125, 375, 625, 750, 875]      # show times in ms, in stored order
    size  = [1237, 57, 48, 38, 40, 41, 29, 37]          # bytes, in stored order
    print(*[number for _, number in sorted(zip(shown, range(1, 9)))])
    print(sum(size), "bytes instead of", 96 * 64 * 3 // 2 * 8)
    ''', out='1 4 3 5 2 6 7 8\n1527 bytes instead of 73728'),
    P('These counts were read from the sample tables of the book’s own clip. The first frame is large and the rest are 29 to 57 bytes. To be fair, 691 of the first frame’s 1,237 bytes are a note in which the encoder wrote its own settings. The picture itself is 546 bytes, against 9,216 uncompressed.'),
    P('Frames do not all have to last equally long. A file with **variable frame rate** gives them different durations, and its "frames per second" is only an average.'),

    H2('Keeping sound and picture together', 'sync'),
    P("Picture and sound travel as separate tracks, often on separate hardware. They stay together only because both carry times on one timeline. A player usually follows the sound's clock and shows each frame when its time comes."),
    P('Two things break **lip sync**. A fixed delay: one path takes longer, such as heavy picture processing or a long [audio buffer](#sound/path). Or drift: two devices record with clocks that do not quite agree, and the gap grows all the time. Of two clocks set at noon, one may be set wrong (an offset) and one may run fast (drift). The lab gives drift in parts per million (ppm). A fast sound clock takes extra samples, and the sound comes late. [One timeline from three clocks](#rf-capstone/timeline) measures both.'),
    P('Viewers are not equally strict in both directions. In ITU tests an error was noticed at about 45 ms when the sound came early and 125 ms when it came late. It stopped being acceptable at about 90 ms early or 185 ms late. Sound naturally arrives later over distance. At [343 m/s](#sound/waves) it takes about 3 ms for every metre. Broadcasters aim tighter: the European Broadcasting Union recommends, end to end, no more than 40 ms early or 60 ms late.'),
    P('Cure a fixed delay by delaying whichever arrives first. Drift needs one track stretched or resampled.'),
    WIDGET('vidsync', id='video-sync', title='Compare the two clocks', about='Set a starting offset and a fast sound clock, then move along the recording.'),
    ASCII('''
                        early     late
    sound noticed       45 ms    125 ms
    sound unacceptable  90 ms    185 ms
    '''),
    P('The two limits for lip sync come from [ITU-R BT.1359](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf). The broadcast limits are from [EBU R37](https://tech.ebu.ch/docs/r/r037.pdf). [FFplay](https://ffmpeg.org/ffplay.html) documents the choice of master clock.'),

    H2('Common mistakes', 'mistakes'),
    UL('Reading `.mp4` as a codec name.',
       'Comparing file sizes before checking duration and frame rate.',
       'Encoding again at a higher rate and expecting missing detail to return.',
       'Using the gross rate to plan what will fit.',
       'Cutting between key frames and expecting the result to decode cleanly without re-encoding.',
       'Shifting the start to cure drift. Check the gap at two different times.'),

    H2('Practice', 'practice'),
    EX('video-ex-raw', 'Count the bits', 'py',
       'Write `bits_per_second(w, h, fps, sampling, depth)`. Return the uncompressed bit rate rounded to the nearest whole bit per second. `sampling` is `"4:4:4"`, `"4:2:2"` or `"4:2:0"`, and `depth` is the bits per value.',
       '''
       def bits_per_second(w, h, fps, sampling, depth):
           components = {"4:4:4": 3, "4:2:2": 2, "4:2:0": 1.5}
           return round(w * h * fps * components[sampling] * depth)
       ''',
       hints=['Count how many component values each pixel gets on average.', 'Round after multiplying by the frame rate.'],
       starter='def bits_per_second(w, h, fps, sampling, depth):\n    pass',
       check='''
       assert bits_per_second(1920, 1080, 25, "4:2:0", 8) == 622_080_000
       assert bits_per_second(1920, 1080, 30, "4:2:2", 10) == 1_244_160_000
       assert bits_per_second(1280, 720, 50, "4:4:4", 8) == 1_105_920_000
       assert bits_per_second(720, 480, 30000 / 1001, "4:2:2", 8) == 165_722_278
       assert bits_per_second(4, 2, 5, "4:2:0", 10) == 600
       assert bits_per_second(640, 480, 30000 / 1001, "4:2:0", 8) == 110_481_518, "the nearest whole bit is below this one"
       '''),
    EX('video-ex-search', 'Find where it went', 'py',
       'Write `best_shift(prev, cur, start, size, reach)`. Compare the block starting at `start` in the current row against the prior row at each shift from −reach through +reach. Skip shifts where the earlier block would leave the list. Return the shift with the smallest sum of absolute differences. On a tie take the shorter move, then the negative one. A positive shift means the block moved right.',
       '''
       def best_shift(prev, cur, start, size, reach):
           def miss(v):
               return sum(abs(cur[i] - prev[i - v]) for i in range(start, start + size))
           fits = [v for v in range(-reach, reach + 1)
                   if 0 <= start - v and start - v + size <= len(prev)]
           return min(fits, key=lambda v: (miss(v), abs(v)))
       ''',
       hints=['A shift of 2 puts the earlier block at start − 2.', 'Both end shifts are candidates. Stop summing after exactly size pixels.'],
       starter='def best_shift(prev, cur, start, size, reach):\n    pass',
       check='''
       prev = [0, 0, 9, 7, 5, 0, 0, 0, 0, 0, 0, 0]
       cur = [0, 0, 0, 0, 9, 7, 5, 0, 0, 0, 0, 0]
       assert best_shift(prev, cur, 4, 4, 3) == 2
       assert best_shift(cur, prev, 2, 4, 3) == -2
       assert best_shift(prev, prev, 2, 4, 3) == 0
       assert best_shift([5,1,9,3,0,1,0,2], [7,6,2,2,8,9,2,7], 0, 3, 1) == -1
       assert best_shift([1,2,3,0,0,0,0,0], [0,1,2,3,9,9,9,9], 1, 3, 1) == 1
       assert best_shift([2,6,6,8,5,8], [7,8,4,0,0,5], 3, 3, 2) == 1
       assert best_shift([3,8,1,7,9], [8,1,7,0,0], 0, 3, 1) == -1
       assert best_shift([0,8,8], [8,1,8], 1, 1, 1) == 1
       assert best_shift([0,8,0], [8,1,8], 1, 1, 1) == -1
       assert best_shift([4,4,4,4], [4,4,4,4], 1, 2, 1) == 0, "all three shifts miss by 0, so take the smallest move"
       '''),
    EX('video-ex-times', 'When is each frame shown?', 'py',
       'Write `shown(durations, offsets, start, scale)`. Return a list of presentation times in seconds, in stored order. Durations and offsets are in ticks. Decode time starts at zero and `start` is the edit list’s starting media time.',
       '''
       def shown(durations, offsets, start, scale):
           t, out = 0, []
           for duration, offset in zip(durations, offsets):
               out.append((t + offset - start) / scale)
               t += duration
           return out
       ''',
       hints=['The duration of the current sample starts at its decode time.', 'Subtract the edit’s starting media time while all the values are still in ticks.'],
       starter='def shown(durations, offsets, start, scale):\n    pass',
       check='''
       assert list(shown([2048] * 8, [4096,10240,4096,0,2048,4096,4096,4096], 4096, 16384)) == [0,.5,.25,.125,.375,.625,.75,.875]
       assert list(shown([1024,3072,1024], [0,1024,0], 0, 1024)) == [0,2,4]
       assert list(shown([1024] * 3, [2048,3072,1024], 1024, 1024)) == [1,3,2]
       assert list(shown([1], [-1], 0, 2)) == [-.5]
       assert list(shown([], [], 1024, 1024)) == []
       '''),
    EX('video-ex-jump', 'Waiting for a jump', 'think',
       'Why might jumping to the same time be slow in one encoding and instant in another?',
       'The first encoding may have key frames further apart. The decoder starts at the previous key frame and follows its references up to the target.'),
    EX('video-ex-rename', 'Rename or convert?', 'think',
       'A player refuses clip.mov. A friend renames it clip.mp4. Will that help?',
       'No. The codec inside is the same. If the player needs a different codec, transcode the file. Changing the wrapper requires remuxing.'),
    EX('video-ex-channel', 'Fill the channel', 'think',
       'How many 8 Mbit/s programmes fit in 31.67 Mbit/s? Why does the 39.27 Mbit/s gross rate give the wrong answer?',
       'Three, before any additional overhead. Error correction consumes the difference between gross and net in this example.'),
    EX('video-ex-late', 'The soundbar is ahead', 'think',
       'A television’s picture processing adds 100 ms. Sound goes directly to a soundbar. Which way is the error, and how would you fix it?',
       'Sound is 100 ms early. Add 100 ms of sound delay or turn off the picture processing that added the delay.'),
    CHECK('video-check', 'Check the picture and the clock',
          Q('At 25 frames a second, how long is a frame?', [('40 ms', True), ('25 ms', False), ('4 ms', False)], 'One second divided by 25 gives 0.04 seconds.'),
          Q('What does one interlaced field hold?', [('Every other line of a picture', True), ('Half its width', False), ('One colour', False)], 'One field takes the even lines, the other the odd lines.'),
          Q('What does composite video carry?', [('Everything in one signal', True), ('Three colours on three wires', False), ('Numbers', False)], 'Brightness, colour and sync share a signal.'),
          Q('How many bits per pixel does 8-bit 4:2:0 use?', [('12', True), ('24', False), ('8', False)], 'Four pixels keep four brightness values and share two colour values: 6 values × 8 bits ÷ 4 pixels.'),
          Q('What is the net bit rate?', [('What is left for data', True), ('Every bit sent', False), ('The file size', False)], 'The link uses some bits to carry and protect the data.'),
          Q('What does H.264 specify?', [('How to decode the bits', True), ('How to search for motion', False), ('How good the picture looks', False)], 'An encoder has a choice of search and rounding strategies.'),
          Q('What is MP4?', [('A container', True), ('A codec', False), ('A resolution', False)], 'The container describes how to read the tracks and their samples.'),
          Q('Where can a decoder start?', [('At a key frame', True), ('At any P-frame', False), ('At any B-frame', False)], 'Nothing before a key frame is needed to decode it.'),
          Q('At constant quality, what does a busier scene usually do?', [('Raises the bit rate', True), ('Lowers the frame rate', False), ('Changes nothing', False)], 'The prediction has more differences to encode.'),
          Q('Which do viewers generally notice sooner?', [('Sound early', True), ('Sound late', False), ('Both the same', False)], 'The early-sound detection threshold was lower in the ITU tests.')),
    PROJECT('video-project', 'Six copies of one clip: what was done to each?', 'core', 90, ['boxes', 'timestamps', 'hashing'],
            H3('Collect the clips'),
            WIDGET('wavedl', title='Project files', about='Unzip the footage and put facts.py in the clips folder.',
                   files=[shipped('clips.zip'), shipped('facts.py')]),
            P('The clip and all five copies are synthetic and use H.264 picture and 16-bit mono PCM sound. In the original, a square flashes white with a beep at 1 s and 2 s. On a Mac, [double-click the zip](https://support.apple.com/guide/mac-help/zip-and-unzip-files-and-folders-on-mac-mchlp2528/mac) in Finder or use unzip. The archive contains a folder named clips. Move the downloaded facts.py into it.'),
            SH('cd clips\nshasum -a 256 *.mov'),
            H3('Watch the picture and listen'),
            P('Turn the volume down. Play all six and note what changes. Use the tools in [See it for real](#video/real) if they are available. On macOS 26.7.5, Finder identified all six as QuickTime movies. QuickTime Player 10.5 playback and Movie Inspector were confirmed for the original and A. The Mac’s AVFoundation decoder read picture and sound from all six.'),
            H3('Measure the samples and their times'),
            P('Complete the `solve` function in `facts.py`. The starter gives you `boxes`, `find`, `u32`, `table`, `kind`, `scale`, `sizes`, `edits` and `chunks`. Run your script with Python 3 and pass every file name as an argument.'),
            UL('List the top-level boxes and record whether `moov` or `mdat` comes first.',
               'In each `trak`, read `mdia/hdlr` for its type (picture or sound) and `mdia/mdhd` for ticks per second. Read `mdia/minf/stbl` for its sample tables.',
               'Turn `stts` into one duration for each sample. Read the numbers of the key frames, counted from 1, from `stss` and the byte sizes from `stsz`. Use `stco` and `stsc` to find where every sample lies.',
               'Read `edts/elst`. Its durations use the ticks of `moov/mvhd`. An entry with media time −1 is empty time. Hash only the video sample bytes.',
               'Unpack sound samples as signed little-endian 16-bit integers. Find the first with absolute value above 1,000. Divide its sample index by the sound rate, then add the empty time.'),
            SH('python3 facts.py original.mov a.mov b.mov c.mov d.mov e.mov'),
            H3('Name what changed'),
            P('Give a number that proves each difference. Which ones could you see or hear and which did you need the file to measure? A different file hash alone only proves that some bytes changed.'),
            H3('Repair copy C'),
            P('Work on a copy. Use `find` to get the address of the sound track’s `elst`. The first entry starts eight bytes after that address, and its first four bytes are the duration. Write zero over them. Then measure the new file. The beep should be back at its old time, to the nearest millisecond. If a player rejects a zero duration, write 1 into the entry count at offset four and copy the second entry’s twelve bytes over the first. Both repairs measured 1.000 s to the nearest millisecond in Python and decoded in AVFoundation on macOS 26.7.5. QuickTime Player 10.5 opened and played the one-entry repair. QuickTime Player playback of the zero-duration repair remains unverified.'),
            H3('Report'),
            P('Give the six measurements, five findings including any innocent change, and the result of your repair. Say what information you could recover.'),
            H3('Compare with the recipe'),
            P('Check your findings here after making your own. The original has 72 frames and three key frames. It uses 17,809 video sample bytes and its first beep is at 1.000 s to the nearest millisecond.'),
            TABLE(['Copy', 'Change', 'Measured evidence', 'What you can recover'], [
                ['A', 'Nine frames dropped', '63 frames, averaging 21 fps, with steps of 1/24 and 1/12 s', 'The missing pictures are gone'],
                ['B', 'One key frame', '11,810 video bytes. The last frame needs 72 decodes instead of 24', 'You can re-encode for faster seeks'],
                ['C', 'Sound held back', '0.5 s empty edit. First beep at 1.500 s', 'Repair the edit to bring it back to 1.000 s'],
                ['D', 'Coarser encoding', '3,972 video bytes. Fine texture is gone', 'Detail discarded during encoding is gone'],
                ['E', 'Index moved to the front', 'moov first, with the same video sample hash', 'The video is intact'],
            ]),
            WIDGET('wavedl', title='Solution and clip recipe', about='facts-solved.py measures and repairs. make.py regenerates the synthetic clips using FFmpeg with libx264.',
                   files=[shipped('facts-solved.py'), shipped('make.py')]),
            P('Optional on a Mac. Transcode the original with [avconvert](https://keith.github.io/xcode-man-pages/avconvert.1.html) and measure again. On macOS 26.7.5 the file went from 68,251 bytes at 24 fps to 45,699 bytes at 15 fps.'),
            SH('avconvert --source original.mov --preset PresetLowQuality --output small.mov')),

    H2('See it for real', 'real'),
    P('Use these tools to inspect a film of your own.'),
    SH('mdls -name kMDItemCodecs -name kMDItemDurationSeconds -name kMDItemVideoBitRate -name kMDItemPixelWidth clip.mov'),
    P('In QuickTime Player, choose Window, then Show Movie Inspector (Command-I). Work out the uncompressed bit rate for that size and frame rate. Divide it by the video bit rate. The result is your compression ratio.'),
    P('See Apple’s guides to the [Movie Inspector](https://support.apple.com/guide/quicktime-player/view-information-about-a-movie-file-qtp65619118c/mac) and [codec metadata](https://developer.apple.com/documentation/coreservices/kmditemcodecs). On macOS 26.7.5, the temporary copy had null values for these Spotlight fields. QuickTime Player 10.5 reported H.264 at 160 × 120 and linear PCM for the original.'),

    H2('Video files', 'video-files'),
    P('Here are the seven video and Flash container formats in this book, byte by byte. The earlier sections explain [containers](#video/containers) and [timestamps](#video/timestamps), and Format Explorer also has an interactive lab for [Matroska](#posters/explorer-mkv).'),
    TABLE(['Group', 'Formats', 'How the container is framed'], [
        ['Containers', 'MP4, QuickTime, Matroska, WebM, AVI', 'ISO boxes or atoms (MP4, QuickTime), EBML trees (Matroska, WebM), or RIFF chunks (AVI)'],
        ['Flash', 'FLV, SWF', '9-byte header and timestamped tags (FLV), or 8-byte header and frame tags with optional zlib/LZMA compression (SWF)'],
    ]),
    SHELF('video#video-files', about='Open any of the seven video and Flash formats to inspect its bytes, samples, reading tour, specification, questions and patterns where available.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The sources linked in this chapter were read on 28 December 2026.'),
    P('Sound and pictures are numbers, and a clock keeps them together. Next, [Inside the Machine](#machine) takes one kind of switch and builds the hardware that does the arithmetic.'),
]

terms = [
    ('frame (video)', 'one picture on the video timeline'),
    ('frame rate', 'how many pictures video shows in a second'),
    ('field (video)', 'every other line of a picture in interlaced video, all captured at one moment'),
    ('interlacing', 'sending alternate sets of lines at successive instants'),
    ('composite video', 'analogue brightness, colour and sync combined into one signal'),
    ('component video', 'video whose picture components travel as separate signals'),
    ('uncompressed video', 'video stored as the full set of picture sample values'),
    ('gross bit rate', 'every bit sent per second on the link'),
    ('net bit rate', 'bits available per second for data after the link’s overhead'),
    ('video coding format', 'rules for interpreting the bits of a coded picture sequence'),
    ('encoder', 'program or circuit that turns pictures into coded bits'),
    ('decoder', 'program or circuit that turns coded bits back into pictures'),
    ('video codec', 'an encoder and decoder for video, or the implementation of either half'),
    ('container format', 'rules for wrapping tracks and their timing around the encoded samples'),
    ('remuxing', 'moving the same coded samples into a new container'),
    ('key frame', 'point in the stream at which a decoder can start'),
    ('group of pictures', 'the set of pictures from one key frame up to the next'),
    ('I-frame', 'a frame coded without reference to other pictures'),
    ('P-frame', 'a frame that can use earlier decoded references'),
    ('B-frame', 'a frame that can predict from two reference pictures'),
    ('motion vector', 'offset that identifies where a block came from in a reference picture'),
    ('presentation timestamp', 'time at which a decoded sample is shown or played'),
    ('lip sync', 'alignment of audible speech with the corresponding picture'),
]

CHAPTER = chapter('video', 'Video: Frames and Codecs',
                  'Still pictures, a clock, and the art of not storing them.', 'images', 120,
                  ['Compute motion and uncompressed or delivered data rates',
                   'Explain interlacing, analogue connectors and key frames',
                   'Distinguish the encoder, decoder, coding format and container',
                   'Predict size and quality trade-offs and read a file’s timestamps',
                   'Measure fixed sound delay and distinguish it from drift'],
                  blocks, terms, part='algo', file='0336-video.gm',
                  needs=['images', 'sound', 'codes'],
                  summary=['A video samples a moving scene in time as well as in space.',
                           'Encoders save bits by predicting, then rounding the difference.',
                           'The container records the tracks, their samples and their timing.',
                           'Picture and sound stay together when both follow the same timeline.'])
