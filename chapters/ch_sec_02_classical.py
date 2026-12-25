from lib import *

# Security part, section "Cryptography", chapter 2 of 3. Classical ciphers: substitution, transposition and the XOR cipher.
# The Caesar text, the cipher lab's Caesar tab and the "crack a Caesar cipher" exercise (same id) moved here from the old single crypto chapter.

TEXT = '''The security of a cipher must not depend on keeping the method secret. It must depend only on the key, and the key must be long and random enough that an enemy cannot guess it. Frequency analysis broke every simple substitution cipher centuries ago, because a letter that is common in the language stays common after it is replaced by another letter. The Vigenere cipher tried to hide those counts by using several shifts in turn, but a patient analyst finds the length of the key and then solves each column on its own.'''

blocks = [
    P('''[Cryptography Foundations](#crypto) named the goals, the key space and the cost of a reused nonce. Nobody protects anything real with the ciphers in this chapter, and that is exactly why they are worth an afternoon. Every idea that matters in modern cryptography shows up here in a form you can break
    with a pencil or a ten-line program: the **key space** and why a big one is not enough, how **patterns in the plaintext leak into the ciphertext**, what **known plaintext** does to a cipher, why **reusing a key** is
    fatal, and what the **XOR** operation that sits inside nearly every modern cipher really does. You will meet substitution and transposition, the two moves all ciphers are built from, break a Caesar cipher, a general substitution cipher and a
    Vigenère cipher, and then spend the second half on XOR: the XOR cipher, the one-time pad that is provably unbreakable, and the key-reuse mistake that has broken real systems.'''),

    H2('Two moves: substitute and rearrange', 'moves'),
    P('''Every cipher, ancient or modern, is some combination of two operations. **Substitution** replaces symbols with other symbols. **Transposition** keeps the symbols and changes their order. Claude Shannon named what each one contributes in 1949:
    **confusion** makes the relationship between the key and the ciphertext complicated (substitution), and **diffusion** spreads the influence of each plaintext symbol over many ciphertext symbols (transposition and mixing). A good modern cipher such as AES applies
    both, many times over: its **S-box** (substitution box) is a fixed table that replaces each byte with another, and its row shifts and column mixing are a diffusion.'''),
    TABLE(['Move', 'What changes', 'What stays', 'Examples in this chapter', 'Weakness'], [
        ['**Substitution**', 'which symbol stands for which', 'the order of symbols', 'Caesar, affine, general substitution, Vigenère, XOR', 'letter and byte *frequencies* (and patterns) show through'],
        ['**Transposition**', 'the order of symbols', 'the symbols themselves', 'rail fence, columnar', 'the symbol counts are untouched, so the text still "looks like" its language'],
    ], 'The two building blocks'),

    H2('Substitution: the Caesar cipher and its relatives', 'caesar'),
    P('''A Caesar cipher shifts every letter by a fixed amount. It has only 26 keys (25 useful ones), and worse, it keeps the *pattern* of the language:
    the most common ciphertext letter is almost certainly `e` shifted. Modern ciphers are designed so the output looks like random bytes
    whatever the input, and the key space is so large that trying every key is impossible. Break the Caesar text in the lab below.'''),
    WIDGET('cipherlab', tabs=['caesar']),
    P('''Three variations show how little changes. **ROT13** is a Caesar cipher with shift 13: because the alphabet has 26 letters, applying it twice returns the original, so one function encrypts and decrypts. Forums use it to hide spoilers, never secrets.
    **Atbash** reverses the alphabet (A↔Z, B↔Y). The **affine** cipher is `E(x) = (a·x + b) mod 26`: still one fixed letter-for-letter substitution, but with 312 keys instead of 25, because `a` must share no factor with 26.'''),
    RUN('''
    import string

    A = string.ascii_lowercase
    shift  = lambda t, k: "".join(A[(A.index(c) + k) % 26] if c in A else c for c in t.lower())
    atbash = lambda t: "".join(A[25 - A.index(c)] if c in A else c for c in t.lower())
    affine = lambda t, a, b: "".join(A[(a * A.index(c) + b) % 26] if c in A else c for c in t.lower())

    msg = "attack at dawn"
    print("caesar(3)  :", shift(msg, 3))
    print("rot13      :", shift(msg, 13), "->", shift(shift(msg, 13), 13), "(applied twice)")
    print("atbash     :", atbash(msg), "->", atbash(atbash(msg)))
    print("affine 5,8 :", affine(msg, 5, 8))
    print("valid affine multipliers:", [a for a in range(1, 26) if all(a * x % 26 != a * y % 26 for x in range(26) for y in range(x))])
    print("affine keys = 12 multipliers x 26 shifts =", 12 * 26)
    '''),

    H2('General substitution and frequency analysis', 'mono'),
    P('''Instead of shifting, give every letter its own random partner: `A→J, B→F, C→W…`. The key is now a *permutation* of the alphabet and the number of keys is 26! (26 factorial), about 4 × 10²⁶, which is
    roughly 2⁸⁸: far more than DES had. For centuries this was thought safe. It is not, because a substitution cipher is **monoalphabetic**: the same plaintext letter always becomes the same ciphertext letter, so the *counts* survive. In English, `e` is about 12.7% of letters, `t` 9.1%, `a` 8.2%; common pairs
    are `th`, `he`, `in`; one-letter words are `a` and `i`. An analyst, human or program, lines up the ciphertext letters by frequency, guesses the most common as `e`, finds a `th_` pattern and pulls the rest out like a thread. The lab lets you try it by hand: type or paste a ciphertext, and swap letter assignments until words appear.'''),
    WIDGET('classic', tab='sub'),
    RUN('''
    from collections import Counter

    TEXT = "@TEXT@"
    SUBKEY = "JFWIHYOTZSNXPQAGVLDRCBUMEK"                 # a fixed random permutation of the alphabet
    LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    plain = "".join(c for c in TEXT.upper() if c.isalpha())
    cipher = "".join(SUBKEY[LETTERS.index(c)] for c in plain)
    print("ciphertext:", cipher[:56], "...")

    # Attack 1: match letters by frequency rank, nothing else.
    by_rank = [c for c, _ in Counter(cipher).most_common()]
    guess = {c: "ETAOINSHRDLCUMWFGYPBVKJXQZ"[i] for i, c in enumerate(by_rank)}
    attempt = "".join(guess[c] for c in cipher)
    print("rank-only guess:", attempt[:56], "...")
    right = sum(a == b for a, b in zip(attempt, plain))
    print(f"letters already right: {right} of {len(plain)} ({right / len(plain):.0%}), key space was 26! = 4.0e26")
    '''.replace('@TEXT@', TEXT)),
    P('''Frequency rank alone gets about a third of the letters right on a 420-letter message, and the first words (`THE…`) are already readable. From there a human fixes the rest in minutes, and a program that scores candidate keys by how English-like the result looks (letter-pair frequencies, then climbing from key to key)
    solves a long substitution cipher in a fraction of a second. The lesson is: **a huge key space is necessary, not sufficient.** What matters is whether the *structure* of the plaintext still shows in the ciphertext.'''),
    CALLOUT('deep', 'A famous failure', '''Mary, Queen of Scots, plotted from prison in 1586 using a substitution cipher with extra symbols for common words, and her messages were read by Elizabeth I's codebreaker, Thomas Phelippes, with frequency analysis.
    The evidence he deciphered cost her her life. Four centuries later the same attack still opens a puzzle in the newspaper: every cryptogram you have solved is a monoalphabetic substitution.'''),

    H2('Polyalphabetic ciphers: Vigenère', 'vigenere'),
    P('''If counts betray a one-to-one substitution, use more than one. The **Vigenère cipher** (16th century, long called *le chiffre indéchiffrable*, "the indecipherable cipher") repeats a key word under the message and shifts each letter by the matching
    key letter: with key `CIPHER`, the first letter is shifted by 2 (C), the second by 8 (I), the third by 15 (P), and after six letters the key repeats. The same plaintext letter now becomes *different* ciphertext letters depending on its position, so a single letter-frequency table no longer applies.'''),
    P('''A worked example. The key `CIPHER` is written under the message and repeated; each plaintext letter is moved forward by the key letter beneath it:'''),
    ASCII('''
      ⟪b:plaintext⟫    T  H  E  S  E  C  U  R  I  T  Y        ⟪d:each letter is shifted by the key letter beneath it⟫
      ⟪y:key⟫          C  I  P  H  E  R  C  I  P  H  E        ⟪d:C=2, I=8, P=15, H=7, E=4, R=17: the key repeats⟫
      ⟪g:ciphertext⟫   V  P  T  Z  I  T  W  Z  X  A  C

      ⟪d:the two Es of THE and SECURITY meet different key letters (P and E), so they become T and I:⟫
      ⟪d:one plaintext letter, several ciphertext letters. That is what flattens the letter counts.⟫
    '''),
    P('''It stood for about three centuries, and then fell to a simple idea: the key *repeats*. Two methods find the key length, after which the cipher is just several Caesar ciphers interleaved:'''),
    UL('**Kasiski examination** (1863): a repeated word in the plaintext (`the`, `tion`) lines up with the same part of the key every so often, so the *distances between repeats* in the ciphertext are multiples of the key length.',
       '**Index of coincidence** (Friedman, 1920s): the chance that two letters picked at random from a text are equal. English text scores about **0.066**, a perfectly random string about **0.038** (1/26). Split the ciphertext into *L* columns, one for each key letter; the right *L* makes every column a single Caesar-shifted piece of English, so the average index jumps back up to about 0.066.'),
    WIDGET('classic', tab='vig'),
    RUN('''
    from collections import Counter

    TEXT = "@TEXT@"
    ENG = [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.15, 0.77, 4.0, 2.4, 6.7, 7.5, 1.9, 0.095, 6.0, 6.3, 9.1, 2.8, 0.98, 2.4, 0.15, 2.0, 0.074]

    def vigenere(text, key, sign=1):
        return "".join(chr((ord(c) - 65 + sign * (ord(key[i % len(key)]) - 65)) % 26 + 65) for i, c in enumerate(text))

    def ioc(s):
        n = len(s)
        return sum(c * (c - 1) for c in Counter(s).values()) / (n * (n - 1))

    plain = "".join(c for c in TEXT.upper() if c.isalpha())
    cipher = vigenere(plain, "CIPHER")
    print(f"index of coincidence: plaintext {ioc(plain):.3f}, Vigenere ciphertext {ioc(cipher):.3f}, random 0.038")

    # Step 1: which key length makes the columns look like English again?
    for L in range(1, 11):
        avg = sum(ioc(cipher[i::L]) for i in range(L)) / L
        print(f"  key length {L:2}: average column index {avg:.3f}", "  <-- English-like" if avg > 0.062 else "")

    # Step 2: each column is a Caesar cipher: pick the shift whose letter counts fit English best.
    def chi2(col, shift):
        n = len(col)
        counts = Counter(chr((ord(c) - 65 - shift) % 26 + 65) for c in col)
        return sum((counts.get(chr(65 + i), 0) - ENG[i] / 100 * n) ** 2 / (ENG[i] / 100 * n) for i in range(26))

    L = 6
    key = "".join(chr(65 + min(range(26), key=lambda s: chi2(cipher[i::L], s))) for i in range(L))
    print("recovered key:", key)
    print("plaintext    :", vigenere(cipher, key, -1)[:50], "...")
    '''.replace('@TEXT@', TEXT)),

    H2('Transposition: rearranging instead of replacing', 'transposition'),
    P('''A transposition cipher never changes a letter; it shuffles their positions by a rule that the key controls. The **rail fence** writes the message in a zigzag across *n* rails and reads it off row by row. `WEAREDISCOVEREDFLEEATONCE` on three rails becomes
    `WECRLTEERDSOEEFEAOCAIVDEN`. A **columnar** transposition writes the text in rows under a keyword and reads the columns in the keyword's alphabetical order. The German army's double columnar transposition and the ADFGVX cipher (substitution followed by transposition) were used in the First World War, and codebreakers still needed weeks.'''),
    WIDGET('classic', tab='rail'),
    RUN('''
    from collections import Counter

    def rail_fence(text, rails, decrypt=False):
        row, step, pattern = 0, 1, []
        for _ in text:
            pattern.append(row)
            if rails > 1:
                if row == 0: step = 1
                elif row == rails - 1: step = -1
                row += step
        order = sorted(range(len(text)), key=lambda i: (pattern[i], i))      # positions in the order the rails are read
        if not decrypt:
            return "".join(text[i] for i in order)
        out = [""] * len(text)
        for position, i in enumerate(order):
            out[i] = text[position]
        return "".join(out)

    secret = rail_fence("WEAREDISCOVEREDFLEEATONCE", 3)
    print(secret, "->", rail_fence(secret, 3, decrypt=True))

    sample = "THESECURITYOFACIPHERMUSTNOTDEPENDONKEEPINGTHEMETHODSECRET"
    print("same letters, new order:", sorted(Counter(sample).items()) == sorted(Counter(rail_fence(sample, 4)).items()))
    '''),
    P('''Transposition leaves the letter counts exactly as they were. That gives the analyst a quick **fingerprint**: compute the index of coincidence of the ciphertext and compare it with English.'''),
    TABLE(['Index of coincidence of the ciphertext', 'Probably', 'Next move'], [
        ['about 0.066 (like English)', 'a **transposition**, or a one-to-one (monoalphabetic) **substitution**: the letter counts are intact', 'if the most common letter is not `e`, it is a substitution: frequency-solve it. If the counts *are* English-like, it is a rearrangement: try anagramming and a range of rail or column counts'],
        ['between 0.04 and 0.06', 'a **polyalphabetic** cipher with a short repeating key (Vigenère)', 'find the key length with the index of coincidence or Kasiski, then solve each column'],
        ['about 0.038 (flat)', 'a long or random key, a **one-time pad**, or a modern cipher', 'no statistical shortcut; look for key reuse or a weak key instead'],
    ], 'Reading the index of coincidence'),

    H2('XOR, the one-time pad and stream ciphers', 'xor'),
    P('''**XOR** (exclusive or, written `^` in Python and JavaScript and ⊕ in textbooks) compares two bits and answers 1 when they *differ*. It is the one operation that you will find inside AES-GCM, ChaCha20, IPsec's ESP, TLS, hash functions and a good share of malware. Four properties explain why:'''),
    TABLE(['A', 'B', 'A ⊕ B'], [['0', '0', '0'], ['0', '1', '1'], ['1', '0', '1'], ['1', '1', '0']], 'XOR truth table'),
    UL('**It undoes itself:** `(A ⊕ K) ⊕ K = A`. The same operation encrypts and decrypts.',
       '**Zero does nothing and a bit of 1 flips:** `A ⊕ 0 = A` and `A ⊕ 1 = ¬A`. XOR with a mask flips exactly the bits where the mask has a 1 (the Bit mask lab in [Python Basics](#py-basics/bitwise-operators-and-network-masks) shows this on a byte).',
       '**It is its own difference:** `A ⊕ A = 0`. XOR two copies of the same key and it cancels, which is both the strength of the one-time pad and the root of the key-reuse attacks below.',
       '**A uniformly random bit XOR anything is uniformly random.** If the key bits are random, the ciphertext bits are random whatever the plaintext is. This is *perfect secrecy*, and it is only true if the key really is random, used once, and as long as the message.'),
    WIDGET('xorlab', tab='bits'),
    H3('The XOR cipher: one byte, then a repeating key', 'xor-cipher'),
    P('''The **XOR cipher** repeats a key over the message and XORs byte by byte. With a single-byte key there are only 256 keys, so the attacker simply tries them all and keeps the output that looks like text. Malware has used this for decades to hide strings and whole programs, and defenders reverse it
    with a loop like the one below (and with tools such as CyberChef and `xorsearch`).'''),
    RUN('''
    def xor(data: bytes, key: bytes) -> bytes:
        return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

    def looks_like_english(b: bytes) -> int:
        score = 0
        for c in b:
            if chr(c).lower() in "etaoin shrdlu": score += 2
            elif 32 <= c < 127:                    score += 1
            else:                                  score -= 5
        return score

    message = b"Attack at dawn. Bring the keys to the server room before the guards change shift."
    cipher = xor(message, b"\\x5a")                                    # one-byte key, 256 possibilities
    print("ciphertext:", cipher[:24].hex(), "...")

    best = max(range(256), key=lambda k: looks_like_english(xor(cipher, bytes([k]))))
    print("best key  :", hex(best))
    print("plaintext :", xor(cipher, bytes([best])).decode())
    '''),
    P('''A **repeating key** (`ICE`, `ICE`, `ICE`…) is the XOR twin of the Vigenère cipher, and it falls the same way. Every *L*-th byte is XORed with the same key byte, so each column is a single-byte cipher, and the index of coincidence over bytes exposes the key length (the right length gives about 0.07, the wrong ones 0.04 or less).
    Then each column is solved on its own, exactly as above.'''),
    RUN('''
    from collections import Counter

    def xor(data, key):
        return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

    def ioc(b):
        n = len(b)
        return sum(c * (c - 1) for c in Counter(b).values()) / (n * (n - 1))

    def english(b):
        return sum(2 if chr(c).lower() in "etaoin shrdlu" else 1 if 32 <= c < 127 else -5 for c in b)

    PLAIN = (b"Security through obscurity is not security. An analyst who sees a repeating key looks for the key length first, "
             b"then treats every column as a separate single-byte cipher and solves each with letter frequency. "
             b"That is why a short key reused over a long message is a weak key, however many bits each byte has.")
    cipher = xor(PLAIN, b"salt!")                                       # a 5-byte key: 40 bits, so brute force is 2^40 tries

    avg = {L: sum(ioc(cipher[i::L]) for i in range(L)) / L for L in range(1, 11)}
    top = max(avg.values())
    L = min(l for l, v in avg.items() if v >= 0.9 * top)               # smallest length that stands out
    print("average column index by key length:", {l: round(v, 3) for l, v in avg.items()})
    print("key length:", L)

    key = bytes(max(range(256), key=lambda k: english(xor(cipher[i::L], bytes([k])))) for i in range(L))
    print("key       :", key)
    print("plaintext :", xor(cipher, key)[:60].decode(), "...")
    '''),
    P('''Notice what happened to the key space: five bytes is 2⁴⁰ keys, far too many to try one by one, yet the attack needed only 5 × 256 guesses, because the columns could be solved *separately*. The structure of the cipher (each key byte acts independently on a slice of the message) let the attacker
    divide the problem. This is the same reason you never reuse a short key over a long message.'''),
    H3('Known plaintext: when you can guess a little, you get the key', 'known-plaintext'),
    P('''XOR gives away its key the moment you know any plaintext: `K = C ⊕ P`. Files start with predictable bytes: a Windows program with `MZ`, a PNG with `\\x89PNG`, a PDF with `%PDF-`, an XML file with `<?xml`, an HTTP request with `GET `, a log line with today's date. If a tool "encrypted" a file with a repeating XOR key,
    those few bytes already reveal the key (or its first bytes), and the key reveals everything.'''),
    RUN('''
    def xor(data, key):
        return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

    program = b"MZ\\x90\\x00\\x03\\x00\\x00\\x00\\x04\\x00\\x00\\x00\\xff\\xff\\x00\\x00This program cannot be run in DOS mode."
    hidden = xor(program, b"\\xa7\\x13")                                  # an "obfuscated" Windows executable, 2-byte key

    print("hidden starts :", hidden[:6].hex())
    key = bytes([hidden[0] ^ ord("M"), hidden[1] ^ ord("Z")])           # every Windows executable starts with "MZ"
    print("recovered key :", key.hex())
    print("matches the file:", xor(hidden, key) == program)
    '''),

    H3('The one-time pad and the two-time pad', 'otp'),
    P('''Take XOR to its limit and use a key that is **truly random, as long as the message, used exactly once, and kept secret**. That is the **one-time pad**, and Shannon proved in 1949 that it is perfectly secret: the ciphertext tells an attacker *nothing* about the plaintext, because every plaintext of that length is
    equally possible, each under a different key. The demonstration below decrypts one ciphertext into two different, equally plausible messages:'''),
    RUN('''
    import random

    def xor(a, b):
        return bytes(x ^ y for x, y in zip(a, b))

    rng = random.Random(1)                                    # demo only: a real pad comes from a hardware random source
    pad = bytes(rng.randrange(256) for _ in range(11))
    cipher = xor(b"ATTACK NOW!", pad)
    print("ciphertext:", cipher.hex())

    # For ANY 11-byte message there is a pad that "decrypts" the ciphertext to it:
    fake_pad = xor(cipher, b"RETREAT NOW")
    print("with the right pad  :", xor(cipher, pad))
    print("with a different pad:", xor(cipher, fake_pad), " <- equally valid, so the ciphertext proves nothing")
    '''),
    P('''The price is practical. The key must be as long as all the traffic, delivered securely to both sides in advance, and *never reused*. Break any of those and the guarantee does not merely weaken, it disappears. Reuse is the dangerous one, and it has happened in earnest: the Soviet Union reused one-time-pad pages
    in the 1940s, and the US Venona project read thousands of those messages for decades. Reusing a pad is called a **two-time pad**, and the attack is one line:'''),
    RUN('''
    import random

    def xor(a, b):
        return bytes(x ^ y for x, y in zip(a, b))

    rng = random.Random(1)
    pad = bytes(rng.randrange(256) for _ in range(24))
    p1, p2 = b"pay alice 100 dollars", b"pay mallory 9 dollars"
    c1, c2 = xor(p1, pad), xor(p2, pad)                      # the bug: the same key stream used twice

    both = xor(c1, c2)                                        # the key cancels: this is p1 XOR p2
    print("c1 XOR c2 equals p1 XOR p2:", both == xor(p1, p2))
    print("a guess for p1 gives away p2:", xor(both, b"pay alice 100 dollars"))
    '''),
    P('''No key was needed. The attacker only XORed two intercepted ciphertexts and then used the structure of the language (or a guessed phrase, called a **crib**) to peel the two messages apart. The same mistake appears in disguise wherever a stream cipher or counter mode reuses a **nonce**, a number used once that must never repeat with the same key:
    Wi-Fi's original **WEP** reused its 24-bit IV so often that a busy network repeated one within minutes, and AES-GCM with a repeated nonce, which you will break in [the symmetric-encryption chapter](#crypto-symmetric), is the same attack.'''),
    H3('From the pad to the stream cipher', 'stream'),
    P('''A one-time pad is impractical because the key is as long as the message. A **stream cipher** keeps the XOR and replaces the pad with a **keystream**: a long pseudo-random sequence produced from a short key (and a nonce) by an algorithm. If the keystream is indistinguishable from random to anyone without the key, you get almost the same
    secrecy with a 32-byte key. ChaCha20 is built this way, and AES in counter mode (CTR, and the encryption half of GCM) turns a **block cipher**, a cipher that encrypts one fixed-size block at a time, into a stream cipher by encrypting 1, 2, 3, … and XORing the output with the message. The toy below makes a keystream by hashing `key ‖ counter`, which is the same shape as CTR mode:'''),
    RUN('''
    import hashlib

    def keystream(key: bytes, nonce: bytes, n: int) -> bytes:
        out, counter = b"", 0
        while len(out) < n:
            out += hashlib.sha256(key + nonce + counter.to_bytes(8, "big")).digest()
            counter += 1
        return out[:n]

    def crypt(key, nonce, data):                               # the same function encrypts and decrypts
        return bytes(a ^ b for a, b in zip(data, keystream(key, nonce, len(data))))

    secret_key = b"a 16-byte secret"
    ct = crypt(secret_key, b"nonce-0001", b"pay alice $100")
    print("ciphertext :", ct.hex())
    print("decrypted  :", crypt(secret_key, b"nonce-0001", ct))

    # XOR ciphers are MALLEABLE: flip bits in the ciphertext and the same bits flip in the plaintext. No key needed.
    forged = bytearray(ct)
    forged[11] ^= ord("1") ^ ord("9")                         # the attacker knows the amount sits at byte 11
    print("after tampering:", crypt(secret_key, b"nonce-0001", bytes(forged)))
    '''),
    CALLOUT('warn', 'Encryption alone does not stop tampering', '''The last line is the reason every real cipher in this book is paired with an integrity check. The tampered message decrypts without any error, to a plausible, different one. Confidentiality and integrity are different goals. **Authenticated encryption** (AES-GCM, ChaCha20-Poly1305) adds a tag that
    detects the change, and is the subject of [the symmetric-encryption chapter](#crypto-symmetric). Never use a cipher that has no authentication to protect anything an attacker could benefit from changing.'''),

    H2('What the classical ciphers teach', 'summary'),
    TABLE(['Cipher', 'Key', 'Key space', 'Broken by', 'The lesson'], [
        ['Caesar / ROT13', 'a shift', '25', 'trying all keys', 'a small key space falls to brute force'],
        ['Affine', 'two numbers', '312', 'trying all keys, or two known letters', 'a slightly larger key space is still tiny'],
        ['General substitution', 'a permutation', '26! ≈ 2⁸⁸', 'frequency analysis', 'a big key space does not hide plaintext statistics'],
        ['Vigenère', 'a word', '26ᴸ', 'key length (Kasiski, index of coincidence), then columns', 'a short repeating key is several weak ciphers'],
        ['Rail fence / columnar', 'rails or a permutation', 'small', 'anagramming; the counts are untouched', 'rearranging alone preserves the symbol counts'],
        ['XOR, repeating key', 'bytes', '256ᴸ', 'key length via index of coincidence; known plaintext', 'XOR is linear, and a repeating key leaks'],
        ['One-time pad', 'random, as long as the message', 'huge', 'only by **reusing the pad**', 'perfect secrecy needs perfect key handling'],
        ['Stream cipher (keystream XOR)', 'a short key plus a nonce', '2¹²⁸–2²⁵⁶', 'nonce reuse; no integrity', 'security depends on never repeating (key, nonce)'],
    ], 'Classical ciphers, their weakness and what to remember'),
    CALLOUT('why', 'Why start here?', '''Every modern attack is a descendant of one of these. Brute force and the birthday bound are limits on key and block sizes. Frequency analysis becomes statistical attacks on biased generators. Known-plaintext and chosen-plaintext attacks decide what a cipher must survive. And the two-time pad is the same bug as a reused nonce in [AES-GCM](#crypto-symmetric) or in [ECDSA](#crypto-signatures). Keep this table in mind when you reach them.'''),

]

