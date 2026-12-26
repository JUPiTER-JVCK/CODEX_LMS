from lib import *
import corkami

# Cryptography part, section "Algorithms", after Hashing and MACs. What "MD5 and SHA-1 are broken" means in practice: how collisions are
# built, the two kinds of attack, how a collision becomes two files that show different things, and how to detect and avoid them.
# Built on corkami/collisions by Ange Albertini and Marc Stevens; the pairs are theirs (data/corkami/coll, see NOTICE.md).

PNG_A, PNG_DIFF = corkami.pair('coll/md5-1.png', 'coll/md5-2.png')
PDF_A, PDF_DIFF = corkami.pair('coll/md5-1.pdf', 'coll/md5-2.pdf')
UC1, UC2 = corkami.b64('coll/uc-png-1.bin'), corkami.b64('coll/uc-png-2.bin')

PAIRS = [
    corkami.trace('wang', 'Wang 2004 (MD5)', 'md5', 'coll/wang1.bin', 'coll/wang2.bin',
                  'The first MD5 collision ever published (Wang, Feng, Lai and Yu, 2004): two 128-byte messages, two blocks each. The states differ after block 0 and meet again after block 1.'),
    corkami.trace('fastcoll', 'FastColl (MD5)', 'md5', 'coll/fastcoll-1.bin', 'coll/fastcoll-2.bin',
                  'Marc Stevens\' **FastColl** (2009) finds a collision like Wang\'s in a few seconds on a laptop. The differences sit at fixed places and flip whole high bits: you cannot choose them.'),
    corkami.trace('unicoll', 'UniColl (MD5)', 'md5', 'coll/unicoll-1.bin', 'coll/unicoll-2.bin',
                  '**UniColl** (Stevens, 2012) is slower, minutes not seconds, but its difference is tiny and predictable: **+1 in byte 9 of the first block, −1 in byte 9 of the second**, and the first bytes of the block can be text you chose ("Here is my prefix").'),
    corkami.trace('cpc', 'Chosen prefix (MD5)', 'md5', 'coll/cpc-yes.bin', 'coll/cpc-no.bin',
                  'A **chosen-prefix** collision (HashClash): the files start with *different* content ("yes" and "no"), so the states differ from block 0. Nine computed blocks pull the two states back together.'),
    corkami.trace('shattered', 'SHAttered 2017 (SHA-1)', 'sha1', 'coll/shattered-1.bin', 'coll/shattered-2.bin',
                  'The first SHA-1 collision (Stevens, Bursztein, Karpman, Albertini and Markov, 2017): an identical PDF prefix of three blocks, then two collision blocks that differ in many bits. Cost: about 6 500 CPU-years and 110 GPU-years.'),
    corkami.trace('shambles', 'SHA-1 is a Shambles 2020', 'sha1', 'coll/shambles-1.bin', 'coll/shambles-2.bin',
                  'The first **chosen-prefix** SHA-1 collision (Leurent and Peyrin, 2020): two different prefixes, joined after the computed blocks. They used it to make two PGP keys with different names share one SHA-1 signature.'),
]

