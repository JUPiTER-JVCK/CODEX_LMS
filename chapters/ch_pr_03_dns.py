from buildkit import *

blocks = [
    P('Your television looks up forty names before breakfast, and you have asked for none of them. Every device in your home asks one server “where is …?” before it does anything. If **you** run that server, you can answer some questions with “nowhere”, give names to your own devices, and encrypt the rest so that your provider no longer reads along. Products such as Pi-hole and AdGuard Home do this. You build your own in two hundred lines of Python, and afterwards you know what they do.'),
    TERM('''
    $ python3 dnsd.py --block hosts --hosts hosts.txt
    answering on 127.0.0.1:5300, 91,974 names blocked, figures on http://127.0.0.1:8053/
    $ dig @127.0.0.1 -p 5300 example.com +noall +answer +stats
    example.com.		166	IN	A	104.20.23.154
    example.com.		166	IN	A	172.66.147.243
    ;; Query time: 72 msec
    $ dig @127.0.0.1 -p 5300 x.ads.example +short
    0.0.0.0
    '''),
    TABLE(['You need', 'Details'], [
        ['Time', 'an evening, plus a week of watching'],
        ['Chapters', '[DNS](#dns), [Python for Networking](#py-net); helpful: [Inside the Operating System](#os-internals/io)'],
        ['Tools', 'Python 3.13, `dig`; nothing to install'],
        ['You practise', 'a binary protocol, asyncio, caching, testing without a network'],
    ]),
    KIT('dns', 'The complete project. It works as it is, on your own computer, without any rights.', 'DNS server'),
    H2('What a question looks like', 'message'),
    P('A DNS message is a small block of bytes. Twelve bytes at the front contain the number of the question, some switches and four counters. Then comes the name, and it is stored in an unusual way: every part has its length in front, and a zero ends it.'),
    RUN('''
    message = bytes.fromhex("1234 0100 0001 0000 0000 0000  03777777 076578616d706c65 03636f6d 00  0001 0001".replace(" ", ""))

    number, flags = message[0:2].hex(), message[2:4].hex()
    print("number", number, " flags", flags, " questions", int.from_bytes(message[4:6], "big"))
    at, parts = 12, []
    while message[at]:                                       # a length, then so many letters
        parts.append(message[at + 1:at + 1 + message[at]].decode())
        at += 1 + message[at]
    print("name", ".".join(parts), " type", int.from_bytes(message[at + 1:at + 3], "big"), "(1 is A, an IPv4 address)")
    '''),
    P('In answers the same name occurs several times. To save space, it is written once, and later there is only a **pointer** to it: two bytes whose first byte is `c0` to `ff`. So `c00c` means “the name at byte 12”. That is convenient and dangerous. A malicious answer can contain a pointer that points at itself, and a careless reader never comes back. Hence the counter in this function.'),
    SRC('dns', 'wire.py', 'def read_name', '            at += 1 + length'),
    H2('Block lists: how to say no', 'no'),
    P('The list contains `shop.example`. Should `ads.shop.example` be blocked too? Yes, because whoever owns a name can invent as many as they like below it. And `notshop.example`? Certainly not. A comparison with `endswith` would get exactly this wrong.'),
    EX('prdns-ex-blocked', 'On the list, or below it', 'py',
       'Write `is_blocked(name, blocked)`, where `blocked` is a set. Check the name itself and everything above it, except for the last part alone. (`com` on a list would be a mistake, not an order.) Upper and lower case and a dot at the end must not matter.',
       '''
       def is_blocked(name, blocked):
           parts = name.lower().rstrip(".").split(".")
           return any(".".join(parts[i:]) in blocked for i in range(len(parts) - 1))
       ''',
       hints=['`a.b.c` has the candidates `a.b.c` and `b.c`.', 'A set answers each question in one step, even with 90,000 names.'],
       starter='def is_blocked(name, blocked):\n    return any(name.endswith(b) for b in blocked)',
       check='B = {"shop.example", "ads.example.net", "com"}\nfor name, want in {"shop.example": True, "a.b.shop.example": True, "notshop.example": False, "example.net": False, "ads.example.net": True, "EU.Ads.Example.NET.": True, "google.com": False, "example": False}.items():\n    assert is_blocked(name, B) is want, name',
       why='A set answers in the same time whether it has ten entries or a hundred thousand, and a name has only a few parents. So at most four or five lookups are enough. Searching the list for endings would take a hundred thousand.'),
    P('What do you answer? There are several possibilities. “This name does not exist” makes some programs ask again at once, a hundred times a minute. The address `0.0.0.0` means “here, on no particular machine”. The connection fails immediately, and the program gives up. Our server does that and lets the answer be remembered for five minutes.'),
    H2('Caching: remember until the TTL runs out', 'cache'),
    P('Every answer carries a **TTL**, the number of seconds for which it may be kept. So we keep it. Two things are easily forgotten. The number of the question belongs to the asker, so it must be replaced. And the TTL has to **count down**. If we kept handing out the full time, an entry could live twice as long as its owner intended.'),
    SRC('dns', 'wire.py', 'def aged', '    return bytes(out)'),
    P('A page opens, and ten devices or tabs ask for the same name in the same instant. Without precautions ten questions go upstream. So the first is noted in `running`, and the others wait for its answer. The trick has a name: request coalescing. [Reliability](#reliability/bulkheads) shows the same pattern: one request works, and the others wait for its result.'),
    SRC('dns', 'dnsd.py', '        if key not in self.running:', '            fresh = await asyncio.shield', 'dnsd.py (part): ask once for everybody'),
    H2('DNS over HTTPS: ask somebody who knows', 'upstream'),
    P('For everything else we need a server that knows. If `--upstream` is an IP address, the question travels as it always has, open and readable for everybody on the way. If it is an address with `https://`, exactly the same bytes become the content of a web request. That is all there is to **DNS over HTTPS**.'),
    SRC('dns', 'dnsd.py', '    def ask_https', '                    return data', 'dnsd.py (part): encrypted or open'),
    P('In the open variant look at the loop: it accepts only an answer with the right number and, thanks to `connect`, only from the right address. Anybody could send us a packet with a false address, and whoever is first wins. That was the [attack by Dan Kaminsky](#hack-dns).'),
    CALLOUT('note', 'Whom do you trust now?', 'Your provider no longer sees your questions. The operator of the upstream server sees all of them instead. Choose one deliberately: Quad9 is a Swiss foundation, Cloudflare and Google are companies with published rules. If you want to depend on nobody, use a server such as Unbound, which asks the root servers itself.'),
    H2('When the answer is too long', 'tcp'),
    P('UDP packets should stay small. If an answer does not fit, the server sends only the head with one bit set: *truncated*. The asker then repeats the question over TCP. Try it with `dig google.com TXT`. Without TCP your server would work for weeks, and then one day a single mail would not go out.'),
    H2('Test without a network', 'tests'),
    P('Networks are slow and moody, and tests must be neither. So the test server inherits everything from the real one and replaces two things: the upstream becomes a function that counts how often it is asked, and the clock becomes a number that we set. A hundred seconds pass in no time.'),
    SRC('dns', 'test_dns.py', 'class Fake', '        return upstream_answer(q)', 'test_dns.py (part): a server that is only pretending'),
    SRC('dns', 'test_dns.py', '    async def test_remembers', '        self.assertEqual(s.asked, 2)', 'test_dns.py (part)'),
    H2('Build it', 'build'),
    PROJECT('prdns-project', 'Your own name server', 'intermediate', 150, ['DNS', 'asyncio', 'caching', 'home network'],
            H3('Read a question'), P('Write `read_name` and `read_question` and test them with the bytes from above. Then listen on UDP port 5300, print the name of every question and send nothing back. Ask with `dig @127.0.0.1 -p 5300 example.com`.'),
            H3('Pass it on'), P('Send the unchanged bytes to your router’s address and return the answer. It works at once. You do not even have to understand the answer.'),
            H3('Say no'), P('Add the list. Fetch a real one, for example the [one by Steven Black](https://github.com/StevenBlack/hosts), and read it. How long does that take for 92,000 names? How long does one question take? (Measured here: 60 ms and one microsecond.)'),
            H3('Remember'), P('Add the memory with a TTL that counts down. Ask twice and compare the times: 72 ms, then below one.'),
            H3('Encrypt'), P('Switch to DNS over HTTPS, and use an upstream URL with an IP address, because a name in the URL is looked up in the open before the HTTPS query. Check with `sudo tcpdump -i any -n port 53` that nothing goes out in the open any more.'),
            H3('Use it'), P('Start it on port 53 with `--listen 0.0.0.0` on a machine that is always on. First enter it in **one** device only, and keep the page with the figures open for a day. Then, if you are satisfied, in the router, for everybody.'),
            H3('Live with it'), P('After a week something will not work: a shop, a game, a login. Find the name in the figures and write an exception list with priority over the block list.')),
    CALLOUT('warn', 'Not for the internet', 'A name server that answers everybody is abused within hours to flood others with answers (*DNS amplification*). Serve only your own network. Do not open port 53 in the router.'),
    H2('Make it yours', 'yours'),
    UL('**Quiet hours**: a second list that applies to certain devices from ten at night. The address of the asker is in `sender`.',
       '**Which device asks what?** Count by address. Put your television in a list of its own and be surprised.',
       '**Keep the connection open**: every question builds a new TLS connection. With one that stays open, a single round trip remains.',
       '**Notice tunnels**: names with more than fifty random letters, hundreds per minute. The method is in [DNS tunnelling](#hack-dns/tunnel).'),
    H2('Practice', 'practice'),
    CHECK('prdns-check', 'Check your understanding',
          Q('Why does the server reduce the TTL of remembered answers?', [('So that others do not keep them longer than intended', True), ('To save memory', False)], 'Otherwise the time would start again at every station.'),
          Q('What does a DNS server for the home not see?', [('Which page of a site you open', True), ('Which sites you open', False)], 'It hears only the name.'),
          Q('A program on your phone still shows advertising. What could be the reason?', [('It comes from the same name as the content, or the program asks a server of its own', True), ('The TTL is too long', False)], 'A list of names can only separate what has different names.'),
          Q('Why is a failed question upstream not remembered?', [('One short fault would otherwise become a long one', True), ('Because it has no TTL', False)], 'There is a test for exactly that.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('The finished products are [Pi-hole](https://pi-hole.net/) and [AdGuard Home](https://adguard.com/en/adguard-home/overview.html). [RFC 1035](https://www.rfc-editor.org/rfc/rfc1035) describes the message in section 4, and [RFC 8484](https://www.rfc-editor.org/rfc/rfc8484) DNS over HTTPS. Next project: [A Search Engine for Your Notes](#pr-search).'),
]

CHAPTER = chapter('pr-dns', 'B03: A DNS Server That Says No',
                  'Block advertising for the whole home, name your own devices and encrypt the rest, in two hundred lines.', 'pr-game', 150,
                  ['Read and write a binary protocol', 'Serve many questions at once with asyncio', 'Build a memory that expires', 'Test a network program without a network'],
                  blocks, [
                           ('upstream (DNS)', 'the server that is asked when one’s own does not know the answer'),
                           ('TTL (DNS)', 'the number of seconds for which an answer may be kept'),
                           ('truncated', 'the mark on an answer that did not fit, so that the asker repeats the question over TCP')],
                  part='proj', file='43p-1-03-dns.gm', section=SECTION,
                  needs=['dns', 'py-net'],
                  summary=[
                      'A DNS message is a small block of bytes. Names are stored with a length in front of each part, and a pointer can stand in for a name that has already been written.',
                      'A block list answers some names with 0.0.0.0. A name below a listed name is blocked too; a name that only ends with the same letters is not.',
                      'Every answer carries a TTL. The server keeps it, counts the TTL down, and asks upstream only once when several askers want the same name.',
                      'DNS over HTTPS puts the same bytes into a web request. An upstream URL with an IP address avoids looking the name up in the open.',
                      'Tests replace the upstream and the clock, so they need no network.',
                  ])
