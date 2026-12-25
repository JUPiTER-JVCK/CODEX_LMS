from lib import *

# Security part, section "Cryptography", chapter 1 of 4. The vocabulary and the limits every later chapter leans on.
# Earlier versions of this chapter were the single "Encryption: Hashes, Keys, Signatures and TLS" chapter. Its content now
# lives in the chapters that follow (classical ciphers, hashing, symmetric, asymmetric, signatures, PKI, TLS); the id `crypto`
# and the id of every exercise and checkpoint that existed are unchanged, so saved progress and links keep working.

blocks = [
    P('''[Attacking and Defending AI Systems](#ai-security) left you deciding what an assistant may do. Limits and permissions still do not tell you whether a message was changed on the way, or who really sent it. You have already used the tools that can, without this vocabulary: TLS in [HTTP and TLS](#http), keys in [Remote Access with SSH](#ssh), signed webhooks in [Web APIs](#apis). Cryptography is what lets you type a password on café Wi-Fi, download software you can trust, push code with a key instead of a
    password, and call an API that nobody can tamper with in transit. This part of the book builds it up from the vocabulary to the working
    protocols. This first chapter is the foundation under all of it: what the words *plaintext*, *ciphertext* and *clear text* really mean, what
    an attacker is trying to do, what a **key length** buys you and why it is not the whole story, where **entropy** comes from and what
    happens when a "random" number can be **predicted**, and what cryptography costs in time, bytes and battery. The chapters after it
    take each tool in turn: classical ciphers, hashing, symmetric and asymmetric encryption, signatures, certificates and PKI, then TLS, IPsec and private messages, and at the end post-quantum cryptography and blockchain.'''),
    CALLOUT('danger', 'The first rule: do not invent your own', '''Every primitive in this part is easy to call and easy to misuse: a reused nonce, a missing authentication tag, a
    password stored with a fast hash, a key made from the clock. Use high-level, maintained tools and libraries (TLS, SSH, age, libsodium, your platform's
    crypto API) and treat home-made schemes as a learning exercise only, never as protection for anything real. Several chapters here have you
    build a weak cipher on purpose. That is so you can see how it breaks, not so you can use it.'''),
    P('''A **nonce** is a number used once: a value that must never repeat with the same key. [Symmetric Encryption](#crypto-symmetric) shows what a repeated nonce does to AES-GCM.'''),

    H2('What cryptography is for', 'goals'),
    P('''Encryption gets all the attention, but it is one tool serving one of several goals. Name the goal first and the tool follows:'''),
    TABLE(['Goal', 'The question it answers', 'Typical tool', 'Example'], [
        ['**Confidentiality**', 'Can anyone else read it?', 'encryption', 'AES-GCM on a backup; TLS on a web page'],
        ['**Integrity**', 'Was it changed on the way or at rest?', 'hash, MAC, signature, AEAD tag', 'SHA-256 of a download; the tag in AES-GCM'],
        ['**Authentication**', 'Who sent this, or who am I talking to?', 'MAC, signature, certificate, password', 'a TLS certificate; an SSH key'],
        ['**Non-repudiation**', 'Can the sender later deny having made it?', 'digital signature (with a trusted clock and a protected key)', 'a signed contract; a signed Git commit'],
        ['**Availability**', 'Will the service still answer?', 'not cryptography: capacity, redundancy', 'but lost keys, expired certificates and expensive handshakes all reduce it'],
    ], 'Security goals and the tools that serve them'),
    P('''An **AEAD tag** is the authentication tag of authenticated encryption with associated data: a check value that detects a changed ciphertext. AES-GCM is the usual example, and [Symmetric Encryption](#crypto-symmetric) builds it.'''),
    P('''Confidentiality, integrity and availability together are the **CIA triad**. Authentication and non-repudiation are what turn "this data is intact"
    into "and it came from them". Most real incidents are not a broken cipher but a goal that nobody protected: encrypted data with no integrity check, or
    a perfectly good certificate on a server that holds a stolen key.'''),
    TABLE(['Tool', 'Needs a key?', 'Reversible?', 'Guarantees', 'Example'], [
        ['**Encoding**', 'no', 'yes, by anyone', 'nothing: it only changes the representation', 'base64, hex, URL encoding'],
        ['**Hashing**', 'no', 'no', 'a fixed-size fingerprint; any change gives a different hash', 'SHA-256 of a download'],
        ['**MAC** (message authentication code)', 'yes, one shared secret', 'no', 'the message came from someone with the key and was not changed', 'HMAC-SHA256 on a webhook'],
        ['**Encryption**', 'yes', 'yes, with the key', 'confidentiality; with *authenticated* encryption also integrity', 'AES-GCM, ChaCha20-Poly1305'],
        ['**Signature**', 'yes, a key *pair*', 'no', 'anyone with the public key can check the private-key holder signed it', 'Ed25519 on a Git commit'],
        ['**Key derivation function**', 'a secret or password', 'no', 'turns a weak or shared secret into one or many strong keys', 'Argon2id, HKDF'],
    ], 'Six tools that are often confused'),
    RUN('''
    import base64, hashlib

    secret = "hunter2"
    encoded = base64.b64encode(secret.encode()).decode()
    print("base64:", encoded, "->", base64.b64decode(encoded).decode())   # anyone can reverse it
    print("sha256:", hashlib.sha256(secret.encode()).hexdigest())
    print("sha256 of a 1 MB file is still", len(hashlib.sha256(b"x" * 1_000_000).hexdigest()), "hex characters")
    '''),
    P('''If a tutorial "encrypts" a password with base64, close the tab: base64 is a way of writing bytes as text and protects
    nothing. Pick the tool by the goal; the rest of this part is about doing that correctly.'''),

    H2('Plaintext, ciphertext and clear text', 'terms'),
    P('''Three words that sound alike and are easy to blur. They name different things, and the difference decides what an attacker with a network capture or a stolen disk actually gets.'''),
    TABLE(['Term', 'What it is', 'Where you meet it'], [
        ['**Plaintext**', 'the readable input to an encryption algorithm: the message *before* it is encrypted (and what you get back after decrypting). It need not be text: a photo, a database page or a JSON body is plaintext too', 'the "input" box of every cipher; the HTTP request inside a TLS record'],
        ['**Ciphertext**', 'the output of encryption: bytes that look random and are useless without the key (the right key turns them back into the plaintext)', 'the bytes of a TLS application-data record; an encrypted backup; a `Salted__…` file from `openssl enc`'],
        ['**Clear text** (cleartext)', 'data that is stored or sent with **no protection at all**, readable by anyone who can see it. It describes *exposure*, not a stage in a cipher', 'HTTP, FTP, Telnet, SNMPv1/2c and plain SMTP on the wire; a password in a config file, a log or a Git history'],
        ['**Encoded text**', 'data in another *representation* (base64, hex, URL-encoding). Reversible by anyone, so it is still clear text', '`Authorization: Basic YWxpY2U6aHVudGVyMg==` is just `alice:hunter2`'],
        ['**Hash** (digest)', 'a one-way fingerprint. Neither plaintext nor ciphertext: there is nothing to decrypt', 'a stored password hash; a file checksum'],
    ]),
    ASCII('''
      ⟪g:plaintext⟫  ──▶  ⟪b:cipher = algorithm + KEY⟫  ──▶  ⟪y:ciphertext⟫  ──▶  (network, disk, cloud)
                                                                    │
      ⟪g:plaintext⟫  ◀──  ⟪b:cipher = algorithm + KEY⟫  ◀──  ⟪y:ciphertext⟫  ◀───────┘      ⟪d:decrypt: needs the key⟫

      ⟪r:clear text⟫ ────────────────────────────▶  (network, disk, cloud)                ⟪d:nothing in the way⟫
    '''),
    P('''"Plaintext" is relative to a cipher. The HTTP request inside a TLS record is plaintext *to TLS*; the TLS record is ciphertext, and that record is plaintext
    to TCP, which only adds a header. "Clear text" is about whether anyone protected the data at all. A password written to a log file is clear text even though no
    cipher was ever involved, so people say "clear-text credentials" for anything an observer can simply read. In everyday speech the two are used interchangeably
    ("plain-text password"); in a security review, ask *which cipher, which key and who holds it*, and if the answer is "none", it is clear text.'''),
    RUN('''
    import base64, hashlib

    message = b"Meet me at the NAS at 21:00"          # plaintext
    key = b"k3y!"                                      # a (very weak) secret key

    def xor_with_key(data: bytes, key: bytes) -> bytes:
        return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

    ciphertext = xor_with_key(message, key)
    print("plaintext :", message)
    print("ciphertext:", ciphertext.hex())
    print("decrypted :", xor_with_key(ciphertext, key))
    print("base64    :", base64.b64encode(message).decode(), " <- encoded, still clear text")
    print("sha-256   :", hashlib.sha256(message).hexdigest()[:24] + "…", " <- hashed: nothing to decrypt")
    '''),
    P('''The same message, five ways. Only the second line is protected, and only by a toy cipher that you will learn to break in the next chapter. The packet lab in the
    Wireshark chapter shows the practical side: a login over HTTP is **clear text** on the wire, and `tls.record` bytes are **ciphertext**.'''),

    H2('Anatomy of a cipher, and what an attacker does', 'anatomy'),
    P('''A **cipher** is a pair of algorithms, encrypt and decrypt, that take a **key**. The key is the only secret. This is **Kerckhoffs's principle** (1883, restated by Shannon as
    "the enemy knows the system"): a system must stay secure even if everything about it except the key is public. It is why the algorithms you trust (AES, SHA-256, Ed25519, TLS) are published and
    attacked by thousands of researchers for years, and why "our own secret algorithm" is a warning sign, not a feature. Secrets you can change (a key) are cheap to replace after a leak; an algorithm
    baked into a million devices is not.'''),
    TABLE(['Attack', 'What the attacker has or does', 'What stops it'], [
        ['**Brute force**', 'tries every key until one gives readable output', 'a long enough key (next section)'],
        ['**Guessing / dictionary**', 'tries likely passwords or keys first', 'real entropy; slow password hashes'],
        ['**Ciphertext-only**', 'sees only ciphertext and looks for statistical patterns', 'a cipher whose output looks random (not true of classical ciphers)'],
        ['**Known-plaintext**', 'knows some plaintext and its ciphertext (a file header, `GET / HTTP/1.1`)', 'ciphers designed so this reveals nothing about the key'],
        ['**Chosen-plaintext / chosen-ciphertext**', 'can get the system to encrypt or decrypt inputs of their choosing (a padding oracle)', 'authenticated encryption; checking before decrypting'],
        ['**Collision / birthday**', 'looks for two inputs with the same hash or the same block', 'long enough digests and block sizes'],
        ['**Side channel**', 'measures time, power or cache behaviour, not the maths', 'constant-time code (`hmac.compare_digest`), hardware protections'],
        ['**Implementation and protocol flaws**', 'a bug, a downgrade, a reused nonce, a predictable "random" number', 'maintained libraries; the rules in this part'],
        ['**Stealing the key**', 'phishing, malware, a leaked repository, an unprotected backup', 'key management: hardware, rotation, least privilege'],
    ], 'How cryptography is attacked'),
    P('''Look at the shape of that table. The mathematics of the good algorithms is almost never what fails. Nearly every real break lives in the bottom four rows: how the cipher was *used*,
    how the randomness was *made*, or where the key was *kept*. The rest of this chapter is about the two numbers that decide how hard the top rows are, key length and entropy.'''),

    H2('Key length, key size and security strength', 'keylength'),
    P('''A key is a string of bits. Its **length** (or size) is how many bits. An *n*-bit key has 2ⁿ possible values, the **key space**, and every extra bit doubles it. An attacker who has to try keys
    one by one finds the right one after, on average, half of them. That is the whole argument for long keys, and it is exponential: 56 bits is a weekend, 128 bits is out of reach for any
    machine that will ever be built, and 256 bits is out of reach by a margin that physics itself enforces. The lab turns the doubling into time:'''),
    WIDGET('keylen'),
    RUN('''
    import math

    SECONDS_PER_YEAR = 365.25 * 24 * 3600
    RATE = 1e12                      # a very well-funded attacker: a trillion keys per second
    UNIVERSE_YEARS = 13.8e9

    def years_to_search(bits, rate=RATE):
        return 2 ** (bits - 1) / rate / SECONDS_PER_YEAR      # on average half the key space

    for name, bits in [("DES (1977)", 56), ("an 80-bit key", 80), ("AES-128", 128), ("AES-256", 256)]:
        y = years_to_search(bits)
        note = "" if y < UNIVERSE_YEARS else f"   = {y / UNIVERSE_YEARS:.1e} x the age of the universe"
        print(f"{name:14} {bits:3} bits  2^{bits} = {2 ** bits:.2e} keys   {y:10.3g} years{note}")

    print()
    for name, block_bits in [("DES, 3DES, Blowfish", 64), ("AES", 128)]:
        blocks = 2 ** (block_bits // 2)                    # birthday bound: repeats start to appear here
        print(f"{name:19} {block_bits:3}-bit block: repeats expected after 2^{block_bits // 2} blocks = {blocks * block_bits // 8 / 1e9:,.3g} GB")
    '''),
    P('''**Security strength** is the honest version of key length: the number of bits of work the *best known attack* needs. For a symmetric cipher with no shortcut, strength equals key length. For
    everything else it is lower. A 2048-bit RSA key has about 112 bits of strength, because an attacker factors the **modulus**, the public number n = p·q of an RSA key, with a sub-exponential algorithm instead of guessing keys.
    That is why public-key keys look so long next to symmetric ones. An **elliptic curve** here is a curve whose points can be added; a key is a point on that curve, not a modulus. NIST's equivalences (SP 800-57):'''),
    TABLE(['Strength', 'Symmetric', 'RSA / Diffie-Hellman modulus', 'Elliptic curve', 'Hash (collisions)', 'Status'], [
        ['112 bits', '3-key 3DES (retired since 2024)', 'RSA-2048', 'about 224 bits', 'SHA-224', 'acceptable today; being phased out by about 2030'],
        ['128 bits', 'AES-128', 'RSA-3072', 'P-256, X25519, Ed25519', 'SHA-256', 'the everyday target for new systems'],
        ['192 bits', 'AES-192', 'RSA-7680', 'P-384', 'SHA-384', 'high-assurance and government use'],
        ['256 bits', 'AES-256', 'RSA-15360', 'P-521', 'SHA-512', 'long-lived secrets; margin against quantum search'],
    ], 'Key sizes that give the same strength'),
    P('''The same table as a picture. Elliptic-curve keys grow slowly as the strength rises; RSA keys grow so fast that the 256-bit row would need a 15,360-bit modulus.'''),
    ASCII('''
      112-bit strength   ECC-224   ▉ 224 bits
                         RSA-2048  ████████ 2048 bits
      128-bit strength   ECC-256   █ 256 bits
                         RSA-3072  ████████████ 3072 bits
      192-bit strength   ECC-384   █▌ 384 bits
                         RSA-7680  ██████████████████████████████ 7680 bits
      256-bit strength   ECC-521   ██ 521 bits
                         RSA-15360 ████████████████████████████████████████████████████████████ 15360 bits

      ⟪d:one block = 256 bits of key.⟫
      ⟪d:For equal strength, RSA needs a modulus up to 30 times longer than an elliptic-curve key.⟫
    '''),
    P('''Two different reasons make elliptic-curve keys shorter. The best attack on RSA and classic Diffie-Hellman is sub-exponential, so the numbers must be huge. The best attack on an elliptic
    curve (Pollard's rho) is fully exponential, so a 256-bit curve gives 128 bits of strength. The result: a 256-bit ECC key and a 3072-bit RSA key are meant to be equally hard to break, and the ECC key is 12 times shorter and much faster to use.'''),
    CALLOUT('gotcha', 'Length is only half the story', '''A key length is an upper bound. A 256-bit key chosen from a predictable source is only as strong as the source: a "256-bit" key derived from a four-digit PIN has under 14 bits of
    strength (next section). The same holds for *weak keys* that some algorithms have by construction, for a key reused across purposes, and for a key that sits in a repository. And "longer" has no value past the
    threat: AES-256 does not protect a message if the password that unlocks it is `summer2026`.'''),
    CALLOUT('deep', 'What quantum computers change, and what they do not', '''Two quantum algorithms matter. **Grover's algorithm** speeds up exhaustive search by a square root, so it halves the strength of symmetric keys and hashes: AES-128 drops to about 64 bits
    against a large quantum computer, AES-256 to about 128. The fix is simply to use 256-bit keys for long-lived secrets. **Shor's algorithm** is much worse: it solves factoring and discrete logarithms in polynomial
    time, which would break RSA, Diffie-Hellman and elliptic-curve cryptography *at any key size*. That is a replacement problem, not a lengthening problem, and it is the reason for the post-quantum standards in [Modern Cryptography](#crypto-modern/lattice).
    Because attackers can record encrypted traffic today and decrypt it later ("harvest now, decrypt later"), anything that must stay secret for decades is already affected.'''),
    H3('Block size, digest size and the other sizes', 'sizes'),
    P('''"Size" in cryptography means several different things, and each one has its own limit and its own cost:'''),
    TABLE(['What', 'Typical sizes', 'Why the size matters'], [
        ['**Key**', '128 or 256 bits (symmetric); 2048-bit RSA, 256-bit ECC (asymmetric)', 'sets the brute-force cost (above)'],
        ['**Block** (block ciphers)', '64 bits (DES, 3DES, Blowfish); 128 bits (AES)', 'repeated blocks leak information after about 2^(n/2) blocks: repeats start after about 2^32 blocks, which is 32 GiB, about 34.4 GB, with a 64-bit block (the **Sweet32** attack on TLS and OpenVPN), unreachable with a 128-bit one'],
        ['**Digest** (hash output)', '256 or 512 bits (SHA-2); 128 (MD5) and 160 (SHA-1) are broken', 'collisions cost 2^(n/2): a 128-bit digest gives only 64 bits of collision resistance'],
        ['**Nonce / IV**', '96 bits (AES-GCM); 24 bytes (XChaCha20)', 'stop after 2^32 messages with random 96-bit nonces under one key: up to there, the chance that two were equal stays below one in four billion'],
        ['**Tag** (MAC / AEAD)', '128 bits; sometimes truncated to 96 (IPsec) or 64', 'a short tag is cheaper but easier to forge by guessing'],
        ['**Signature**', '64 bytes (Ed25519, ECDSA P-256); 256 bytes (RSA-2048); 3,309 bytes (ML-DSA-65)', 'every signature rides in every certificate and handshake'],
        ['**Public key**', '32 bytes (X25519); 256 bytes (RSA-2048); 1,184 bytes (ML-KEM-768)', 'post-quantum keys are tens of times bigger'],
        ['**Ciphertext expansion**', '0 (CTR, stream); +16 (GCM tag); up to +16 (CBC padding); a whole key length (RSA)', 'protocol overhead on small packets; the MTU'],
    ], 'The sizes you meet'),

    H2('Entropy: where unpredictability comes from', 'entropy'),
    P('''Every key, nonce, salt and session token is only as good as the unpredictability of the process that made it. That unpredictability is **entropy**, and the word has two meanings that are worth keeping apart:'''),
    P('''[Codes: Shorter, Safer, Repairable](#codes/entropy) already measured Shannon entropy of a source. What is new here is the entropy of a secret: a property of *how the secret was generated*, not of how the string looks.'''),
    UL('**Shannon entropy** measures a *distribution*: the average information, in bits per symbol, of a source, H = −Σ p·log₂ p. A coin that always lands heads has 0 bits; a fair coin has 1 bit; a fair byte has 8. You can *measure* it from a sample.',
       '**Security entropy** (for passwords and keys) is **log₂ of the number of equally likely possibilities, from the attacker\'s point of view**. A key chosen uniformly from 2¹²⁸ values has 128 bits. Crucially it is a property of *how the secret was generated*, not of how the string looks, and you cannot measure it by looking at one value.'),
    RUN('''
    import math
    from collections import Counter

    def shannon(s):
        n = len(s)
        return sum(-c / n * math.log2(c / n) for c in Counter(s).values())     # bits per character

    for s in ["aaaaaaaaaaaa", "password", "correcthorsebatterystaple", "9fA3kQ7xLm2Z", "abcdefghijkl"]:
        print(f"{s:27} {shannon(s):.2f} bits/char x {len(s):2} = {shannon(s) * len(s):5.1f} bits as a string")

    print()
    print("4 words picked at random from a 7776-word list :", round(4 * math.log2(7776), 1), "bits")
    print("12 letters picked at random from a-z           :", round(12 * math.log2(26), 1), "bits")
    print("8 characters picked at random from 94 printable:", round(8 * math.log2(94), 1), "bits")
    print("a 4-digit PIN picked at random                 :", round(4 * math.log2(10), 1), "bits")
    print("secrets.token_hex(16)                          :", 16 * 8, "bits")
    '''),
    P('''Read the first block carefully. `abcdefghijkl` scores exactly the same Shannon entropy as `9fA3kQ7xLm2Z`, yet one of them is the start of the alphabet and the other might be a real random key. And
    `correcthorsebatterystaple` scores 84 "bits" as a string, while four words picked at random from a list of 7,776 have **51.7**: the strength comes from the picking, not from the 25 characters. The lab
    measures a string the way a *tool* would, and then lets you see what a *predictable* generator does to the same numbers.'''),
    P('''Here are the bits of entropy of some common secrets, drawn to scale. Notice how a short random secret can beat a long human-chosen one, and how far a real key is above both.'''),
    ASCII('''
      4-digit PIN, random              █▋ 13.3 bits
      8 random printable characters    ██████▌ 52.4 bits
      4 random diceware words          ██████▌ 51.7 bits
      12 random lowercase letters      ███████ 56.4 bits
      "Tr0ub4dor&3" (a known pattern)  ███▌ 28 bits
      16 random bytes (an API token)   ████████████████ 128 bits
      AES-256 key                      ████████████████████████████████ 256 bits

      ⟪d:one block = 8 bits of entropy.⟫
      ⟪d:A long-looking password with a pattern can be weaker than a short random one.⟫
    '''),
    WIDGET('entropylab'),
    H3('Sources of randomness: TRNG, PRNG and CSPRNG', 'rng'),
    TABLE(['Kind', 'How it works', 'Predictable?', 'Use for'], [
        ['**TRNG** (true random number generator)', 'measures a physical process: thermal noise, ring-oscillator jitter, timing of interrupts and keystrokes (the Apple Secure Enclave TRNG). Intel `RDSEED` returns seed bits from the hardware source; `RDRAND` returns output of a generator that those bits seed', 'no', 'seeding the next kind'],
        ['**PRNG** (pseudo-random)', 'expands a small seed with a fixed formula: Mersenne Twister (Python `random`, PHP `mt_rand`), linear congruential generators (`rand()`), xorshift (`Math.random()`)', '**yes**: a few outputs reveal the whole state', 'simulations, games, shuffling for fun. Never secrets'],
        ['**CSPRNG** (cryptographically secure)', 'a PRNG built from a cipher or hash (ChaCha20, AES-CTR, HMAC-DRBG, Fortuna), re-seeded from TRNG entropy by the operating system', 'no: even with all past outputs, the next one is infeasible to guess', 'keys, nonces, salts, tokens, IDs'],
    ], 'Three kinds of random'),
    P('''Always take secrets from the operating system's CSPRNG, which is fed by hardware entropy and mixed continuously: `getentropy()` and `arc4random_buf()` on macOS (`SecRandomCopyBytes` in Swift and Objective-C), `getrandom()` on Linux, and `/dev/urandom`
    on both once the system has booted. In code that means Python's `secrets` module or `os.urandom`, `crypto.getRandomValues` in the browser and Node, and `SecureRandom` in Java. The names to avoid are `random`, `Math.random()`, `rand()`, and
    any seed taken from the clock or a process ID.'''),
    H3('Predictability: when "random" is not', 'predictable'),
    P('''A PRNG is a deterministic machine, and a deterministic machine can be copied. Python's `random` uses the Mersenne Twister, whose entire internal state is 624 numbers of 32 bits. Each output is a reversible scramble of one of those numbers,
    so an attacker who sees 624 outputs can *undo the scramble*, rebuild the state and predict every later "random" value. The code below does exactly that: the clone never sees the victim's seed.'''),
    RUN('''
    import random

    def untemper(y):                       # undo the Mersenne Twister's output scrambling, step by step
        y ^= y >> 18
        y ^= (y << 15) & 0xEFC60000
        t = y
        for _ in range(5):
            t = y ^ ((t << 7) & 0x9D2C5680)
        y = t
        t = y
        for _ in range(3):
            t = y ^ (t >> 11)
        return t & 0xFFFFFFFF

    victim = random.Random(2026)                                   # the attacker does not know this seed
    seen = [victim.getrandbits(32) for _ in range(624)]            # ...but sees 624 outputs, say 624 "random" session IDs
    clone = random.Random()
    clone.setstate((3, tuple(untemper(v) for v in seen) + (624,), None))

    print("victim's next five:", [victim.getrandbits(32) for _ in range(5)])
    print("clone's next five: ", [clone.getrandbits(32) for _ in range(5)])
    print("the next 1000 all match:", all(victim.getrandbits(32) == clone.getrandbits(32) for _ in range(1000)))
    '''),
    P('''No weakness in the algorithm was needed: it is simply not designed to resist this. The same is true of `Math.random()` in browsers (xorshift128+, state recoverable from a handful of outputs) and of `rand()` in C. Real systems have failed this way
    again and again:'''),
    TABLE(['Year', 'Failure', 'What went wrong', 'Lesson'], [
        ['1995', 'Netscape Navigator 1.1 (SSL 2)', 'the session key was seeded from the time of day and process IDs: a few million guesses, found in minutes', 'a seed is a key; it needs entropy'],
        ['2006–2008', 'Debian OpenSSL', 'a packaging change removed the entropy source, leaving the process ID as the only input: **32,767 possible keys** per key type and size, for two years', 'one "harmless" cleanup can delete all the security'],
        ['2010', 'Sony PlayStation 3', 'the ECDSA signing nonce was a constant, so the private signing key could be computed (see [the signatures chapter](#crypto-signatures))', 'a nonce must be unpredictable *and* never repeated'],
        ['2012', 'Embedded devices', 'routers and appliances generated their keys at first boot, before they had collected entropy: thousands of devices shared keys, and some RSA keys shared a prime factor and could be factored with a GCD', 'generate keys *after* entropy, or on a different machine'],
        ['2013', 'Android `SecureRandom`', 'a bug made the generator repeat; Bitcoin wallets reused ECDSA nonces and lost funds', 'a CSPRNG is only secure when it is used correctly'],
        ['2013–2014', 'Dual_EC_DRBG', 'a NIST-standardised generator with constants that could hide a backdoor; later withdrawn', 'who chose the parameters matters'],
    ], 'Famous randomness failures'),

    H2('The cost of cryptography: overhead and limits', 'overhead'),
    P('''Cryptography is not free, and the cost explains many of the design choices in the chapters ahead. It is paid in CPU time, bytes on the wire, round trips, memory, battery and, above all, in the complexity and key management that someone has to run. These are the limits to keep in mind whenever you choose an algorithm:'''),
    TABLE(['Limit', 'What it means', 'Example and what to do about it'], [
        ['**Computational overhead** (speed)', 'public-key operations are hundreds to thousands of times slower than symmetric ones; slow password hashes are slow *on purpose*', 'TLS uses RSA or ECDHE only to agree a key, then AES or ChaCha20 for the data (**hybrid** encryption)'],
        ['**Size**', 'keys, signatures and certificate chains add bytes to every handshake; post-quantum ones add kilobytes', 'a certificate chain can be 3–5 kB; ECC and Ed25519 keep it small; compression and resumption help'],
        ['**Latency**', 'each handshake costs round trips before the first byte of data', 'TLS 1.3 needs 1 round trip instead of 2; session resumption and 0-RTT shorten it further'],
        ['**Power and constrained devices**', 'sensors, smart cards and tags have little CPU, memory and battery', 'ChaCha20 is fast without AES hardware; NIST standardised the **Ascon** family (SP 800-232) for constrained devices; use ECC rather than RSA'],
        ['**Weak and short keys**', 'old limits (40-bit "export" keys, 56-bit DES, 512-bit RSA) stay in code and get downgraded to', 'disable them; test with `nmap --script ssl-enum-ciphers`'],
        ['**Time and longevity**', 'data may need to stay secret longer than the algorithm stays safe', 'pick margin for the data\'s lifetime; plan **crypto agility** (the ability to swap algorithms) and post-quantum hybrids'],
        ['**Reuse**', 'the same key, nonce, IV or password in two places multiplies every other weakness', 'one key per purpose; a fresh nonce for every message; unique passwords'],
        ['**Predictability / entropy**', 'a flawed generator makes the strongest algorithm irrelevant', 'use the OS CSPRNG; never seed from the clock'],
        ['**Resource vs. security constraints**', 'every control costs something, so the right level depends on what you protect and from whom', 'full-disk encryption on a laptop is nearly free; per-field encryption in a database costs queries, indexes and operations. Decide with a threat model'],
    ], 'The limits of cryptography'),
    P('''Measure rather than guess. The lab below runs the real operations in your browser's Web Crypto implementation, so it shows the cost on *your* hardware. Expect hashing and AES to be hundreds to thousands of megabytes per second (the CPU has instructions for them), RSA signing to be
    hundreds of operations a second, and a password hash to take a deliberate, large fraction of a second:'''),
    WIDGET('cryptobench'),

    H2('Where cryptography is applied: at rest, in transit and in use', 'where'),
    P('''Once you know *what* to protect, the next question is *where*. The same data can be protected at several levels, and each level protects against a different thing. Choosing one is a matter of what attacker you are defending against:'''),
    TABLE(['Level', 'What it encrypts', 'Protects against', 'Does not protect against'], [
        ['**Full-disk**', 'the whole drive, below the file system (FileVault, BitLocker, LUKS)', 'a lost or stolen powered-off laptop', 'malware or a logged-in attacker: the disk is unlocked while it runs'],
        ['**Partition / volume**', 'one partition or APFS volume, or an encrypted disk image (VeraCrypt, `hdiutil`)', 'someone with the device while that volume is locked', 'anything while the volume is mounted'],
        ['**File / folder**', 'individual files with a tool such as `age` or GPG', 'a leaked backup or cloud copy; other users on the same machine', 'metadata (names, sizes, times) and anyone with the passphrase'],
        ['**Database**', 'the database files (transparent data encryption) or whole tablespaces', 'stolen database files and backups', 'a SQL injection or a stolen application credential: the database decrypts for them'],
        ['**Record / field**', 'individual values (a card number, a national ID) encrypted by the application with its own keys', 'a database administrator and a dumped database', 'a compromised application; costs search and indexing'],
        ['**In transit**', 'data on the move: TLS, SSH, IPsec, WireGuard, Wi-Fi encryption', 'anyone on the path', 'an endpoint that is compromised or malicious'],
        ['**In use**', 'data while it is processed: hardware enclaves and confidential computing; **homomorphic encryption** computes on ciphertext but is still slow and niche', 'a hostile host or cloud operator', 'bugs in the enclave; side channels'],
    ], 'Levels of encryption'),
    P('''Follow one piece of data from your laptop to a database and back. Each hop is protected by something different, and each protection ends where the next begins: a stolen laptop, a café network, a compromised server process and a leaked backup are four different attackers.'''),
    ASCII('''
          ⟪g:AT REST⟫                  ⟪y:IN TRANSIT⟫                 ⟪r:IN USE⟫                    ⟪g:AT REST⟫
      ┌───────────────┐  Wi-Fi, TLS  ┌──────────────┐    TLS     ┌────────────────┐   SQL    ┌─────────────────┐
      │ laptop disk   │ ════════════▶│ the path     │═══════════▶│ server memory  │═════════▶│ database, backup│
      │ ⟪b:FileVault⟫     │              │ café, ISP    │            │ keys and data  │          │ ⟪b:TDE, field keys⟫ │
      └───────────────┘              └──────────────┘            └────────────────┘          └─────────────────┘
       ⟪d:stolen, powered-off⟫         ⟪d:anyone on the⟫               ⟪d:enclaves, or not⟫            ⟪d:stolen copies of⟫
       ⟪d:laptops⟫                     ⟪d:path⟫                        ⟪d:at all⟫                      ⟪d:the files⟫
    '''),
    H3('Hiding is not protecting: obfuscation, steganography, tokenization and masking', 'obfuscation'),
    P('''Several techniques *look* like encryption and are not. They have real uses, but the guarantee is different and weaker:'''),
    TABLE(['Technique', 'What it does', 'Real use', 'The catch'], [
        ['**Obfuscation**', 'makes code or data hard to read (renaming, packing, XOR with a constant)', 'slowing casual copying; malware authors', 'reversible by anyone patient; no key is secret'],
        ['**Steganography**', 'hides the *existence* of a message inside a harmless carrier: the low bits of image pixels, audio or video', 'covert channels, watermarking', 'detectable by statistics; says nothing about confidentiality unless you also encrypt'],
        ['**Tokenization**', 'swaps a sensitive value (a card number) for a random token that means nothing, and keeps the mapping in a locked vault', 'payment systems (PCI DSS scope reduction)', 'security moves to the vault; the token is only safe while the vault is'],
        ['**Data masking**', 'shows or stores a partial or fake value (`•••• 1234`, a scrambled test dataset)', 'screens, logs, test environments', 'masked data can sometimes be re-identified; it is not a way to *store* the original'],
    ], 'Look-alikes'),
    RUN('''
    cover = bytes((i * 37 + 11) % 256 for i in range(160))          # stand-in for 160 grey pixels of an image
    secret = b"meet at 9"
    bits = [(byte >> k) & 1 for byte in secret for k in range(7, -1, -1)]

    stego = bytearray(cover)
    for i, bit in enumerate(bits):
        stego[i] = (stego[i] & 0xFE) | bit                          # overwrite the lowest bit of each pixel

    print("pixels changed:", sum(a != b for a, b in zip(cover, stego)), "of", len(cover))
    print("largest change to any pixel:", max(abs(a - b) for a, b in zip(cover, stego)), "(out of 255: invisible)")

    out = bytearray()
    for i in range(0, len(secret) * 8, 8):
        v = 0
        for b in stego[i:i + 8]:
            v = (v << 1) | (b & 1)
        out.append(v)
    print("recovered:", bytes(out))
    '''),
    P('''The picture changes by at most 1 out of 255 per pixel, so nobody notices, and the message comes back out. But anyone who *knows to look* reads it just as easily: steganography is hiding, not locking. Combine it with encryption if the content matters.'''),

]