blocks += [
    H2('Practice', 'practice'),
    EX('crypto-ex-vigenere-key-length', 'Find the key length', 'py',
       '''Implement `ioc(s)` (the index of coincidence: the sum of `count * (count - 1)` over the letters, divided by `n * (n - 1)`) and `guess_key_length(ct, max_len=10)`. For each length `L` from 1 to `max_len`, split the text into `L` columns
       (`ct[i::L]`), average the columns' indexes, and return the **smallest** `L` whose average is at least 90% of the best average (multiples of the true length score high too, so you want the smallest). Print the guess for `CT`.''',
       '''
       from collections import Counter

       CT = ("VPTZITWZXACFHIRPTYGZBBWKPWIKIGGVSVRBGMEPRXVPTTIKJWSZITTMIPXDWAIKIGGVSV"
             "RCAWCALVMMNHRUVPTRIPOCHAFVNWCNEEFZPUHFOMCVYXJBWHXRPMCLQPEICUSKICTZWZVN"
             "GLULGVRFEECTNZMJDZDRIVXMGFWZOXALWLDAIPXLVQDUGZRPTYGVPBJYMVUIVVFVEIJZIR"
             "NMIAIIVPPAMJEWBTSEKVIOICCVVBEXGAIHCJEWBTSECNILVZVQHYIGNIRLHSAICVXYGZAL"
             "XKGZIOIMKOTUIIGKXWLVTBGPIUVWWPHVVPDZITQCCAWSACHPRXUMKLVRNAWPJKUQCAYIPJ"
             "JAEGCBXLRKCVPSCJVNXUHJVPTSIEIBWVJKJMZLCRPLIOIEUWACIJGIROGFNCBUSEKBHVAE")

       def ioc(s):
           n = len(s)
           return sum(c * (c - 1) for c in Counter(s).values()) / (n * (n - 1))

       def guess_key_length(ct, max_len=10):
           avg = {}
           for L in range(1, max_len + 1):
               avg[L] = sum(ioc(ct[i::L]) for i in range(L)) / L
           best = max(avg.values())
           return min(L for L, v in avg.items() if v >= 0.9 * best)

       print(guess_key_length(CT))
       ''',
       hints=['A column is `ct[i::L]`. Average `ioc` over the `L` columns for each `L`.', 'Multiples of the true length score high too, so take the smallest length whose average is within 90% of the maximum.'],
       why='''The index of coincidence turns "does this look like English" into a number, so the machine can search. The same trick recovers the key length of a repeating-key XOR later in this chapter: any repeating key leaves a repeating signature.''',
       starter='''
       from collections import Counter

       CT = ("VPTZITWZXACFHIRPTYGZBBWKPWIKIGGVSVRBGMEPRXVPTTIKJWSZITTMIPXDWAIKIGGVSV"
             "RCAWCALVMMNHRUVPTRIPOCHAFVNWCNEEFZPUHFOMCVYXJBWHXRPMCLQPEICUSKICTZWZVN"
             "GLULGVRFEECTNZMJDZDRIVXMGFWZOXALWLDAIPXLVQDUGZRPTYGVPBJYMVUIVVFVEIJZIR"
             "NMIAIIVPPAMJEWBTSEKVIOICCVVBEXGAIHCJEWBTSECNILVZVQHYIGNIRLHSAICVXYGZAL"
             "XKGZIOIMKOTUIIGKXWLVTBGPIUVWWPHVVPDZITQCCAWSACHPRXUMKLVRNAWPJKUQCAYIPJ"
             "JAEGCBXLRKCVPSCJVNXUHJVPTSIEIBWVJKJMZLCRPLIOIEUWACIJGIROGFNCBUSEKBHVAE")

       def ioc(s):
           return 0.0

       def guess_key_length(ct, max_len=10):
           return 1

       print(guess_key_length(CT))
       ''',
       check='''
       assert abs(ioc("AAAA") - 1.0) < 1e-9, "Four identical letters have index 1.0"
       assert guess_key_length(CT) == 6, "CT was encrypted with a 6-letter key. Got " + repr(guess_key_length(CT))
       def vig(t, k):
           return "".join(chr((ord(c) - 65 + ord(k[i % len(k)]) - 65) % 26 + 65) for i, c in enumerate(t))
       plain = "".join(c for c in ("The security of a cipher must not depend on keeping the method secret. It must depend only on the key, and the key must be long and random enough that an enemy cannot guess it. Frequency analysis broke every simple substitution cipher centuries ago, because a letter that is common in the language stays common after it is replaced by another letter. The Vigenere cipher tried to hide those counts by using several shifts in turn, but a patient analyst finds the length of the key and then solves each column on its own.").upper() if c.isalpha())
       for key in ("LEMON", "KEY", "SECRET"):
           assert guess_key_length(vig(plain, key)) == len(key), "Wrong length for key " + key
       assert "6" in out, "Print the guess"
       '''),
    EX('crypto-ex-xor-known-plaintext', 'Recover an XOR key from a known prefix', 'py',
       '''A tool "encrypted" a log file by XORing it with a repeating 4-byte key. Every line of that log starts with the date `2026-`, and the file's first bytes are `2026-11-29`. Write `recover_key(ct, known, key_len)` that returns the key, and `decrypt(ct, key)`
       that returns the plaintext. Print the decrypted log.''',
       '''
       CT_HEX = ("2dba31e332bb32f82db323e52db032e125ba34f56cf96bb144bc32e742b02393"
                 "7ee36fb07baa73b46cf974ba6dee23b370f823a770e577f579f86cb83fb833e6"
                 "31ba2de42eb92dec15b833e729a732e432b83af52fb839e42bb033ec3ff970bd"
                 "7bd135e42dd739f559eb6ab97aee23a57ef970a270f867f579e571f56de56ca1"
                 "3fec71ba72aa31e52ca433fb2ebb30fb268031e52dbc2ee42ea731ec3fba31ef"
                 "2ebe39e42daa70a677ee58e32eb85eef3fcb60b67afa77b07baa73b46cf974ba"
                 "6dee23b370f823b17afa6fba66aa65a770e723e426b22de02ea432e52fa437df")
       CT = bytes.fromhex(CT_HEX)

       def recover_key(ct, known, key_len):
           return bytes(c ^ p for c, p in zip(ct, known))[:key_len]

       def decrypt(ct, key):
           return bytes(b ^ key[i % len(key)] for i, b in enumerate(ct))

       key = recover_key(CT, b"2026-11-29", 4)
       print(decrypt(CT, key).decode())
       ''',
       hints=['`key[i] = ct[i] ^ known[i]` for the first `key_len` bytes.', 'Decrypt with the key repeated: index it with `i % len(key)`.'],
       why='''The cipher was never attacked directly; a guess about the *plaintext* was enough. Real systems leak known plaintext constantly: protocol headers, file magic numbers, the fixed first lines of an email, the zero padding at the end of a block. A cipher must be secure even when the attacker knows (or chooses) much of the plaintext, and a repeating XOR is not.''',
       starter='''
       CT_HEX = ("2dba31e332bb32f82db323e52db032e125ba34f56cf96bb144bc32e742b02393"
                 "7ee36fb07baa73b46cf974ba6dee23b370f823a770e577f579f86cb83fb833e6"
                 "31ba2de42eb92dec15b833e729a732e432b83af52fb839e42bb033ec3ff970bd"
                 "7bd135e42dd739f559eb6ab97aee23a57ef970a270f867f579e571f56de56ca1"
                 "3fec71ba72aa31e52ca433fb2ebb30fb268031e52dbc2ee42ea731ec3fba31ef"
                 "2ebe39e42daa70a677ee58e32eb85eef3fcb60b67afa77b07baa73b46cf974ba"
                 "6dee23b370f823b17afa6fba66aa65a770e723e426b22de02ea432e52fa437df")
       CT = bytes.fromhex(CT_HEX)

       def recover_key(ct, known, key_len):
           return b""

       def decrypt(ct, key):
           return ct
       ''',
       check='''
       def x(d, k):
           return bytes(b ^ k[i % len(k)] for i, b in enumerate(d))
       key = recover_key(x(b"2026-11-29 02:14 sshd: Failed password", b"\\x1f\\x8a\\x03\\xd5"), b"2026-11-29", 4)
       assert key == b"\\x1f\\x8a\\x03\\xd5", "Wrong key: " + repr(key)
       assert decrypt(x(b"hello world", b"ab"), b"ab") == b"hello world", "decrypt must repeat the key"
       k3 = recover_key(x(b"%PDF-1.7 rest of file", b"Xz9"), b"%PDF-", 3)
       assert k3 == b"Xz9", "recover_key must work for other key lengths"
       assert out.startswith("2026-11-29"), "Print the decrypted log, which starts with the date"
       '''),
    EX('crypto-ex-flip-the-amount', 'Change the amount without the key', 'py',
       '''A stream cipher produced the ciphertext of `pay alice $100`. You do not know the key, but you know the plaintext format and that the digit `1` of the amount is at byte 11. Write `forge(ct, pos, old, new)` that returns a copy of `ct` where that byte is changed so the receiver decrypts `new` in place of `old`. Print the forged ciphertext as hex.''',
       '''
       CT = bytes.fromhex("b6d5b2b25903f95e845842328be9")

       def forge(ct, pos, old, new):
           out = bytearray(ct)
           out[pos] ^= ord(old) ^ ord(new)
           return bytes(out)

       print(forge(CT, 11, "1", "9").hex())
       ''',
       hints=['A stream cipher computes `ct = pt XOR keystream`. If you XOR `ord(old) ^ ord(new)` into the ciphertext byte, the plaintext byte changes by exactly that.'],
       why='''You never touched the key or the keystream. XOR is linear: changing a ciphertext bit changes the matching plaintext bit and nothing else. That is why encryption without authentication is dangerous, and why GCM, Poly1305 and every other **AEAD** (authenticated encryption with associated data) attach a tag over the whole ciphertext.''',
       starter='''
       CT = bytes.fromhex("b6d5b2b25903f95e845842328be9")

       def forge(ct, pos, old, new):
           return ct

       print(forge(CT, 11, "1", "9").hex())
       ''',
       check='''
       import hashlib
       def ks(n):
           out, i = b"", 0
           while len(out) < n:
               out += hashlib.sha256(b"a 16-byte secret" + b"nonce-0001" + i.to_bytes(8, "big")).digest(); i += 1
           return out[:n]
       dec = lambda c: bytes(a ^ b for a, b in zip(c, ks(len(c))))
       assert dec(CT) == b"pay alice $100", "The sample ciphertext is the stream-cipher output for 'pay alice $100'"
       assert dec(forge(CT, 11, "1", "9")) == b"pay alice $900", "Digit 1 should become 9"
       assert dec(forge(CT, 4, "a", "A")) == b"pay Alice $100", "forge must work at any position, for any characters"
       assert forge(CT, 11, "1", "9") != CT and len(forge(CT, 11, "1", "9")) == len(CT), "Return a modified copy of the same length"
       '''),
    CHECK('crypto-ch-classical-checkpoint', 'Classical ciphers checkpoint',
          Q('A general substitution cipher has 26! (about 4 × 10²⁶) keys. Why is it still easy to break?', [('26! is smaller than it looks', False), ('Each plaintext letter always maps to the same ciphertext letter, so letter frequencies and patterns survive', True), ('Substitution ciphers use a short key', False), ('Computers can try 4 × 10²⁶ keys instantly', False)],
            'A big key space stops brute force, not statistics. The plaintext\'s letter counts show straight through a one-to-one substitution.'),
          Q('You compute the index of coincidence of a ciphertext and get about 0.066. What is it most likely?', [('A one-time pad', False), ('A Vigenère cipher with a long key', False), ('A transposition or a one-to-one substitution', True), ('AES-GCM', False)],
            'An English-like index means the letter counts were not flattened, so the text was rearranged or consistently substituted. A flat 0.038 would suggest a polyalphabetic cipher with a long key, a pad or a modern cipher.'),
          Q('How is a Vigenère cipher broken?', [('Brute-forcing a 26-letter key', False), ('Finding the key length, then solving each column like a Caesar cipher', True), ('Applying frequency analysis to the whole text at once', False), ('It cannot be broken', False)],
            'A repeating key means every L-th letter is shifted the same way. Kasiski or the index of coincidence gives L; each column is then an ordinary Caesar cipher.'),
          Q('XOR with the same key twice returns the original. What is the main consequence for a *two-time pad*?', [('Nothing, the key is still secret', False), ('XORing two ciphertexts cancels the key and leaves plaintext XOR plaintext', True), ('The key doubles in length', False), ('The cipher becomes authenticated', False)],
            '(P1 ⊕ K) ⊕ (P2 ⊕ K) = P1 ⊕ P2. A guess at one message exposes the other, with no key.'),
          Q('Which conditions make a one-time pad perfectly secret?', [('A 128-bit random key', False), ('A truly random key, at least as long as the message, used once and kept secret', True), ('A key made from a good password', False), ('Any key, if the message is short', False)],
            'All four conditions are needed: random, as long as the message, never reused, secret. Drop any one and the proof no longer applies.'),
          Q('An attacker flips one bit of a stream-cipher ciphertext. What does the receiver see?', [('An error', False), ('The same bit flipped in the plaintext, with no error', True), ('Complete garbage', False), ('Nothing: the message is dropped', False)],
            'Stream ciphers and CTR mode are malleable. That is why they must be combined with a MAC or used as AEAD.')),
    PROJECT('crypto-pr-cipher-breaker', 'breaker.py: identify and break a classical cipher', 'intermediate', 45,
            ['index of coincidence', 'frequency analysis', 'XOR', 'CLI design'],
            P('''Write `breaker.py`, a command-line tool that reads a ciphertext from a file or standard input and reports what it probably is and what the plaintext probably says. Everything you need is in this chapter.'''),
            H3('1. Classify'),
            P('''Compute the index of coincidence (for text) and the byte distribution (for binary input). Print one of: "looks like English", "probably a one-to-one substitution or a transposition", "probably a polyalphabetic cipher (short key)", "looks random". State the number that led you there.'''),
            H3('2. Try the cheap attacks'),
            UL('Caesar: all 26 shifts, scored by letter frequency or by a short list of common words.',
               'Single-byte XOR: all 256 keys, scored for printable text.',
               'Repeating-key XOR and Vigenère: guess the key length with the index of coincidence, then solve each column. Print the key you found.'),
            H3('3. Report'),
            P('''Print the best three candidates with their scores and the method that produced them, and exit non-zero if nothing scores above a threshold you choose and can defend.'''),
            H3('4. Test it'),
            P('''Write a test file that builds ciphertexts with a Caesar shift, a Vigenère key, a one-byte XOR and a three-byte XOR, and checks that `breaker.py` recovers each. Then feed it a file encrypted with `age` (`brew install age`, then `age -p -o FILE.age FILE`) or `openssl enc` and confirm it reports "looks random" instead of inventing an answer. [Symmetric Encryption](#crypto-symmetric) explains `age`. That last check is the point: a modern cipher gives an attacker no statistical foothold.''')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now explain substitution and transposition, confusion and diffusion; break Caesar, general substitution and Vigenère ciphers with frequency analysis and the index of coincidence; use XOR correctly and break single-byte and repeating-key XOR; explain why reusing a one-time pad is fatal; and say why encryption without authentication can be tampered with."),
    P("Next: [Hashing and MACs](#crypto-hashing) answers a different question: not how to hide a message but how to prove it has not changed. It covers what a hash promises and how it fails, why passwords need salted slow hashes, and how HMAC proves a message came from a key-holder. The malleability you saw here is the reason authenticated encryption exists, and it returns in [Symmetric Encryption](#crypto-symmetric)."),
]

terms = [
    ('substitution cipher', 'a cipher that replaces each symbol with another; Caesar, affine and Vigenère are examples'),
    ('transposition cipher', 'a cipher that keeps the symbols and rearranges their order, such as the rail fence'),
    ('Caesar cipher', 'a substitution that shifts every letter by a fixed amount; 25 useful keys'),
    ('ROT13', 'a Caesar cipher with shift 13; applying it twice restores the text'),
    ('frequency analysis', 'breaking a substitution by matching how often each symbol appears with how often letters occur in the language'),
    ('Vigenère cipher', 'a polyalphabetic substitution that shifts each letter by the matching letter of a repeating key word'),
    ('index of coincidence', 'the chance that two randomly chosen letters of a text are equal: about 0.066 for English, 0.038 for random letters'),
    ('Kasiski examination', 'finding the key length of a repeating-key cipher from the distances between repeated ciphertext patterns'),
    ('confusion and diffusion', 'Shannon\'s two properties of a good cipher: a complicated key-to-ciphertext relation, and each input bit affecting many output bits'),
    ('XOR', 'exclusive or: 1 when the two bits differ; its own inverse, so the same operation encrypts and decrypts'),
    ('one-time pad', 'XOR with a truly random key as long as the message, used once: provably perfectly secret'),
    ('two-time pad', 'reusing a one-time pad or keystream: XORing the ciphertexts cancels the key'),
    ('keystream', 'the pseudo-random byte sequence a stream cipher XORs with the message'),
    ('crib', 'a guessed piece of plaintext used to attack a cipher'),
    ('malleability', 'the property that an attacker can change a ciphertext so the plaintext changes in a predictable way'),
]

CHAPTER = chapter('crypto-classical', 'Classical Ciphers',
                  'Break Caesar, substitution and Vigenère ciphers, then see what XOR really does: the XOR cipher, the one-time pad, the two-time pad and why every stream cipher needs authentication',
                  'crypto', 115,
                  ['Explain substitution and transposition, and say what confusion and diffusion mean',
                   'Break a Caesar, a general substitution and a Vigenère cipher with frequency analysis and the index of coincidence',
                   'Use XOR correctly: its properties, the XOR cipher, and how to break a single-byte or repeating-key XOR',
                   'Explain the one-time pad, why reusing it (the two-time pad) is fatal, and where the same bug appears in modern ciphers',
                   'Recognise why encryption without authentication is malleable, and what that means for tampering'],
                  blocks, terms, part='sec', file='41.02-classical.gm',
                  needs=['crypto', 'computers', 'py-data'],
                  summary=[
                      'Every cipher substitutes symbols, rearranges them, or both. Confusion hides the key; diffusion spreads each plaintext symbol across the ciphertext.',
                      'A huge key space is necessary and not sufficient. Frequency analysis still opens a general substitution cipher, because the letter counts survive.',
                      'XOR undoes itself. A one-time pad is perfectly secret only when the key is random, as long as the message, used once and kept secret.',
                      'Reuse a pad or a keystream and XOR of the two ciphertexts cancels the key. That two-time pad is the same bug as a reused nonce.',
                      'A stream cipher without a tag is malleable: flip a ciphertext bit and the same plaintext bit flips, with no error.',
                  ])
