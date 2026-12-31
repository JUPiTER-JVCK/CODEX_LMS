from more import *

blocks = [
    P('HTTP/1.1 is a polite conversation: one question, one answer, next question. A page of today asks a hundred. This chapter follows the three attempts to make that fast. Each solves the main problem of its predecessor and thereby uncovers the next one. At the end stands a protocol that no longer uses TCP at all. On the way you meet two relatives that solve a different problem: WebSocket, for talking in both directions, and gRPC, for programs that talk to programs.'),
    H2('HTTP/1.1 and head-of-line blocking: the queue at the counter', 'http1'),
    P('On one HTTP/1.1 connection, the second answer cannot start before the first has ended. If the first is a large picture, a tiny style sheet waits behind it. That is **head-of-line blocking**, and everybody who has stood behind a person with a full trolley knows it. Browsers helped themselves by opening six connections per site, and web developers by packing many files into one. Both were crutches.'),
    H2('HTTP/2: cut everything into slices', 'http2'),
    P('**HTTP/2** (2015) keeps the questions and answers as you know them from [HTTP and TLS](#http), and changes the packaging. Every message is cut into **frames**, each frame carries the number of its **stream**, and frames of different streams can be mixed on one connection.'),
    LAB('http2', 'Load the same page with both. Follow the small files, not the large one: they are the winners.'),
    P('A frame has a header of nine bytes. You can read it with what you know.'),
    ASCII('''
    ┌─────────────────────────────┬───────────┬───────────┬─┬─────────────────────────────┐
    │  length of the content      │  type     │  flags    │0│  stream number              │   content …
    │  3 bytes                    │  1 byte   │  1 byte   │ │  31 bits                    │
    └─────────────────────────────┴───────────┴───────────┴─┴─────────────────────────────┘
    type   0 DATA   1 HEADERS   3 RST_STREAM   4 SETTINGS   6 PING   7 GOAWAY   8 WINDOW_UPDATE
    '''),
    P('Stream number zero stands for the whole connection. In frames of type DATA and HEADERS the flag 1 means “this was the last one of this stream”.'),
    RUN('''
    TYPES = {0: "DATA", 1: "HEADERS", 3: "RST_STREAM", 4: "SETTINGS", 6: "PING", 7: "GOAWAY", 8: "WINDOW_UPDATE"}

    def frames(data):
        at = 0
        while at + 9 <= len(data):
            length = int.from_bytes(data[at:at + 3], "big")
            kind, flags = data[at + 3], data[at + 4]
            stream = int.from_bytes(data[at + 5:at + 9], "big") & 0x7FFFFFFF
            yield stream, TYPES.get(kind, kind), flags, data[at + 9:at + 9 + length]
            at += 9 + length

    wire = bytes.fromhex(
        "000000 04 00 00000000"                                      # settings, empty, for the whole connection
        "000005 00 00 00000003  626f64797b"
        "000006 00 01 00000001  48656c6c6f21"
        "000001 00 01 00000003  7d")
    for stream, kind, flags, content in frames(wire):
        print(f"stream {stream}  {kind:9} flags {flags}  {content}")
    '''),
    P('Stream 1 delivers a greeting, and stream 3 delivers a style sheet in two pieces around it. The receiver sorts by number and has both files.'),
    H3('Credit on two levels'),
    P('Now that streams share a connection, one greedy download could use it alone. So each stream has a credit of bytes, and the connection has one for all together. Sending needs both.'),
    LAB('h2flow', 'Use up the credit of the connection with one stream. Another stream still has credit of its own and may not send.'),
    P('Servers and proxies that forget to refill the shared credit produce the strangest failures: everything works, and after exactly 65,535 bytes it stops.'),
    H2('What HTTP/2 could not fix', 'hol'),
    P('All streams sit on **one** TCP connection, and TCP guarantees order ([Retransmission and SACK](#tcp/loss) showed how it keeps that order). If one packet is lost, TCP holds back everything behind it, although it belongs to other streams that are complete. The queue at the counter is gone. The queue at the entrance has remained. On a poor mobile connection HTTP/2 can be slower than the six old connections.'),
    P('TCP cannot be repaired for that. It lives in the kernels of billions of devices, and countless boxes in between check its header and drop what they do not know. So the new protocol was built on UDP, which everybody lets through and nobody understands, and almost everything in it was encrypted, so that no box in between can ever get used to it again.'),
    H2('QUIC', 'quic'),
    P('**QUIC** contains what TCP does (numbering, repeating, limiting) and what TLS does, in one protocol. The streams are part of it. A loss stops only the stream it hits.'),
    LAB('quic', 'Compare the time to the first byte. Then lose a packet and see what stops in each of the two.'),
    TABLE(['', 'TCP + TLS 1.3 + HTTP/2', 'QUIC + HTTP/3'], [
        ['Round trips before the first request', '2', '1, or 0 on a return visit'],
        ['A lost packet stops', 'all streams', 'one stream'],
        ['Visible on the way', 'ports, numbers, flags', 'ports and a connection ID'],
        ['Runs in', 'the kernel', 'the program, updated with it'],
        ['Changing from Wi-Fi to mobile', 'ends the connection', 'does not interrupt it'],
    ]),
    P('The last row deserves a look of its own. TCP recognises a connection by four numbers, two addresses and two ports. If one of them changes, it is a stranger. QUIC gives connections a name.'),
    LAB('quicmig', 'Start a download and walk out of the house.'),
    H3('Nothing to wait for'),
    P('Whoever has been here before can send the first request together with the first packet. This saves a whole round trip. It has one catch: a listener can send a copy of that packet again, and the server cannot tell.'),
    LAB('zerortt', 'Replay a GET, then a POST that pays. Which requests may a server accept in early data?'),
    P('This is why the [idempotency](#http/methods) of a request matters even here. Good servers accept only harmless requests early and answer all others with `425 Too Early`.'),
    H3('The headers get small'),
    LAB('http3', 'Send the same headers twice and count the bytes. The second time only a few numbers remain.'),
    P('That shrinking is **QPACK**, the header compression of HTTP/3: after the first request, a repeated header can be sent as a short number that both sides already know.'),
    P('How does a browser learn that a server speaks HTTP/3? It asks by TCP first, and the server mentions it in a header: `alt-svc: h3=":443"`. Or it is in the DNS already, in an `HTTPS` record. If UDP is blocked somewhere, the browser quietly returns to HTTP/2.'),
    H2('WebSocket and server-sent events: when the server has something to say', 'websocket'),
    P('In HTTP the client always begins. For a chat, a game or live prices, the server would like to. A **WebSocket** starts as an ordinary request and then changes its nature: from then on both sides may send at any time.'),
    LAB('websocket', 'Let the lab compute the answer to the challenge. Then build a frame and find the mask.'),
    EX('webp-ex-accept', 'Shake hands', 'py',
       'The client sends a random `Sec-WebSocket-Key`. The server appends the fixed text `258EAFA5-E914-47DA-95CA-C5AB0DC85B11`, computes the SHA-1, and returns it in Base64. Write `accept(key)`. Then write `unmask(mask, data)`: every byte of a client’s frame is XORed with the four bytes of the mask in turn.',
       '''
       import base64, hashlib

       def accept(key):
           text = key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
           return base64.b64encode(hashlib.sha1(text.encode()).digest()).decode()

       def unmask(mask, data):
           return bytes(b ^ mask[i % 4] for i, b in enumerate(data))
       ''',
       hints=['Use the raw 20 bytes of the hash, not the hexadecimal text.', '`i % 4` selects the byte of the mask.'],
       starter='import base64, hashlib\n\ndef accept(key):\n    return key\n\ndef unmask(mask, data):\n    return data',
       check='assert accept("dGhlIHNhbXBsZSBub25jZQ==") == "s3pPLMBiTxaQ9kYGzzhZRbK+xOo="\nassert unmask(bytes.fromhex("37fa213d"), bytes.fromhex("7f9f4d5158")) == b"Hello"\nassert unmask(b"\\0\\0\\0\\0", b"abc") == b"abc"',
       why='The answer proves that the server knows the protocol and did not merely repeat what it received. The mask is no encryption. It prevents a hostile page from sending bytes that an old proxy in between would take for an HTTP request. The protection of the bytes themselves comes from `wss://`, that is, TLS.'),
    P('Neither is encryption. The first only proves that the server understood what it was asked. The mask prevents a page from forcing bytes of its choice onto the wire, which once confused old proxies. The protection comes from `wss://`, that is, TLS.'),
    P('If only the server talks, there is something simpler: **server-sent events**. That is one HTTP answer that never ends, with a line per message. The browser reconnects by itself. Language models send their answers this way, see [AI APIs](#ai-apis).'),
    RUN('''
    def events(stream):
        """Read server-sent events: lines, and an empty line ends each event."""
        event = {}
        for line in stream.splitlines():
            if not line:
                if event:
                    yield event
                event = {}
            elif not line.startswith(":"):                    # a colon at the start is a comment that keeps the line open
                name, _, value = line.partition(":")
                value = value.removeprefix(" ")
                event[name] = event[name] + "\\n" + value if name in event else value

    answer = "id: 7\\nevent: price\\ndata: 18.40\\n\\n: still here\\n\\nid: 8\\ndata: two\\ndata: lines\\n\\n"
    for e in events(answer):
        print(e)
    '''),
    H2('Programs among themselves: gRPC', 'grpc'),
    P('JSON over HTTP is readable and generous with space. When services call each other thousands of times a second, many teams use **gRPC**. The interface is described in a file, code for both sides is generated from it, the data travel as Protocol Buffers, and HTTP/2 carries them.'),
    LAB('grpc', 'Fill in a request and see it become a few bytes. Look for the status: it comes at the very end, after the data.'),
    H3('Reading Protocol Buffers without the description'),
    P('A message is a list of fields. Each starts with one number that contains two: the lowest three bits say how the value is stored, the rest is the number of the field. Names are not transmitted. They are in the interface file, which both sides have. You can take a message apart even without it. The numbers themselves are **varints**, the variable-length integers of [Codes](#codes/framing).'),
    RUN('''
    def varint(data, at):
        value = shift = 0
        while True:
            byte = data[at]
            value |= (byte & 0x7F) << shift                          # seven bits per byte, the lowest first
            at, shift = at + 1, shift + 7
            if byte < 0x80:                                          # the top bit says: more follows
                return value, at

    def fields(data):
        at = 0
        while at < len(data):
            tag, at = varint(data, at)
            number, kind = tag >> 3, tag & 7
            if kind == 0:                                            # a whole number
                value, at = varint(data, at)
            elif kind == 2:                                          # text, bytes or another message
                size, at = varint(data, at)
                value, at = data[at:at + size], at + size
            else:
                raise ValueError(f"kind {kind} is not handled here")
            yield number, value

    message = bytes.fromhex("0a066170706c6573 10ac02 1a06 0a0464616e61".replace(" ", ""))
    for number, value in fields(message):
        print("field", number, "=", value)
    print("inside field 3:", dict(fields(b"\\x0a\\x04dana")))
    '''),
    P('The same message in JSON would be about three times as long. The price: without the interface file nobody knows what field 2 means.'),
    POSTER('protobuf', 'A small message taken apart: tag, length, value, and a message inside a message.'),
    P('Errors in gRPC arrive with HTTP status 200, and the real result is in the **trailer** `grpc-status`, a header that comes after the body. Monitoring that looks only at HTTP status codes sees no errors at all.'),
    H2('Which one do I take?', 'choose'),
    TABLE(['You need', 'Take'], [
        ['pages, files, ordinary APIs', 'HTTP, and leave the version to the server and the client'],
        ['news from the server to the page', 'server-sent events'],
        ['both directions, many small messages', 'WebSocket'],
        ['services among themselves, a strict interface', 'gRPC'],
        ['sound and pictures with the least delay', '[WebRTC](#streaming/webrtc), a set of browser protocols for live sound and pictures, sent directly between devices where the network allows'],
    ]),
    H2('Practice', 'practice'),
    EX('webp-ex-varint', 'Read a varint', 'py',
       'Protocol Buffers stores integers as **varints**: seven data bits per byte, with the top bit set while more bytes follow. Write `read_varint(data, at=0)` that returns `(value, next_position)`.',
       '''
       def read_varint(data, at=0):
           value = shift = 0
           while True:
               byte = data[at]
               value |= (byte & 0x7F) << shift
               at += 1
               shift += 7
               if byte < 0x80:
                   return value, at
       ''',
       hints=['Use the chapter rule: seven data bits per byte, with the top bit marking whether another byte follows.', 'The protobuf parser earlier in this chapter reads field tags the same way.'],
       starter='def read_varint(data, at=0):\n    return data[at], at + 1',
       check='''
       assert read_varint(bytes([0x00])) == (0, 1)
       assert read_varint(bytes([0xac, 0x02])) == (300, 2)
       data = bytes([0x8a, 0x02])
       v, n = read_varint(data, 0)
       assert (v, n) == (266, 2)
       ''',
       why='Every protobuf field tag and length starts as a varint. Reading them is the first step towards understanding a message without the interface file.'),
    EX('webp-ex-frame-header', 'Nine bytes of HTTP/2', 'py',
       'An HTTP/2 frame header is nine bytes: three-byte length (big-endian), one-byte type, one-byte flags, four-byte stream id (the top bit is reserved and cleared). Write `frame_header(data)` returning `(length, kind, flags, stream)` for the header at the start of `data`.',
       '''
       def frame_header(data):
           length = int.from_bytes(data[0:3], "big")
           kind, flags = data[3], data[4]
           stream = int.from_bytes(data[5:9], "big") & 0x7FFFFFFF
           return length, kind, flags, stream
       ''',
       hints=['Follow the frame diagram in the HTTP/2 section: length, type, flags, then the 31-bit stream number.', 'The diagram shows one reserved bit before the stream number; use only the 31 bits that identify the stream.'],
       starter='def frame_header(data):\n    return len(data), data[0], 0, 0',
       check='''
       hdr = bytes.fromhex("000005000000000003")
       assert frame_header(hdr) == (5, 0, 0, 3)
       hdr = bytes.fromhex("000006000100000001")
       assert frame_header(hdr) == (6, 0, 1, 1)
       hdr = bytes.fromhex("000006010000000001")
       assert frame_header(hdr) == (6, 1, 0, 1)
       hdr = bytes.fromhex("000005000080000003")
       assert frame_header(hdr) == (5, 0, 0, 3)
       ''',
       why='Once you can read the header, you know which stream a slice belongs to and how many bytes of payload follow. That is the same layout the chapter’s parser uses on the wire.'),
    EX('webp-ex-sse-parse', 'Lines in server-sent events', 'py',
       'Server-sent events use lines of `name: value`, and a blank line ends one event. Lines starting with `:` are comments. Write `events(stream)` that yields a dict per event (combine repeated names with newlines, like the chapter example).',
       '''
       def events(stream):
           event = {}
           for line in stream.splitlines():
               if not line:
                   if event:
                       yield event
                   event = {}
               elif not line.startswith(":"):
                   name, _, value = line.partition(":")
                   value = value.removeprefix(" ")
                   event[name] = event[name] + "\\n" + value if name in event else value
       ''',
       hints=['Use the `events` parser in the runnable example a few sections above as your model.', 'Treat comment lines and duplicate field names the way that example does.'],
       starter='def events(stream):\n    yield {}',
       check='''
       text = "id: 7\\nevent: price\\ndata: 18.40\\n\\n: still here\\n\\nid: 8\\ndata: two\\ndata: lines\\n\\n"
       out = list(events(text))
       assert out[0] == {"id": "7", "event": "price", "data": "18.40"}
       assert out[1] == {"id": "8", "data": "two\\nlines"}
       ''',
       why='Many live pages, including streamed model answers, use this format. Parsing it is choosing HTTP for a one-way feed instead of opening a WebSocket.'),
    EX('webp-ex-h2-tcp-hol', 'One TCP, many streams', 'py',
       'A page opens streams `document`, `style` and `photo` on one connection. A packet of `style` is lost, and later bytes of all three streams are already waiting. Write `streams_waiting(protocol, lost)` that returns the **sorted** tuple of streams that cannot deliver those later bytes until the lost packet arrives. Use `"http2"` and `"http3"`. Print both answers.',
       '''
       def streams_waiting(protocol, lost):
           if protocol == "http2":
               return ("document", "photo", "style")
           return (lost,)

       print(streams_waiting("http2", "style"))
       print(streams_waiting("http3", "style"))
       ''',
       hints=['Ask whether the three streams share one ordered byte stream, or keep their own order.', 'The section on what HTTP/2 could not fix compares that with QUIC and HTTP/3.'],
       starter='def streams_waiting(protocol, lost):\n    return ()',
       check='''
       assert streams_waiting("http2", "style") == ("document", "photo", "style")
       assert streams_waiting("http3", "style") == ("style",)
       assert streams_waiting("http3", "photo") == ("photo",)
       assert out.splitlines() == ["('document', 'photo', 'style')", "('style',)"], repr(out)
       ''',
       why='HTTP/2 removed head-of-line blocking between requests on the wire, but TCP retransmission can still stall every stream until one missing packet arrives.'),
    CHECK('webp-check', 'Check your understanding',
          Q('Why can one lost packet stop all HTTP/2 streams?', [('They share a TCP connection, and TCP delivers everything in order', True), ('HTTP/2 allows only one stream at a time', False)], 'TCP does not know that the streams are independent.'),
          Q('Why was QUIC built on UDP and not as a new protocol next to TCP?', [('Boxes on the way let UDP through and drop unknown protocols', True), ('UDP is more reliable', False)], 'UDP itself does almost nothing. That is the attraction.'),
          Q('Which request may be sent as early data without risk?', [('GET /news', True), ('POST /transfer', False)], 'A copy of a read request changes nothing.'),
          Q('A gRPC call fails. Which HTTP status do you usually see?', [('200', True), ('500', False)], 'The result is in the trailer.')),
    H2('See it for real: which version do I get?', 'real'),
    SH('''
    for v in --http1.1 --http2 --http3; do
        curl -so /dev/null $v -w '%{http_version}  first byte after %{time_starttransfer}s\\n' https://www.cloudflare.com
    done
    dig +short TYPE65 cloudflare.com                     # HTTPS record; this dig prints raw data
    '''),
    P('The `curl` that comes with macOS may not know `--http3`. The one from Homebrew does. The `dig` that ships with macOS is 9.10.6. `dig +short HTTPS cloudflare.com` looks up a host named HTTPS and prints addresses, because that `dig` does not know the type HTTPS. `TYPE65` asks for the same record. On this version `dig +short TYPE65` prints the record as raw data, not as `alpn="h3,h2"`. In the browser’s Network pane, right-click the column heads and switch on **Protocol**. In Wireshark, QUIC appears with its own name, and [with the session keys](#wireshark) you can read inside.'),
    P('The standards are short enough to read in parts: [RFC 9113](https://www.rfc-editor.org/rfc/rfc9113) for HTTP/2, [RFC 9000](https://www.rfc-editor.org/rfc/rfc9000) for QUIC. The free book [HTTP/3 explained](https://http3-explained.haxx.se/) is by the author of curl.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Next: [Streaming and Live Video](#streaming) puts these protocols to work on sound and pictures.'),
]