blocks += [
    H2('Practice', 'practice'),
    EX('crypto-ex-classify-the-text', 'Clear text, ciphertext or something else?', 'think',
       '''Classify each item as **plaintext**, **ciphertext**, **clear text** (exposed, with no cipher), **encoded**, or **hash**, and say why: (a) `Authorization: Basic YWxpY2U6aHVudGVyMg==` in an
       HTTP request seen on café Wi-Fi; (b) the bytes `17 03 03 00 5a 9f 3a 71 …` inside a TCP segment to port 443; (c) the line `password=hunter2` in `/var/log/app.log`; (d) the column value
       `$argon2id$v=19$m=19456,t=2,p=1$…` in a users table; (e) a file whose first bytes are `Salted__` made by `openssl enc -aes-256-cbc -pbkdf2`; (f) `API_KEY=sk_live_…` committed to a Git repository.''',
       '''(a) clear text: base64 is an *encoding*, so anyone decodes it to alice:hunter2 (and "Basic" auth over HTTP sends it with every request)
(b) ciphertext: a TLS application-data record (type 0x17); its plaintext is the HTTP exchange
(c) clear text: no cipher was ever involved; anyone who can read the log can read the password
(d) hash: a salted Argon2id password hash. There is no key and nothing to decrypt; an attacker can only guess
(e) ciphertext: OpenSSL's salted file format. The password is the key; the file can be decrypted by anyone who knows it
(f) clear text, and it is now in the history for ever: rotate the key, do not just delete the line''',
       hints=['Ask: is there a key, and who has it? If there is no cipher, nothing is "decrypted": it is clear text, encoded text or a hash.'],
       why='''Clear text is a statement about exposure; ciphertext is a statement about what a cipher produced. Encoding and hashing change how data looks without protecting it
       (encoding) or without being reversible at all (hashing). Spotting which one you are looking at is the first step in every capture analysis and every code review.'''),
    EX('crypto-ex-entropy-bits', 'Count the bits', 'py',
       '''Write three functions. `shannon_entropy(s)` returns the Shannon entropy of the string in **bits per character** (0 for an empty or one-letter-only string). `generator_bits(choices, picks)` returns the entropy in bits of picking
       `picks` items independently and uniformly from `choices` options. `years_to_crack(bits, guesses_per_second)` returns the **average** time in years to find the secret by guessing (half the key space). Use a year of 365.25 days.''',
       '''
       import math
       from collections import Counter

       def shannon_entropy(s):
           n = len(s)
           return sum(-c / n * math.log2(c / n) for c in Counter(s).values())

       def generator_bits(choices, picks):
           return picks * math.log2(choices)

       def years_to_crack(bits, guesses_per_second):
           return 2 ** (bits - 1) / guesses_per_second / (365.25 * 24 * 3600)

       print(round(generator_bits(7776, 4), 1), "bits for 4 diceware words")
       print(years_to_crack(40, 1e9), "years for 40 bits at a billion guesses a second")
       ''',
       hints=['`Counter(s).values()` gives how often each character occurs; each probability is `count / len(s)`.', 'Average guesses is `2 ** (bits - 1)`; divide by the guess rate to get seconds, then by seconds per year.'],
       why='''Three numbers cover most password and key arguments: what the *generator* contributes (`generator_bits`), what an attacker can try per second, and therefore how long the average case takes. Notice that `shannon_entropy` is about a string and `generator_bits` is about a process:
       only the second tells you how strong a secret is.''',
       starter='''
       import math
       from collections import Counter

       def shannon_entropy(s):
           return 0.0

       def generator_bits(choices, picks):
           return 0.0

       def years_to_crack(bits, guesses_per_second):
           return 0.0
       ''',
       check='''
       assert shannon_entropy("aaaa") == 0, "One repeated symbol carries no information"
       assert abs(shannon_entropy("abab") - 1.0) < 1e-9, "Two equally likely symbols give 1 bit"
       assert abs(shannon_entropy("abcd") - 2.0) < 1e-9, "Four equally likely symbols give 2 bits"
       assert abs(generator_bits(7776, 4) - 51.7) < 0.1, "4 words from 7776 is about 51.7 bits"
       assert abs(generator_bits(10, 4) - 13.29) < 0.01, "A 4-digit PIN is about 13.3 bits"
       y = years_to_crack(40, 1e9)
       assert abs(y - 1.742e-5) < 1e-7, "Half of 2**40, at a billion a second, in years: " + repr(y)
       assert years_to_crack(56, 1e12) < 0.01, "DES at a trillion keys a second takes about a day"
       '''),
    EX('crypto-ex-predict-the-lcg', 'Predict the next "random" number', 'py',
       '''A server makes tokens with a linear congruential generator, `x = (a * x + c) % m`, and you know `m = 2**31` but not `a` or `c`. You have seen three consecutive tokens. Write `crack_lcg(x0, x1, x2, m)` that returns `(a, c)`, then use them to predict
       the next token and print it. A **modular inverse** of `d` modulo `m` is a number `x` such that `d * x` leaves remainder 1 when divided by `m`. (Hint: subtract the equations to eliminate `c`, then use `pow(d, -1, m)` for the modular inverse.)''',
       '''
       m = 2 ** 31
       TOKENS = [1744812643, 2118039136, 1250236185]

       def crack_lcg(x0, x1, x2, m):
           a = ((x2 - x1) * pow(x1 - x0, -1, m)) % m
           c = (x1 - a * x0) % m
           return a, c

       a, c = crack_lcg(*TOKENS, m)
       print((a * TOKENS[-1] + c) % m)
       ''',
       hints=['From `x1 = a*x0 + c` and `x2 = a*x1 + c`, subtracting gives `x2 - x1 = a * (x1 - x0)`.', 'Divide by `(x1 - x0)` with `pow(x1 - x0, -1, m)`; then `c = x1 - a * x0 (mod m)`.'],
       why='''Three outputs were enough to recover the generator completely, and the next token is then certain. A CSPRNG hides its state behind a one-way function, so seeing outputs gives you no such equations. This is the same reason you never use `rand()` for session tokens.''',
       starter='''
       m = 2 ** 31
       TOKENS = [1744812643, 2118039136, 1250236185]

       def crack_lcg(x0, x1, x2, m):
           return 0, 0

       a, c = crack_lcg(*TOKENS, m)
       print((a * TOKENS[-1] + c) % m)
       ''',
       check='''
       a, c = crack_lcg(1744812643, 2118039136, 1250236185, 2 ** 31)
       assert (a, c) == (1103515245, 12345), "Expected the multiplier and increment. Got " + repr((a, c))
       assert "2114626526" in out, "Print the predicted next token, 2114626526"
       n2 = 2 ** 32
       s0 = 7
       s1 = (1664525 * s0 + 1013904223) % n2
       s2 = (1664525 * s1 + 1013904223) % n2
       a2, c2 = crack_lcg(s0, s1, s2, n2)
       assert (a2, c2) == (1664525, 1013904223), "crack_lcg must work for any modulus, not only 2**31"
       '''),
    EX('crypto-ex-constraints', 'Choose under constraints', 'think',
       '''Say what you would use, and why, in each case: (a) a battery-powered soil sensor sends 20 bytes every 10 minutes over a radio link whose maximum payload is 51 bytes, from a microcontroller with no AES hardware; (b) a phone app calls the same API about
       a thousand times a day; (c) an archive of medical records must stay confidential for 30 years.''',
       '''(a) a pre-shared key per device and an AEAD built for small devices: ChaCha20-Poly1305 or Ascon-AEAD128, with a counter as the nonce (not 12 random bytes) so it adds only a few bytes. 20 bytes + a 16-byte tag still fits in 51. No public-key operation per message
(b) TLS 1.3 with ECDHE (X25519): one round trip, forward secrecy, and session resumption so most requests skip the full handshake; keep connections open (HTTP/2 or HTTP/3)
(c) AES-256, so Grover's algorithm still leaves a wide margin; keys in an HSM (hardware security module) or cloud KMS (key management service) with envelope encryption (a master key wraps the data keys), plans to rotate and re-encrypt, and any public-key wrapping done with a post-quantum hybrid, because the data can be harvested now and decrypted later. [Symmetric Encryption](#crypto-symmetric/keys) builds the wrapping; [Digital Certificates and PKI](#crypto-pki) stores the master key.''',
       hints=['Ask what is scarce (bytes, battery, time) and what must last (the secret, the key). Then pick the *cheapest* primitive that meets the goal.'],
       why='''Cryptography choices are engineering trade-offs: a 28-byte AES-GCM overhead is nothing on a laptop and everything on a 51-byte radio frame; a 2 ms handshake is nothing once per session and everything once per request. Start from the constraint, not the algorithm.'''),
    CHECK('crypto-ch-foundations-checkpoint', 'Foundations checkpoint',
          Q('A system stores `base64(password)`. How protected are the passwords?', [('Strongly encrypted', False), ('Hashed but unsalted', False), ('Not at all: anyone can decode base64', True), ('Protected unless the attacker has a quantum computer', False)],
            'Encoding has no key. It is a representation, not a protection.'),
          Q('Which statement about "plaintext", "ciphertext" and "clear text" is correct?', [('They are three names for the same thing', False), ('Plaintext is the input to a cipher, ciphertext is its output, and clear text is data with no protection at all', True), ('Clear text is what you get after decryption', False), ('Ciphertext is any data stored in a database', False)],
            'Plaintext and ciphertext are the two ends of a cipher; clear text describes data that was never protected, and can be read by anyone who sees it.'),
          Q('What makes a 2048-bit RSA key about as strong as a 112-bit symmetric key, instead of 2048 bits?', [('RSA keys are compressed', False), ('The best attack on RSA is factoring, which is much faster than trying every key', True), ('RSA uses a smaller block size', False), ('2048-bit keys are padded', False)],
            'Security strength is the work of the best known attack. Factoring is sub-exponential, so RSA needs a far larger key than a cipher that can only be brute-forced.'),
          Q('A random-looking 256-bit key is derived from a four-digit PIN. How strong is it?', [('256 bits', False), ('About 128 bits', False), ('About 13 bits: the strength is that of the PIN, not the key length', True), ('Zero, because a PIN is a number', False)],
            'Entropy is about how the secret was generated. A key derived from 10,000 equally likely PINs has log2(10,000), about 13.3, bits of entropy, however long the key is.'),
          Q('An attacker sees 624 consecutive outputs of Python\'s `random.getrandbits(32)`. What can they do?', [('Nothing, 32 bits is too short', False), ('Rebuild the generator\'s state and predict every later output', True), ('Recover the operating system\'s entropy pool', False), ('Only guess the next value with probability 1/2', False)],
            'The Mersenne Twister is not a CSPRNG: its output is a reversible function of its state. Use `secrets` or `os.urandom` for anything that must be unpredictable.'),
          Q('Why do long-lived secrets favour AES-256 over AES-128?', [('AES-128 is already broken', False), ('Grover\'s algorithm halves the strength of symmetric keys against a quantum computer, leaving AES-256 with a wide margin', True), ('AES-256 is much faster', False), ('AES-128 cannot be used with TLS', False)],
            'AES-128 is secure today. Grover would reduce it to about 64 bits against a large quantum computer; AES-256 keeps about 128. Shor\'s algorithm, by contrast, breaks RSA and elliptic curves entirely.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now say which security goal a tool serves and tell encoding, hashing, MACs, encryption, signatures and key derivation apart; use plaintext, ciphertext and clear text precisely; compare key length, key space and security strength across symmetric, RSA and elliptic-curve keys; measure entropy and tell a TRNG, a PRNG and a CSPRNG apart; and weigh the overhead of cryptography and the level (disk, file, field, transit) at which to apply it."),
    P("Next: [Classical Ciphers](#crypto-classical) puts these ideas to work on the oldest ciphers: you break Caesar, substitution and Vigenère ciphers by counting letters, then meet XOR, the operation under every modern cipher."),
]

terms = [
    ('plaintext', 'the readable input to an encryption algorithm, before encryption and after decryption'),
    ('ciphertext', 'the output of encryption: bytes that look random and are unreadable without the key'),
    ('clear text', 'data stored or sent with no protection at all, so anyone who can see it can read it (also "cleartext")'),
    ('cipher', 'an algorithm for encryption and decryption, controlled by a key'),
    ('key (cryptography)', 'the secret value that controls a cipher; its length in bits sets the size of the key space'),
    ('key space', 'the number of possible keys: 2 to the power of the key length'),
    ('security strength', 'the number of bits of work the best known attack needs; equal to the key length only if there is no shortcut'),
    ('Kerckhoffs\'s principle', 'a system must stay secure even if everything about it except the key is public'),
    ('entropy (security)', "a measure of unpredictability; in security, log2 of the number of equally likely possibilities from the attacker's point of view. High-entropy strings in code are likely to be keys or tokens"),
    ('CSPRNG', 'cryptographically secure pseudo-random number generator: seeded from real entropy, with outputs that cannot be predicted from earlier ones'),
    ('brute force', 'trying every possible key (or password) until one works'),
    ('birthday bound', 'about 2 to the power n/2 items before a repeat is expected among 2 to the power n possibilities; limits block and digest sizes'),
    ('crypto agility', 'designing a system so algorithms and key sizes can be replaced without redesigning it'),
    ('steganography', 'hiding the existence of a message inside a harmless carrier such as an image'),
    ('tokenization', 'replacing a sensitive value with a random token and keeping the mapping in a protected vault'),
]

CHAPTER = chapter('crypto', 'Cryptography Foundations',
                  'What plaintext, ciphertext and clear text mean, what key length and size really buy, where entropy comes from, why predictable "random" numbers break everything, and what cryptography costs',
                  'ai-security', 100,
                  ['Say which security goal a tool serves, and tell encoding, hashing, MACs, encryption, signatures and key derivation apart',
                   'Use plaintext, ciphertext and clear text correctly, and classify what you see in a capture or a log',
                   'Explain key length, key space, block size, digest size and security strength, and compare symmetric, RSA and elliptic-curve keys',
                   'Measure entropy, tell a TRNG from a PRNG and a CSPRNG, and show how a predictable generator is broken',
                   'Weigh the computational overhead, size and latency of cryptography, and choose the level (disk, file, field, transit) at which to apply it'],
                  blocks, terms, level='core', part='sec', file='41.01-foundations.gm',
                  needs=['codes', 'computers', 'py-modules'],
                  summary=[
                      'Name the security goal first. Confidentiality, integrity, authentication, non-repudiation and availability each need a different tool, and encoding is not one of them.',
                      'Plaintext is the readable input to a cipher, ciphertext is the unreadable output, and clear text is data with no protection at all.',
                      'Key length is an upper bound. Security strength is the work of the best known attack, so a 2048-bit RSA modulus is about as strong as a 112-bit symmetric key.',
                      'Entropy is a property of how a secret was generated. A CSPRNG seeded from real entropy is the only generator fit for keys, nonces and tokens.',
                      'Cryptography costs time, bytes and battery. Apply it at the level that matches the attacker: disk, file, field or transit.',
                  ])
