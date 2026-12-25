from lib import *
from itp import *

# Field Projects P05. Chapter file 43p-4-itp-05-decode.gm. Files: labs/itp/p05-phish (a made-up phishing email and kit).
# Labs: itpkit (a), itplayers, itpurl, itpjwt (src/ws-9-itp-b.js). URL notes are a port of ByteTools/URLAnatomy.swift.
# Facts: docs/itp-facts.md (Bytes panel: Universal Converter never guesses Base58/Ascii85/octal; JWT Decoder HS256/384/512; XOR breaker best 6).

PJ = 'p05-phish'

blocks = [
    P('''[P04](#itp-binary) read a program without running it. This project peels a different kind of hidden content.
    Finance forwards an email: “Is this real? It says our payroll invoice is overdue.” It has a link, an HTML attachment, and the sender’s name is right. Your job is to say, with evidence, whether it is a phish, what it was trying to do, and what the defenders should block. That means reading the message the way a mail server does, the link the way a browser does, and the attachment the way its author hoped nobody would.
    The kit hides its settings under four layers of encoding. Peeling them is the core skill here, and it is mostly pattern recognition: every encoding has a look.'''),
    about('the Bytes panel: Universal Converter, Base64, Base32 / 58 / 85, URL Encoding, URL Anatomy, Punycode (IDN), JWT Decoder, XOR & Ciphers', '#HEX → Structure for a gzip stream'),
    danger('**Never click, fetch or detonate.** Open the email and the attachment as **text** only: not in Mail, not in a browser, not in Quick Look. Do not visit any address in them, even to “just check”: a visit tells the sender the address is live and who you are.',
           'Every indicator in this project is fake (`.test` names, documentation addresses) and is written **defanged** in reports: `hxxps://collect[.]evil[.]test/p`, so nobody can click it by accident. Do the same with real ones.'),

    kit(PJ, 'The email as it arrived (<code>invoice.eml</code>), its attachment saved separately, and a README. Open them in a text editor or with <code>less</code>.'),
    toolbox([
        ['Read headers and parts', 'any text view; #HEX for exact bytes', '`less invoice.eml`, `grep -i ^authentication-results`'],
        ['Decode a layer', 'Bytes → Universal Converter (auto-detects most), or the specific tool', '`base64 -d`, `xxd -r -p`, `python3 -c`'],
        ['Unpack gzip', '#HEX → Structure shows the gzip header; save and open the inner file', '`gunzip -c`'],
        ['Break single-byte XOR', 'Bytes → XOR & Ciphers: scores all 256 keys, shows the best 6', 'a five-line Python loop'],
        ['Read a URL', 'Bytes → URL Anatomy; Punycode (IDN)', '`python3 -c "from urllib.parse import urlsplit"`'],
        ['Read a JWT', 'Bytes → JWT Decoder (verifies HS256/384/512 with a key you give)', '`cut -d. -f2 | base64 -d`'],
    ]),

    H2('Mail headers: read the envelope first', 'headers'),
    P('''The headers your mail server added are the most trustworthy part of the message, because the sender did not write them. SPF, DKIM and DMARC are explained in [DNS Through an Attacker’s Eyes](#hack-dns/mail). Read the headers bottom to top (each server adds its lines on top), and find the receiving server’s verdict:'''),
    SH("grep -iE '^(received|authentication-results|from|reply-to|return-path):' -A1 invoice.eml"),
    UL('**`spf=fail`**: `203.0.113.45` is not allowed to send for the MAIL FROM domain `example-payroll.test` (`smtp.mailfrom`).',
       '**`dkim=none`** and **`dmarc=fail`**: no signature, and the domain in **From** did not authenticate.',
       '**Reply-To** is a different domain from **From**. Replies go to the attacker, whatever the From line says.',
       'The **Subject** is MIME-encoded (`=?UTF-8?B?…?=`): Base64 of UTF-8, normal for any subject with a dash or an accent.'),

    H2('Links and Punycode: read the link right to left', 'url'),
    P('''The link looks like it goes to `accounts.example.com`. It does not. In a URL, everything between `//` and an `@` is a **user name**, and the host is what comes after. Browsers still accept that form, so it remains a favourite trick. Then the host itself is written in **Punycode** (`xn--…`), the ASCII form of a name with non-ASCII letters, and decoded it imitates a payroll name with one Cyrillic letter in it.'''),
    WIDGET('itpurl', project=PJ),
    CALLOUT('gotcha', 'When iTERMiNAL warns, and when it does not',
            'URL Anatomy writes the look-alike note (“A label mixes alphabets…”) only for a host already written as `xn--…` whose decoded label mixes scripts. A host typed in Unicode gets a different note: that it will be sent as Punycode, with the ASCII form. Read both: the first tells you what a host really is, the second what will really be looked up.'),

    H2('Base64, gzip and XOR: peel the attachment', 'layers'),
    P('''The attachment is an HTML page whose script holds one long string and a number. Kits hide their settings like this so a scanner looking for URLs finds none. XOR itself is in [Classical Ciphers](#crypto-classical/xor); scoring all 256 keys is the work here. Each layer has a tell:'''),
    TABLE(['If it looks like…', 'It is probably…', 'Because'], [
        ['letters, digits, `+` `/`, length a multiple of 4, maybe `=` at the end', 'Base64', 'that is the whole alphabet; `-` `_` instead of `+` `/` is Base64URL'],
        ['starts `H4sI`', 'Base64 of gzip', '`1F 8B 08` in Base64 is `H4sI`'],
        ['starts `eyJ`', 'Base64 of JSON (often a JWT)', '`{"` in Base64 is `eyJ`'],
        ['only `0-9a-f`, even length', 'hex', ''],
        ['upper case and `2-7`, `=` padding to 8', 'Base32', ''],
        ['binary, starts `1F 8B`', 'gzip', 'the gzip magic number'],
        ['binary, high entropy, no signature, short', 'XOR or encryption', 'try single-byte XOR first: it is the commonest cheap trick'],
    ], title='Tells'),
    WIDGET('itplayers', project=PJ),
    P('''The order here is Base64, then gzip, then XOR with one byte, then JSON. The XOR step is the interesting one: there are only 256 possible single-byte keys, so you try them all and score each result by how much it looks like English text (spaces and common letters score high, control bytes score very low). The script even contains the key (`var k = 0x5a`), but you did not need it. That is the lesson: **encoding is not encryption**. Anything a program can undo without a secret, so can you.'''),
    CALLOUT('note', 'The Universal Converter guesses, but not everything',
            'It recognises Base64, hex, URL encoding and others on sight, but it never guesses Base58, Ascii85 or octal: those you choose yourself in the Base32 / 58 / 85 tool. Guessing them would be wrong too often, because their alphabets overlap ordinary text.'),

    H2('JSON Web Tokens: the token in the link', 'jwt'),
    P('''The link carries a `session=` value that starts `eyJ`: a **JSON Web Token**. Its first two parts are Base64URL JSON that anyone can read; the third is a signature that only the holder of the key could make. Tokens of this kind stand in [Web APIs](#apis/auth) and in [Authorisation and Sessions](#sec-access/oauth). The kit’s settings contained a `jwt_secret`. Does it sign this token?'''),
    WIDGET('itpjwt', project=PJ),
    P('''It does, which tells you the link and the attachment are one campaign, built by one kit. In a real case the token’s claims (who it targets, when it was made) go into your timeline, and the secret goes to whoever runs the real service it imitates, in case it was stolen from them.'''),
    H2('Practice', 'practice'),

    PROJECT('itp-decode-pr', 'What does this phishing kit hide?', 'intermediate', 90, ['email headers', 'URL parsing', 'IDN', 'encodings', 'XOR', 'JWT', 'indicators'],
            H3('1. Question and scope'),
            P('''“Is this message a phish, what does it do, and what should be blocked?” Scope: the three files, as text. Nothing is opened in a mail client or browser; no address is visited.'''),
            H3('2. Collect'),
            P('''Hash `invoice.eml`. Extract the attachment from it yourself (`python3 -c "import email;m=email.message_from_file(open('invoice.eml'));print([p.get_filename() for p in m.walk()])"`, then `get_payload(decode=True)`) and check that its hash matches the separate `invoice-2026-0412.html`.'''),
            H3('3. Headers'),
            P('''Write the authentication verdicts, the delivering address and the Reply-To. Decode the Subject.'''),
            H3('4. The link'),
            P('''Split the link into its parts. Name the real host, decode its Punycode, and say which letter is not Latin (its code point too: `python3 -c "print(hex(ord('а')))"`).'''),
            H3('5. The attachment'),
            P('''Peel the string layer by layer, writing each step and how you recognised it. Record the decoded settings.'''),
            H3('6. The token'),
            P('''Decode the JWT’s claims, convert its times to dates, and test the secret from the settings against it.'''),
            H3('7. Indicators and report'),
            P('''List every indicator, **defanged**: domains, URLs, addresses, the campaign name, the email addresses targeted. Then the report: the verdict (a phish), how it works in three sentences, what to block, who else to warn (the second address in `targets`), and what you could not check (whether anyone clicked).''')),

    EX('itp-decode-ex1', 'Peel it in Python', 'py',
       'Given the string `d` and the key `k` from the attachment, decode it the way the comment says (Base64, gunzip, XOR each byte with `k`) and print the `collect` value from the JSON.',
       '''
       import base64, gzip, json
       d = "H4sIANwptWkC/1WPS07EMBBEYYGQWHAANghY4FhDQ8afxOqZ6SvkCBFsHBsxEjjE6tPjJIjPrl31uqt803GuFeSes8V2KiPHFPi9wQPxo+SdEQxb4taY+iN/FtphI1Ht9byi9GYKb9GvhiAEOsy6D/51CsMUh0vv+xj6cDxZGWMtuSVuCyCrfhy/pUQbZRNQBaNc0B1a26Kr/7Lx5TkdY4ohJD+MbuFagXoJvb4tzSzxBd6JcnMxnx7grKLS7OeH6+u3NaDYE1TFPu24pCqN2tEVrceSM82McUb5T+v4vLv/AqvtEQE9AQAA"
       k = 0x5a
       raw = gzip.decompress(base64.b64decode(d))
       config = json.loads(bytes(b ^ k for b in raw))
       print(config["collect"])
       ''',
       starter='''
       import base64, gzip, json
       d = "H4sIANwptWkC/1WPS07EMBBEYYGQWHAANghY4FhDQ8afxOqZ6SvkCBFsHBsxEjjE6tPjJIjPrl31uqt803GuFeSes8V2KiPHFPi9wQPxo+SdEQxb4taY+iN/FtphI1Ht9byi9GYKb9GvhiAEOsy6D/51CsMUh0vv+xj6cDxZGWMtuSVuCyCrfhy/pUQbZRNQBaNc0B1a26Kr/7Lx5TkdY4ohJD+MbuFagXoJvb4tzSzxBd6JcnMxnx7grKLS7OeH6+u3NaDYE1TFPu24pCqN2tEVrceSM82McUb5T+v4vLv/AqvtEQE9AQAA"
       k = 0x5a
       config = {}
       print(config.get("collect"))
       ''',
       check='''
       assert config["collect"] == "https://collect.evil.test/p", "Base64-decode, gunzip, then XOR every byte with k"
       assert out.strip() == "https://collect.evil.test/p"
       ''',
       hints=['`base64.b64decode(d)` gives gzip bytes; `gzip.decompress` gives the XORed bytes.', '`bytes(b ^ k for b in raw)` undoes the XOR.'],
       why='Three standard-library calls undo the whole disguise. In a real case you would print the URL defanged, not plain.'),

    CHECK('itp-decode-check', 'Check your understanding',
          Q('`https://accounts.example.com@login.evil.test/verify`: which host does the browser contact?',
            [('accounts.example.com', False), ('login.evil.test', True), ('example.com', False), ('Both', False)],
            'Before the @ is user info. The host is after it.'),
          Q('A string starts with `H4sI`. What is the likely first step?',
            [('XOR it', False), ('Base64-decode it, and expect a gzip stream', True), ('URL-decode it', False), ('Treat it as hex', False)],
            '`1F 8B 08`, the gzip magic, encodes to `H4sI` in Base64.'),
          Q('Why can you break single-byte XOR without the key?',
            [('XOR is weak against quantum computers', False), ('There are only 256 keys: try them all and score which result looks like text', True), ('The key is always 0x5a', False), ('XOR leaves the length unchanged', False)],
            'A key space of 256 is no key space. Encoding hides from scanners, not from people.'),
          Q('What does decoding a JWT prove about it?',
            [('That it is genuine', False), ('Nothing: anyone can read the first two parts; only checking the signature with the key proves who made it', True), ('That it has not expired', False), ('That the server issued it', False)],
            'Reading is not verifying.'),
          Q('How should an indicator appear in your report?',
            [('As a clickable link, so colleagues can check it', False), ('Defanged: hxxps://collect[.]evil[.]test/p', True), ('Base64-encoded', False), ('Left out, to be safe', False)],
            'Defanged indicators can be copied and searched but not clicked by accident.')),


    H2('See it for real: decoding from the shell', 'real'),
    SH("grep -o 'var d = \"[^\"]*' invoice-2026-0412.html | cut -d'\"' -f2 | base64 -d | gunzip | python3 -c \"import sys;print(bytes(b^0x5a for b in sys.stdin.buffer.read()).decode())\""),
    SH("python3 -c \"print('xn--pyroll-example-vtl'.encode().decode('idna'))\""),
    SH("echo 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9' | base64 -d; echo"),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [P06: What is listening, and who can reach it?](#itp-inventory) turns from what arrives to what you expose. To look mail authentication up again, see [DNS mail](#hack-dns/mail); for the encodings, [Cryptography Foundations](#crypto).'''),]

terms = [
    ('phishing', 'a message that imitates someone trusted to get the reader to act: click, sign in, pay, open'),
    ('Punycode', 'the ASCII encoding of an internationalised domain name label, written with the prefix xn--'),
    ('homograph attack', 'a look-alike domain that uses letters from another alphabet that look like Latin ones'),
    ('Base64URL', 'Base64 with - and _ instead of + and /, and usually no padding; used in URLs and JWTs'),
    ('indicator of compromise', 'a fact that identifies an attack, such as a domain, an address or a file hash'),
    ('defanging', 'writing an indicator so it cannot be clicked: hxxps and [.] instead of https and .'),
]

CHAPTER = chapter('itp-decode', 'P05: What Does This Phishing Kit Hide?',
                  'Read a phishing email as a mail server, its link as a browser, and its attachment as its author hoped nobody would: authentication results, a user-info and Punycode trick, four layers of encoding, a single-byte XOR, and a JWT signed with the kit’s own secret',
                  'itp-binary', 90,
                  ['Read SPF, DKIM and DMARC results and spot a Reply-To that sends answers elsewhere',
                   'Split a URL correctly, find its real host, and decode and judge a Punycode name',
                   'Recognise Base64, Base64URL, hex, Base32, gzip and XOR by their look, and peel them in order',
                   'Break a single-byte XOR by scoring all 256 keys',
                   'Decode a JWT, convert its times, and verify its signature with a key',
                   'Report indicators defanged, with what to block and whom to warn'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-05-decode.gm', section=SECTION,
                  needs=['hack-dns', 'crypto-classical', 'apis'],
                  summary=[
                      'The headers a mail server added are the most trustworthy part of the message. SPF reports the MAIL FROM domain, DKIM reports a signature domain, and DMARC reports whether the From domain authenticated by SPF or DKIM alignment.',
                      'In a URL the host is what comes after an @. Punycode is the ASCII form of a name with non-ASCII letters.',
                      'Each encoding has a look. Encoding is not encryption: anything a program can undo without a secret, so can you.',
                      'A JSON Web Token can be read by anyone. Only checking the signature with the key proves who made it.',
                      'Indicators go into the report defanged, so nobody can click them by accident.',
                  ])