CHAPTER = chapter('webproto', 'HTTP/2, QUIC and HTTP/3',
                  'Why the web left TCP, step by step, with WebSocket and gRPC along the way.', 'http', 125,
                  ['Explain head-of-line blocking on both levels', 'Read HTTP/2 frames', 'Say what QUIC changes and what early data risks', 'Choose between HTTP, events, WebSocket and gRPC'],
                  blocks, [('head-of-line blocking', 'waiting because something in front of you is not finished'),
                           ('stream (web protocols)', 'one of several independent conversations on a connection'),
                           ('frame (web protocols)', 'a piece of a message with its length, type and stream number'),
                           ('QUIC', 'an encrypted transport protocol over UDP with independent streams'),
                           ('0-RTT', 'sending data with the very first packet on a return visit (a resumed TLS 1.3 connection); it can be replayed'),
                           ('WebSocket', 'a connection that starts as HTTP and then lets both sides send at any time'),
                           ('server-sent events', 'an endless HTTP answer that carries one message after another'),
                           ('gRPC', 'remote calls with a generated interface, Protocol Buffers and HTTP/2')],
                  part='net', file='16b-webproto.gm',
                  needs=['tcp', 'http', 'codes'],
                  summary=[
                      'HTTP/1.1 sends one request after another on a connection. A slow answer holds up everything behind it.',
                      'HTTP/2 puts many streams on one TCP connection. TCP still delivers bytes in order, so one lost packet can stall every stream.',
                      'QUIC runs on UDP and keeps streams independent. HTTP/3 uses QUIC, and TLS 1.3 is part of its handshake.',
                      'A WebSocket starts as HTTP and then lets both sides send. Server-sent events are one long HTTP answer from the server.',
                      'gRPC calls a generated method. The HTTP status is often 200, and the real result is in a trailer after the body.',
                  ])