blocks = [
    P('''[Hashing and MACs](#crypto-hashing) said that MD5 and SHA-1 are **broken** because collisions can be found. This chapter shows what that sentence means in bytes. You will verify a real collision yourself, watch the hash's internal state as two different inputs converge, learn the two kinds of attack and how long each takes, and then see how researchers turn
    two colliding blocks of noise into **two meaningful files**, two images or two PDFs that show different things, with the same MD5. Then: where this has been used in the real world, and how to detect it.'''),
    P('''The ideas and the sample files come from [corkami/collisions](https://github.com/corkami/collisions), Ange Albertini and Marc Stevens' guide to exploiting hash collisions. It is worth reading in full once you have finished here. You will also need [File Formats](#formats): every trick below is a file-format trick.'''),

    H2('Verify a collision', 'verify'),
    P('''In 2004 Xiaoyun Wang and her colleagues published two 128-byte messages with the same MD5 digest. Here they are, as hex. They differ in six bytes. Run it:'''),
    RUN('''
    import hashlib

    m1 = bytes.fromhex(
        "d131dd02c5e6eec4693d9a0698aff95c2fcab58712467eab4004583eb8fb7f89"
        "55ad340609f4b30283e488832571415a085125e8f7cdc99fd91dbdf280373c5b"
        "d8823e3156348f5bae6dacd436c919c6dd53e2b487da03fd02396306d248cda0"
        "e99f33420f577ee8ce54b67080a80d1ec69821bcb6a8839396f9652b6ff72a70")
    m2 = bytes.fromhex(
        "d131dd02c5e6eec4693d9a0698aff95c2fcab50712467eab4004583eb8fb7f89"
        "55ad340609f4b30283e4888325f1415a085125e8f7cdc99fd91dbd7280373c5b"
        "d8823e3156348f5bae6dacd436c919c6dd53e23487da03fd02396306d248cda0"
        "e99f33420f577ee8ce54b67080280d1ec69821bcb6a8839396f965ab6ff72a70")

    print("bytes that differ:", [i for i in range(len(m1)) if m1[i] != m2[i]])
    print("MD5    ", hashlib.md5(m1).hexdigest(), hashlib.md5(m2).hexdigest())
    print("SHA-256", hashlib.sha256(m1).hexdigest()[:32], hashlib.sha256(m2).hexdigest()[:32])

    suffix = b"anything at all, as long as both get the same"
    print("MD5 + suffix", hashlib.md5(m1 + suffix).hexdigest() == hashlib.md5(m2 + suffix).hexdigest())
    '''),
    P('''Two different inputs, one MD5. SHA-256 tells them apart at once. The last line is the property every attack below depends on: **after a collision, appending the same bytes to both keeps them colliding.** To see why, look inside the hash.'''),

    H2('Inside the hash: why collisions spread', 'inside'),
    P('''MD5, SHA-1 and SHA-2 are **Merkle–Damgård** hashes ([Hashing and MACs](#crypto-hashing) introduced the shape). They cut the message into 64-byte blocks and keep a small running state, the **chaining value** (128 bits for MD5, 160 for SHA-1). Each block is mixed into the state by a compression function; the digest is simply the state after the last block, padding included.'''),
    ASCII('''
      file 1:   IV ─▶ ⟪c:f⟫ ─▶ s1 ─▶ ⟪c:f⟫ ─▶ ⟪r:s2⟫  ─▶ ⟪c:f⟫ ─▶ ⟪g:s3⟫ ─▶ ⟪c:f⟫ ─▶ ⟪g:s4⟫ ─▶ … ─▶ ⟪g:digest⟫
                      ▲          ▲           ▲          ▲
                   prefix   ⟪r:collision 1⟫ ⟪r:collision 2⟫  suffix
                   ⟪d:(same)⟫    ⟪r:(differs)⟫   ⟪r:(differs)⟫   ⟪d:(same)⟫
      file 2:   IV ─▶ ⟪c:f⟫ ─▶ s1 ─▶ ⟪c:f⟫ ─▶ ⟪r:s2'⟫ ─▶ ⟪c:f⟫ ─▶ ⟪g:s3⟫ ─▶ ⟪c:f⟫ ─▶ ⟪g:s4⟫ ─▶ … ─▶ ⟪g:digest⟫

      ⟪d:The attack computes two pairs of blocks that steer s1 to the same s3 by two routes.⟫
      ⟪d:From s3 on, the inputs are equal, so the states stay equal, whatever follows.⟫
    '''),
    P('''In symbols: if `H(A) = H(B)` and `A`, `B` have the same length, then `H(A ‖ C) = H(B ‖ C)` for **any** suffix `C`. Below are six real colliding pairs. Each row is one 64-byte block and the state after it, for both inputs; digits that differ are marked. Click a row to compare the bytes, and type a suffix to append to both.'''),
    WIDGET('mdtrace', pairs=PAIRS, pick='unicoll'),
    P('''Notice how few bytes differ, and where: always inside the **collision blocks**, never in the prefix or suffix. Each attack has its own **difference mask**, the pattern of bits that must differ for its mathematics to work. FastColl flips the top bit of a few bytes at fixed positions; UniColl changes one byte by exactly one. That predictability is what lets UniColl be aimed at a length field or a digit inside a file.'''),

    H2('Two kinds of collision', 'kinds'),
    ASCII('''
      ⟪b:identical prefix⟫ (FastColl, UniColl, SHAttered): one prefix, chosen once, shared by both files
      ┌────────────────────┬──────────────┐
      │ prefix P           │ ⟪r:collision A⟫  │ ─▶ H(P ‖ A) ⟪g:= ⟫H(P ‖ B)
      ├────────────────────┼──────────────┤
      │ prefix P           │ ⟪r:collision B⟫  │
      └────────────────────┴──────────────┘

      ⟪b:chosen prefix⟫ (HashClash, Shambles): two different prefixes, chosen by the attacker
      ┌────────────────────┬─────────────────────────────────┐
      │ prefix P           │ ⟪r:birthday bits ‖ near-collisions⟫ │ ─▶ H(P ‖ X) ⟪g:= ⟫H(Q ‖ Y)
      ├────────────────────┼─────────────────────────────────┤
      │ prefix Q (other)   │ ⟪r:birthday bits ‖ near-collisions⟫ │
      └────────────────────┴─────────────────────────────────┘
    '''),
    P('''An **identical-prefix** collision makes two files that start the same and differ only in the computed blocks, so the *content* has to be in both files and the blocks only *select* which part a reader sees. A **chosen-prefix** collision is far stronger: the two files can start with anything at all, for example two certificates with different names, and the attack computes blocks that make the states meet.
    It costs much more, because it first has to bring two unrelated states close (a birthday search), then cancel the remaining difference block by block.'''),
    TABLE(['Attack', 'Hash', 'Kind', 'Year', 'Time (on the hardware of its day)', 'Blocks', 'What you control'], [
        ['Wang et al.', 'MD5', 'identical prefix', '2004', 'about an hour on a cluster', '2', 'the prefix'],
        ['**FastColl** (Stevens)', 'MD5', 'identical prefix', '2009', '**seconds** on a laptop', '2', 'the prefix; the differences are fixed and random-looking'],
        ['**UniColl** (Stevens)', 'MD5', 'identical prefix', '2012', 'minutes to an hour', '2', 'the prefix, plus the start of the first block; the difference is +1 on byte 9'],
        ['**HashClash** (Stevens)', 'MD5', 'chosen prefix', '2007 to 2009', 'hours to days on a few GPUs', '9 or more', 'both prefixes entirely'],
        ['**SHAttered**', 'SHA-1', 'identical prefix', '2017', '≈ 6 500 CPU-years + 110 GPU-years', '2', 'the prefix'],
        ['**Shambles** (Leurent, Peyrin)', 'SHA-1', 'chosen prefix', '2020', 'about two months on 900 GPUs, tens of thousands of dollars of rented time', 'many', 'both prefixes'],
    ], 'Collision attacks you can run, or that someone has run'),
    P('''The trend is the lesson. MD5 went from "theoretical weakness" (1996) to "collisions in seconds" (2009). SHA-1 was deprecated in 2011, publicly collided in 2017, and fell to chosen-prefix attacks in 2020. Attacks only get cheaper, because computing does.'''),

    H2('Exploiting a collision: from noise to two meaningful files', 'exploit'),
    P('''A collision is two blocks of noise. To make it *useful*, the noise has to sit somewhere a file format ignores, and the one byte that differs has to change what the reader does. With UniColl the trick is to put the difference in a **length field**:'''),
    ASCII('''
      ┌──────────────┬───────────────────────────┬────────────────┬───────────┬───────────┐
      │ prefix       │ ⟪r:collision blocks⟫ (128 B)  │ skip-chunk     │ ⟪m:content B⟫ │ ⟪g:content A⟫ │
      │ (header and  │ a chunk starts here; its  │ header         │           │           │
      │ alignment)   │ length is ⟪r:L⟫ or ⟪r:L + 256⟫    │                │           │           │
      └──────────────┴───────────────────────────┴────────────────┴───────────┴───────────┘
                                                 └─────── identical in both files ────────┘
      ⟪g:file 1⟫: length L        → the chunk ends early → the skip chunk jumps over B → reads ⟪g:A⟫
      ⟪m:file 2⟫: length L + 256  → the chunk swallows the skip header               → reads ⟪m:B⟫ and stops
    '''),
    P('''Both files contain **both** contents. The prefix, the collision and the suffix are computed once; after that, you can put *any* two images in the suffix and the MD5s still match, with no new computation. That is what makes UniColl collisions "reusable". Here is a real pair from corkami: a PNG with a green circle and a PNG with a red cross. Switch between them:'''),
    WIDGET('collswitch', kind='png', a=corkami.b64(PNG_A), diff=PNG_DIFF, names=['md5-1.png', 'md5-2.png']),
    P('''The `cOLL` chunk's length is `0x71` (113) in one file and `0x171` (369) in the other, because the UniColl +1 lands on the third byte of the length. The PNG specification requires `IHDR` to be the first chunk, and these files put two chunks before it to align the collision, so strict decoders, including the one in Chromium-based browsers, refuse them; the widget shows the image each file's chunk walk reaches.
    Tolerant viewers open them as they are. The same idea works in any format with a skippable, length-prefixed piece: JPEG comments (`FF FE`), MP4 `free` boxes, GIF comment blocks.'''),
    P('''PDF is easier still, because it is text and forgiving. The collision block hides inside a PDF comment, and the +1/−1 lands on **a digit in the catalog**: `/Pages 3 0 R` in one file, `/Pages 2 0 R` in the other. Both page trees are in both files; each catalog points at a different one:'''),
    WIDGET('collswitch', kind='pdf', a=corkami.b64(PDF_A), diff=PDF_DIFF, names=['md5-1.pdf', 'md5-2.pdf'], title='Two PDFs, one MD5'),
    TABLE(['Format', 'How the collision selects the content', 'Attack'], [
        ['PNG', 'the length of an ancillary chunk: short in one file, long enough to swallow a skip chunk in the other', 'UniColl'],
        ['JPEG', 'the length of a comment segment (`FF FE`): the same trick as PNG', 'UniColl (FastColl with more work)'],
        ['PDF', 'a digit in an object reference: `/Pages 3 0 R` or `2 0 R`', 'UniColl'],
        ['GIF', 'comment sub-block lengths; also used to build an animated GIF that shows its own MD5', 'FastColl, UniColl'],
        ['MP4 and other ISO media', 'the size of a `free` box', 'UniColl'],
        ['Windows PE, ELF', 'two programs that compare a collision block and branch; or different headers via chosen prefix', 'FastColl, HashClash'],
        ['Any two files', 'append computed blocks to two arbitrary prefixes', 'HashClash (MD5), Shambles (SHA-1)'],
    ], 'How collisions are steered in common formats'),
    CALLOUT('note', 'Polyglots meet collisions',
            '''Combine this with the polyglots of [File Formats](#formats) and it gets stranger: corkami shows **pileups**, a single collision shared by a PNG, a PDF, a PE and an MP4 at once, and **hashquines**, files that display their own MD5 (a GIF that shows its digest one digit at a time, each digit chosen by a separate collision). None of these need new cryptanalysis, only careful layout.'''),

    H2('Build your own colliding PNGs', 'build'),
    P('''Because the collision blocks are reusable, you can make your own pair from the 192-byte UniColl prefix pair in corkami's workshop, with no cryptography at all: only chunk layout. In file 1 the `cOLL` chunk ends exactly at byte 192; in file 2 it is 256 bytes longer and ends at `0x1C0`. You supply the bytes after 192 (identical in both files).'''),
]

