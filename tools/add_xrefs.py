#!/usr/bin/env python3
"""Place short "see also" pointers inside older chapters (data/book.json) that lead to newer ones.

Each pointer is a {"t": "callout"} block with one paragraph, inserted right after a block located by chapter + text snippet,
exactly like the labs (tools/add_labs.py). Running it twice changes nothing, it fails loudly when an anchor is missing, and
it verifies that removing the new block gives back exactly the original chapter.

usage: python3 tools/add_xrefs.py            (writes data/book.json)
       python3 tools/add_xrefs.py --check    (exit 1 if anything would change)
Chapters that live in chapters/*.py carry their pointers in the source instead.
"""
import copy, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'data/book.json')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from add_labs import locate  # noqa: E402  same anchor rules as the labs

# (chapter, anchor snippet, callout kind, title, text)
XREFS = [
    ('http', 'The attributes on a cookie are security controls', 'tip', 'Cookies in depth',
     'This section is the wire format only. [Cookies, Tracking and Privacy](#cookies) goes on from here: each attribute with a lab that applies the browser\'s real rules, '
     'which requests carry a cookie back, how session cookies are stolen and defended, and who uses cookies to follow people across sites.'),
    ('devtools', "In a real browser, Chrome's Application > Storage > **Clear site data**", 'tip', 'Cookies in depth',
     'The cookie columns you see here (Domain, Path, Expires, HttpOnly, Secure, SameSite) are explained in [Cookies, Tracking and Privacy](#cookies), '
     'which starts with a lab that follows one login cookie through your own browser.'),
    # Learn to Code part: the older chapters that go deeper point back at the gentle version
    # Security part: the older networking chapters point at the chapters that go deeper into the cryptography
    ('http', '**TLS** (Transport Layer Security) wraps a TCP connection', 'tip', 'TLS and certificates in depth',
     'This section is the practical minimum. [TLS: Encryption in Transit](#tls) walks through the handshake message by message, how to read a cipher suite, forward secrecy and the attacks that shaped the protocol, '
     'and [Digital Certificates and PKI](#crypto-pki) takes the certificate and the chain of trust apart and has you build your own certificate authority.'),
    ('ssh', 'When you log in, the server sends a challenge, your client signs it with the private key', 'tip', 'The cryptography behind keys',
     'What a key pair is, why signing a challenge proves you hold the private key, and how a repeated nonce or a weak random number breaks it: [Asymmetric Cryptography](#crypto-asymmetric) and [Digital Signatures](#crypto-signatures). '
     'Why host keys are trusted on first use, and how certificates remove that step, is in [Digital Certificates and PKI](#crypto-pki).'),
    # Projects part: the HTTP client workbench picks up from curl and dig
    ('http', 'The ending matters: the final', 'tip', 'A workbench for all of this',
     'When you are *finding out* what a request should be, more than repeating one, a client with headers as a table, a history and the connection details one tab away is easier than editing a command line. '
     '[Web Studio: HTTP, Site Explorer & Network](#httpclient) uses one to send and read requests, keep them in shareable `.http` collections, and check certificates and security headers, with the `curl` equivalent beside each feature.'),
    ('dns', '`nslookup`, `host` and `whois` ship with macOS and are simpler than `dig`.', 'tip', 'Names and addresses in one place',
     'The Network → Host Lookup in [Web Studio: HTTP, Site Explorer & Network](#httpclient) asks for every record type in one go, says what *kind* of address each answer is (public, private, loopback, link-local, carrier-grade NAT), and adds a reverse name, a certificate check and, if you choose, the network and country. '
     'It also spells out which lookup services learn which address, which `dig` never has to.'),
    ('welcome', 'You do not need prior experience with the shell or with Python.', 'tip', 'New to programming?',
     'If you have never written code, the **Learn to Code** part comes right after the shell chapters, once you can drive the Mac from the command line. [Meet Bit](#code-hello) starts with what a program is and takes you, in ten short chapters, to a small project, '
     'with Python and JavaScript side by side and a robot you can watch. Do it before the networking and Python parts, or skip it if you already code.'),
    ('scripting', 'A script is a text file of commands that the shell runs in order', 'tip', 'The ideas, from scratch',
     'Variables, decisions, loops and functions are the four ideas behind every script, and this chapter teaches each of them as it goes. If they are completely new, carry on here and meet them again, slowly and with pictures of the program running, '
     'in Python and JavaScript in the [Learn to Code](#code-hello) part that comes right after the shell part.'),
    ('py-start', 'You already know how a shell turns text into processes. Python is the next layer up', 'tip', 'Already met Python?',
     'If you did the [Learn to Code](#code-hello) part you have already written Python: variables, decisions, loops, functions, lists, dictionaries and a class. This part starts with the interpreter and your tools and goes much deeper into each of those. '
     'If you skipped that part and the next chapters move quickly, its first few chapters are an easy way in.'),
    ('py-basics', 'Every program is values and operations on values.', 'tip', 'The gentle version',
     'The ideas in this chapter (boxes with labels, the kinds of value, joining text) are introduced slowly, with pictures, in [Variables and Values](#code-vars). Read that first if the types and operators feel like too much at once.'),
    ('py-flow', 'A program that runs every line once, top to bottom, is just a calculator.', 'tip', 'The gentle version',
     'Decisions, loops and functions are each taught from scratch, with a stepper that shows the program running, in [Decisions](#code-decide), [Loops](#code-loops) and [Functions](#code-funcs). They cover the same ground at a slower pace.'),
    ('py-data', 'Programs are mostly data moving between containers', 'tip', 'The gentle version',
     '[Lists](#code-lists) and [Dictionaries](#code-dicts) show the same containers as pictures, including why two names can point at one list, which is the root of many aliasing bugs. Start there if the choices below feel abstract.'),
    ('py-errors', 'Every program you have written so far assumed that the input is well formed', 'tip', 'The gentle version',
     '[Errors and Debugging](#code-debug) is the beginner’s version of this chapter: the three kinds of problem, how to read an error message, the off-by-one error and a method for finding bugs. Read it first if tracebacks still look like noise.'),
    ('py-oop', 'So far your programs have been functions acting on lists and dicts.', 'tip', 'The gentle version',
     '[Objects and Classes](#code-objects) explains classes, `self`, methods and many objects from one blueprint, with pictures, in Python and JavaScript. Start there if this chapter moves too fast.'),
    ('js-basics', 'JavaScript is the one language every browser runs', 'tip', 'If JavaScript is your first language',
     '[Learn to Code](#code-hello) teaches the same ideas (variables, decisions, loops, functions, arrays, objects and classes) in JavaScript and Python side by side, with a stepper and a robot, before you meet the details here.'),
    # Foundations: How Computers Work hands over to File Formats (corkami material)
    ('computers', "because `0xff` can never start a UTF-8 character", 'tip', 'Before UTF-8: one byte, many characters',
     'ASCII stops at 127, and for decades every system filled the other 128 values of a byte differently: `0xE9` is `é` on Windows, `Θ` on an IBM PC and `È` on a classic Mac, and IBM mainframes use EBCDIC, where even `A` is a different byte. '
     '[File Formats](#formats) has a table of six character sets to click through, and shows where mojibake such as `cafÃ©` comes from.'),
    ('computers', 'Dump something real', 'tip', 'What the bytes mean',
     '`file` guessed each type from a few bytes at the start, the **signature**. [File Formats](#formats) is the next step: the signatures of common formats, the chunks most binary files are built from, a dozen real files to click through byte by byte, '
     'and a single file that is a PNG, a PDF and a ZIP at once.'),
    # Projects part: the Field Projects (iTERMiNAL) put these chapters to work on one real question each
    ('ssh', 'Servers on a private network are often reachable only via a **bastion** or jump host.', 'tip', 'Try it on a real bastion',
     '[P07: How Do I Reach the Machine I Cannot Reach?](#itp-tunnels) builds a three-host Docker lab with a bastion and two internal services that listen only on their own loopback, '
     'and has you reach both with ProxyJump and `-L`, prove every listener is on `127.0.0.1`, and see why agent forwarding to a jump host is the wrong tool.'),
    ('capture', 'The file is in pcap format.', 'tip', 'Read a capture byte by byte',
     '[P03: What Is Actually on the Wire?](#itp-pcap) takes a small capture apart without Wireshark: the pcap header, each frame’s Ethernet, IP and TCP or UDP fields, the checksums, and a DNS answer, with a lab that lights up the bytes behind every field.'),
    ('ports', 'Each line is a program (`COMMAND`) listening on an address and port.', 'tip', 'Turn this into an inventory',
     '[P06: What Is Listening, and Who Can Reach It?](#itp-inventory) does this for every machine you run: listeners, bind addresses, container ports published on all interfaces, and an inventory in YAML that says what *should* be true.'),
    ('xml', 'CSS selectors can find elements by name, class, attribute and position', 'tip', 'Selectors on a real page',
     '[P09: Get the Data Out of the Page](#itp-extract) uses CSS and XPath to extract a catalogue from a lab bookshop, with robots.txt, a bounded crawl and JSON-LD, and a lab that highlights what each selector matches.'),
    ('thinking', '#git', 'tip', 'From local Git to review',
     'Continue to [GitHub](#github) to propose a change, review its diff and run the same checks on each revision.'),
    ('py-files', '#csv', 'tip', 'Validate a fuller table',
     '[CSV](#csv) uses quoted fields, schemas, missing values and streaming sums.'),
    ('py-modules', '#stdlib', 'tip', 'Use a relational database',
     '[SQL](#sql) builds on the standard library’s SQLite driver and shows how to bind parameters.'),
    ('py-net', '#monitor', 'tip', 'Analyse observations together',
     '[Exploratory analysis](#datascience) compares distributions, groups and missing observations.'),
    ('dom', '#render', 'tip', 'Render from state',
     '[TypeScript](#typescript) models the data shape, [React](#react) describes the view, and [AI APIs](#ai-apis) shows how to handle streamed data.'),
    ('next', '#tracks', 'tip', 'Data and AI learning tracks',
     'For data and machine learning, start with [CSV](#csv), [SQL](#sql) and [Data Science](#datascience), then compare models in [Machine Learning](#ml). For AI engineering, follow [Foundations](#ai-foundations), [APIs](#ai-apis), [Agents](#ai-agents) and [Agent Systems](#ai-systems).'),
]


