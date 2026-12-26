import base64
import os

from more import *

_LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'polylab')
FILES = {name.split('.')[0]: base64.b64encode(open(os.path.join(_LAB, name), 'rb').read()).decode() for name in sorted(os.listdir(_LAB))}

blocks = [
    P('[The Software Supply Chain](#sec-supply) ended with one download that can be two things at once. A picture arrives at your server. The name ends in `.png`, the first bytes say PNG, and it opens as a picture. It is also a ZIP archive with a program inside, and a web page. None of the three is broken. Each reader finds what it is looking for and ignores the rest. This chapter shows how such files come about, why they defeat so many checks, and what a check looks like that they do not defeat. The methods come from Ange Albertini, who has taken apart file formats for many years and published tools, posters and thousands of samples under the name Corkami. [File Formats](#formats) already showed that a name and the first bytes are only claims.'),
    H2('A file has no type', 'type'),
    P('No place in a file says what it is: the name and the first bytes are only claims, as [File Formats](#formats/magic) showed. `file`, your browser, the mail scanner and the program that finally opens it may all disagree, and an attacker needs only two that do.'),
    TABLE(['A reader looks', 'Examples', 'So a foreign file can'], [
        ['at byte 0 and nowhere else', 'PNG, GIF, JPEG, ELF, WebAssembly', 'only be the host, not the guest'],
        ['somewhere in the first kilobyte', 'PDF', 'come first, if it is short'],
        ['from the end backwards', 'ZIP, and with it DOCX, APK, JAR', 'come before it, whatever its size'],
        ['at a fixed distance', 'TAR (257 bytes in), DICOM (128), ISO images (32 KB)', 'use the free space in front'],
        ['at anything that makes sense', 'HTML', 'be almost everywhere'],
    ]),
    P('With uploads, a filter accepts `avatar.png` because it is a valid PNG, and the server later serves it as HTML or runs it as a script. The same trap waits in forensics: a tool reports one type and misses the archive hidden inside the file or after it.'),
    H2('Polyglots: build one', 'build'),
    P('Every format has places that readers must skip: comments, private chunks, padding. That is where the guest goes. The lab does the byte work and then gives the finished file to real parsers. Download one and try your own programs on it.'),
    WIDGET('polybuild', files=FILES),
    TABLE(['Try', 'And explain'], [
        ['PNG with a ZIP inside, then untick “Correct the offsets”', 'What does the ZIP reader stumble over?'],
        ['GIF with the PDF inside', 'Why is it refused, and how could one get round it?'],
        ['BMP with the PDF after its end', 'Why does the order matter here?'],
        ['WebAssembly with HTML', 'Where would you store such a file to attack somebody?'],
        ['Press “Decode and save the picture again”', 'Which reader fails now, and why is this a good defence?'],
    ]),
    H2('Four ways to share a file', 'layouts'),
    ASCII('''
    stack       ┌───── A ─────┐┌───── B ─────┐          B is simply appended
                                                         (A allows a tail, B may start late)

    parasite    ┌─ A ─┬ comment(  B  ) ┬─ A ─┐          B lies inside a comment of A

    cavity      ┌─ A in the empty front of B ─┬── B ──┐  B begins with unused space
                                                         (DICOM: 128 bytes, ISO: 32 KB)

    zipper      ┌ A1 ┬ (B1) ┬ A2 ┬ (B2) ┬ A3 ┐          each is a comment for the other
    '''),
    P('Corkami’s program [mitra](https://github.com/corkami/mitra) knows about forty formats and finds 288 combinations of them that work. The fourth layout is the surprising one. Neither format has to accept being second.'),
    POSTER('dicom', 'The clearest cavity of all. A medical image starts with 128 bytes that mean nothing. The standard left them free on purpose, so that the file could be a TIFF at the same time. In 2019 a researcher put a Windows program there: a picture of a patient that is also malware.'),
    H2('Files that only pretend', 'mocks'),
    P('A polyglot really is two things, while a **mock** has only the signature of a format, in the right place and nothing else ([File Formats](#formats/polyglots) calls one with many signatures a **polymock**). That is enough for a type checker, and useful against a scanner that decides by signature which checks to run: “This is a picture, no need to look for macros” (small programs stored inside a document, which Word can run).'),
    RUN('''
    SIGNATURES = {"PNG": (0, b"\\x89PNG\\r\\n\\x1a\\n"), "PDF": (0, b"%PDF-"), "ZIP": (0, b"PK\\3\\4"), "TAR": (257, b"ustar"), "DICOM": (128, b"DICM"), "GIF": (0, b"GIF89a")}

    def looks_like(data):
        return [name for name, (at, magic) in SIGNATURES.items() if data[at:at + len(magic)] == magic]

    note = b"GIF89a: this is only a text file, honestly\\n"
    mock = bytearray(note.ljust(300, b" "))
    mock[128:132], mock[257:262] = b"DICM", b"ustar"
    print(looks_like(note))
    print(looks_like(bytes(mock)), "and it contains", len(mock), "bytes of nothing")
    '''),
    H2('Parser differentials: two readers, one archive', 'differential'),
    P('You do not even need two formats. Two programs that read the **same** format differently are enough. A ZIP archive lists its contents twice, once in front of every file and once in a central directory at the end. What happens if the two disagree?'),
    RUN('''
    import io, struct, warnings, zipfile
    warnings.simplefilter("ignore")                     # Python would warn about the double name

    box = io.BytesIO()
    with zipfile.ZipFile(box, "w") as z:
        z.writestr("price.txt", "10")
        z.writestr("price.txt", "10000")
    data = box.getvalue()

    print("a reader that starts at the end sees  ", zipfile.ZipFile(io.BytesIO(data)).read("price.txt").decode())

    size, name_length, extra = struct.unpack("<I4xHH", data[18:30])
    print("a reader that starts at the front sees", data[30 + name_length + extra:][:size].decode())
    '''),
    P('One program checks the archive and sees 10. The other unpacks it and gets 10,000. In 2013 this was the *master key* of Android: the signature was checked on one copy of a file, and the other copy was installed. Such disagreements are called **parser differentials**. You will find them between scanners and programs, between proxies and servers, and between any two JSON libraries when a key occurs twice.'),
    H2('Seen in the wild', 'wild'),
    TABLE(['Year', 'What it was', 'Why it worked'], [
        ['2008', '**GIFAR**: a GIF picture with a Java archive behind it', 'Sites accepted pictures, and the browser ran the archive as if it came from that site.'],
        ['2014', '**Rosetta Flash**: a Flash program made only of letters and digits', 'It could be passed through an interface that returned your own text to you.'],
        ['2017', 'Two different PDFs with the same SHA-1', 'Not a polyglot, but built with the same knowledge. See [Hash Collisions](#crypto-collisions).'],
        ['2019', 'A DICOM image that is a Windows program', 'The free 128 bytes at the start'],
        ['2022', 'One encrypted file that gives two different documents under two keys', 'AES-GCM does not tie a ciphertext to one key. See [Symmetric Encryption](#crypto-symmetric/aead).'],
        ['2023', '**MalDoc in PDF**: a PDF with a Word document behind it', 'Scanners saw a PDF without scripts. Word opened the macro, a small program stored in the document. Described by [JPCERT](https://blogs.jpcert.or.jp/en/2023/08/maldocinpdf.html).'],
    ]),
    H2('Decompression bombs: files that explode', 'bombs'),
    P('Strange files do not always hide something. Some are simply very large once you open them.'),
    RUN('''
    import zlib
    small = zlib.compress(bytes(50_000_000), 9)
    print(f"{len(small):,} bytes on disk, {len(zlib.decompress(small)):,} in memory: {50_000_000 // len(small)} times as much")

    def careful(data, limit):
        d = zlib.decompressobj()
        out = d.decompress(data, limit)                 # never more than this at once
        if d.unconsumed_tail or not d.eof:
            raise ValueError(f"more than {limit:,} bytes inside")
        return out

    try:
        careful(small, 1_000_000)
    except ValueError as refused:
        print("refused:", refused)
    '''),
    P('The size written in the header is a claim by the sender. Count what really comes out, and stop. The same goes for pictures: a PNG of a few hundred bytes can declare 50,000 by 50,000 pixels, which is ten gigabytes in memory.'),
    H2('Zip Slip: names that walk away', 'zipslip'),
    P('An archive also contains names, and a name may be `../../.ssh/authorized_keys`. A careless unpacker writes it there. This is called **Zip Slip**. Python’s own `zipfile` cleans such names, many home-made loops do not.'),
    EX('secfile-ex-unzip', 'Decide before you unpack', 'py',
       'Write `check(entries, max_files, max_total)`. `entries` is a list of `(name, size, is_link)`. Raise `ValueError` for: too many files, too many bytes in total, a link, an absolute name, a backslash or a drive letter with a colon, a part that is `..`, and two names that are equal when upper and lower case are ignored (a Mac would store them as one file). Otherwise return the list of names.',
       '''
       def check(entries, max_files, max_total):
           if len(entries) > max_files:
               raise ValueError("too many files")
           if sum(size for _, size, _ in entries) > max_total:
               raise ValueError("too large")
           seen = set()
           for name, _, is_link in entries:
               if is_link:
                   raise ValueError(f"link: {name}")
               if name.startswith("/") or "\\\\" in name or ":" in name or ".." in name.split("/"):
                   raise ValueError(f"bad name: {name}")
               if name.lower() in seen:
                   raise ValueError(f"twice: {name}")
               seen.add(name.lower())
           return [name for name, _, _ in entries]
       ''',
       hints=['`"a/../b".split("/")` gives the parts. A file called `..notes` is fine.', 'A double name is how two readers end up with different contents.'],
       starter='def check(entries, max_files, max_total):\n    return [name for name, _, _ in entries]',
       check='''
       f = lambda *names: [(n, 10, False) for n in names]
       assert check(f("a.txt", "b/c.txt", "..notes"), 10, 1000) == ["a.txt", "b/c.txt", "..notes"]
       bad = {"dots": f("a/../../x"), "absolute": f("/etc/passwd"), "backslash": f("a\\\\b"), "drive": f("C:x"), "double": f("Price.txt", "price.txt"),
              "many": f(*map(str, range(11))), "large": [("a", 1001, False)], "link": [("a", 1, True)]}
       for reason, entries in bad.items():
           try:
               check(entries, 10, 1000)
           except ValueError:
               continue
           raise AssertionError("accepted: " + reason)
       ''',
       why='Everything is checked before the first byte is written, so a bad archive leaves nothing half unpacked. The sizes in the archive are claims by the sender. Count while unpacking too, and stop at the limit.'),
    H2('Safe uploads: a check that holds', 'defence'),
    OL('**Decide what you accept.** “PNG and JPEG up to 10 MB and 6,000 pixels” is a rule. “No dangerous files” is a wish.',
       '**Do not guess the type.** The upload form says what it wants. If that parser fails, refuse. Never fall back to “then it might be …”.',
       '**Parse completely and write again.** Decode the picture and save the pixels as a new file. Convert the document. What you did not understand does not survive. Strip or reject what you do not need, such as trailing data after `IEND` or a ZIP end record inside an image.',
       '**Store it where nothing runs.** Give the file a new random name with an extension you choose, and keep it outside the web root.',
       '**Serve it so that nobody guesses.** Fixed `Content-Type`, `X-Content-Type-Options: nosniff`, `Content-Disposition: attachment`, and a separate domain for foreign content. A file that is both an image and valid JavaScript can otherwise be loaded as a script from an allowed origin, past your Content-Security-Policy.',
       '**Open it in a box.** Parsers for complicated formats have holes. Let them run without network and without rights, see [Sandboxes](#sec-sandbox).',
       '**Use one parser for checking and for using.** Two parsers are two opinions.'),
    P('Rule three has a price. Re-encoding a photo loses a little quality, and re-writing a signed PDF breaks the signature. Where the original must be kept, store it out of reach and show people the converted copy.'),
    H2('Practice', 'practice'),
    CHECK('secfile-check', 'Check your understanding',
          Q('Why can a ZIP archive be hidden behind almost any other file?', [('Its readers start at the end', True), ('It has no signature', False), ('It is always compressed', False)], 'They look for the end record and follow its pointers backwards.'),
          Q('An upload filter checks the first eight bytes for the PNG signature. What does that prove?', [('Only that the first eight bytes are right', True), ('That the file is a harmless picture', False)], 'Polyglots and mocks both pass.'),
          Q('What removes a hidden guest from a picture most reliably?', [('Decoding it and saving the pixels as a new file', True), ('Renaming it', False), ('Scanning it for known malware', False)], 'Only what the decoder understood is written out again.'),
          Q('You serve an upload with a fixed `Content-Type`. What does `X-Content-Type-Options: nosniff` add?', [('The browser may not guess another type from the bytes', True), ('The server scans the file for malware', False), ('The file can no longer be a polyglot', False)], 'Without it a browser may look at the bytes and decide for itself. The file stays what it is; only the guessing stops.'),
          Q('Two JSON libraries read `{"admin": false, "admin": true}` differently. What is that called?', [('A parser differential', True), ('A polyglot', False)], 'One format, two opinions. Refuse input with double keys.')),
    PROJECT('secfile-project', 'Judge an upload form', 'advanced', 90, ['file formats', 'testing', 'defence'],
            H3('Collect witnesses'), P('Download six files from the lab: a real PNG, a PNG with ZIP, a PNG with HTML, a JPEG with PDF, a GIF with ZIP behind it, and a text file renamed to `.png`.'),
            H3('Ask several readers'), P('For each file note the answers of `file`, `unzip -l`, `pdfinfo`, Preview and your browser. Mark every row in which two of them disagree.'),
            H3('Build a gate'), P('Write a Python function with Pillow, a library that opens and saves pictures (`python3 -m pip install pillow`), that accepts only pictures up to a given size, re-encodes them and returns new bytes. Run all six through it, and ask the readers again.')),
    H2('See it for real: mitra', 'real'),
    SH('''
    git clone https://github.com/corkami/mitra && cd mitra
    python3 -m pip install pymupdf
    python3 mitra.py picture.png archive.zip            # writes every combination that works
    for f in [PS]\\(*; do echo "$f"; file -b "$f"; unzip -l "$f" | tail -1; done
    '''),
    P('Its input files can be small: the collections [mini and tiny](https://github.com/corkami/pocs) hold the smallest valid example of many formats. For the history and more tricks read the magazine [PoC||GTFO](https://www.pocorgtfo.com), whose issues are themselves polyglots, and [Paged Out!](https://pagedout.institute/). The research on files with two keys is in [How to Abuse and Fix Authenticated Encryption Without Key Commitment](https://eprint.iacr.org/2020/1456). All posters are in the [Poster Gallery](#posters).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Every check in this chapter can miss something, and one day it will. Next: [Reverse Engineering and Malware Analysis](#re-malware) reads a small compiled program from its source, its listing and a decompiler.'),
]