blocks += [

    H2('Where collisions have been used', 'history'),
    TABLE(['Year', 'What happened', 'Collision'], [
        ['2004', 'Wang, Feng, Lai and Yu publish the first MD5 collision', 'identical prefix'],
        ['2008', 'A rogue certificate authority: researchers (Stevens, Sotirov, Appelbaum, Lenstra and others) used 200 PlayStation 3s to forge an intermediate CA certificate (a certificate that a root authority has authorised to issue further certificates) that a real CA had, in effect, signed with MD5', 'chosen prefix (MD5)'],
        ['2012', '**Flame**, state-sponsored malware, spread by posing as Windows Update, signed with a code-signing certificate forged from a Microsoft licensing certificate that still used MD5, by a previously unknown chosen-prefix variant', 'chosen prefix (MD5)'],
        ['2017', '**SHAttered**: two PDFs with one SHA-1; the WebKit project\'s Subversion repository broke when someone committed them as a test', 'identical prefix (SHA-1)'],
        ['2020', '**SHA-1 is a Shambles**: two PGP keys with different user IDs whose certifications share a SHA-1, enough to impersonate someone in the web of trust (GnuPG\'s model, in which users sign each other\'s keys instead of relying on a certificate authority); GnuPG then stopped trusting SHA-1 identity signatures made after early 2019', 'chosen prefix (SHA-1)'],
    ], 'Collisions in the real world'),
    P('''Several of these collisions were turned into forged **signatures**; Wang’s first collision and the SHAttered PDFs were demonstrations, and the repository case was a hash clash in version control. A signature signs a hash ([Digital Signatures](#crypto-signatures)), so if two documents share a hash, a signature on one is a valid signature on the other. The innocent document is shown to the signer; the malicious one is used afterwards. That is why collision resistance matters for certificates ([Digital Certificates and PKI](#crypto-pki)), code signing and version control, and much less for, say, a checksum on a download page whose *publisher* you trust.'''),
    TABLE(['Use of the hash', 'Does an MD5 or SHA-1 collision hurt?', 'Why'], [
        ['Signing documents, certificates, code', '**yes, directly**', 'the attacker prepares both documents, so a chosen-prefix collision gives a valid signature on the bad one'],
        ['Version control (Git, Subversion)', '**yes**', 'two different files with one ID can be swapped, or confuse deduplication'],
        ['Deduplication, caches, "is this file known malware?"', '**yes**', 'a harmless file and a malicious one get the same ID'],
        ['Checking a download against the publisher\'s digest', 'not by collision alone', 'needs a *second preimage* for a file the attacker did not make, which is still infeasible for MD5, unless the attacker made the original'],
        ['Password storage, HMAC', 'not by collision', 'HMAC-MD5 is not broken by collisions, but use HMAC-SHA-256 anyway; MD5 is far too fast for passwords'],
    ], 'When a collision matters'),

    H2('Detecting collisions, and what to use instead', 'detect'),
    P('''Collision attacks leave fingerprints: the near-collision blocks follow the attack's difference path, and the internal states pass through improbable values. Marc Stevens' **counter-cryptanalysis** turns this into a check: `detectcoll` (and its SHA-1 sibling, `sha1collisiondetection`) hashes a file and reports whether any block looks like half of a known attack, *from one file alone*.
    After SHAttered, **Git** switched to that library (SHA-1DC), so a repository rejects objects built with the attack, while it migrates to SHA-256 (`git init --object-format=sha256`).'''),
    TERM('''
    $ md5 md5-1.pdf md5-2.pdf
    MD5 (md5-1.pdf) = 150df5a6596a8c06a879c4b84e331c8a
    MD5 (md5-2.pdf) = 150df5a6596a8c06a879c4b84e331c8a
    $ shasum -a 1 md5-1.pdf md5-2.pdf
    9df23472eeb8f5f03265874c103b6e39bbb3157a  md5-1.pdf
    1570243bbacbf08ecbe660281ec517de4cad9e40  md5-2.pdf
    $ shasum -a 256 md5-1.pdf md5-2.pdf
    e224b26dceb63934420aa98c0d83d8a6d87ced1e74941b2da9dfeebc5649994a  md5-1.pdf
    2a65e95aa17d9cbf7494e7b364818dac9a1d3934d58d0940051edbad861fff63  md5-2.pdf
    '''),
    P('''Those are the two PDFs from the widget above (the files are in [corkami/collisions](https://github.com/corkami/collisions/tree/master/examples/free)). A different hash separates them at once. `detectcoll`, built with [HashClash](https://github.com/cr-marcstevens/hashclash), goes further: given only `md5-1.pdf`, it reports that a block is part of a collision attack. The practical rules are short:'''),
    UL('**Never use MD5 or SHA-1 where an attacker could prepare the input**: signatures, certificates, commit IDs, deduplication. Use SHA-256, SHA-3 or BLAKE2/3.',
       'Where you must handle legacy MD5 or SHA-1 (old archives, Git repositories), use a collision-detecting implementation.',
       '**Do not trust a hash to tell you what a file *shows***: two files with one hash can show different content, as the widgets proved, and one file can be read as several formats.',
       'For evidence and forensics, record **SHA-256** (and keep MD5 only for matching legacy databases).'),
]

