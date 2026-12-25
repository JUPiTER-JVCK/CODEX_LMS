from buildkit import *

blocks = [
    P('“Dinner is ready” – sent to every device in the house, without a company on another continent knowing about it. In this project you write a chat, and you write it **completely**: not only the page and the server, but also the protocol in between, bit by bit. Libraries can do that better. But whoever has once built a WebSocket server by hand has no more fear of protocols, and knows what the libraries have to deal with.'),
    TERM('''
    $ python3 server.py --listen 0.0.0.0
    chat on http://0.0.0.0:8060/

      You are Dana                                     Here: Ari, Dana
      Dana came in 06:47
      Dana  Shall we eat at seven? 06:47
      Ari   Half past, I am still at the station 🚉 06:48
    '''),
    TABLE(['You need', 'Details'], [
        ['Time', 'two evenings'],
        ['Chapters', '[HTTP/2, QUIC and HTTP/3](#webproto/websocket), [Python for Networking](#py-net), [The DOM](#dom)'],
        ['Tools', 'Python, a browser; nothing to install'],
        ['You practise', 'a protocol from the standard, asyncio with many people, slow and vanished clients, tests that break rules'],
    ]),
    KIT('chat', 'Two hundred lines of server, sixty of JavaScript, and a test client that breaks the rules on purpose.', 'Chat'),
    H2('From HTTP to conversation', 'handshake'),
    P('It begins as an ordinary web request. The browser asks whether the server would like to change over, and sends a random key. The server appends a fixed sentence, computes the SHA-1 and sends it back. With that it proves that it understood the question and has not just repeated something. From then on both may speak at any time.'),
    SRC('chat', 'server.py', 'def accept_key', '    return base64'),
    P('One check is missing in many examples. Browsers do **not** apply the same-origin rule to WebSockets. Any page that you visit could open a connection to `ws://127.0.0.1:8060` and read along in your name. The browser does say honestly from which page the wish comes, in the header `Origin`. It is up to the server to look.'),
    SRC('chat', 'server.py', '        if not key or headers', '            return', 'server.py (part): who is asking?'),
    H2('A frame, bit by bit', 'frames'),
    ASCII('''
      byte 0                byte 1                 then
     ┌─┬─────┬─────────┐   ┌─┬───────────────┐   ┌──────────────┬───────────┬──────────────
     │L│ 000 │  kind   │   │M│    length     │   │ more length  │   mask    │  content …
     │1│  3  │    4    │   │1│       7       │   │ 0, 2 or 8 B  │  4 bytes  │
     └─┴─────┴─────────┘   └─┴───────────────┘   └──────────────┴───────────┴──────────────
      L: last piece of this message               126: the next 2 bytes say how long
      kind: 1 text, 2 binary, 8 close,            127: the next 8 bytes
            9 ping, 10 pong, 0 continued
    '''),
    SRC('chat', 'server.py', 'class Frames', '                return kind, whole', 'server.py (part)'),
    UL('**A message may come in pieces**, even in the middle of a letter. `ü` consists of two bytes, and between them there may be a whole frame boundary. So decode only when everything is there.',
       '**A ping may stand in between.** The other side asks whether you are still there and will not wait until your long text is finished.',
       '**The length is a claim.** Eight bytes can announce sixteen million terabytes. Whoever reserves memory first and thinks later is out of order for everybody. So compare first, then read.'),
    EX('prchat-ex-frame', 'Pack and unpack', 'py',
       'Write `frame(kind, data)`: the frame of a server, complete in one piece and without a mask. The first byte is `0x80 | kind`. Up to 125 bytes the length stands in the second byte, up to 65,535 there is 126 followed by two bytes, above that 127 followed by eight bytes (big-endian). Then write `unpack(raw)` for a masked frame of a client, which returns `(kind, data, rest)`. Raise `ValueError` if the mask bit is missing. You may assume that the frame is complete.',
       '''
       import struct

       def frame(kind, data):
           n = len(data)
           if n < 126:
               size = bytes([n])
           elif n < 65536:
               size = bytes([126]) + struct.pack(">H", n)
           else:
               size = bytes([127]) + struct.pack(">Q", n)
           return bytes([0x80 | kind]) + size + data

       def unpack(raw):
           kind, n, at = raw[0] & 15, raw[1] & 127, 2
           if not raw[1] & 128:
               raise ValueError("a client must mask")
           if n == 126:
               n, at = struct.unpack(">H", raw[2:4])[0], 4
           elif n == 127:
               n, at = struct.unpack(">Q", raw[2:10])[0], 10
           mask, at = raw[at:at + 4], at + 4
           return kind, bytes(b ^ mask[i % 4] for i, b in enumerate(raw[at:at + n])), raw[at + n:]
       ''',
       hints=['`struct.pack(">H", n)` gives two bytes, `">Q"` eight.', 'The mask comes after the length and before the content.'],
       starter='import struct\n\ndef frame(kind, data):\n    return bytes([0x80 | kind, len(data)]) + data\n\ndef unpack(raw):\n    n = raw[1] & 127\n    return raw[0] & 15, raw[2:2 + n], raw[2 + n:]',
       check='''
       assert frame(1, b"Hello") == bytes.fromhex("810548656c6c6f")
       assert frame(9, b"") == bytes.fromhex("8900")
       assert frame(2, bytes(256))[:4] == bytes.fromhex("827e0100") and frame(2, bytes(65536))[:10] == bytes.fromhex("827f0000000000010000")
       assert unpack(bytes.fromhex("818537fa213d7f9f4d5158") + b"next") == (1, b"Hello", b"next")
       big = bytes(range(256)) * 2
       m = b"\\1\\2\\3\\4"
       assert unpack(b"\\x82\\xfe" + (512).to_bytes(2, "big") + m + bytes(b ^ m[i % 4] for i, b in enumerate(big))) == (2, big, b"")
       try:
           unpack(b"\\x81\\x02hi")
       except ValueError:
           pass
       else:
           raise AssertionError("unmasked frames of a client must be refused")
       ''',
       why='Small messages cost two bytes, large ones up to ten, and nobody has to agree on a maximum. A client that does not mask is refused, as the standard demands, because it is either broken or wants to test you.'),
    H2('Backpressure: many people in one room', 'room'),
    P('Somebody writes, and the server passes it on to everybody. The obvious way is a loop that sends to one after the other. And then somebody drives through a tunnel. Sending to them blocks, and nobody in the whole house gets another message.'),
    P('So everybody gets a **mailbox**. Whoever speaks puts a note into each and goes on at once. For each person one small task empties the box and waits for **their** network. If a box is overfull, its owner is shown out. That sounds harsh, but they connect again by themselves, and the others notice nothing.'),
    SRC('chat', 'server.py', '    def tell', '        return event', 'server.py (part): notes for everybody'),
    P('And the vanished? A cable that has been pulled out does not say goodbye. TCP would notice only after hours. So the server asks every thirty seconds, and after two silences it assumes that nobody is there any more.'),
    H2('The page', 'page'),
    P('Two details distinguish a page that you like to use from one that merely works. It reconnects by itself, with pauses that become longer and a little randomness, as described in [Reliability](#reliability/overload). And it does not scroll you to the end if you are reading further up.'),
    SRC('chat', 'chat.js', 'function connect()', '    wait = Math.min', 'chat.js (part)'),
    P('What people write is inserted as text and never as HTML. In the test, Dana sends `<img src=x onerror=alert(1)>`, and Ari sees exactly these characters.'),
    H2('A client that breaks the rules', 'tests'),
    P('A browser keeps to the standard. If you test only with a browser, you never learn what happens otherwise. The test client is written by hand and can do everything a browser does not do.'),
    SRC('chat', 'test_server.py', '        cases = {', 'reserved bit', 'test_server.py (part)'),
    P('In the first version of this server a ping in the middle of a divided text made it forget the first half. No browser would ever have shown that. The test with the divided `ü` did, at the first attempt. That is why the pieces are now kept in the object `Frames` and not in a local variable.'),
    P('Each case must end with the right number, and the server must go on living. In addition, the finished server was tried with a real browser and with the well-known library `websockets`. Your own client and your own server can make the same mistake and understand each other perfectly.'),
    H2('Build it', 'build'),
    PROJECT('prchat-project', 'A chat, down to the last bit', 'advanced', 210, ['WebSocket', 'asyncio', 'protocols', 'JavaScript'],
            H3('Say hello'), P('Answer the handshake. Check with the values from the standard: `dGhlIHNhbXBsZSBub25jZQ==` becomes `s3pPLMBiTxaQ9kYGzzhZRbK+xOo=`.'),
            H3('An echo'), P('Read a frame, send it back. Try it in the console of the browser: `w = new WebSocket("ws://127.0.0.1:8060/chat")`.'),
            H3('A room'), P('Several people, first with the simple loop. Then add a client that reads nothing, and watch everything stop.'),
            H3('Mailboxes'), P('Give each person a box and a task. Repeat the experiment.'),
            H3('The page'), P('Name, list, input. Stop the server while you are typing. Is the text still there afterwards?'),
            H3('Break it'), P('Write the client for the tests. Try at least five offences.'),
            H3('In the house'), P('Start it with `--listen 0.0.0.0` and open the page on your phone: `http://ADDRESS-OF-YOUR-MAC:8060/`. Let somebody walk out of range of the Wi-Fi and come back.')),
    CALLOUT('warn', 'For the house, not for the world', 'There are no passwords, and everything travels unencrypted. For use outside, put a server such as Caddy in front of it, which adds TLS, and let it ask for a login.'),
    H2('Make it yours', 'yours'),
    UL('**“Ari is typing …”**: a new kind of event that is not stored.',
       '**Rooms**: `/chat/kitchen`, `/chat/garden`.',
       '**Two players**: use the same connection to let the ships from [B02](#pr-game) meet. Which side decides whether a shot has hit?',
       '**A machine takes part**: let the alarms from [B09](#pr-watch) speak in the chat.',
       '**Secret from the server**: agree on a key between the browsers with the Web Crypto API, so that the server passes on only sealed letters.'),
    H2('Practice', 'practice'),
    CHECK('prchat-check', 'Check your understanding',
          Q('Why must the server check the header `Origin`?', [('Otherwise any page you visit could join in from your browser', True), ('Otherwise the connection would not be encrypted', False)], 'WebSockets are not subject to the same-origin rule.'),
          Q('What happens to a text that is cut in the middle of the letter ü?', [('It is put together first and decoded afterwards', True), ('The letter is lost', False)], 'That is why `message` returns bytes.'),
          Q('One person has a very slow network. What do the others notice?', [('Nothing, because each has a mailbox and a task of their own', True), ('Everything becomes slower', False)], 'With the simple loop it would be different.'),
          Q('Both your client and your server pass your tests. What is still missing?', [('A test with somebody else’s client', True), ('Nothing', False)], 'You could have misread the standard in the same way twice.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The standard, [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455), is short and has a chapter on every question that came up here. The project [Autobahn](https://github.com/crossbario/autobahn-testsuite) tests servers with more than five hundred cases. Last project: [Ship It](#pr-ship).'),
]

CHAPTER = chapter('pr-chat', 'B13: Chat from Scratch',
                  'A chat for your home, with a WebSocket server written by hand and tested by a client that breaks the rules.', 'pr-poster', 210,
                  ['Implement a protocol from its standard', 'Serve many people without letting one hold up the others', 'Notice connections that have silently died', 'Test with a client that misbehaves'],
                  blocks, [('masking', 'changing the bytes of a client’s frame with a random key so that they cannot be chosen'),
                           ('control frame', 'a short frame for closing, ping or pong'),
                           ('backpressure', 'the slowness of a receiver reaching the sender'),
                           ('heartbeat', 'regular signs of life with which vanished connections are noticed')],
                  level='advanced', part='proj', file='43p-1-13-chat.gm', section=SECTION,
                  needs=['webproto', 'py-net', 'dom'],
                  summary=[
                      'A WebSocket begins as an ordinary web request. The server proves that it understood the handshake, and from then on both may speak at any time.',
                      'The server checks the header Origin, because browsers do not apply the same-origin rule to WebSockets.',
                      'A message may come in pieces, a ping may stand in between, and the length is a claim that is compared before memory is reserved.',
                      'Each person gets a mailbox and a task of their own, so one slow reader cannot hold up the others. A heartbeat notices a connection that has silently died.',
                      'A test client that breaks the rules finds mistakes that a browser never shows. A test with somebody else’s client is still needed.',
                  ])
