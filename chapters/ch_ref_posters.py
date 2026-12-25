from more import *
from posters import GALLERY, INDEX

blocks = [
    P(f'Ange Albertini takes file formats apart and draws them: every byte in its place, coloured by its task, with the smallest file that still works as the example. Here are {len(INDEX)} of his posters. They are published in the collection [corkami/pics](https://github.com/corkami/pics) under the licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). For this book they were reduced in size and stored in a compact format, otherwise unchanged. The originals are larger and look splendid in print.'),
    P('Click on a poster to enlarge it. Move with the mouse or a finger, and zoom with the wheel, with two fingers, or with the keys <kbd>+</kbd> and <kbd>−</kbd>. The arrow keys lead to the next one.'.replace('<kbd>', '`').replace('</kbd>', '`')),
    GALLERY(),
    H2('How to read one', 'read'),
    TABLE(['Look for', 'And ask'], [
        ['the first bytes', 'Is there a signature, and is it at the very beginning?'],
        ['numbers just in front of something', 'Is this the length of what follows, or the place where it stands?'],
        ['the byte order', 'Is 256 written as `00 01` or as `01 00`?'],
        ['the last bytes', 'Does the format know its end? What would a reader do with further bytes?'],
        ['fields that are always zero', 'Reserved for the future, or a place where something could hide?'],
        ['the same value twice', 'What happens if the two disagree?'],
    ]),
    P('The last two questions lead straight to [Strange Files](#sec-files). What a reader does with further bytes is taught in [File Formats](#formats/polyglots). If you want to draw such a poster yourself, project [B12](#pr-poster) shows how.'),
    H2('Where they are used', 'where'),
    TABLE(['Group', 'Chapter'], [
        ['Images, archives, documents', '[File Formats](#formats), [Codes](#codes), [XML and Friends](#xml), [Strange Files](#sec-files)'],
        ['Programs', '[File Formats](#formats/executables)'],
        ['Data and metadata', '[Digital Certificates and PKI](#crypto-pki) for ASN.1, [HTTP/2, QUIC and HTTP/3](#webproto/grpc) for Protocol Buffers, [File Formats](#formats/metadata) for Exif, [File Formats](#formats/mac-formats) for the binary property list'],
        ['Cryptography', '[Symmetric Encryption](#crypto-symmetric)'],
        ['Disks and devices', '[P01: What Is Really on This USB Stick?](#itp-magic), [Firmware on the nRF52840 Dongle](#rfdev-nrf), [Physical and Local Access](#hack-physical)'],
        ['Sound and video', 'this gallery'],
        ['Fonts', 'this gallery'],
        ['History', 'this gallery'],
    ]),
    CHECK('posters-check', 'Can you read them?',
          Q('In a ZIP archive the names of the files occur twice. Where?', [('In front of each file and in the directory at the end', True), ('In the first and in the second half of each name', False)], 'And if the two disagree, two programs see two different archives.'),
          Q('Which of these formats begins with a length and not with a signature?', [('MP4', True), ('PNG', False), ('GIF', False)], 'Its first four bytes are the size of the first box. The letters `ftyp` follow.'),
          Q('What do ELF, PE and Mach-O have in common?', [('A header with a table that says which parts are loaded where', True), ('The same signature', False)], 'Compare the three posters next to each other.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Back to the [Contents](#contents), or on to the [Cheat Sheets](#cheats).'),
]

CHAPTER = chapter('posters', 'Poster Gallery: File Formats',
                  f'{len(INDEX)} file formats, drawn byte by byte by Ange Albertini.', 'wireshark-ref', 30,
                  ['Recognise the building plan of a file', 'Compare formats of the same kind', 'Find places where something could hide'],
                  blocks, [
                           ('header (file)', 'the first part of a file, which describes the rest'),
                           ('footer', 'the last part of a file, which some formats are read from')],
                  level='basics', part='ref', file='90b-posters.gm',
                  needs=['formats'],
                  summary=[
                      'Ange Albertini draws file formats byte by byte. This gallery holds 126 of those posters.',
                      'To read one, look for a signature, a length or a place, the byte order, the last bytes, fields that are always zero, and the same value twice.',
                      'What a reader does with further bytes is taught in File Formats. Files with two meanings are taught in Strange Files.',
                      'The table names the chapters that already show a poster of that group. Sound and video, fonts and history stand only in this gallery.',
                  ])
