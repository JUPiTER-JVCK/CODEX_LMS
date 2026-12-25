from buildkit import *

blocks = [
    P('Ange Albertini has drawn more than a hundred file formats as posters: every byte in its place, coloured according to its task. You have met some of them in [File Formats](#formats). In this project you write a program that draws such a poster for **your** file. On the way you learn more about formats than by reading ten specifications. And you get a tool that shows at a glance what other programs keep quiet about, for example that something is standing behind the end of a picture.'),
    WIDGET('fileposter', project='poster', code='poster.py', samples=['samples/secret.png', 'samples/picture.png', 'samples/two-files.zip', 'samples/animation.gif', 'samples/tone.wav']),
    TABLE(['You need', 'Details'], [
        ['Time', 'two evenings'],
        ['Chapters', '[File Formats](#formats), [Classes and Idiomatic Python](#py-oop); helpful: [Strange Files](#sec-files)'],
        ['Tools', 'Python; nothing to install'],
        ['You practise', 'reading binary data, separating description and drawing, SVG, damaged input'],
    ]),
    KIT('poster', 'The program that is running above, its tests and five small files.', 'File poster'),
    H2('Read with a pencil in hand', 'reader'),
    P('Most programs read a file and keep the result. Ours is interested in the way there. So the reader has a single tool, `take`, which does two things at once: it returns the next bytes **and** writes down where they were, what they are called and what they mean.'),
    SRC('poster', 'poster.py', '    def take(self', '        return raw'),
    P('With it the description of a format becomes a list that almost reads like the specification:'),
    SRC('poster', 'poster.py', 'def png(f)', '            return', 'poster.py (part): all of PNG'),
    P('The same pattern works for sounds, archives and programs. Compare it with the poster above, field by field. If you understand this function, you have understood PNG.'),
    H2('Nothing may be missing', 'complete'),
    P('A poster that leaves out bytes is worse than none. Because everything goes through `take`, one can check it: strung together, the fields must give exactly the original file, byte for byte, without a gap.'),
    SRC('poster', 'test_poster.py', '    def test_every_byte', '                at += len(raw)', 'test_poster.py (part)'),
    P('And what is left when the format is finished? That is the most interesting part. Picture viewers stop reading at the last chunk. Whatever stands behind it, nobody ever sees. Our reader gives it a group of its own, in red, and checks whether it recognises the beginning.'),
    SRC('poster', 'poster.py', '    if f.at < len(data):', '    return name, what, f.groups', 'poster.py (part): what is left'),
    P('Draw `secret.png` and compare it with `picture.png`. Both show the same picture. One contains a ZIP archive as well. Now try photos from your own disk. Some cameras and editing programs really do leave things there.'),
    EX('prposter-ex-riff', 'Boxes in a box', 'py',
       'WAV, AVI and WebP use the same principle, **RIFF**: four letters `RIFF`, a length (four bytes, little-endian), four letters for the kind, then chunks: four letters, a length, the content, and one byte of padding if the length is odd. Write `chunks(data)`, which returns `(kind, [(name, start, size), …])`. `start` is the place of the content. Raise `ValueError` if the file does not begin with `RIFF` or a chunk reaches beyond the end of the data.',
       '''
       def chunks(data):
           if data[:4] != b"RIFF" or len(data) < 12:
               raise ValueError("not a RIFF file")
           at, found = 12, []
           while at + 8 <= len(data):
               name, size = data[at:at + 4].decode("latin-1"), int.from_bytes(data[at + 4:at + 8], "little")
               if at + 8 + size > len(data):
                   raise ValueError(f"{name} reaches beyond the end")
               found.append((name, at + 8, size))
               at += 8 + size + size % 2
           return data[8:12].decode("latin-1"), found
       ''',
       hints=['The first chunk begins at byte 12.', '`size % 2` is 1 for odd lengths. That is the padding.'],
       starter='def chunks(data):\n    kind = data[8:12].decode()\n    name, size = data[12:16].decode(), data[16]\n    return kind, [(name, 20, size)]',
       check='''
       le = lambda n: n.to_bytes(4, "little")
       body = b"WAVE" + b"fmt " + le(16) + bytes(16) + b"note" + le(3) + b"abc" + b"\\0" + b"data" + le(300) + bytes(300)
       data = b"RIFF" + le(len(body)) + body
       assert chunks(data) == ("WAVE", [("fmt ", 20, 16), ("note", 44, 3), ("data", 56, 300)])
       assert chunks(b"RIFF" + le(4) + b"WEBP") == ("WEBP", [])
       for bad in [b"", b"RIFX" + data[4:], data[:100]]:
           try:
               chunks(bad)
           except ValueError:
               continue
           raise AssertionError(bad[:12])
       ''',
       why='Three lines of a loop read half of all sound and video files. The length of each chunk is a claim, so it is compared with the end of the data before it is used. The byte of padding is forgotten by almost everybody once.'),
    H2('Draw', 'draw'),
    P('SVG is a picture made of text. A rectangle is a line, a word is a line. So a program that can print can draw as well. [XML and Friends](#xml/svg) shows SVG as XML you can script. The drawing part knows nothing about PNG or ZIP. It gets groups and fields, and puts them one below the other. That is why a new format costs only a new list and not one line of drawing.'),
    TABLE(['Decision', 'Reason'], [
        ['Colours by **task**, not by position', 'Lengths are brown in every format, checks green, places pink. After three posters you read them without a legend.'],
        ['Every colour in two versions, for light and for dark paper', 'The same value would be glaring on one and unreadable on the other.'],
        ['Long contents are shortened to three lines', 'Nobody reads 440 compressed bytes. That they are there, and how many, is enough.'],
        ['The strip at the top is to scale, but every group gets at least a few pixels', 'Otherwise the small, important ones would vanish next to a megabyte of data.'],
        ['Every text goes through `html.escape`', 'File names and contents come from strangers. A name such as `<script>` must remain text.'],
    ]),
    H2('Damaged files are the normal case', 'damaged'),
    P('A tool for looking into strange files has to put up with everything. The test cuts every sample off at **every** possible place, and changes three random bytes a thousand times. Not once may the program crash or lose a byte. When `take` gets fewer bytes than expected, it notes “cut off”, draws them all the same and stops.'),
    SRC('poster', 'test_poster.py', '    def test_cut_off', '                poster.draw', 'test_poster.py (part)'),
    H2('Build it', 'build'),
    PROJECT('prposter-project', 'Your own poster', 'intermediate', 150, ['binary formats', 'SVG', 'robust parsing'],
            H3('One format, as text'), P('Write `take` and the list for PNG. Print one line per field: place, bytes, name, meaning. Compare with `xxd`.'),
            H3('No gaps'), P('Write the test that puts all fields together again. Then show what is left at the end.'),
            H3('The first picture'), P('Draw the lines as SVG, without colours. Open the file in a browser.'),
            H3('Colours and groups'), P('Give every field a task and every task a colour. Put related fields into a box.'),
            H3('A format of your choice'), P('Add one that is not included. BMP and TAR are easy, MP3 and MP4 a challenge. The [poster gallery](#posters) shows what you have to expect.'),
            H3('Print it'), P('Choose a file that means something to you, a first photo or an old game, and print its poster in A3.')),
    H2('Make it yours', 'yours'),
    UL('**Find hidden things**: go through a whole folder and list all files with something behind their end.',
       '**Compare two files**: draw both next to each other and mark the fields that differ.',
       '**Let others describe**: [Kaitai Struct](https://kaitai.io/) has descriptions of nearly two hundred formats. Read those instead of writing your own lists.'),
    H2('Practice', 'practice'),
    CHECK('prposter-check', 'Check your understanding',
          Q('Why does everything go through a single function `take`?', [('So that every byte is recorded and nothing can be forgotten', True), ('Because it is faster', False)], 'And a test can check it.'),
          Q('An image viewer shows `secret.png` without complaint. Why?', [('It stops reading at the last chunk', True), ('It has checked the archive', False)], 'What comes after is not its concern. That is what makes hiding places.'),
          Q('What do you gain by separating reading and drawing?', [('A new format needs no new drawing code', True), ('Smaller files', False)], 'And another output, such as text or HTML, needs no new parser.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('All originals are at [corkami/pics](https://github.com/corkami/pics), under the licence CC BY 4.0. Next project: [Chat from Scratch](#pr-chat).'),
]

CHAPTER = chapter('pr-poster', 'B12: Draw a File',
                  'A program that turns any PNG, GIF, WAV, ZIP or ELF file into a poster, and finds what stands behind its end.', 'pr-siem', 150,
                  ['Write a parser that records what it reads', 'Prove that no byte is missing', 'Draw with SVG', 'Cope with damaged files'],
                  blocks, [('parser', 'a program that turns bytes into fields with a meaning'),
                           ('trailing data', 'bytes behind the official end of a file'),
                           ],
                  part='proj', file='43p-1-12-poster.gm', section=SECTION,
                  needs=['formats', 'py-oop'],
                  summary=[
                      'The reader has one tool, take, which returns the next bytes and writes down where they were, what they are called and what they mean.',
                      'Strung together, the fields must give exactly the original file, byte for byte, without a gap. Bytes behind the official end get a group of their own.',
                      'SVG is a picture made of text, so a program that can print can draw. A new format costs only a new list.',
                      'Damaged files are the normal case. The test cuts every sample at every place and changes random bytes, and the program must not crash or lose a byte.',
                      'A name such as <script> must remain text. File names and contents come from strangers.',
                  ])
