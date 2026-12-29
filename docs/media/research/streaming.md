# Research brief: Streaming and Live Video

Job R6, **28 December 2026**. **[TESTED]** means `streaming-checks.py`, Linux, ffmpeg 6.1.1. Mac steps: **NOT RUN**. The checks file holds pictures, `run` blocks, maker and solutions.

## 1. Identity

- **ID** `streaming`. **Title** Streaming and Live Video. **Subtitle** Play what has not all arrived, and account for every second of delay.
- **Part** `net`, `file='0455-streaming.gm'`, `after='webproto'`, before `capture`. **Level** intermediate. **Needs** `http`, `ports`, `video`.
- **Time** **120 minutes**, plus 90 for the project.
- **Rows** Streaming media; Live television / transmission.

`minutes()` of `tools/restructure.py`, recomputed by the checks file.

Section | Words | Code lines/run | Lab, practice | Minutes
--- | --- | --- | --- | ---
`opening` | 55 | - | - | 0.3
`play-early` | 221 | 4+16 run | 1 lab | 9.9
`segments` | 206 | 11 | - | 2.9
`ladder` | 200 | 10+5 run | - | 4.0
`adapt` | 192 | 4 | 1 lab | 6.6
`dash` | 152 | 7 | - | 1.9
`live` | 256 | 6+6 run | 1 lab | 8.8
`scale` | 166 | 3 | - | 1.3
`broadcast` | 224 | 3 | - | 1.6
`rtp` | 191 | 5+9 run | - | 3.8
`jitter-buffer` | 214 | 4 | 1 lab | 6.7
`webrtc` | 273 | 6 | - | 2.4
`choosing` | 78 | - | - | 0.4
`mistakes` | 48 | - | - | 0.2
`practice` | 1 | - | 3 py, 4 think, 10 questions | 66.0
`real` | 59 | - | - | 0.3
`glossary-and-next-steps` | 72 | - | - | 0.4
**Total** | 2608 | - | - | **117.5**, shown as **120**

## 2. Already in the book

