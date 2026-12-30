from more import *

blocks = [
    P('The last chapter said what the bytes of a file mean. It did not say how to make them fewer, or how to notice that one of them is wrong. A song on your phone takes a tenth of the space it once did. A torn ticket still opens the gate. A bank transfer with one wrong digit is refused. All three are the work of **codes**: ways of writing the same information differently. Some codes make it shorter. Some make it longer on purpose, so that damage can be noticed or even repaired. This chapter shows how both work, and you will build the most important ones yourself.'),
    H2('Entropy: how much is really in it?', 'entropy'),
    P('Toss a coin and tell somebody the result: that is one bit. Tell them that the sun rose this morning: you have told them nothing, because they expected it. **Information is surprise.** In 1948 Claude Shannon turned this into a number. An event with probability *p* carries −log₂ *p* bits. The average over all symbols of a text is its **entropy**, and no code can go below it without losing something.'),
    RUN('''
    from collections import Counter
    from math import log2

    def entropy(text):
        n = len(text)
        return sum(c / n * log2(n / c) for c in Counter(text).values())

    for text in ["aaaaaaaaaaaaaaaa", "abababababababab", "mississippi river", "q7#Kz!m2Xv9pL0w@"]:
        print(f"{text:18} {entropy(text):.2f} bits per letter, stored with 8")
    '''),
    P('The second line is instructive. One bit per letter, it says, and yet the whole text is described by “ab, eight times”. Counting letters sees frequencies, not patterns. A good compressor needs both ideas, and the two halves of this chapter’s first part supply them.'),
    H2('Huffman coding: short names for frequent things', 'huffman'),
    P('Morse gave the letter E a single dot and Q four signs. **Huffman coding** does this in the best possible way. Take the two rarest symbols, tie them together, treat the pair as one new symbol, and repeat. The tree that grows says which code each symbol gets.'),
    LAB('huffman', 'Type a text with one very frequent letter and look at its code. Then type one in which every letter occurs once, and see that nothing is gained.'),
    P('No code is the beginning of another. That is why the receiver needs no separators: the moment the bits match a code, that symbol is complete.'),
    EX('codes-ex-huffman', 'Build the code', 'py',
       'Write `codes(text)`, which returns a dictionary from character to a string of `0` and `1`. Keep a heap of entries `(count, number, group)`, where `group` maps characters to their codes so far and `number` is a running number that breaks ties. Take the two smallest, put `0` in front of all codes of the first and `1` in front of those of the second, and push the union back. A text with only one kind of character gets the code `0`.',
       '''
       import heapq
       from collections import Counter

       def codes(text):
           heap = [(n, i, {ch: ""}) for i, (ch, n) in enumerate(sorted(Counter(text).items()))]
           heapq.heapify(heap)
           if len(heap) == 1:
               return {ch: "0" for ch in heap[0][2]}
           number = len(heap)
           while len(heap) > 1:
               n1, _, a = heapq.heappop(heap)
               n2, _, b = heapq.heappop(heap)
               group = {ch: "0" + c for ch, c in a.items()} | {ch: "1" + c for ch, c in b.items()}
               heapq.heappush(heap, (n1 + n2, number, group))
               number += 1
           return heap[0][2]
       ''',
       hints=['`heapq.heappop` always gives the smallest entry.', 'The codes grow from the back: the digit you add later goes in front.'],
       starter='from collections import Counter\n\ndef codes(text):\n    # every character gets a code of the same length\n    letters = sorted(set(text))\n    width = max(1, (len(letters) - 1).bit_length())\n    return {ch: f"{i:0{width}b}" for i, ch in enumerate(letters)}',
       check='''
       from math import log2
       from collections import Counter as C
       def total(t):
           return sum(len(codes(t)[ch]) for ch in t)
       assert codes("aaaa") == {"a": "0"}
       assert total("abracadabra") == 23, total("abracadabra")
       assert total("mississippi") == 21
       k = codes("the quick brown fox jumps over the lazy dog")
       assert not any(a != b and k[b].startswith(k[a]) for a in k for b in k), "one code is the beginning of another"
       t = "aaaaaaaabbbbccd"
       e = sum(n * log2(len(t) / n) for n in C(t).values())
       assert e <= total(t) < e + len(t)
       ''',
       why='The two rarest characters are joined first, so they end up deepest in the tree and get the longest codes. No code is the beginning of another, because characters sit only at the ends of branches. That is why no separators are needed.'),
    P('Huffman has one weakness. A symbol costs at least one whole bit, even if it is almost certain and therefore worth a tenth of one. **Arithmetic coding** gives the entire message a single number instead. Its successors, called ANS, sit in Zstandard, in Apple’s LZFSE and in JPEG XL.'),
    LAB('arith', 'Encode a text in which one letter is very common and compare the length with Huffman’s and with the entropy.'),
    H2('LZ77: replace repeats with references', 'lz'),
    P('The second idea is as old as lazy writing. If a passage has occurred before, do not repeat it. Write “go back 12 characters and copy 7”.'),
    LAB('lz77', 'Step through a text with a repetition and watch the pairs of distance and length appear. Then find a text in which the copy overlaps itself.'),
    EX('codes-ex-lz', 'Unpack', 'py',
       'A compressed text is a list. Each entry is either a string, which is taken as it is, or a pair `(distance, length)`: go back `distance` characters in what you have written so far and copy `length` characters. The length may be greater than the distance. Then the copy reads characters it has only just written. Write `unpack(parts)`, and raise `ValueError` if a distance is 0 or reaches back before the beginning.',
       '''
       def unpack(parts):
           out = []
           for part in parts:
               if isinstance(part, str):
                   out.extend(part)
                   continue
               distance, length = part
               if not 1 <= distance <= len(out):
                   raise ValueError("points outside the text")
               for _ in range(length):
                   out.append(out[-distance])
           return "".join(out)
       ''',
       hints=['Copy one character at a time. Then the overlapping case works by itself.', '`out[-distance]` is the character that many places back.'],
       starter='def unpack(parts):\n    text = ""\n    for part in parts:\n        if isinstance(part, str):\n            text += part\n        else:\n            distance, length = part\n            text += text[-distance:][:length]\n    return text',
       check='assert unpack(["the cat and ", (12, 4), "dog"]) == "the cat and the dog"\nassert unpack(["ab", (2, 14)]) == "ab" * 8\nassert unpack(["-", (1, 9)]) == "-" * 10\nassert unpack([]) == ""\nfor bad in [[(1, 1)], ["ab", (3, 1)], ["ab", (0, 2)]]:\n    try:\n        unpack(bad)\n    except ValueError:\n        continue\n    raise AssertionError(bad)',
       why='A copy may read what it has just written. The pair `(1, 100)` after a single `a` therefore means one hundred more of them. The check of the distance matters: without it, a damaged file makes the program read memory it should not.'),
    P('The check in that exercise is not a formality. Forgetting it in a language without bounds checks has led to serious holes in real unpackers.'),
    P('First replace repetitions, then give frequent things short codes: that is **DEFLATE**, the method inside ZIP, gzip and PNG since the early 1990s. Zstandard and Brotli do the same with better parts.'),
    TABLE(['Wrapper', 'Header', 'Trailer', 'Typical use'], [
        ['Raw DEFLATE', 'None', 'None', 'Inside ZIP archive entries'],
        ['zlib', '2 bytes (`CMF`, `FLG`; e.g. `78 DA`, divisible by 31)', '4-byte big-endian Adler-32 checksum', 'PNG `IDAT` chunks'],
        ['gzip', 'At least 10 bytes starting `1F 8B 08` (method 8 = DEFLATE); tools such as `gzip` may store the file name here too', '4-byte CRC-32 and 4-byte size mod 2^32 (little-endian)', '`.gz` files, `.tar.gz`'],
    ], 'Three wrappers around DEFLATE'),
    RUN('''
    import bz2, zlib, random
    random.seed(1)
    samples = {
        "server log": "".join(f"2026-12-22 10:{m:02}:{s:02} GET /status 200 {random.randrange(90, 99)} ms\\n" for m in range(60) for s in range(0, 60, 3)).encode(),
        "random bytes": random.randbytes(40_000),
        "one letter": b"A" * 40_000,
    }
    samples["the log again, packed"] = zlib.compress(samples["server log"], 9)
    for name, data in samples.items():
        print(f"{name:22} {len(data):>7,}  zlib {len(zlib.compress(data, 9)):>6,}  bzip2 {len(bz2.compress(data)):>6,}")
    '''),
    P('Random data do not get smaller, and packed data look nearly random. The packed log above still shrinks from 3,970 to 3,538 bytes on a second pass, because a zlib stream still has a header, a checksum and some leftover structure. A second pass is not a method you can count on, and encrypted data look random, so compress **before** encrypting. One caution: if an attacker can mix their own text into a secret and see how long the packed and encrypted result is, the length gives the secret away, letter by letter. That attack on the web was called CRIME, and it is why TLS, the encryption of a web connection, no longer compresses.'),
    LAB('bwt', 'A trick that looks like magic: sort all rotations of a text, keep only the last column, and still get the original back. The letters now stand in groups.'),
    H2('Lossy compression: leaving out what nobody will miss', 'lossy'),
    P('Everything so far returns exactly what went in. For pictures, sound and video that is not necessary. You may drop what an eye or ear does not notice, and that brings another factor of ten. [Sound](#sound/smaller) shows what an ear does not notice.'),
    LAB('jpeg', 'Pull the quality down slowly. Find the point at which the numbers have mostly become zero and the picture still looks right, and then the point at which you see blocks.'),
    P('JPEG describes each block of 8 by 8 pixels as a mixture of patterns and rounds their weights, and what it rounds to zero is gone. Every save rounds again, so keep the original; [Digital Images](#images/jpeg) shows the steps.'),
    LAB('interframe', 'Move the camera and see how little has to be stored: “this block, but four pixels further left”. Then let a new object appear.'),
    P('That is why a video call of a person sitting still needs little data, why it breaks into blocks when somebody throws confetti, and why jumping to an arbitrary place in a film takes a moment. The player has to go back to the last complete picture. A real encoder usually stores a new object as a few blocks coded on their own inside a predicted frame (a P-frame), and starts a fresh complete picture at a cut or at a regular spacing. [Video](#video/key-frames) says which pictures a player can start from.'),
    H2('Check digits and checksums: noticing damage', 'checks'),
    P('Now the opposite direction. We add something, so that errors show. The simplest example is on the back of every package. The last digit of a barcode is not information. It is calculated from the others.'),
    LAB('barcode', 'Change one digit: caught. Swap two neighbours: caught, except for certain pairs. Find such a pair and work out why.'),
    EX('codes-ex-luhn', 'Check a card number', 'py',
       'Payment cards use the **Luhn** check. From the right: every second digit, starting with the second from the right, is doubled, and if that gives more than 9, subtract 9. Add up everything. The number is valid if the sum ends in 0. Write `luhn(number)` for a string that may contain spaces.',
       '''
       def luhn(number):
           digits = [int(c) for c in number if c.isdigit()]
           total = 0
           for i, d in enumerate(reversed(digits)):
               if i % 2:
                   d = d * 2 - 9 if d > 4 else d * 2
               total += d
           return len(digits) > 1 and total % 10 == 0
       ''',
       hints=['Go through the digits from the right with `reversed`, so that the position does not depend on the length.'],
       starter='def luhn(number):\n    digits = [int(c) for c in number if c.isdigit()]\n    return sum(digits) % 10 == 0',
       check='assert luhn("4539 1488 0343 6467")\nassert not luhn("4539 1488 0343 6476") and not luhn("4539 1488 0343 6468")\nassert luhn("79927398713") and not luhn("79927398710")\nassert luhn("0 0") and not luhn("0")\nassert luhn("90") == luhn("09"), "swapping 0 and 9 is the one swap Luhn misses"',
       why='Doubling every second digit catches every single wrong digit and almost every swap of two neighbours. It is protection against typing mistakes and not against fraud, since anybody can calculate a number that passes.'),
    P('A check digit is made for people. For cables and disks we need something that also catches bursts of errors. A **CRC** treats the data as one enormous binary number, divides it by a fixed one, and sends the remainder along. CRC-32 is the 32-bit form you already met behind every PNG chunk.'),
    LAB('crc32', 'Feed bytes into the register, then flip a single bit at the start and compare the results.'),
    RUN('''
    import zlib

    def crc32(data):
        rest = 0xFFFFFFFF
        for byte in data:
            rest ^= byte
            for _ in range(8):
                rest = rest >> 1 ^ (0xEDB88320 if rest & 1 else 0)
        return rest ^ 0xFFFFFFFF

    print(f"{crc32(b'123456789'):08x} {zlib.crc32(b'123456789'):08x}")
    a, b = b"pay ari   10 crowns", b"pay ari 9010 crowns"
    print(f"{crc32(a):08x} {crc32(b):08x}")
    '''),
    CALLOUT('warn', 'A checksum is not a seal', 'A CRC protects against accidents. Anybody can change the message **and** compute the new checksum, and can even choose a change that leaves the CRC as it was. Against people you need a key: see [Hashing and MACs](#crypto-hashing).'),
    P('A **MAC** (message authentication code) is a check that needs that key: without the key nobody can compute a matching value. HMAC is a MAC built from a hash. A signature does a related job with a pair of keys, and belongs to a later part.'),
    H2('Error correction: repairing damage', 'repair'),
    P('If you notice an error, you can ask again. A space probe four hours away cannot. Richard Hamming was annoyed in the 1940s that the computer stopped at every weekend error while he was away, and invented a code that finds the error by itself.'),
    LAB('hamming', 'Flip any one of the seven bits. The three checks, read as a binary number, name its position. Then flip two and see the code “repair” the wrong one.'),
    P('The memory in servers works like this: one flipped bit is repaired, two are at least noticed. [Hardware](#hardware/modules) shows where such memory sits.'),
    P('For scratches and holes, where many neighbours are lost at once, there is **Reed–Solomon**. Put your numbers on a curve and send a few more points of it than you need. Any sufficient number of points brings the curve back, no matter which ones are missing.'),
    LAB('reedsolomon', 'Scratch away as many symbols as were added. All fine. Then one more.'),
    LAB('qrcode', 'See all of this together in one picture: data, correction, and a mask that keeps the pattern even. Type your own digits.'),
    P('Print a QR code, cover a corner of it with your thumb and scan it. It works. The same mathematics sits in DVDs, in satellite links, in storage systems that survive the loss of two disks, and in [secret sharing](#crypto-modern/sharing), where the points are handed to different people.'),
    TABLE(['You want to', 'Use', 'Added'], [
        ['catch typing mistakes', 'a check digit', '1 digit'],
        ['catch damage in transit', 'CRC-32', '4 bytes'],
        ['repair single bits', 'Hamming, ECC memory', '8 bits per 64'],
        ['repair lost pieces', 'Reed–Solomon', 'as much as you may lose'],
        ['detect tampering', 'HMAC (a MAC built from a hash) or a signature', '32 bytes, 64 or more for a signature, and a key'],
    ]),
    H2('Varints and framing: where does a number end?', 'framing'),
    P('The last kind of code answers a small question that every protocol has to answer. If numbers have different lengths, how does the reader know where one ends?'),
    LAB('varint', 'Type 127, then 128. Then a negative number, and look at what zigzag does for it.'),
    LAB('cobs', 'Send data full of zeros and still use zero as the end mark. The cost is one byte per 254.'),
    P('You will see varints in [Protocol Buffers](#webproto/grpc), in databases, in WebAssembly and in QUIC.'),
    POSTER('png', 'Nearly everything from this chapter in one small file: chunks with a length in front, DEFLATE inside, a CRC behind each. Find the three.'),
    H2('Practice', 'practice'),
    CHECK('codes-check', 'Check your understanding',
          Q('Can any program make every file smaller?', [('No, some files must get longer', True), ('Yes, with enough computing time', False)], 'There are fewer short files than long ones, so not every long file can have a short one of its own.'),
          Q('In which order do you compress and encrypt?', [('Compress, then encrypt', True), ('Encrypt, then compress', False)], 'Encrypted data look random and cannot be compressed.'),
          Q('A file has the right CRC-32. What do you know?', [('It was probably not damaged by accident', True), ('Nobody changed it on purpose', False)], 'Anybody can compute a CRC.'),
          Q('You add four Reed–Solomon symbols to a block. How many missing symbols can you restore, if you know which ones are missing?', [('4', True), ('2', False), ('8', False)], 'If you do not know where the errors are, it is two: half of the information goes into finding them.')),
    PROJECT('codes-project', 'Your own compressor', 'intermediate', 90, ['compression', 'binary files', 'testing'],
            H3('Pack'), P('Combine the two ideas: find repetitions of at least four characters within the last 4,000, then write a file. Use one marker byte for “text follows” and one for “copy”, and varints for the lengths.'),
            H3('Unpack and compare'), P('Write the other direction, with all checks. Test with 200 random files, an empty one, and one of a million equal bytes: what comes out must be what went in.'),
            H3('Measure'), P('Compare with `gzip -9` on a log file, a picture and a book. You will lose. Where does the difference come from?')),
    H2('See it for real: tools on your Mac', 'real'),
    SH('''
    brew install zstd qrencode
    cp /usr/share/dict/words . && for t in "gzip -9" "bzip2 -9" "xz -9" "zstd -19"; do printf '%-9s ' "$t"; $=t -c < words | wc -c; done
    cksum -o 3 words && shasum -a 256 words               # -o 3: the CRC-32 that ZIP and PNG use, in decimal
    qrencode -t ansiutf8 -l H 'https://example.com'        # -l H: a third of it may be destroyed
    '''),
    P('`$=t` splits the text into words, which zsh does not do by itself. The [Zstandard documentation](https://facebook.github.io/zstd/) has a chart of speed against size, and the site [Reed–Solomon codes for coders](https://en.wikiversity.org/wiki/Reed%E2%80%93Solomon_codes_for_coders) builds a complete QR decoder in Python.'),
    H2('Compression codecs', 'codec-files'),
    P('Here are the six single-stream compression formats in this book, byte by byte. The earlier sections explain [LZ77 and DEFLATE](#codes/lz) and [command-line tools](#codes/real), and Format Explorer also has an interactive lab for [XZ](#posters/explorer-xz). Pick any format below to open its map, samples, reading tour, specification and web references.'),
    TABLE(['Format', 'Extension', 'Stream and integrity check'], [
        ['gzip', '.gz, .tgz', 'Header with optional name and comment, DEFLATE stream, CRC-32 and ISIZE trailer (RFC 1952)'],
        ['LZMA', '.lzma, .tlz', '13-byte header (coder properties, dictionary size, unpacked size) and raw range-coded stream; no magic or checksum'],
        ['XZ', '.xz, .txz', 'Stream header, LZMA2 blocks with filter chains and check (CRC-32, CRC-64 or SHA-256), block index and footer'],
        ['BZIP2', '.bz2', 'Bit-packed `BZh` stream of Burrows–Wheeler and Huffman blocks with block and stream CRC-32'],
        ['LZ4', '.lz4', 'Frame header, literal-and-match blocks, zero end mark and optional XXH32 checksums'],
        ['Zstandard', '.zst', 'Frame header, raw/RLE/compressed blocks and optional XXH64 content checksum (RFC 8878)'],
    ]),
    SHELF('codes#codec-files', about='Open gzip, LZMA, XZ, BZIP2, LZ4 or Zstandard to inspect its bytes, samples, reading tour, specification, questions and patterns.'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('You have seen what can be done with bytes that somebody else made. Next: [Sound: From Air to Numbers](#sound) shows how a wave in the air becomes such bytes. Later, in [How Networks Work](#networks), the codes of this chapter are at work in every packet.'),
]

CHAPTER = chapter('codes', 'Codes: Shorter, Safer, Repairable',
                  'Compression, checksums and error correction, from Huffman’s tree to the QR code under your thumb.', 'formats', 125,
                  ['Estimate how far a text can be compressed', 'Build a Huffman code and unpack an LZ77 stream', 'Choose between a check digit, a CRC and a MAC', 'Explain how a damaged QR code can still be read'],
                  blocks, [('entropy (information)', "the average information per symbol, a lower limit for lossless compression; for a file's bytes it runs from 0 to 8 bits per byte and is high for compressed, encrypted and random data"),
                           ('lossless compression', 'compression that returns exactly the original'),
                           ('lossy compression', 'compression that drops details a person is unlikely to notice'),
                           ('Huffman code', 'a code with short words for frequent symbols, none of which begins another'),
                           ('LZ77', 'replacing a repeated passage by a distance and a length'),
                           ('CRC', 'a checksum that is the remainder of a division, good against accidental damage'),
                           ('error-correcting code', 'a code with enough redundancy to repair damage'),
                           ('Reed–Solomon', 'an error-correcting code that restores lost symbols from any sufficient number of others'),
                           ('varint', 'a number stored in as many bytes as it needs, with a mark that says whether more follow')],
                  part='found', file='02b-codes.gm',
                  needs=['structures', 'formats', 'py-basics'],
                  summary=['Entropy is the average surprise per symbol, and no lossless code can go below it. Huffman coding gives frequent symbols short codes, none of which begins another.',
                           'LZ77 replaces a repeated passage with a distance and a length. DEFLATE does that first and then Huffman coding.',
                           'A check digit and a CRC notice accidental damage. A CRC is not a seal: anybody can recompute it. A MAC needs a key.',
                           'Hamming codes repair one flipped bit. Reed–Solomon restores lost symbols from any sufficient number of others, which is how a scratched QR code can still be read.'])