CHAPTER = chapter('sec-files', 'Strange Files: Polyglots, Mocks and Bombs',
                  'Build a file that is two files, let real parsers open it, and design a check it cannot pass.', 'sec-supply', 40,
                  ['Explain why a file has no built-in type', 'Build and recognise a polyglot', 'Find places where two readers disagree', 'Design an upload check that holds'],
                  blocks, [
                           ('parasite', 'a foreign file inside a comment or private chunk of a host'),
                           ('cavity', 'unused space at the start of a format in which another file fits'),
                           ('mock', 'a file that carries a signature without being valid in that format'),
                           ('parser differential', 'two programs understanding the same bytes differently'),
                           ('decompression bomb', 'a small file that becomes enormous when opened'),
                           ('Zip Slip', 'archive entries whose names lead outside the target folder')],
                  part='sec', file='42.10-files.gm',
                  needs=['formats', 'sec-web', 'sec-sandbox'],
                  summary=[
                      'A file has no built-in type. The name and the first bytes are claims, and two readers can disagree.',
                      'A polyglot really is two files. A mock carries only a signature. A parser differential is two programs understanding the same format differently.',
                      'A decompression bomb is small on disk and enormous in memory. Zip Slip is a name that walks out of the target folder.',
                      'A check that holds decides what it accepts, refuses if that parser fails, writes the file again, stores it where nothing runs, and serves it so that nobody guesses.',
                      'Every check can miss something. One day it will, and somebody has to notice.',
                  ])