def main():
    check = '--check' in sys.argv
    book = json.load(open(PATH, encoding='utf-8'))
    ch = {c['id']: c for c in book['chapters']}
    changed = 0
    for cid, snippet, kind, title, text in XREFS:
        blocks = ch[cid]['blocks']
        matching = [i for i, b in enumerate(blocks) if b['t'] == 'callout' and b.get('title') == title]
        if len(matching) > 1:
            raise SystemExit(f'{cid}: duplicate pointer title {title!r}')
        if matching and blocks[matching[0]]['blocks'][0].get('text') == text:
            continue
        if matching:
            existing = blocks[matching[0]]
            assert existing['kind'] == kind and len(existing['blocks']) == 1
            existing['blocks'][0]['text'] = text
            changed += 1
            print(f'~ {cid:9} pointer {title}')
            continue
        before = copy.deepcopy(blocks)
        at = locate(blocks, ('end-of', snippet[1:]) if snippet.startswith('#') else ('after', snippet, 0))
        prev = blocks[at - 1]
        new = {'t': 'callout', 'kind': kind, 'title': title, 'blocks': [{'t': 'p', 'text': text, 'line': 1}], 'line': prev.get('line', 0)}
        blocks.insert(at, new)
        assert blocks[:at] + blocks[at + 1:] == before, 'content changed'
        changed += 1
        print(f'+ {cid:9} pointer after block {at - 1} ({prev["t"]})')
    print(f'{changed} pointer(s) updated' if changed else 'nothing to do')
    if check:
        sys.exit(1 if changed else 0)
    if changed:
        json.dump(book, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
