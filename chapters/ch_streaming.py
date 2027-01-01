from lib import *
import base64
import hashlib
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / 'labs/streaming'


def shipped(name):
    data = (LABS / name).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


blocks = [
    P('Press play on a two-hour film. The file is gigabytes, and the picture appears within seconds. Or watch a match: your neighbour, with an aerial on the roof, cheers before your player shows the goal. [Video](#video) made the film small. This chapter moves it across a network while you watch, and accounts for the delay.'),

    H2('Play before the file has arrived', 'play-early'),
    P('With an ordinary **download**, playback waits for the whole file. **Streaming** plays the start while the rest is still coming. (In [HTTP/2](#webproto) a stream is something else: one of several conversations on a connection.)'),
    P('A player asks for one file over [HTTP](#http) and starts once it has the index and a little data, which is why [fast start](#formats/everyday) matters. This is **progressive download**. To skip ahead, it asks for a later part with a [range request](#http/caching-and-conditional-requests).'),
    P('What has arrived and not yet been shown waits in the **playback buffer**. The network fills it, unevenly. Watching empties it, one second of film per second. If it runs dry the picture stops: **rebuffering**. A 3 Mbit/s film on a 6 Mbit/s link receives two seconds of film each second and plays one, so the buffer grows by one. On a 2 Mbit/s link it receives two thirds of a second and loses one third.'),
    P('So a player collects a few seconds before it starts. That costs a wait and helps through a short slow period, but cannot save a link that stays too slow. Think of a water tank with the tap on: you can draw steadily as long as the tank is not empty.'),
    ASCII('''
    Network → [playback buffer] → screen
    Arrivals vary. Playback takes 1 s of film
    each second while there is enough stored.
    An empty buffer stops the picture.
    '''),
    RUN('''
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
    ''', out='after  5 s:  7.0 s in store, 2 s without a picture\nafter 10 s: 12.0 s in store, 2 s without a picture\nafter 15 s:  8.7 s in store, 2 s without a picture\nafter 20 s:  5.3 s in store, 2 s without a picture\nafter 25 s: 10.3 s in store, 2 s without a picture\nafter 30 s: 15.3 s in store, 2 s without a picture\nafter 35 s: 20.3 s in store, 2 s without a picture\nafter 40 s: 25.3 s in store, 2 s without a picture'),
    WIDGET('strbuffer', id='streaming-buffer', title='Fill and drain the playback buffer', about="Choose the film's bit rate, the link and how much to collect before starting. Watch the store of seconds through a ten-second dip. The level line is the store needed to start, and the shaded band is the dip."),

    H2('Segments and playlists: HLS', 'segments'),
    P("One big file is awkward: it has one quality, and a live event has no end yet. So streaming systems cut the programme into pieces of a few seconds, called **media segments** (TCP uses the word segment for its own units), and publish a list of them, the **playlist**. **HLS**, HTTP Live Streaming, is Apple's design. [RFC 8216](https://www.rfc-editor.org/rfc/rfc8216) describes it. A [second edition](https://datatracker.ietf.org/doc/draft-pantos-hls-rfc8216bis/) is to replace it. On 28 December 2026 it was in its final review and had no RFC number yet."),
    P('The player fetches the playlist, then one segment after another, with ordinary GET requests. Any web server can serve them and any cache can keep them. Below, `#EXTINF` gives the length of a segment in seconds. Rounded, it may not exceed the **target duration**.'),
    P("A player may start at any segment, or arrive there from another quality, on one condition. The segment should begin with a [key frame](#video/key-frames), and Apple's rules require it. Otherwise its first pictures are predicted from frames the player never received. It is like a novel in weekly parts with a contents page: you can begin at any part that does not open in mid-sentence."),
    P('HLS segments commonly use **MPEG transport stream** (`.ts`), the packet format of digital television, or fragmented MP4 (`.m4s`), made of boxes. **CMAF**, the Common Media Application Format, specifies a common way to package fragmented MP4 so HLS and [DASH](#streaming/dash) can share the same media files. Segments may hold sound alone, for internet radio or music.'),
    ASCII('''
    #EXTM3U
    #EXT-X-TARGETDURATION:6
    #EXT-X-MEDIA-SEQUENCE:0
    #EXTINF:6.000000,
    seg0.ts
    #EXTINF:6.000000,
    seg1.ts
    #EXTINF:4.500000,
    seg2.ts
    #EXT-X-ENDLIST

    Each file starts with a key frame.
    '''),
    P('Apple’s [HLS authoring specification](https://developer.apple.com/streaming/hls-authoring-specification-for-apple-devices.html) requires a video segment to start with an instantaneous decoder refresh picture, a key frame that clears old references. Apple’s [CMAF notes](https://developer.apple.com/documentation/http-live-streaming/about-the-common-media-application-format-with-http-live-streaming-hls) show how to use the same media files across delivery formats.'),

    H2('Several bit rates of one film', 'ladder'),
    P('The film is encoded several times, from small and coarse to large and sharp. Each version is a **rendition**. Together they make the **ladder**. A second kind of playlist lists them: the **multivariant playlist**, which RFC 8216 calls the master playlist.'),
    P('`BANDWIDTH` declares the **peak segment bit rate**. If all segments are equally long, take the largest one and divide its size in bits by its duration. `AVERAGE-BANDWIDTH` is the whole rendition divided by its duration. A quiet film with one busy scene can average less than half its peak. A player that trusts an understated `BANDWIDTH` picks a rendition its link cannot carry. `CODECS` names the [coding formats](#video/codecs), so that a player skips what it cannot decode.'),
    P('Renditions are normally cut at the same moments, so that the next segment of one can follow the last segment of another. Think of the same atlas in pocket, desk and wall sizes, page for page.'),
    P('Apple’s authoring guide offers an H.264 ladder starting at 145 kbit/s with a 416 × 234 picture. At the top of that example, 1920 × 1080 uses 7,800 kbit/s. The guide recommends six-second segments and a key frame every two seconds.'),
    P('Each `#EXT-X-STREAM-INF` entry occupies one line in the actual file. The example wraps its attributes for reading.'),
    ASCII('''
    #EXTM3U
    #EXT-X-STREAM-INF:BANDWIDTH=1400000,
      AVERAGE-BANDWIDTH=900000,
      RESOLUTION=640x360,CODECS="avc1.64001e"
    low/index.m3u8
    #EXT-X-STREAM-INF:BANDWIDTH=4200000,
      AVERAGE-BANDWIDTH=2800000,
      RESOLUTION=1280x720,CODECS="avc1.64001f"
    mid/index.m3u8
    #EXT-X-STREAM-INF:BANDWIDTH=8000000,
      AVERAGE-BANDWIDTH=5500000,
      RESOLUTION=1920x1080,CODECS="avc1.640028"
    high/index.m3u8
    '''),
    RUN('''
    sizes = [610_000, 580_000, 600_000, 1_800_000, 640_000, 590_000]   # bytes
    rates = [size * 8 / 6 for size in sizes]                           # 6 s segments
    print("kbit/s:", [round(rate / 1000) for rate in rates])
    print(f"BANDWIDTH (peak)     {max(rates) / 1000:.0f} kbit/s")
    print(f"AVERAGE-BANDWIDTH    {sum(rates) / len(rates) / 1000:.0f} kbit/s")
    ''', out='kbit/s: [813, 773, 800, 2400, 853, 787]\nBANDWIDTH (peak)     2400 kbit/s\nAVERAGE-BANDWIDTH    1071 kbit/s'),

    H2('The player chooses: adaptive bit rate', 'adapt'),
    P('**Adaptive bit rate** streaming chooses the rendition again and again, at segment boundaries. The choice belongs to the player. The server only hands out files.'),
    P('A simple player measures how fast the last segment arrived, its [throughput](#networks/performance), and asks for the highest rendition whose `BANDWIDTH` fits under a share of that figure, say 80%. The margin covers bad luck. Real players also watch the buffer: with much film stored they can risk more, and with little they choose a lower rendition at once. HLS does not fix the rule, so players differ.'),
    P('Each choice is a bet about the next few seconds. The player is like a driver who chooses a speed from the road just covered: the next bend is unknown. Bet high and the picture is sharp until the network dips and stops. Bet low and it never stops and never looks its best. Switching at every small change is a fault too: the viewer sees the picture turn sharp and soft again and again.'),
    WIDGET('strabr', id='streaming-abr', title='Choose a rendition under changing conditions', about='The lab plays six segments over a link that changes speed. It uses the simple rule above. Change how much of the measured speed the player dares to use, or pin one rendition.'),

    H2('DASH, and the browser', 'dash'),
    P('**DASH**, Dynamic Adaptive Streaming over HTTP, is the ISO standard for this kind of delivery. HLS and DASH are like two timetables, laid out differently, for the same trains. Its sixth edition appeared in July 2026. Its list is an XML file called the **MPD** (media presentation description). A **Period** is a stretch of time. Inside it an **Adaptation Set** is one kind of thing, such as the video, and each **Representation** is one rendition of it.'),
    P('`$Number%05d$` in the example below is a pattern: segment 7 becomes `00007`. The player builds the file names itself, so the list stays short.'),
    P('Safari plays HLS by itself. A web page can also do the whole job: JavaScript fetches segments and hands them to the video element through **Media Source Extensions**, a W3C interface made with adaptive streaming in mind.'),
    P('Segments can be encrypted, with keys given only to approved players. This is **DRM** (digital rights management), and the book goes no further into it.'),
    ASCII('''
     <MPD type="static" mediaPresentationDuration="PT4.0S">
       <Period>
         <AdaptationSet contentType="video">
           <Representation id="0" codecs="avc1.64000b" width="160" height="90">
             <SegmentTemplate
                initialization="init-stream$RepresentationID$.m4s"
                media="chunk-stream$RepresentationID$-$Number%05d$.m4s"/>
    '''),
    P('The [MPEG DASH overview](https://www.mpeg.org/standards/MPEG-DASH/1/) lists the delivery formats. The browser interface is [Media Source Extensions](https://www.w3.org/TR/media-source-2/). Web applications may use the W3C’s [Encrypted Media Extensions](https://www.w3.org/TR/encrypted-media-2/) to ask an approved playback component to open protected media.'),

    H2('Live streams, and where the delay comes from', 'live'),
    P('A live playlist is never finished. The encoder completes a segment, the server adds it at the bottom and, usually, removes one at the top. There is no `#EXT-X-ENDLIST` line, so the player fetches the playlist again and again, about once a segment. `#EXT-X-MEDIA-SEQUENCE` numbers the first segment still listed, so the player can tell what is new.'),
    P('Now count the delay, from the camera onwards.'),
    OL('A segment cannot be sent before it is complete. That costs up to one segment.',
       'The player does not start at the newest one. RFC 8216 says not to pick a segment that starts less than three target durations from the end of the playlist, or playback is likely to stall.',
       'Encoding, caches and the network add their share.'),
    P('With 6-second segments, point 2 alone is 18 seconds.'),
    P('Shorter segments help. But they need more requests and more key frames, and the player has less in hand. **Low-Latency HLS** is a way between the two. It cuts each segment into **partial segments**, up to about a second long, and publishes each as soon as it exists. The player may leave its playlist request open until the next part is listed, a **blocking reload**. The distance kept from the end is then counted in parts: at least two, with three recommended. Apple says this brings delay into the range of broadcast television. DASH has low-latency tools of its own. Whole segments are a bakery that sells whole batches only. Parts hand out each loaf as it is ready.'),
    ASCII('''
    Now                     One segment later
    sequence 40             sequence 41
    seg40.ts · leaves next  seg41.ts
    seg41.ts · start here   seg42.ts · start
    seg42.ts                seg43.ts
    seg43.ts                seg44.ts · new
    '''),
    RUN('''
    def delay(piece, held=3, encode=1, network=1):
        smallest = encode + held * piece + network    # the newest piece has just appeared
        return smallest, smallest + piece             # ...or is almost one piece old

    for name, piece in (("6 s segments", 6), ("1 s parts", 1)):
        low, high = delay(piece)
        print(f"{name}: {low} to {high} s behind the camera")
    ''', out='6 s segments: 20 to 26 s behind the camera\n1 s parts: 5 to 6 s behind the camera'),
    WIDGET('strlive', id='streaming-live', title='Add up the live delay', about='A model with stated times for encoding and network. Change the segment length and switch parts on.'),
    P('Apple explains the parts and blocking reload in its [Low-Latency HLS guide](https://developer.apple.com/documentation/http-live-streaming/enabling-low-latency-http-live-streaming-hls).'),

    H2('One sender, a great many screens', 'scale'),
    P('A finished segment never changes, so it is ideal for caching. A [CDN](#reliability/cache) keeps copies near the viewers, and [caching headers](#http/caching-and-conditional-requests) say for how long. A live playlist is the opposite: it changes every few seconds and must expire quickly. The second edition of HLS suggests half a target duration for an ordinary playlist request. Give it the lifetime of a segment and the live stream freezes.'),
    P('Still, each viewer receives a copy of their own. This is **unicast**. A hundred thousand viewers at 5 Mbit/s need 500 Gbit/s from the caches.'),
    P('A network can instead copy packets where paths divide, with [multicast](#routing/one-sender-many-listeners). It is rare on the open internet. A provider can run it inside its own network, as in the DVB standard for live television over IP. A radio transmitter goes further: it sends once, and one more receiver costs it nothing. Unicast posts every reader a photocopy. A transmitter pins up one notice where all can see it.'),
    ASCII('''
    Unicast     3 copies → router → 3 viewers
    Multicast   1 copy   → router → 3 viewers
    Broadcast   transmitter ))) all in range
    '''),
    P('The DVB specification for television over IP is [ETSI TS 102 034](https://www.etsi.org/deliver/etsi_ts/102000_102099/102034/01.05.01_60/ts_102034v010501p.pdf).'),

    H2('Broadcast television', 'broadcast'),
    P('**Broadcasting** sends one signal that any receiver in range can pick up, and nothing has to come back. It is like news called out in a square: everyone near hears it at once, and nobody can ask for a sentence again. ITU-R describes two generations of digital television over the air. The first, Systems A to D, is ATSC, DVB-T, ISDB-T and DTMB. The second is ATSC 3.0, DVB-T2, DTMB-A and ISDB-T3. Satellite and cable are broadcast too.'),
    P('Many of these carry an **MPEG transport stream**: packets of 188 bytes, each labelled with a number, the PID, that says which picture, sound or table it belongs to. ATSC 3.0 sends internet-style IP packets instead, and there is a DASH profile written for it.'),
    P('A live programme travels the same road either way until the last step: cameras, mixing, encoding, then a transmitter or a CDN. Broadcast takes time too, to encode and to protect against errors, but a receiver of a transport stream need not wait for whole segments and keep three in hand. That is why the aerial next door is usually ahead of a stream with ordinary segments: the BBC [reported 3 to 6 seconds for its broadcasts in 2017](https://dashif.org/docs/Report%20on%20Low%20Latency%20DASH.pdf), measured from the encoder input. Our model gives 20 to 26 seconds for segmented streaming from the camera. Low-latency streams can catch up. [Gross and net](#video/bit-rate) worked out what one DVB-T channel can carry, and [Listening to FM](#sdr-decode/fm) receives a sound broadcast.'),
    ASCII('''
    camera → encoder
             ├─ packets → transmitter )))
             │                     aerial → TV
             └─ segments → CDN → player
    '''),
    P('The generations are listed in [ITU-R BT.1306](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1306-9-202612-I!!PDF-E.pdf) and [BT.1877](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1877-4-202606-I!!PDF-E.pdf). The [DASH-IF guide for ATSC 3.0](https://dashif.org/docs/DASH-IF-IOP-for-ATSC3-0-v1.1.pdf) describes that use of DASH. The packets of 188 bytes are described in [ETSI TR 101 290](https://www.etsi.org/deliver/etsi_tr/101200_101299/101290/01.04.01_60/tr_101290v010401p.pdf).'),

    H2('Two-way talk: RTP and RTCP', 'rtp'),
    P('Talk cannot wait for segments. ITU-T advises planning for no more than 400 ms one way, and warns that a much shorter delay can already disturb a call or a meeting.'),
    P('**RTP**, the Real-time Transport Protocol, sends media in small packets, usually over [UDP](#ports/udp). Once speech misses its playback time, waiting for it delays the conversation. [TCP’s ordered delivery](#webproto/hol) can hold up new data until a missing piece arrives. Each packet says what is needed to play it:'),
    UL('A **sequence number** rises by one with each packet. It shows loss and disorder.',
       'A **timestamp** says when its first sample was taken. It counts the ticks of a media clock: 8,000 a second for [telephone sound](#sound/pcm), 90,000 for video.',
       'An **SSRC** is an identifier chosen at random to name the source.',
       'A **payload type** identifies the format inside.'),
    P('RTP packets are like numbered, time-stamped postcards: a lost one leaves a gap you can see. **RTCP** is the companion protocol. Both ends report how much was lost and how unevenly it arrived.'),
    P('A G.711 telephone packet holds 20 ms of speech, or 160 bytes. The simplest RTP header adds 12 bytes. With 8 bytes for UDP and 20 for IPv4, this sends 200 bytes per packet. At 50 packets a second, 64 kbit/s of speech takes 80 kbit/s at the IP layer. [Gross and net](#video/bit-rate) explains the distinction.'),
    ASCII('''
    Bytes 0–1    version, flags, payload type
    Bytes 2–3    sequence number
    Bytes 4–7    timestamp
    Bytes 8–11   source (SSRC)
    After byte 11, payload in this example.
    '''),
    RUN('''
    import struct

    first = bytes.fromhex("80000064 9c40a1f0 deadbeef")    # two headers,
    second = bytes.fromhex("80000066 9c40a330 deadbeef")   # one after the other
    for packet in (first, second):
        byte0, byte1, sequence, stamp, source = struct.unpack("!BBHII", packet)
        print(f"version {byte0 >> 6}, type {byte1 & 0x7F}, sequence {sequence}, time {stamp}, source {source:08x}")
    a, b = (struct.unpack("!BBHII", p) for p in (first, second))
    print("missing between them:", b[2] - a[2] - 1)
    print("apart:", (b[3] - a[3]) / 8000 * 1000, "ms")
    ''', out='version 2, type 0, sequence 100, time 2621481456, source deadbeef\nversion 2, type 0, sequence 102, time 2621481776, source deadbeef\nmissing between them: 1\napart: 40.0 ms'),
    P('The one-way planning figure is from [ITU-T G.114](https://www.itu.int/dms_pubrec/itu-t/rec/g/T-REC-G.114-200305-I!!SUM-HTM-E.htm). The packet fields are in [RFC 3550](https://www.rfc-editor.org/rfc/rfc3550), and the media clocks and common packet durations are in [RFC 3551](https://www.rfc-editor.org/rfc/rfc3551).'),

    H2('The jitter buffer, and what was lost', 'jitter-buffer'),
    P('Packets leave every 20 ms and arrive unevenly: that is [jitter](#networks/performance). Played as they come, speech would crackle. The receiver holds them in a **jitter buffer** and plays each at a set time after it was sent. A packet that misses its turn is as good as lost. A deeper buffer loses fewer and makes the talk later. Good receivers change the depth as the network changes. It is like a dinner for guests told to arrive by eight: serve later and fewer miss it, and everyone waits.'),
    P('RFC 3550 fixes how RTCP measures jitter. Take the change in travel time from one packet to the next, drop the sign, and move the estimate a sixteenth of the way towards it. From 0, a change of 16 ms moves it to 1 ms. One late packet changes it only a little.'),
    P('For a packet that is missing, a receiver can hide the gap by guessing the sound (**concealment**), ask for it again (worth it only if the answer can return in time), use spare data sent beforehand, or, for video, ask for a fresh key frame. Spare data is [error correction](#codes/repair). A full router queue, [bufferbloat](#tcp/congestion), adds delay and unevenness.'),
    WIDGET('strjitter', id='streaming-jitter', title='Choose when to play each packet', about='Twelve packets with fixed travel times. Choose how long after sending each one is played.'),
    P('A browser exposes real jitter, buffer delay and concealed samples through the [WebRTC statistics](https://www.w3.org/TR/webrtc-stats/) interface. [Network Quality](#net-reach/nq) measures the effects of load, and [network metrics](#net-reach/metrics) shows a simpler jitter calculation.'),

    H2('WebRTC: calls in the browser', 'webrtc'),
    P('**WebRTC** lets browsers send live sound and pictures to each other. The W3C defines the JavaScript interface. The IETF defines the protocols that carry the data. RTP is the parcel. WebRTC is the courier firm that finds the door, seals the box and agrees what may be sent.'),
    P('The media are RTP, always encrypted (**SRTP**), with keys agreed by DTLS, a relative of [TLS](#tls) for datagrams. Every WebRTC browser must support Opus and G.711 for sound, and VP8 and H.264 for video.'),
    P('Behind [NAT](#networks/nat), two browsers cannot simply call each other. **ICE** gathers addresses that might work and tries them: the local one, the one a **STUN** server sees from outside and, if nothing direct works, a **TURN** server that relays the packets. [VPNs](#vpn/handshakes) has the lab, and [leaks](#vpn/leaks) shows what a web page can learn from those addresses.'),
    P('One thing is left out on purpose: **signalling**, how the two sides find each other and exchange their offers (formats and addresses), written in a format called SDP. Each application does it its own way, often over [HTTPS or a WebSocket](#webproto/websocket).'),
    P('In a meeting of ten, sending nine copies of yourself could overload your connection. A **selective forwarding unit** is a server that takes a stream from each participant and forwards what the others need without encoding the pictures again. To do so, the server has to open the encryption. So whoever runs the meeting could see and hear it, unless the application adds a second layer of encryption, such as SFrame.'),
    P('To send a stream from a studio into such a service, **WHIP** offers a small HTTP exchange.'),
    ASCII('''
    Signalling    application exchanges SDP
    Media         Opus, G.711, VP8, H.264
    SRTP          encrypted RTP
    ICE           choose a path or relay
    UDP           carry the media datagrams
    '''),
    P('The [W3C WebRTC Recommendation](https://www.w3.org/TR/webrtc/) defines the interface applications call. The IETF side starts with the overview in [RFC 8825](https://www.rfc-editor.org/rfc/rfc8825), and [RFC 8827](https://www.rfc-editor.org/rfc/rfc8827) covers security. The required codecs are in [RFC 7742](https://www.rfc-editor.org/rfc/rfc7742) and [RFC 7874](https://www.rfc-editor.org/rfc/rfc7874), ICE in [RFC 8445](https://www.rfc-editor.org/rfc/rfc8445), meeting servers in [RFC 7667](https://www.rfc-editor.org/rfc/rfc7667), SFrame in [RFC 9605](https://www.rfc-editor.org/rfc/rfc9605) and WHIP in [RFC 9725](https://www.rfc-editor.org/rfc/rfc9725).'),

    H2('Which one do I take?', 'choosing'),
    TABLE(['You want', 'Take', 'What sets the delay'], [['a film or a recording', 'HLS or DASH', 'hardly matters'], ['a match, to very many, over the internet', 'low-latency HLS or DASH', 'the part length and what is held back'], ['the same, over the air', 'broadcast', 'encoding and error protection'], ['a conversation', 'WebRTC', 'distance and the jitter buffer']]),
    P('Work on one protocol for match and conversation, over [QUIC](#webproto/quic) and called [Media over QUIC](https://datatracker.ietf.org/doc/draft-ietf-moq-transport/), was still a draft in December 2026.'),

    H2('Common mistakes', 'mistakes'),
    UL('Declaring the average as `BANDWIDTH`.',
       'Cutting segments where the next picture depends on a previous one.',
       'Caching a live playlist for as long as the segments it lists.',
       'Expecting more buffered seconds to cure a link that stays too slow.',
       'Using ordinary segmented streaming for a conversation.',
       'Blaming the network for a delay before counting the segments held back.'),

    H2('Practice', 'practice'),
    EX('streaming-ex-playlist', 'Read a playlist', "py",
       'Write `summary(text)` to return `(segments, seconds, fits, live)`: how many segments the playlist lists, their total duration, whether every segment fits the target, and whether the playlist is live. A segment fits when its duration, rounded to whole seconds with halves rounded up, is at most the `#EXT-X-TARGETDURATION`. A title can follow the duration and comma. A playlist is live if it has no `#EXT-X-ENDLIST`.',
       '''
       def summary(text):
           lines = text.splitlines()
           durations = [float(x[8:].split(",")[0]) for x in lines if x.startswith("#EXTINF:")]
           target = next(int(x.split(":")[1]) for x in lines if x.startswith("#EXT-X-TARGETDURATION:"))
           fits = all(int(d + 0.5) <= target for d in durations)
           return len(durations), sum(durations), fits, "#EXT-X-ENDLIST" not in lines
       ''',
       hints=['Get the number from each #EXTINF line before its comma.'], starter='def summary(text):\n    pass',
       check=r'''
       def test(text, expected, about):
           count, seconds, fits, live = summary(text)
           got = (count, round(seconds, 3), fits, live)
           assert got == expected, f"{about}: {got} instead of {expected}"

       p = "#EXTM3U\n#EXT-X-TARGETDURATION:6\n"
       end = "#EXT-X-ENDLIST\n"
       test(p + "#EXTINF:6.0,\na\n#EXTINF:6.4,\nb\n#EXTINF:3.0,\nc\n" + end, (3, 15.4, True, False), "a finished playlist")
       test(p + "#EXTINF:6.0,\na\n#EXTINF:6.6,\nb\n", (2, 12.6, False, True), "live, and 6.6 rounds to 7")
       test(p + "#EXTINF:6.5,\na\n#EXTINF:6.0,Title one\nb\n" + end, (2, 12.5, False, False), "6.5 rounds up")
       test(p + "#EXT-X-PLAYLIST-TYPE:EVENT\n#EXTINF:6.0,Title one\nb\n" + end, (1, 6.0, True, False), "only the end line decides")
       test(p.replace("6", "4") + "#EXTINF:4.0,\na\n#EXTINF:5.0,\nb\n" + end, (2, 9.0, False, False), "the target is 4 here")
       '''),
    EX('streaming-ex-choose', 'Choose a rendition', "py",
       'Write `choose(variants, throughput, share)`. The non-empty list contains (bandwidth, name) pairs in any order and has distinct bandwidths. Return the name of the highest bandwidth at or below share × throughput. If none fits, return the name of the lowest.',
       '''
       def choose(variants, throughput, share):
           fitting = [v for v in variants if v[0] <= share * throughput]
           return (max(fitting) if fitting else min(variants))[1]
       ''',
       hints=['Apply the share before comparing rates. An exact fit counts.'], starter='def choose(variants, throughput, share):\n    pass',
       check=r'''
       ladder = [(3_000_000, "mid"), (1_000_000, "low"), (6_000_000, "high")]
       assert choose(ladder, 5_000_000, 0.8) == "mid", "the budget is 4 Mbit/s"
       assert choose(ladder, 4_000_000, .75) == "mid", "an exact fit counts"
       assert choose(ladder, 20_000_000, .8) == "high", "everything fits"
       assert choose(ladder, 500_000, .8) == "low", "nothing fits, so the lowest"
       assert choose(ladder, 7_000_000, .8) == "mid", "the budget is 5.6 Mbit/s, not 7"
       assert choose(ladder, 5_000_000, .5) == "low", "the share is 50% here, not 80%"
       assert choose([(4, "only")], 1, .8) == "only", "a list with one rendition"
       '''),
    EX('streaming-ex-rtp', 'Loss and jitter', "py",
       'Write `lost(numbers)` to count missing RTP sequence numbers from the first received number to the highest received. After 65,535 comes 0 (numbers wrap). They may come out of order or repeat. A long call wraps more than once. Neither list is empty, and no gap is above 1,000. Also write `jitter(transits)` to smooth travel-time changes in milliseconds using RFC 3550’s rule, starting from zero.',
       '''
       def lost(numbers):
           first, seen, highest = numbers[0], {0}, 0
           for number in numbers[1:]:
               step = (number - first - highest + 32768) % 65536 - 32768
               seen.add(highest + step)
               highest = max(highest, highest + step)
           return highest + 1 - sum(1 for at in seen if at >= 0)

       def jitter(transits):
           estimate = 0.0
           for before, after in zip(transits, transits[1:]):
               estimate += (abs(after - before) - estimate) / 16
           return estimate
       ''',
       hints=['Unwrap each number around the highest seen before counting distinct arrivals. Smooth absolute differences between consecutive travel times.'], starter='def lost(numbers):\n    pass\n\ndef jitter(transits):\n    pass',
       check=r'''
       for numbers, wanted in (
           ([1,2,3], 0), ([1,2,5], 2), ([10,12,11], 0), ([65534,65535,1], 1),
           ([5,5,6], 0), ([100,102,101,101,104], 1), ([65535,1,0,2], 0),
           ([101,100,103], 1), ([65535], 0), ([0,3,65535,2], 1),
           ([1,5,3], 2), ([n * 500 % 65536 for n in range(200)], 199 * 499),
       ):
           assert lost(numbers) == wanted, f"lost({numbers[:6]}) gives {lost(numbers)} instead of {wanted}"
       for transits, wanted in (
           ([50,50,50], 0), ([40,56], 1), ([40,56,40], 1.9375),
           ([56,40], 1), ([12], 0),
       ):
           assert abs(jitter(transits) - wanted) < 1e-9, f"jitter({transits}) gives {jitter(transits)} instead of {wanted}"
       '''),
    EX('streaming-ex-delay', 'Add the delay', 'think',
       'Your stream uses 4 s segments and holds three back. Encoding takes 2 s and network delivery takes 1 s. What is the range in the lab’s model?',
       '15 to 19 s. The waiting time for the latest segment adds between 0 and 4 s to 2 + 12 + 1.'),
    EX('streaming-ex-cache', 'The live playlist stays still', 'think',
       'A cache keeps a live playlist for an hour. What would a viewer see? How should each kind of file be cached?',
       'The player runs out of listed pieces at the end and stalls. Cache playlists for seconds, segments for long.'),
    EX('streaming-ex-fan', 'One programme, many viewers', 'think',
       'What leaves the caches for 200,000 viewers at 5 Mbit/s each? What changes when another television tunes in to a transmitter?',
       'The caches send 1 Tbit/s across their links. One more television adds no traffic to the broadcast transmitter.'),
    EX('streaming-ex-call', 'Use HLS for a call?', 'think',
       'Why would ordinary HLS with two-second segments make a poor video call?',
       'Three held segments are already 6 s, fifteen times the 400 ms one-way planning figure in ITU-T G.114. Talk needs a different delay budget.'),
    CHECK('streaming-check', 'Check the path to the player',
          Q('When does the playback buffer grow?', [('Film arrives faster than it is played', True), ('The file is large', False), ('The playlist is long', False)], 'Measure the rates in seconds of film per second.'),
          Q('What does a media playlist list?', [('Segments', True), ('Renditions', False), ('Viewers', False)], 'A multivariant playlist points to the renditions.'),
          Q('What does `BANDWIDTH` declare?', [('Peak segment bit rate', True), ('Average bit rate', False), ('Link speed', False)], 'The peak is the data the link must be able to carry through the busiest pieces.'),
          Q('Who chooses the rendition?', [('The player', True), ('The server', False), ('The CDN', False)], 'The player can see its buffer and can time its own requests.'),
          Q('What should a segment begin with for a clean switch?', [('A key frame', True), ('A P-frame', False), ('Sound', False)], 'The decoder needs a starting point that has no missing reference picture.'),
          Q('A live playlist has no #EXT-X-ENDLIST. What should the player do?', [('Fetch the playlist again', True), ('Treat the file as damaged', False), ('Assume it is encrypted', False)], 'New pieces will enter the playlist as the encoder finishes them.'),
          Q('What does Low-Latency HLS publish early?', [('Parts of segments', True), ('One larger segment', False), ('The stream over multicast', False)], 'A partial segment can be ready while the rest is still being encoded.'),
          Q('What does an RTP sequence number show?', [('Loss and disorder', True), ('Time of day', False), ('Bit rate', False)], 'Look for missing or out-of-order numbers.'),
          Q('What does a deeper jitter buffer do?', [('Makes fewer packets arrive too late and adds delay', True), ('Removes delay', False), ('Raises the bit rate', False)], 'More time in the buffer gives a late packet a greater chance to arrive.'),
          Q('What does a TURN server provide?', [('A relay for the media', True), ('Conversion from HLS to DASH', False), ('Only your observed address', False)], 'When a direct path fails, a relay sends the packets onwards.')),
    PROJECT('streaming-project', 'One stream, three faults', 'core', 90, ['HTTP', 'HLS', 'Python', 'packet fields'],
            H3('Unpack and start the server'),
            WIDGET('wavedl', title='Local HLS project', about='The archive contains the stream folder, the starter and the live server.',
                   files=[shipped('stream.zip')]),
            P('The three renditions are recordings of a synthetic moving square with a burst of visual noise. The supplied clips and tools run on your computer without internet access. Unzip it, then serve only this folder, and only to your own computer: `127.0.0.1` is the address of the machine itself. Leave this Terminal running and open another one in the same folder for the requests.'),
            SH('cd stream\npython3 -m http.server 8000 --bind 127.0.0.1'),
            H3('Read the playlists by hand'),
            SH('''
            curl -s http://127.0.0.1:8000/master.m3u8
            curl -s http://127.0.0.1:8000/low/index.m3u8
            curl -s http://127.0.0.1:8000/mid/index.m3u8
            curl -s http://127.0.0.1:8000/high/index.m3u8
            curl -sI http://127.0.0.1:8000/low/seg0.ts
            '''),
            P('The segment’s Content-Type comes from your computer’s type table. This Linux run reported `text/vnd.trolltech.linguist` for `.ts`. On macOS 26.7.5, Python 3.12.16 served the same file as `video/mp2t`. The bytes give you stronger evidence than the media type.'),
            H3('Measure the rate and HTTP status'),
            P('Finish check_stream.py. For each rendition, read the multivariant playlist’s declared peak and average. Read each `#EXTINF` duration and its following media file. Fetch each file and show its HTTP status and size. Use size in bits divided by duration for the segment rate. For the measured average, divide total received bits by total received media duration. Treat unavailable pieces separately.'),
            P('Fetch with `urllib.request.urlopen`. For a 404 it raises `urllib.error.HTTPError`: catch it and record its `code`. ([HTTP clients](#py-net/clients) comes later.) Each file name is relative to the playlist that names it: `urllib.parse.urljoin(playlist_url, name)`.'),
            SH('python3 check_stream.py http://127.0.0.1:8000/master.m3u8'),
            H3('Check the first picture'),
            P('Call the starter’s `first_video(data)` for every retrieved segment. It walks the 188-byte transport packets and returns the flags of the first packet beginning a video PES unit. PES means packetised elementary stream. In the supplied files each video PES unit starts a picture. Test the random-access bit with `flags & 0x40`: it says that a decoder can start here. The playlist line `#EXT-X-INDEPENDENT-SEGMENTS` promises that for every segment. Compare the two.'),
            H3('Name the three faults'),
            P('List each fault with an HTTP status, rate or packet observation that demonstrates it. Describe what someone already watching might see, and what a player choosing that segment as an entry point would see.'),
            H3('Watch a live window'),
            P('In the stream folder, start live.py in another Terminal. Fetch the same URL every few seconds for half a minute. Note the first sequence number and the extra line that appears when the six pieces go round again.'),
            SH('python3 live.py'),
            SH('curl -s http://127.0.0.1:8001/live.m3u8'),
            H3('Try Safari'),
            P('Optional. Open `http://127.0.0.1:8001/live.m3u8` in Safari. Watch the Terminal for repeated playlist requests and segment requests.'),
            H3('Stretch the window'),
            P('Write your own playlist(elapsed) and include the last five finished pieces. Work out the sequence number and the restart markers from elapsed time. Set `WINDOW = 5` in the supplied version to compare.'),
            H3('Compare your findings'),
            WIDGET('wavedl', title='Solution and media recipe', about='The solution reads the same local HTTP URLs. The recipe makes such media in a new folder with FFmpeg and libx264. On another computer the sizes can differ a little, so the table is about the supplied files.',
                   files=[shipped('check_stream-solved.py'), shipped('make.py')]),
            TABLE(['Fault', 'Evidence', 'What a viewer notices'], [
                ['High rendition declares its average as its peak', 'It declares 41,109 bit/s. Segment 3 holds 32,524 bytes in 2 s, or 130,096 bit/s', 'On a link that just carries the declared rate, the picture stops at segment 3'],
                ['Mid rendition names a missing segment', 'mid/seg4.ts returns HTTP 404', 'Playback can stop when it reaches the missing segment'],
                ['Low rendition was cut between key frames', 'Only segments 0 and 3 start with a key frame', 'Starting or switching at a different segment may lose pictures until the next key frame'],
            ]),
            P('The mid rendition measures 30,832 bit/s on the files that arrived. Its declared average, 29,328 bit/s, includes the missing piece. Leaving that piece out changes the average without introducing another fault.'),
            P('FFmpeg decodes the low rendition from the start. On its own, low/seg2.ts produces no picture and low/seg1.ts produces only its second half. In the live window the media sequence advances every two seconds and `#EXT-X-DISCONTINUITY` marks a restart of the clip’s media clock.')),

    H2('See it for real', 'real'),
    P('The project reads a stream with `curl`. To watch a player do it, open your local stream in Safari and watch the Terminal where the server runs. Each playlist or segment request gets a line. Use your own files or the supplied ones: recording or copying protected streams is not part of this book.'),
    P('See the [Apple HLS guide](https://developer.apple.com/documentation/http-live-streaming). Safari 27.3.1 showed Live Broadcast and repeatedly requested the playlist and segments of the supplied stream.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('So far the programs have told you what they sent. Next, [Packet Capture with tcpdump](#capture) records what crosses your own wire.'),
]

terms = [
    ('streaming', 'playing media as it is received'),
    ('progressive download', 'playing a single file before the transfer has finished'),
    ('playback buffer', 'seconds of media already received and waiting to be played'),
    ('rebuffering', 'stopping to collect more media after the playback buffer runs dry'),
    ('media segment', 'a separately requested piece containing a few seconds of a programme'),
    ('playlist (HLS)', 'text file that lists media pieces or points to other playlists'),
    ('multivariant playlist', 'the HLS file that lists different renditions of the same media'),
    ('rendition', 'one encoded version of the programme'),
    ('adaptive bit rate', 'choosing a rendition repeatedly as conditions change'),
    ('DASH', 'Dynamic Adaptive Streaming over HTTP, an ISO adaptive streaming format'),
    ('MPD', 'media presentation description, the XML description of a DASH stream'),
    ('partial segment', 'a piece published before the full segment has been finished'),
    ('unicast', 'sending each recipient their own copy'),
    ('broadcasting', 'sending one signal to everyone in range'),
    ('MPEG transport stream', 'fixed-length packets carrying numbered streams of media or tables'),
    ('RTP', 'Real-time Transport Protocol, which carries media with sequence numbers and timestamps'),
    ('RTCP', 'RTP companion protocol for information about streams and how they arrived'),
    ('SSRC', 'synchronisation source identifier, a number naming one source in an RTP session'),
    ('jitter buffer', 'waiting area that allows unevenly arriving packets to play at regular times'),
    ('packet loss concealment', 'filling a gap in playback by estimating the missing media'),
    ('WebRTC', 'browser interfaces and Internet protocols for real-time media'),
    ('SRTP', 'Secure RTP, the protected form of the media protocol'),
    ('signalling', 'exchanging addresses and offers so that participants can start a call'),
    ('selective forwarding unit', 'a meeting server that forwards selected streams without re-encoding'),
]

CHAPTER = chapter('streaming', 'Streaming and Live Video',
                  'Play what has not all arrived, and account for every second of delay.', 'webproto', 120,
                  ['Predict when a playback buffer grows or runs dry',
                   'Read HLS playlists and a DASH description (MPD), and fetch an HLS stream by hand',
                   'Explain player choices and diagnose faults in a stream’s playlists and segments',
                   'Account for live delay and compare broadcast, HTTP streaming and WebRTC',
                   'Read an RTP header and explain what a jitter buffer buys'],
                  blocks, terms, part='net', file='0455-streaming.gm', needs=['http', 'ports', 'video'],
                  summary=['A player keeps seconds of media in hand and stalls when it runs short.',
                           'Playlists describe the segments and renditions, and the player chooses what to request.',
                           'A live viewer waits while pieces are made, held and delivered.',
                           'A call trades a little delay in the jitter buffer for fewer missing sounds and pictures.'])