| Home | Linked, not repeated |
| --- | --- |
| [video](#video) | [key frames](#video/key-frames), [codecs](#video/codecs), [gross and net](#video/bit-rate), frame, bit rate, timestamps, lip sync |
| [sound](#sound) | [PCM and G.711](#sound/pcm), sampling, audio buffers and latency |
| [formats#everyday](#formats/everyday) | MP4 boxes, fast start |
| [http](#http) | requests, [caching headers](#http/caching-and-conditional-requests), range requests (lab there), `python3 -m http.server`, `curl` |
| [ports#udp](#ports/udp), [tcp](#tcp) | datagrams; retransmission |
| [tcp#congestion](#tcp/congestion), `net-reach#nq` | bufferbloat, with a lab |
| [codes#repair](#codes/repair) | extra data that repairs a loss |
| [py-net#clients](#py-net/clients) | `urllib` and `HTTPError` |
| [vpn#leaks](#vpn/leaks) | a web page reading your addresses through WebRTC |
| [webproto#hol](#webproto/hol), [#websocket](#webproto/websocket) | head-of-line blocking; a channel both ways |
| [networks](#networks/performance), [net-reach](#net-reach/metrics) | latency, jitter, loss, throughput; a simple jitter figure; [NAT](#networks/nat) |
| [vpn#handshakes](#vpn/handshakes) | the lab on NAT traversal (STUN, TURN, ICE) |
| [reliability#cache](#reliability/cache), `cloudflare` | what a CDN is; HIT, MISS, `Age` |
| [routing#lan](#routing/one-sender-many-listeners) | multicast and IGMP |
| [sdr-decode#fm](#sdr-decode/fm), `rf-physics` | receiving a broadcast by radio |

**`streaming` becomes the home of:** progressive download against streaming, the playback buffer and rebuffering, media segments and playlists, HLS, DASH, renditions and adaptive bit rate, live playlists and live delay (Low-Latency HLS), delivering segments to many viewers, broadcast against streaming, digital television systems, RTP and RTCP, the jitter buffer, WebRTC media. No chapter teaches these; `webproto`, `networks`, `ports`, `vpn` and `httpclient-explore` only name some.

**Not taken over:** CDN, multicast, NAT traversal: two sentences and a link each.

**Clashing words:** "segment" (TCP), "stream" (HTTP/2, `ai-apis`) and "buffer" (bufferbloat). At first use say "media segment", "media stream" and "playback buffer".

## 3. After this chapter the reader can

1. Say when a playback buffer grows, drains and runs dry.
2. Read an HLS playlist and an MPD, and fetch a stream by hand with `curl`.
3. Say what `BANDWIDTH` declares and how a player chooses a rendition.
4. Find three common faults: a wrong bit rate, a missing segment, a segment without a key frame.
5. Add up live delay and say what shortens it, at what price.
6. Compare broadcast, HTTP streaming and WebRTC.
7. Read an RTP header and explain the jitter buffer.

## 4. Sections

Bold each term where explained.

### Opening (no ID)

**Draft.** Press play on a two-hour film. The file is gigabytes, and the picture appears within seconds. Or watch a match: your neighbour, with an aerial on the roof, cheers before your player shows the goal. [Video](#video) made the film small. This chapter moves it across a network while you watch, and accounts for the delay.

### `play-early` - Play before the file has arrived

**Draft.** A **download** fetches the whole file, then plays it. **Streaming** plays the start while the rest is still coming.

The simplest way needs nothing new. A player asks for one file over [HTTP](#http) and starts once it has the index and a little data, which is why [fast start](#formats/everyday) matters. This is **progressive download**. To skip ahead, it asks for a later part with a [range request](#http/caching-and-conditional-requests).

What has arrived and not yet been shown waits in the **playback buffer**. The network fills it, unevenly. Watching empties it, one second of film per second. If it runs dry the picture stops: **rebuffering**. A 3 Mbit/s film on a 6 Mbit/s link receives two seconds of film each second and plays one, so the buffer grows by one. On a 2 Mbit/s link it receives two thirds of a second and loses one third.

So a player collects a few seconds before it starts. That costs a wait and buys safety against a slow patch, but cannot save a link that stays too slow.

**Analogy.** A water tank with the tap on: you can draw steadily as long as the tank is not empty.

**Picture.** A store filling and draining. **Run.** The buffer through a dip.

**Before the lab.** Choose the film's bit rate, the link and how much to collect before starting. Watch the store of seconds through a ten-second dip.

**Claims.** As `formats`; [TESTED].

### `segments` - Segments and playlists: HLS

**Draft.** One big file is awkward: it has one quality, and a live event has no end yet. So streaming systems cut the programme into pieces of a few seconds, the **media segments**, and publish a list of them, the **playlist**. **HLS**, HTTP Live Streaming, is Apple's design. RFC 8216 describes it; a second edition was awaiting publication in December 2026.

The player fetches the playlist, then one segment after another, with ordinary GET requests. Any web server can serve them and any cache can keep them.

A player may start at any segment, or arrive there from another quality, on one condition. The segment should begin with a [key frame](#video/key-frames), and Apple's rules require it. Otherwise its first pictures are predicted from frames the player never received.

A segment is usually an **MPEG transport stream** file (`.ts`), the packet format of digital television, or a fragmented MP4 (`.m4s`), made of boxes. **CMAF** is the standard for the second kind, designed so that HLS and DASH can share one set of files. Segments may hold sound alone, for internet radio or music.

**Analogy.** A serial in weekly parts with a contents page: you can begin at any part that does not open in mid-sentence.

**Picture.** Playlist beside folder.

**Claims.** Playlist, segments, TS and fMP4, audio-only segments, key frame "SHOULD" [SOURCE 1, 2]; second edition status [SOURCE 2]; IDR required [SOURCE 3]; CMAF [SOURCE 6].

### `ladder` - Several bit rates of one film

**Draft.** The film is encoded several times, from small and coarse to large and sharp. Each version is a **rendition**; together they are the **ladder**. A second kind of playlist lists them: the **multivariant playlist**, which RFC 8216 calls the master playlist.

`BANDWIDTH` is not the average. It is the **peak segment bit rate**: in simple cases, the size of the hardest segment divided by its duration. `AVERAGE-BANDWIDTH` is the whole rendition divided by its duration. A quiet film with one busy scene can average less than half its peak. A player that trusts an understated `BANDWIDTH` picks a rendition its link cannot carry. `CODECS` names the [coding formats](#video/codecs), so that a player skips what it cannot decode.

Renditions are normally cut at the same moments, so that the next segment of one can follow the last segment of another.

Apple's rules for its devices, as revised in June 2025, offer a sample H.264 ladder from 145 kbit/s at 416 × 234 to 7,800 kbit/s at 1920 × 1080, and ask for segments of 6 seconds and a key frame every 2 seconds.

**Analogy.** The same atlas in pocket, desk and wall sizes, page for page.

**Picture.** A multivariant playlist. **Run.** Peak and average.

**Claims.** Tags, peak, stalls [SOURCE 1, 2]; aligned renditions [SOURCE 1, 6]; ladder [SOURCE 3]; run [TESTED].

### `adapt` - The player chooses: adaptive bit rate

**Draft.** **Adaptive bit rate** streaming chooses the rendition again and again, at segment boundaries. The choice belongs to the player. The server only hands out files.

A simple player measures how fast the last segment arrived, its [throughput](#networks/performance), and asks for the highest rendition whose `BANDWIDTH` fits under a share of that figure, say 80%. The margin covers bad luck. Real players also watch the buffer: with much in hand they can risk more, and nearly empty they drop at once. HLS does not fix the rule, so players differ.

Each choice is a bet about the next few seconds. Bet high and the picture is sharp until the network dips and stops. Bet low and it never stops and never looks its best. Switching at every small change is a fault too: the viewer sees the sharpness pump.

**Before the lab.** The lab plays six segments over a link that changes speed. It uses the simple rule above. Change how much of the measured speed the player dares to use, or pin one rendition.

**Analogy.** A driver choosing a speed from the road just covered: the next bend is unknown.

**Picture.** Link and choice, one segment behind.

**Claims.** Client chooses [SOURCE 1, 2]; the rule is our model [TESTED].

### `dash` - DASH, and the browser

**Draft.** **DASH**, Dynamic Adaptive Streaming over HTTP, is the ISO standard for the same idea; its sixth edition appeared in July 2026. Its list is an XML file, the **MPD** (media presentation description). A **Period** is a stretch of time. Inside it an **Adaptation Set** is one kind of thing, such as the video, and each **Representation** is one rendition of it.

`$Number%05d$` in the picture is a pattern. The player builds the file names itself, so the list stays short.

Safari plays HLS by itself. A web page can also do the whole job: JavaScript fetches segments and hands them to the video element through **Media Source Extensions**, a W3C interface made with adaptive streaming in mind.

Segments can be encrypted, with keys given only to approved players. This is **DRM**, and the book goes no further into it.

**Analogy.** Two timetables, laid out differently, for the same trains.

**Picture.** A real MPD, shortened.

**Claims.** Edition [SOURCE 7]; on demand and live, MP4 and TS [SOURCE 8]; Period, Adaptation Set, Representation [SOURCE 9]; MPD text made by ffmpeg [TESTED]; Safari [SOURCE 4]; MSE [SOURCE 11]; encryption [SOURCE 12].

### `live` - Live streams, and where the delay comes from

**Draft.** A live playlist is never finished. The encoder completes a segment, the server adds it at the bottom and, usually, removes one at the top. There is no `#EXT-X-ENDLIST` line, so the player fetches the playlist again and again, about once a segment. `#EXT-X-MEDIA-SEQUENCE` numbers the first segment still listed, so the player can tell what is new.

Now count the delay, from the camera onwards.

1. A segment cannot be sent before it is complete.
2. The player does not start at the newest one. RFC 8216 says not to pick a segment that starts less than three target durations from the end of the playlist, or playback is likely to stall.
3. Encoding, caches and the network add their share.

With 6-second segments, rule 2 alone is 18 seconds.

Shorter segments help, and cost more requests, more key frames and less in hand. **Low-Latency HLS** splits the difference. It cuts each segment into **partial segments**, up to about a second long, and publishes each as soon as it exists. The player may leave its playlist request open until the next part is listed, a **blocking reload**. The distance kept from the end is then counted in parts: at least two, better three. Apple says this brings delay into the range of broadcast television. DASH has low-latency tools of its own.

**Analogy.** A bakery selling whole batches only, against one handing out each loaf.

**Picture.** One live playlist at two moments. **Run.** Two delays.

**Before the lab.** A model with stated times for encoding and network. Change the segment length and switch parts on.

**Claims.** Reload, sequence number, hold-back rule [SOURCE 1]; parts, blocking reload, PART-HOLD-BACK, trade-off [SOURCE 2]; "range of standard television broadcasts" [SOURCE 5]; DASH [SOURCE 7]; arithmetic [TESTED].

### `scale` - One sender, a great many screens

**Draft.** A finished segment never changes, so it is ideal for caching. A [CDN](#reliability/cache) keeps copies near the viewers, and [caching headers](#http/caching-and-conditional-requests) say for how long. A live playlist is the opposite: it changes every few seconds and must expire quickly. The second edition of HLS suggests half a target duration for an ordinary playlist request. Give it the lifetime of a segment and the broadcast freezes.

Still, each viewer receives a copy of their own. This is **unicast**. A hundred thousand viewers at 5 Mbit/s need 500 Gbit/s from the caches.

A network can instead copy packets where paths divide, with [multicast](#routing/one-sender-many-listeners). That barely exists on the open internet, but a provider can run it inside its own network; the DVB standard for television over IP does so for live channels. A radio transmitter goes further: it sends once, and one more receiver costs it nothing.

**Analogy.** Posting every reader a photocopy, against pinning one notice where all can see it.

**Picture.** Unicast, multicast, transmitter.

**Claims.** Caching [SOURCE 2]; DVB live multicast [SOURCE 26]; arithmetic [TESTED].

### `broadcast` - Broadcast television

**Draft.** **Broadcasting** sends one signal that any receiver in range can pick up, and nothing need come back. ITU-R describes two generations of digital television over the air. First, as Systems A to D: ATSC, DVB-T, ISDB-T and DTMB. Second: ATSC 3.0, DVB-T2, DTMB-A and ISDB-T3. Satellite and cable are broadcast too.

Many of these carry an **MPEG transport stream**: packets of 188 bytes, each labelled with a number, the PID, that says which picture, sound or table it belongs to. ATSC 3.0 sends internet-style IP packets instead, and there is a DASH profile written for it. 

A live programme travels the same road either way until the last step: cameras, mixing, encoding, then a transmitter or a CDN. Broadcast takes time too, to encode and to protect against errors, but a receiver of a transport stream need not wait for whole segments and keep three in hand. That is why the aerial next door is usually ahead of a stream with ordinary segments: the BBC measured 3 to 6 seconds for its broadcasts, and our model gives 20 to 26. Low-latency streams can draw level. [Gross and net](#video/bit-rate) worked out what one DVB-T channel can carry, and [Listening to FM](#sdr-decode/fm) receives a sound broadcast.

**Analogy.** A town crier: everyone in earshot hears it at once, and nobody can ask for a sentence again.

**Picture.** Transmitter path and CDN path.

**Claims.** Systems A to D [SOURCE 27]; names DVB-T [SOURCE 33], DTMB, second generation [SOURCE 28]; 188 bytes, PID [SOURCE 31]; ATSC 3.0 IP [SOURCE 28, 30]; DASH profile [SOURCE 10]; BBC figures (encoder input to TV: air, satellite, cable) [SOURCE 36]; drawing level [SOURCE 5].

### `rtp` - Two-way talk: RTP and RTCP

**Draft.** Talk cannot wait for segments. ITU-T advises planning for no more than 400 ms one way, and warns that many calls and meetings suffer from far less.

**RTP**, the Real-time Transport Protocol, sends media in small packets, usually over [UDP](#ports/udp). Speech that arrives late is useless, so nothing may wait for it; TCP's habit of [holding everything back](#webproto/hol) is wrong here. Each packet says what is needed to play it:

- a **sequence number**, one more for each packet, which shows loss and disorder;
- a **timestamp**, when its first sample was taken, on a media clock: 8,000 ticks a second for [telephone sound](#sound/pcm), 90,000 for video;
- an **SSRC**, a random number naming the source;
- a **payload type**, which says what format is inside.

**RTCP** is the companion protocol. Both ends report how much was lost and how unevenly it arrived.

The labels cost something. A telephone packet holds 20 ms of speech, 160 bytes. RTP adds 12 bytes, UDP 8 and IPv4 20, so 64 kbit/s of speech takes 80 kbit/s: [gross and net](#video/bit-rate) again.

**Analogy.** Numbered, time-stamped postcards: a lost one leaves a gap you can see.

**Picture.** The 12-byte header. **Run.** Read two headers.

**Claims.** Delay [SOURCE 25]; header, RTCP, UDP [SOURCE 13]; clocks, 20 ms, types [SOURCE 14]; overhead, run [TESTED].

### `jitter-buffer` - The jitter buffer, and what was lost

**Draft.** Packets leave every 20 ms and arrive unevenly: that is [jitter](#networks/performance). Played as they come, speech would crackle. The receiver holds them in a **jitter buffer** and plays each at a set time after it was sent. A packet that misses its turn is as good as lost. A deeper buffer loses fewer and makes the talk later. Good receivers change the depth as the network changes.

RFC 3550 fixes how RTCP measures jitter. Take the change in travel time from one packet to the next, drop the sign, and move the estimate a sixteenth of the way towards it. One freak packet therefore nudges the figure and does not take it over.

For a packet that is missing, a receiver can hide the gap by guessing the sound (**concealment**), ask for it again (worth it only if the answer can return in time), use spare data sent beforehand, or, for video, ask for a fresh key frame. Spare data is [error correction](#codes/repair). A full router queue, [bufferbloat](#tcp/congestion), adds delay and unevenness.

**Analogy.** Guests told to arrive by eight and dinner served at eight: serve later and fewer miss it, and everyone waits.

**Picture.** Send, arrive, play.

**Before the lab.** Twelve packets with fixed travel times. Choose how long after sending each one is played.

**Claims.** Buffer, concealment [SOURCE 24]; late discards [SOURCE 15]; estimator [SOURCE 13]; repair requests [SOURCE 18].

### `webrtc` - WebRTC: calls in the browser

**Draft.** **WebRTC** lets browsers send live sound and pictures to each other. The W3C defines the JavaScript side (Recommendation, text of March 2025); the IETF defines what goes on the wire.

The media are RTP, always encrypted (**SRTP**), with keys agreed by DTLS, a relative of [TLS](#tls) for datagrams. Every WebRTC browser must support Opus and G.711 for sound, and VP8 and H.264 for video.

Behind [NAT](#networks/nat), two browsers cannot simply call each other. **ICE** gathers addresses that might work and tries them: the local one, the one a **STUN** server sees from outside and, if nothing direct works, a **TURN** server that relays the packets. [VPNs](#vpn/handshakes) has the lab, and [leaks](#vpn/leaks) shows what a web page can learn from those addresses.

One thing is left out on purpose: **signalling**, how the two sides find each other and exchange their offers, written in a format called SDP. Each application does it its own way, often over [HTTPS or a WebSocket](#webproto/websocket).

In a meeting of ten, sending nine copies of yourself would swamp an uplink. A **selective forwarding unit** is a server that takes one copy from each person and passes on those the others need, without encoding them again. It must be able to open the encryption to do so, so the meeting's operator is inside the circle of trust unless the application adds a second layer, such as SFrame.

To send a stream from a studio into such a service, **WHIP** offers a small HTTP exchange.

**Analogy.** RTP is the parcel; WebRTC is the courier firm that finds the door, seals the box and agrees what may be sent.

**Picture.** UDP up to codecs.

**Claims.** API [SOURCE 23]; RTP, SRTP, signalling left open [SOURCE 16]; DTLS-SRTP [SOURCE 19]; codecs [SOURCE 20, 21]; ICE, STUN, TURN [SOURCE 17, 22]; SDP offer and answer [SOURCE 16]; forwarding unit and keys [SOURCE 29]; SFrame [SOURCE 35]; WHIP [SOURCE 22].

### `choosing` - Which one do I take?

**Draft.**

| You want | Take | What sets the delay |
| --- | --- | --- |
| a film or a recording | HLS or DASH | hardly matters |
| a match, to very many, over the internet | low-latency HLS or DASH | the part length and what is held back |
| the same, over the air | broadcast | encoding and error protection |
| a conversation | WebRTC | distance and the jitter buffer |

Work on doing both jobs over [QUIC](#webproto/quic), called Media over QUIC, was still a draft in December 2026.

**Claims.** Media over QUIC [SOURCE 32].

### `mistakes` - Common mistakes

**Draft.** Declaring the average as `BANDWIDTH`. Cutting segments away from key frames. Caching a live playlist like a segment. Expecting a longer buffer to cure a link that is too slow. Using segmented streaming for a conversation. Blaming every delay on "the internet" before counting the segments.

### `practice` - Practice

See 6 and 7.

### `real` - See it for real

**Draft.** The project reads a stream with `curl`. To watch a player do it, open your local stream in Safari and keep an eye on the Terminal where the server runs: it prints a line for every request. Playlist, segment, segment. Use your own files: recording or copying protected streams is not part of this book.

**Claims.** [SOURCE 4]. **NOT RUN.**

### `glossary-and-next-steps` - Key terms and what comes next

**Draft.** In short: a stream is a store of seconds that must not run dry. Segments let a web server deliver it and a player change quality. Live delay comes mostly from what must be finished and held. Talk uses RTP and drops what is late.

So far the programs have told you what they sent. Next: [Packet Capture with tcpdump](#capture) records what crosses your own wire.

**Terms.** streaming, progressive download, playback buffer, rebuffering, media segment, playlist (HLS), multivariant playlist, rendition, adaptive bit rate, DASH, MPD, partial segment, unicast, broadcasting, MPEG transport stream, RTP, RTCP, SSRC, jitter buffer, packet loss concealment, WebRTC, SRTP, signalling, selective forwarding unit.

## 5. Labs

Widgets in `src/ws-streaming.js` on `window.__v3lab`. All are labelled models and **stills**: a control redraws a picture and a table; no motion, sound, media or network APIs. Shuffle choices; `.btn`, tokens, `tools/ui_style.py --check`.

### `lab-streaming-buffer` (`strbuffer`), in `play-early`

- **Model:** one-second steps for 60 s. Each step adds link ÷ film rate seconds of film; the link is 1 Mbit/s from second 10 to 19 when the dip is on. Play starts once the store holds the start threshold; a second of play removes 1; below 1 s it stops until the threshold is reached again.
- **Evidence:** store against time, start time, stalls, seconds stopped.
- **Controls:** film 2, 3 or 6 Mbit/s; link 2, 4 or 8; start after 2, 5 or 10 s; dip on or off.
- **Question:** "A 5 Mbit/s film plays over a steady 4 Mbit/s link. It starts with 10 s stored. After about how many seconds of play is the store empty?"
- **Right:** 50 s.
- **10 s:** "The download goes on while you watch, adding 0.8 s each second."
- **12.5 s:** "You divided by what arrives. Divide by what is lost each second, 0.2."
- **Never:** "The link is slower than the film. It loses ground every second."

### `lab-streaming-abr` (`strabr`), in `adapt`

- **Model:** renditions 1, 3 and 6 Mbit/s; six segments of 4 s; link 8, 8, 2, 2, 8, 8 Mbit/s while segment 1 to 6 loads. Rule: first segment lowest, then the highest rate not above share × last measured throughput, else the lowest. Play starts after segment 1.
- **Evidence:** table per segment: choice, download time, store, stall.
- **Controls:** share of the measured speed 50%, 80% or 150%; or pin 1, 3 or 6 Mbit/s.
- **Question:** "The last segment arrived at 7 Mbit/s. The player uses 80% of that. Which of 1, 3 and 6 Mbit/s does it ask for next?"
- **Right:** 3.
- **6:** "Under the measured 7, but above 80% of it, 5.6."
- **1:** "The budget is 5.6. A rendition of 3 fits under it."
- **5.6:** "Only the listed renditions exist. 5.6 is the budget."

### `lab-streaming-live` (`strlive`), in `live`

- **Model (invented times):** encoding and packaging 1 s, network 1 s. Delay = 1 + age of the newest listed piece's end (0 to one piece) + 3 pieces held back + 1. A piece is a segment, or a 1 s part when parts are on.
- **Evidence:** a labelled bar of the four shares; smallest and largest delay; fetches a minute (60 ÷ piece) and key frames a minute (at least 60 ÷ segment).
- **Controls:** segment 2, 4 or 6 s; parts off or on.
- **Question:** "Segments are 10 s, with no parts. By the same model, what is the smallest delay?"
- **Right:** 32 s.
- **12 s:** "The player holds back three segments, not one."
- **10 s:** "That is one segment length alone."
- **42 s:** "That is the largest, when the newest segment is already 10 s old."

### `lab-streaming-jitter` (`strjitter`), in `jitter-buffer`

- **Model:** packets sent every 20 ms with travel times 45, 50, 47, 92, 46, 44, 61, 128, 49, 47, 52, 48 ms. Play time = send time + D. A packet with travel time above D is late.
- **Evidence:** each packet's arrival and play time, late count, the mean wait of those in time.
- **Controls:** D = 50, 75, 100 or 130 ms.
- **Question:** "Another call: travel times vary from 30 to 80 ms. What is the smallest D that makes no packet late?"
- **Right:** 80 ms.
- **50 ms:** "That is the spread, 80 − 30. D counts from sending."
- **55 ms:** "That is the middle. Every slower packet would be late."
- **110 ms:** "That works, but is not the smallest: you added the two."

## 6. Project: `streaming-project`, "One stream, three faults"

Core, 90 minutes. HLS by hand, `curl`, Python, bytes. No hardware or internet.

**Supplied:** `stream.zip` (about 85 KB; about 113,000 characters as base64), one folder `stream/`: `master.m3u8`; `low/`, `mid/`, `high/`, each with six 2-second segments; `check_stream.py`, a starter; and `live.py`. Our own content: a moving square and some noise. `make.py` (ffmpeg, libx264, no B-frames) built the media; commit the output, never rebuild it in CI. Two runs gave identical files, and the only faults found are the three below [TESTED].

**Steps.**

1. Unzip, `cd stream`, run `python3 -m http.server 8000 --bind 127.0.0.1`.
2. `curl -s` the master playlist, then each media playlist. `curl -sI` one segment: the type comes from the computer's table. Here it was `text/vnd.trolltech.linguist` for `.ts` [TESTED]; a Mac is **NOT RUN**.
3. Finish `check_stream.py`: for every segment the HTTP status, size and bit rate; per rendition the peak and average against the declared figures. `urlopen` raises `HTTPError` for a 404: catch it, as [HTTP clients](#py-net/clients) shows.
4. For each segment, test the **random access** flag of the first video packet. The starter gives `first_video(data)`: it walks the 188-byte packets and returns the flags byte of the first one that starts a picture. The flag is its bit `0x40`.
5. Name three faults, each with a number, and what a viewer would notice.
6. Run `python3 live.py` in the folder; it serves on `127.0.0.1` only. Fetch `/live.m3u8` every few seconds for half a minute. What moves, and which new line appears when the six pieces start again?
7. Optional, **NOT RUN**: open the live address in Safari.
8. Stretch: write `playlist(elapsed)` yourself, with a window of five segments. The supplied one with `WINDOW = 5` is the answer.

**Answers**, hidden until step 5 [TESTED]:

| Fault | Evidence |
| --- | --- |
| `high` declares its average as its peak | declared 41,109 bit/s; segment 3 is 32,524 bytes in 2 s = 130,096 |
| `mid/seg4.ts` is missing | 404 |
| `low` is cut every 2 s but has a key frame every 3 s | segments 0 and 3 start with one; 1, 2, 4 and 5 do not, although the playlist says each is independent |

ffmpeg plays `low` from the start; the fault bites on joining or switching: alone, `low/seg2.ts` gives no picture and `seg1.ts` only its second half [TESTED].

`mid` shows an average of 30,381 bit/s against 28,827 declared, only because the declared figure includes the missing segment.

Step 6 [TESTED]: the media sequence grows by one every 2 s; `#EXT-X-DISCONTINUITY` marks the restart.

## 7. Practice

### Exercises

**`streaming-ex-playlist`** (py) "Read a playlist": `summary(text)` returns `(segments, seconds, fits, live)`. `fits`: every duration, rounded to whole seconds, is at most the target. `live`: no `#EXT-X-ENDLIST`. A title may follow the duration's comma.

**`streaming-ex-choose`** (py) "Choose a rendition": `choose(variants, throughput, share)`, with `(bandwidth, name)` pairs in any order: returns the name of the highest not above `share × throughput`, else of the lowest. One check, 7 Mbit/s at 0.8, fails anyone who ignores the share.

**`streaming-ex-rtp`** (py) "Loss and jitter": `lost(numbers)` returns how many sequence numbers are missing between the first received and the highest, allowing disorder, repeats and the wrap at 65,536 (no gap above 1,000). `jitter(transits)` applies RFC 3550's rule to a list of travel times in ms, starting from 0.

The checks file rejects two or more wrong solutions per function.

**`streaming-ex-delay`** (think) Segments of 4 s, three held back, 2 s to encode, 1 s of network: the range of delay in the lab's model? 15 to 19 s: 2 + (0 to 4) + 12 + 1.

**`streaming-ex-cache`** (think) A live playlist is cached for an hour. What happens? Viewers stall at its end; cache playlists for seconds.

**`streaming-ex-fan`** (think) 200,000 viewers at 5 Mbit/s: how much leaves the caches, and what changes for a transmitter? 1 Tbit/s; nothing.

**`streaming-ex-call`** (think) Why no video calls over 2-second HLS segments? Three held back are already 6 s, fifteen times ITU-T's 400 ms.

### Checkpoint `streaming-check` (right answer first)

1. The playback buffer grows when: seconds of film arrive faster than they are played / the file is large / the playlist is long.
2. A media playlist lists: segments / renditions / viewers.
3. `BANDWIDTH` is: the peak segment bit rate / the average / the link's speed.
4. Who chooses the rendition? the player / the server / the CDN.
5. A segment a player can switch to should start with: a key frame / a P-frame / the sound.
6. No `#EXT-X-ENDLIST` means: fetch the playlist again / the file is damaged / the stream is encrypted.
7. Low-Latency HLS mainly publishes: parts of segments early / one larger segment / over multicast.
8. RTP's sequence number shows: loss and disorder / the time of day / the bit rate.
9. A deeper jitter buffer: loses fewer packets and adds delay / removes delay / raises the bit rate.
10. A TURN server: relays the media / converts HLS to DASH / only tells you your address.

## 8. Build spec

### Files to create

`chapters/ch_streaming.py`; `src/ws-streaming.js`; `src/ws-9-art-streaming.js` (segments leaving a server for a buffer that drains); `src/streaming.add.css`; `labs/streaming/` (`make.py`, `stream.zip`, `live.py`, `check_stream.py` starter with `first_video`; no supplied file has a standard module's name); `test/streaming.py`. Pictures are `ASCII(...)`.

Lab IDs as in section 5; no new ID is in use.

The starter relies on a sync byte of `0x47`, 188-byte packets [SOURCE 31, 33] and `random_access_indicator` at an H.264 access point [SOURCE 34]. Its bit positions are only [TESTED]; ITU-T H.222.0 is sold.

`http.server` ignores range requests [TESTED]: do not demonstrate progressive download with it.

**Order:** merge `video` first. When building, look up the second HLS edition again; if numbered, name and catalogue it.

### Exact changes the lead makes

1. `chapters/ch_net_02_webproto.py`, last paragraph: `Next: [Packet Capture with tcpdump](#capture), to see all of this on your own wire.` becomes `Next: [Streaming and Live Video](#streaming) puts these protocols to work on sound and pictures.`
2. Same file, table in `choose`: `'WebRTC, a browser protocol for live sound and pictures that goes directly between the devices'` becomes `'[WebRTC](#streaming/webrtc), a set of browser protocols for live sound and pictures, sent directly between devices where the network allows'`.
3. `data/base/capture.json`, opener: `[HTTP/2, QUIC and HTTP/3](#webproto) ended with the protocols themselves.` becomes `[HTTP/2, QUIC and HTTP/3](#webproto) and [Streaming and Live Video](#streaming) described what travels.` The rest stays; its warning box is untouched.
4. `video` (after it is built), `containers`: `called streaming, has problems of its own` becomes `called [streaming](#streaming), has problems of its own`.
5. `routing`, `one-sender-many-listeners`: after "a copy of their own." add `[Why that matters](#streaming/scale).`
6. `reliability#cache`: after "in hundreds of cities." add `[Streaming video](#streaming/scale) depends on it.`
7. `net-reach#metrics`: after the sentence ending "with `awk` in a few lines." add `A call uses a [smoothed one](#streaming/jitter-buffer).`
8. `formats#everyday`: after "so a browser can play while downloading." add `([More](#streaming/play-early).)`
9. `data/placements.json`: `move` gains `"streaming": {"part": "net", "file": "0455", "section": ""}`; "Transport, names and the web" gains `"streaming"` after `"webproto"`; `art` gains `"streaming": "A list of short pieces on a server, and a player that keeps a few seconds in hand. While there is something in hand, the picture moves."`
10. `data/part_openers.json`, `net`: `resolve names, capture packets and read them` becomes `resolve names, follow a video stream from server to screen, capture packets and read them`. "The part follows the layers from the cable and the radio up to the web" stays true.
11. `src/ws-0-paths.js`, route `networks`: `'streaming'` after `'webproto'`.
12. `data/rfcs.json`, under `rfcs` (nothing in `extra`): `"8216": {"title": "HTTP Live Streaming"}` and `"3550": {"title": "RTP: A Transport Protocol for Real-Time Applications"}`.
13. `chapters/ch_http_explore.py`: `` `.m3u8` is saved as the playlist, not stitched `` becomes `` `.m3u8` is saved as the [playlist](#streaming/segments), not stitched ``.
14. Usual records: `dist/`, generated tables, counts.

No locked box changes.

## 9. Open questions for Gotti

1. Once built, can you run the project on your Mac, Safari step included, and paste the output?

## 10. Sources

Read **28 December 2026**. Refused, not worked around: `iso.org` (403) and the `atsc.org` PDF (bot check).

1. RFC 8216: https://www.rfc-editor.org/rfc/rfc8216
2. HLS 2nd Edition, draft 22 (1 May 2026): https://www.ietf.org/archive/id/draft-pantos-hls-rfc8216bis-22.txt , https://datatracker.ietf.org/doc/draft-pantos-hls-rfc8216bis/
3. Apple HLS authoring, 26 June 2025: https://developer.apple.com/streaming/hls-authoring-specification-for-apple-devices.html
4. Apple HLS: https://developer.apple.com/documentation/http-live-streaming
5. Apple LL-HLS: https://developer.apple.com/documentation/http-live-streaming/enabling-low-latency-http-live-streaming-hls
6. Apple CMAF: https://developer.apple.com/documentation/http-live-streaming/about-the-common-media-application-format-with-http-live-streaming-hls
7. ISO/IEC 23009-1:2026, free front matter: https://cdn.standards.iteh.ai/samples/iso/iso-iec-23009-1-2026/960f359d741f495e89d7cce591c2e0db/iso-iec-23009-1-2026.pdf
8. MPEG, DASH part 1: https://www.mpeg.org/standards/MPEG-DASH/1/
9. DASH-IF IOP 4.3: https://dashif.org/docs/DASH-IF-IOP-v4.3.pdf
10. DASH-IF for ATSC 3.0: https://dashif.org/docs/DASH-IF-IOP-for-ATSC3-0-v1.1.pdf
11. W3C MSE, 9 November 2026: https://www.w3.org/TR/media-source-2/
12. W3C EME, 26 November 2026: https://www.w3.org/TR/encrypted-media-2/
13. RFC 3550: https://www.rfc-editor.org/rfc/rfc3550
14. RFC 3551: https://www.rfc-editor.org/rfc/rfc3551
15. RFC 3611: https://www.rfc-editor.org/rfc/rfc3611
16. RFC 8825: https://www.rfc-editor.org/rfc/rfc8825
17. RFC 8835: https://www.rfc-editor.org/rfc/rfc8835
18. RFC 8834: https://www.rfc-editor.org/rfc/rfc8834
19. RFC 8827: https://www.rfc-editor.org/rfc/rfc8827
20. RFC 7874: https://www.rfc-editor.org/rfc/rfc7874
21. RFC 7742: https://www.rfc-editor.org/rfc/rfc7742
22. ICE, STUN, TURN, WHIP: https://www.rfc-editor.org/rfc/rfc8445 , rfc8489, rfc8656, rfc9725
23. W3C WebRTC, 13 March 2025: https://www.w3.org/TR/webrtc/
24. W3C WebRTC stats, 10 December 2026: https://www.w3.org/TR/webrtc-stats/
25. ITU-T G.114 (05/2003), summary: https://www.itu.int/dms_pubrec/itu-t/rec/g/T-REC-G.114-200305-I!!SUM-HTM-E.htm
26. ETSI TS 102 034: https://www.etsi.org/deliver/etsi_ts/102000_102099/102034/01.05.01_60/ts_102034v010501p.pdf
27. ITU-R BT.1306-9 (12/2026): https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1306-9-202612-I!!PDF-E.pdf
28. ITU-R BT.1877-4 (06/2026): https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1877-4-202606-I!!PDF-E.pdf
29. RFC 7667: https://www.rfc-editor.org/rfc/rfc7667
30. ATSC A/331 page (approved 14 April 2026): https://www.atsc.org/atsc-documents/3312017-signaling-delivery-synchronization-error-protection/
31. RFC 4259: https://www.rfc-editor.org/rfc/rfc4259
32. MoQ draft 23: https://datatracker.ietf.org/doc/draft-ietf-moq-transport/
33. ETSI TR 101 290: https://www.etsi.org/deliver/etsi_tr/101200_101299/101290/01.04.01_60/tr_101290v010401p.pdf
34. ETSI TS 101 154: https://www.etsi.org/deliver/etsi_ts/101100_101199/101154/02.09.01_60/ts_101154v020901p.pdf
35. RFC 9605: https://www.rfc-editor.org/rfc/rfc9605
36. DASH-IF/DVB, Low-Latency report (2017): https://dashif.org/docs/Report%20on%20Low%20Latency%20DASH.pdf