blocks += [

    H2('Practice', 'practice'),
    EX('coll-ex-own-pngs', 'Collide two PNGs of your own', 'py',
       '''`P1` and `P2` are the two 192-byte UniColl prefixes (same MD5). `png_body(w, h, grey)` returns the chunks `IHDR`, `IDAT`, `IEND` of a small grey image. Write `collide(a, b)` that returns `(file1, file2)` such that both have the **same MD5**, a reader that walks the chunks (and skips lowercase ones) reaches image `a`'s `IHDR` in file 1 and image `b`'s in file 2.
       Use the layout from the diagram: after the prefix, the CRC of file 1's `cOLL` chunk, then a `sKIP` chunk whose data is padding up to offset `0x1C4` followed by `b`, then `a`. Print both MD5s and the image size each file shows.''',
       '''
       import base64, hashlib, struct, zlib

       P1 = base64.b64decode("%s")
       P2 = base64.b64decode("%s")

       def chunk(t, body):
           return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))

       def png_body(w, h, grey):
           raw = b"".join(b"\\x00" + bytes([grey]) * w for _ in range(h))
           return chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")

       def shown(data):                       # the size in the first IHDR a chunk walk reaches
           pos = 8
           while pos < len(data):
               length, t = struct.unpack(">I4s", data[pos:pos + 8])
               if t == b"IHDR":
                   return struct.unpack(">II", data[pos + 8:pos + 16])
               pos += 12 + length

       def collide(a, b):
           crc = struct.pack(">I", zlib.crc32(P1[0x4B:0xC0]))          # type + data of file 1's cOLL chunk
           skip = b"\\x00" * (0x1C4 - (len(P1) + 4 + 8)) + b              # pad so that b starts at 0x1C4
           suffix = crc + chunk(b"sKIP", skip) + a
           return P1 + suffix, P2 + suffix

       f1, f2 = collide(png_body(3, 1, 0), png_body(5, 2, 255))
       print(hashlib.md5(f1).hexdigest(), shown(f1))
       print(hashlib.md5(f2).hexdigest(), shown(f2))
       ''' % (UC1, UC2),
       hints=['File 1 reads: prefix, then 4 bytes of CRC (the end of `cOLL`), then the next chunk header. Make that header a `sKIP` chunk whose data covers everything up to the end of `b`.',
              'File 2\'s `cOLL` chunk ends at `0x1C0`, its CRC slot is `0x1C0` to `0x1C3`, and its next chunk starts at `0x1C4`. That is where `b` must begin, inside the data of file 1\'s `sKIP` chunk.',
              'The `sKIP` header is 8 bytes and starts at 192 + 4, so its data starts at 204; the padding is `0x1C4 - 204` bytes.'],
       why='''You just made an MD5 collision between two images you chose, in microseconds, by reusing someone else's computed blocks. That is why "MD5 is broken" is not academic: once a reusable prefix exists for a format, colliding new content in it is free. (File 2’s `cOLL` CRC is wrong because bytes `0x1C0` to `0x1C3` are zero padding, and the image starts at `0x1C4`; PNG readers treat a bad ancillary CRC as a warning, and the MD5 does not care.)''',
       starter='''
       import base64, hashlib, struct, zlib

       P1 = base64.b64decode("%s")
       P2 = base64.b64decode("%s")

       def chunk(t, body):
           return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))

       def png_body(w, h, grey):
           raw = b"".join(b"\\x00" + bytes([grey]) * w for _ in range(h))
           return chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")

       def shown(data):                       # the size in the first IHDR a chunk walk reaches
           pos = 8
           while pos < len(data):
               length, t = struct.unpack(">I4s", data[pos:pos + 8])
               if t == b"IHDR":
                   return struct.unpack(">II", data[pos + 8:pos + 16])
               pos += 12 + length

       def collide(a, b):
           return P1, P2

       f1, f2 = collide(png_body(3, 1, 0), png_body(5, 2, 255))
       print(hashlib.md5(f1).hexdigest(), shown(f1))
       print(hashlib.md5(f2).hexdigest(), shown(f2))
       ''' % (UC1, UC2),
       check='''
       a, b = png_body(7, 3, 40), png_body(2, 9, 200)
       x, y = collide(a, b)
       assert x != y, "The two files must differ"
       assert hashlib.md5(x).digest() == hashlib.md5(y).digest(), "The MD5s differ: the suffix after the 192-byte prefixes must be identical in both files"
       assert shown(x) == (7, 3), "File 1 should show image a, but a chunk walk reaches " + repr(shown(x))
       assert shown(y) == (2, 9), "File 2 should show image b, but a chunk walk reaches " + repr(shown(y))
       assert hashlib.sha256(x).digest() != hashlib.sha256(y).digest()
       '''),
    EX('coll-ex-suffix', 'The suffix still collides', 'py',
       '''Two different byte strings `m1` and `m2` already have the same MD5. Write `suffix_collides(m1, m2, suffix)` that returns whether `md5(m1 + suffix)` equals `md5(m2 + suffix)`. The chapter's Wang pair is given as `WANG1` and `WANG2`; print the result for suffix `b" anything at all"` and for `b" different lengths do not matter if both get the same"`.''',
       '''
       import hashlib

       WANG1 = bytes.fromhex(
           "d131dd02c5e6eec4693d9a0698aff95c2fcab58712467eab4004583eb8fb7f89"
           "55ad340609f4b30283e488832571415a085125e8f7cdc99fd91dbdf280373c5b"
           "d8823e3156348f5bae6dacd436c919c6dd53e2b487da03fd02396306d248cda0"
           "e99f33420f577ee8ce54b67080a80d1ec69821bcb6a8839396f9652b6ff72a70")
       WANG2 = bytes.fromhex(
           "d131dd02c5e6eec4693d9a0698aff95c2fcab50712467eab4004583eb8fb7f89"
           "55ad340609f4b30283e4888325f1415a085125e8f7cdc99fd91dbd7280373c5b"
           "d8823e3156348f5bae6dacd436c919c6dd53e23487da03fd02396306d248cda0"
           "e99f33420f577ee8ce54b67080280d1ec69821bcb6a8839396f965ab6ff72a70")

       def suffix_collides(m1, m2, suffix):
           return hashlib.md5(m1 + suffix).digest() == hashlib.md5(m2 + suffix).digest()

       for suffix in (b" anything at all", b" different lengths do not matter if both get the same"):
           print(suffix, suffix_collides(WANG1, WANG2, suffix))
       ''',
       hints=['Once the internal states match and the lengths match, MD5 processes any common tail identically.', 'Compare digests with `digest()` or hex strings; either works if you compare the same representation.'],
       why='''This is the Merkle–Damgård property every collision attack exploits: the collision is not a one-off trick but survives any shared suffix, which is why a signature on one document can bind another.''',
       starter='''
       import hashlib

       WANG1 = bytes.fromhex(
           "d131dd02c5e6eec4693d9a0698aff95c2fcab58712467eab4004583eb8fb7f89"
           "55ad340609f4b30283e488832571415a085125e8f7cdc99fd91dbdf280373c5b"
           "d8823e3156348f5bae6dacd436c919c6dd53e2b487da03fd02396306d248cda0"
           "e99f33420f577ee8ce54b67080a80d1ec69821bcb6a8839396f9652b6ff72a70")
       WANG2 = bytes.fromhex(
           "d131dd02c5e6eec4693d9a0698aff95c2fcab50712467eab4004583eb8fb7f89"
           "55ad340609f4b30283e4888325f1415a085125e8f7cdc99fd91dbd7280373c5b"
           "d8823e3156348f5bae6dacd436c919c6dd53e23487da03fd02396306d248cda0"
           "e99f33420f577ee8ce54b67080280d1ec69821bcb6a8839396f965ab6ff72a70")

       def suffix_collides(m1, m2, suffix):
           return False
       ''',
       check='''
       assert suffix_collides(WANG1, WANG2, b"tail") and suffix_collides(WANG1, WANG2, b""), "Any common suffix must keep a collision"
       assert not suffix_collides(WANG1, WANG2 + b"x", b""), "Different lengths break the property even before the suffix"
       assert hashlib.md5(WANG1).digest() != hashlib.md5(WANG2 + b"x").digest()
       assert "True" in out, "Print whether the Wang pair still collides after a suffix"
       '''),
    EX('coll-ex-matters', 'When a collision hurts', 'py',
       '''The chapter's table names several uses of a hash. Write `collision_matters(use)` that returns `True` when an MD5 or SHA-1 collision is directly dangerous for that use, and `False` when the table says collision alone is not enough or HMAC/password storage is a different story. Recognise these `use` strings: `signing`, `git`, `dedup`, `download_check`, `hmac`, `passwords`. Print one line per use in that order: the name and `True` or `False`.''',
       '''
       USES = ("signing", "git", "dedup", "download_check", "hmac", "passwords")

       def collision_matters(use):
           return use in ("signing", "git", "dedup")

       for use in USES:
           print(use, collision_matters(use))
       ''',
       hints=['Read the table headed "When a collision matters" and its **Does an MD5 or SHA-1 collision hurt?** column.', 'Treat **yes, directly** as `True`; entries that say collision alone is not enough, or point to a different kind of attack, as `False`.'],
       why='''Knowing where collisions bite (anything the attacker can prepare two versions of) saves you from both panic and complacency: Git and deduplication really are at risk, but a publisher's SHA-256 on a file you did not author is a preimage problem, not a collision.''',
       starter='''
       USES = ("signing", "git", "dedup", "download_check", "hmac", "passwords")

       def collision_matters(use):
           return True
       ''',
       check='''
       assert collision_matters("signing") and collision_matters("git") and collision_matters("dedup")
       assert not collision_matters("download_check") and not collision_matters("hmac") and not collision_matters("passwords")
       assert out.splitlines() == ["signing True", "git True", "dedup True", "download_check False", "hmac False", "passwords False"], repr(out)
       '''),
    EX('coll-ex-kind', 'Identical or chosen prefix?', 'py',
       '''Write `attack_kind(name)` that returns `"identical"` or `"chosen"` from the **Kind** column of the table "Collision attacks you can run" for: `Wang`, `FastColl`, `UniColl`, `HashClash`, `SHAttered`, `Shambles` (match those spellings). Map identical prefix to `"identical"` and chosen prefix to `"chosen"`. Print `HashClash` and `UniColl` on separate lines.''',
       '''
       def attack_kind(name):
           return "chosen" if name in ("HashClash", "Shambles") else "identical"

       for name in ("HashClash", "UniColl"):
           print(name, attack_kind(name))
       ''',
       hints=['In that table, the Kind column labels each attack as identical prefix or chosen prefix.', 'Chosen prefix means the two inputs may start with different content; identical prefix means they share a prefix until the collision blocks.'],
       why='''The kind tells you what an attacker could control: identical-prefix collisions can only *select* among content already embedded in both files, whereas chosen-prefix collisions are what forged certificates need.''',
       starter='''
       def attack_kind(name):
           return "identical"
       ''',
       check='''
       for name in ("Wang", "FastColl", "UniColl", "SHAttered"):
           assert attack_kind(name) == "identical", name
       assert attack_kind("HashClash") == attack_kind("Shambles") == "chosen"
       assert out.strip().split("\\n") == ["HashClash chosen", "UniColl identical"], repr(out)
       '''),
    CHECK('coll-checkpoint', 'Hash collisions checkpoint',
          Q('`md5(A) == md5(B)` for two different 128-byte inputs. What about `md5(A + C)` and `md5(B + C)`?', [('They differ: the suffix breaks the collision', False), ('They are equal for any suffix C', True), ('Equal only if C is a multiple of 64 bytes', False), ('It depends on C', False)],
            'Merkle–Damgård hashes carry only the state between blocks. Once the states are equal and the lengths match, identical blocks keep them equal.'),
          Q('What is the difference between an identical-prefix and a chosen-prefix collision?', [('One works on MD5, the other on SHA-1', False), ('In a chosen-prefix collision the two files can start with different content chosen by the attacker', True), ('Identical-prefix collisions are slower', False), ('There is no difference', False)],
            'Identical-prefix files share everything before the collision blocks; chosen-prefix attacks join two arbitrary prefixes, which is what forged certificates need, and cost far more.'),
          Q('How do two colliding PNGs show different images?', [('The collision blocks contain the images', False), ('One differing byte is in a chunk length, so the two files skip different chunks and reach different images, both present in both files', True), ('The PNG decoder checks the MD5', False), ('They use different compression', False)],
            'Both images are in both files; the collision only steers the reader. That is also why one prefix can be reused for any pair of images.'),
          Q('Which use of MD5 is hurt most by collisions?', [('Checking a download against a digest the publisher made', False), ('Signing certificates or code', True), ('HMAC-MD5 for message authentication', False), ('A hash table in memory', False)],
            'A signature covers a hash. If the attacker prepares two inputs with one hash, a signature on the harmless one is valid on the malicious one: the 2008 rogue CA and Flame.'),
          Q('What does `sha1collisiondetection` (used by Git) do?', [('Replaces SHA-1 with SHA-256', False), ('Computes SHA-1 and flags inputs whose blocks match a known collision attack, from one file', True), ('Compares every pair of files', False), ('Encrypts the repository', False)],
            'Counter-cryptanalysis spots the near-collision blocks the attacks need, so a forged object is rejected without needing its twin.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can now verify a collision, explain why a collision survives any common suffix, tell identical-prefix from chosen-prefix attacks and their costs, explain how one differing byte makes two files show different content, build colliding PNGs from a reusable prefix, and say where collisions are dangerous and how to detect them.'''),
    P('''For far more on collisions, read [corkami/collisions](https://github.com/corkami/collisions) and its workshop, and Marc Stevens' [HashClash](https://github.com/cr-marcstevens/hashclash) to compute your own.'''),
    P('''Next: [Symmetric Encryption](#crypto-symmetric), which ends with a cousin of this chapter: an AES-GCM ciphertext that decrypts, and authenticates, under two different keys.'''),
]

terms = [
    ('chaining value', 'the internal state a Merkle–Damgård hash carries from one block to the next; the digest is its final value'),
    ('identical-prefix collision', 'a collision between two inputs that share the same prefix and differ only in computed blocks (FastColl, UniColl, SHAttered)'),
    ('chosen-prefix collision', 'a collision between inputs with two different, attacker-chosen prefixes (HashClash, Shambles); much costlier and much more dangerous'),
    ('near-collision block', 'a computed block that brings two different hash states closer, used in sequence to reach a full collision'),
    ('difference mask', 'the pattern of bits that differ between two collision blocks, fixed by the attack'),
    ('FastColl', 'Marc Stevens\' MD5 identical-prefix collision tool (2009): seconds on a laptop'),
    ('UniColl', 'an MD5 identical-prefix attack whose blocks differ by +1 and −1 in one byte, so the difference can be aimed at a length or a digit'),
    ('HashClash', 'Marc Stevens\' framework for MD5 chosen-prefix collisions'),
    ('SHAttered', 'the first SHA-1 collision (2017), two PDFs with one SHA-1'),
    ('Shambles', 'the first SHA-1 chosen-prefix collision (2020), used to forge PGP key certifications'),
    ('pileup', 'one collision shared by several file formats at once'),
    ('hashquine', 'a file that shows its own hash, built from many collisions'),
    ('counter-cryptanalysis', 'detecting that a single file contains a collision block by recognising the attack\'s footprint (detectcoll, sha1collisiondetection)'),
]

CHAPTER = chapter('crypto-collisions', 'Hash Collisions',
                  'What "MD5 and SHA-1 are broken" means in bytes: verify a real collision, watch two hash states converge, and turn one changed byte into two PNGs or PDFs that show different things with one MD5',
                  'crypto-hashing', 50,
                  ['Verify an MD5 collision and explain, with the chaining value, why it survives any common suffix',
                   'Tell identical-prefix from chosen-prefix collisions, and know what each attack costs and lets you control',
                   'Explain how a one-byte difference in a length field makes two files show different content, and build such a pair from a reusable prefix',
                   'Say where collisions are dangerous (signatures, certificates, version control) and how they are detected and avoided'],
                  blocks, terms, level='advanced', part='sec', file='41.03a-collisions.gm',
                  needs=['crypto-hashing', 'formats', 'py-files'],
                  summary=[
                      'An MD5 collision is two different inputs with one digest. Once the internal states meet, any common suffix keeps the collision.',
                      'Identical-prefix attacks need matching starts. Chosen-prefix attacks start from different content and pull the states back together, at a higher cost.',
                      'A one-byte change in a length field can make two files show different pictures or pages with the same MD5. The colliding blocks can be reused.',
                      'Collisions hurt signatures, certificates and version control. Detect the attack footprint, and use SHA-256 or SHA-3 where an attacker can choose the input.',
                  ])
