from lib import *

# Security part, section "Cryptography", chapter 3 of 3. Hashes, MACs and password storage.
# The hash, password and HMAC sections, and the SHA-256 exercise (same id), moved here from the old single crypto chapter.

blocks = [
    P('''[Classical Ciphers](#crypto-classical) hid a message with a key. A **hash function** is the one cryptographic tool that needs no key at all, and it is everywhere: it fingerprints downloads, protects stored passwords, links the blocks of a blockchain, sits inside digital signatures, and gives HMAC, **HKDF** (a function that turns one secret into several keys) and TLS their strength. This chapter starts with what a hash must promise and how it can fail (collisions, the birthday bound, length extension), shows why a *fast* hash is the wrong tool for passwords and what to use instead (salts, key stretching, Argon2id), and then adds a key to get a **MAC**,
    which proves a message came from someone who holds a secret.'''),

    H2('What a hash function must do', 'properties'),
    P('''A cryptographic hash function `H` maps any input, from one byte to many gigabytes, to a fixed-size **digest**. SHA-256 always gives 32 bytes. It is deterministic (the same input always gives the same digest), fast to compute, and designed so that three things
    are hopelessly hard. Their difficulty is measured in the number of hash evaluations an attacker needs, for an *n*-bit digest:'''),
    TABLE(['Property', 'In plain words', 'The attack', 'Work for an n-bit digest'], [
        ['**Preimage resistance** (one-way)', 'given a digest `h`, you cannot find any input that hashes to it', 'a **preimage** attack: recover a password from its hash, forge data with a known hash', '2ⁿ'],
        ['**Second-preimage resistance**', 'given one input `m`, you cannot find a *different* input with the same digest', 'swap a malicious file for a legitimate one that has a published hash', '2ⁿ'],
        ['**Collision resistance**', 'you cannot find *any* two different inputs with the same digest', 'a **collision** attack: create two documents, one harmless to show a signer and one malicious, that hash alike', '**2ⁿ⁄²** (the birthday bound)'],
        ['**Avalanche** (diffusion)', 'changing one input bit changes about half of the output bits', 'a hash that leaked "how close" two inputs were would help every other attack', 'a design property, not an attack'],
    ], 'What a hash promises'),
    P('''Collision resistance is the weakest, because of the birthday paradox: in a room of only 23 people, two probably share a birthday, because what counts is the number of *pairs*, not people. Hashing works the same way. Among about 2ⁿ⁄² digests, a repeat is likely. So a 256-bit hash gives about
    128 bits of collision resistance (safe), but a 128-bit hash like MD5 gives at best 64 bits, which is within reach of a determined attacker even if the function had no other flaws.'''),
    P('''Hashing is not encryption: there is no key and no way to run it backwards, so you cannot "decrypt" a hash. You can only **guess** inputs and compare. That distinction drives the password half of this chapter: an attacker with a stolen hash is not decrypting anything, only guessing very fast.'''),

    H2('Hash functions in use: SHA-256, broken hashes and length extension', 'hashes'),
    P('''The previous section named the avalanche effect: any change to the input, even a single bit, changes about half of the output bits. That is what makes a hash a reliable fingerprint:'''),
    RUN('''
    import hashlib

    def bits_differ(a: bytes, b: bytes) -> int:
        return sum(bin(x ^ y).count("1") for x, y in zip(a, b))

    a, b = b"hello", b"hellO"             # 'o' (0x6f) and 'O' (0x4f) differ in one bit
    ha, hb = hashlib.sha256(a).digest(), hashlib.sha256(b).digest()
    print(ha.hex())
    print(hb.hex())
    print("input bits that differ: ", bits_differ(a, b))
    print("output bits that differ:", bits_differ(ha, hb), "of", len(ha) * 8)
    '''),
    WIDGET('avalanche'),
    P('''The everyday use is checking that a download is exactly what the publisher released. macOS ships `shasum` (and `openssl dgst`).
    Compare the digest you compute with the one on the project's website or in its signed release notes:'''),
    TERM('''
    $ printf 'hello' | shasum -a 256
    2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824  -
    $ printf 'hello' > a.txt && shasum -a 256 a.txt > SHA256SUMS
    $ cat SHA256SUMS
    2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824  a.txt
    $ shasum -a 256 -c SHA256SUMS
    a.txt: OK
    $ printf 'hellO' > a.txt && shasum -a 256 -c SHA256SUMS
    a.txt: FAILED
    shasum: WARNING: 1 computed checksum did NOT match
    '''),
    CALLOUT('gotcha', 'A hash proves integrity, not origin', '''If an attacker can replace the download, they can replace the checksum on the same page too. A hash only helps when you get
    it through a channel you trust more than the file: a signed release, a different site, or a package manager that checks signatures for
    you (Homebrew and pip verify hashes of what they download).'''),

    H3('Collisions and the birthday bound', 'birthday'),
    P('''Chop SHA-256 down to its first *k* bits and the birthday bound becomes something you can watch. The program hashes `msg-0`, `msg-1`, … and stops at the first repeat. Theory says about 2^(k/2) tries; this is what a real run looks like:'''),
    RUN('''
    import hashlib

    def first_collision(bits):
        seen = {}
        i = 0
        while True:
            digest = int.from_bytes(hashlib.sha256(f"msg-{i}".encode()).digest(), "big") >> (256 - bits)   # keep only the top `bits` bits
            if digest in seen:
                return i + 1, seen[digest], i
            seen[digest] = i
            i += 1

    for bits in (16, 24, 32):
        tries, a, b = first_collision(bits)
        print(f"{bits}-bit digest: collision after {tries:>7,} hashes (2^{bits // 2} = {2 ** (bits // 2):>6,})   msg-{a} and msg-{b}")
    print("A full 256-bit digest would need about 2^128 hashes: more than all computers on Earth could do in the age of the universe.")
    '''),
    P('''Each added 8 bits multiplies the work by 16, not 256, and nothing about the method changes with size: it is the same attack. Real collisions in broken hashes (MD5, SHA-1) exploit *structural* weaknesses to do better than the birthday bound, which is why those two are retired.'''),
    H3('Broken hashes in practice', 'broken'),
    P('''A "broken" hash is one where collisions can be found faster than the birthday bound. That does not mean every use breaks at once, but it does mean an attacker can make two files with the same digest, and that is enough to forge a signature on one of them:'''),
    TABLE(['Hash', 'Digest', 'Status', 'What happened', 'Use for'], [
        ['**MD5**', '128 bits', 'broken', 'collisions found in 2004 and now take seconds; chosen-prefix collisions since 2007. A rogue CA certificate was forged from an MD5-signed one (2008), and the Flame malware (2012) forged a Microsoft code-signing certificate this way', 'nothing security-related; non-adversarial checksums only'],
        ['**SHA-1**', '160 bits', 'broken', 'first practical collision, **SHAttered**, 2017 (about 2⁶³ work); chosen-prefix collision in 2020. Browsers and CAs retired it, and Git is moving to SHA-256', 'legacy only; not for new signatures'],
        ['**SHA-256 / SHA-512** (SHA-2)', '256 / 512 bits', 'secure', 'no attack better than brute force on the full function', 'the default everywhere today: TLS, downloads, signatures'],
        ['**SHA-3, BLAKE2, BLAKE3**', '256+ bits', 'secure', 'no known weaknesses; different internal designs from SHA-2', 'good alternatives; BLAKE2 and BLAKE3 are very fast in software'],
    ], 'Which hash, and what happened to it'),
    CALLOUT('gotcha', 'Do not use MD5 or SHA-1 where an attacker can choose the input', '''Using MD5 to detect accidental corruption is fine. Using it to prove that a *file an attacker may have crafted* is the one you reviewed is not: someone who can choose both documents can arrange a collision. The same warning applies to SHA-1 in new signatures, certificates and Git
    trust decisions.'''),
    CALLOUT('note', 'See a collision byte by byte', '''[Hash Collisions](#crypto-collisions) makes this concrete: you verify Wang's 2004 MD5 collision, watch the internal state of two inputs converge block by block, and switch between two real PNGs (and two PDFs) that show different pictures with the same MD5, built from a single changed length byte.'''),
    H3('Inside a hash, and the length-extension trap', 'construction'),
    P('''SHA-1 and SHA-2 use the **Merkle–Damgård** construction: pad the message, cut it into blocks, and feed them one at a time into a compression function that updates a fixed-size internal **state**. The digest *is* the final state. SHA-3 instead uses a **sponge**: it absorbs the message into a larger state and squeezes the digest out, and the state is never fully exposed.'''),
    ASCII('''
      ⟪b:Merkle–Damgård⟫ (MD5, SHA-1, SHA-2)

      IV ──▶ ⟪c:compress⟫ ──▶ ⟪c:compress⟫ ──▶ ⟪c:compress⟫ ──▶ ⟪g:digest = the final state⟫
                ▲            ▲            ▲
             block 1      block 2      block 3 + padding (which includes the message length)
    '''),
    P('''The **IV** in that picture is the hash's starting state: a fixed public value, not a secret key.'''),
    P('''Because the digest is the whole internal state, anyone who knows `SHA-256(secret ‖ message)` and the length of the secret can *continue* hashing from that state and compute `SHA-256(secret ‖ message ‖ padding ‖ extra)` **without knowing the secret**. This is a **length-extension attack**,
    and it is why `sha256(key + message)` is **not** a MAC. Two ways around it: use **HMAC**, which nests two hashes so the state is never exposed (below), or use a hash that has no such weakness (SHA-3, BLAKE2, or truncated SHA-512/256). If you ever see a signature scheme written as `hash(secret + data)`,
    treat it as a bug: a number of real web APIs have been forged this way.'''),

    H2('What hashes are used for', 'uses'),
    TABLE(['Use', 'How', 'Which property it relies on'], [
        ['**Integrity checks**', '`shasum -a 256 -c SHA256SUMS` after a download', 'second-preimage resistance (and a trustworthy source for the digest)'],
        ['**Digital signatures**', 'sign the *hash* of a document instead of the document itself (hash-then-sign)', 'collision resistance: otherwise one signature covers two documents'],
        ['**Password storage**', 'store a salted, slow hash, never the password', 'preimage resistance, plus deliberate slowness'],
        ['**MACs and KDFs**', 'HMAC, HKDF, PBKDF2 are built from a hash', 'pseudo-randomness of the output'],
        ['**Content addressing**', 'Git objects, Docker image layers, deduplicating backups: the name *is* the hash', 'collision resistance'],
        ['**Blockchains and logs**', 'link records into a chain; summarise many records in a Merkle tree', 'collision resistance and one-wayness (see [the blockchain chapter](#blockchain))'],
        ['**Certificate fingerprints**', '`openssl x509 -fingerprint -sha256` identifies a certificate', 'collision resistance'],
        ['**Threat intelligence**', 'hashes of known-bad files shared as indicators', 'preimage resistance; also why malware authors recompile to change the hash'],
    ], 'Where hashes show up'),
    P('''A **Merkle tree** summarises many records by hashing them in pairs, then hashing those hashes, until one root remains. [The blockchain chapter](#blockchain) builds one.'''),
    P('''`openssl dgst` hashes a file or standard input with a chosen algorithm, and with `-hmac` it computes an HMAC. The card below is the reference.'''),
    CMD('openssl dgst', 'sec-crypto', 'brew:openssl@3', 'Hash a file or standard input with a chosen algorithm, or compute an HMAC.',
        'openssl dgst -sha256 FILE\nopenssl dgst -sha256 -hmac KEY FILE\nopenssl dgst -sha3-256 -binary FILE | xxd -p',
        ['`openssl dgst` computes digests with any algorithm OpenSSL supports. It prints `SHA2-256(file)= hex…`, a slightly different format from `shasum`, so scripts should parse the hex string and not the whole line.',
         'With `-hmac KEY` it computes an HMAC. That is convenient for a quick check against a webhook signature, but putting a secret on the command line exposes it to `ps` and to your shell history; for real use read the key from a file with `-mac HMAC -macopt hexkey:…`, or use your language\'s `hmac` module.'],
        flags=[('-sha256, -sha512, -sha3-256, -blake2b512', 'choose the algorithm'), ('-hmac KEY', 'compute an HMAC with a text key'), ('-binary', 'write raw bytes instead of hex (to pipe on)'), ('-r', 'print in the `shasum` layout: digest, then file name')],
        examples=[('ex', 'SHA-256 of a download', 'openssl dgst -sha256 ~/Downloads/installer.pkg'), ('pipe', 'The same digest in `shasum` layout, to compare with SHA256SUMS', 'openssl dgst -r -sha256 notes.txt')],
        gotchas=['macOS ships LibreSSL as `/usr/bin/openssl`, which lacks some newer algorithms. Install OpenSSL 3 with Homebrew when a command says an algorithm is unknown.'],
        see=['shasum', 'md5'], tags=['hash']),

    H2('Passwords need slow hashes', 'passwords'),
    P('''Storing `sha256(password)` looks safe and is not. SHA-256 is designed to be *fast*: a single graphics card computes billions of
    them per second, so an attacker who steals your database tries every common password against every hash in minutes. Two fixes, always
    together: a random **salt** per user (so identical passwords give different hashes and precomputed tables are useless) and a
    deliberately **slow, memory-hard** function, so each guess costs real time and memory.'''),
    WIDGET('crackcalc'),
    TABLE(['Function', 'Cost it imposes', 'OWASP minimum (2025 guidance)', 'Recommendation'], [
        ['**Argon2id**', 'memory, time and parallelism', '19 MiB memory, 2 iterations, 1 lane (and more if your server can afford it)', 'the first choice for new systems (winner of the Password Hashing Competition, RFC 9106)'],
        ['**scrypt**', 'CPU and memory', 'N = 2¹⁷, r = 8, p = 1', 'good; built into Python\'s `hashlib` wherever Python was built with OpenSSL'],
        ['**bcrypt**', 'a tunable work factor', 'cost 10 or more', 'fine and very widely supported; truncates passwords at 72 bytes'],
        ['**PBKDF2-HMAC-SHA256**', 'iterations only (no memory cost)', '600,000 iterations', 'only where compliance (FIPS) requires it'],
    ], 'Password hashing functions'),
    P('''The browser has PBKDF2 built in. Run this and change the iteration count: the time grows in proportion, which is the whole
    point. The fixed salt is only so the output is the same every time; real code generates a random one per password and stores it next
    to the hash.'''),
    JSRUN('''
    const enc = new TextEncoder();
    const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');

    async function pbkdf2(password, salt, iterations) {
      const base = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveBits']);
      const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode(salt), iterations }, base, 256);
      return hex(bits);
    }

    console.log(await pbkdf2('correct horse', 'salt-for-alice', 1000));
    console.log(await pbkdf2('correct horse', 'salt-for-bob', 1000));        // same password, different salt
    console.log(await pbkdf2('correct horse', 'salt-for-alice', 1000));      // same salt again: same result
    ''', browser=True),
    P('''Change `1000` to `600000` in all three calls and run again: the pause you notice is the work every single guess now costs an
    attacker.'''),
    P('''On your Mac, the Python from Homebrew or python.org has `hashlib.scrypt`, because it is built with OpenSSL. (Apple's own `/usr/bin/python3` is built with
    LibreSSL and has no `scrypt`, and neither has the in-page Python, which is why the box above uses the browser.) This is the whole job with nothing but the standard library. For a real application prefer a
    library such as `argon2-cffi`, which picks safe parameters and stores them inside the hash string:'''),
    FILE('passwords.py', '''
    import hashlib, hmac, os

    N, R, P = 2**17, 8, 1       # 128 MB of memory and a good part of a second for every guess
    ROOM = 2**28                # hashlib refuses to use more than 32 MB unless you allow it

    def hash_password(password: str) -> str:
        salt = os.urandom(16)
        digest = hashlib.scrypt(password.encode(), salt=salt, n=N, r=R, p=P, maxmem=ROOM)
        return f"scrypt${N}${R}${P}${salt.hex()}${digest.hex()}"

    def check_password(password: str, stored: str) -> bool:
        _, n, r, p, salt, digest = stored.split("$")       # the stored parameters, not today's: old hashes stay valid
        candidate = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), maxmem=ROOM)
        return hmac.compare_digest(candidate.hex(), digest)

    stored = hash_password("correct horse battery staple")
    print(stored[:40] + "…")
    print(check_password("correct horse battery staple", stored), check_password("Tr0ub4dor&3", stored))
    '''),

    H3('Salt, pepper and rainbow tables', 'salt'),
    P('''Without a salt, two users with the same password have the same hash, so an attacker can compute the hashes of a million likely passwords **once** and look up every stolen hash in that table. (A **rainbow table** is a compressed form of the same idea, trading time for space.) A random per-user **salt**, stored next to the hash,
    ruins this: the same password now hashes differently for every user, so each stolen hash has to be attacked on its own. The salt is not secret and it is not a key; it only makes each hash unique.'''),
    RUN('''
    import hashlib

    users = {"alice": "summer2026", "bob": "summer2026", "carol": "Tr0ub4dor&3"}
    common = ["123456", "password", "summer2026", "qwerty", "letmein"]
    lookup = {hashlib.sha256(p.encode()).hexdigest(): p for p in common}      # the attacker precomputes this table once

    print("-- unsalted: sha256(password)")
    unsalted = {u: hashlib.sha256(p.encode()).hexdigest() for u, p in users.items()}
    for u, h in unsalted.items():
        print(f"  {u:6} {h[:16]}…  cracked by lookup: {lookup.get(h, '-')}")
    print("  alice and bob have the same hash:", unsalted["alice"] == unsalted["bob"], " <- also reveals that they share a password")

    print("-- salted: sha256(salt + password)")
    salts = {"alice": bytes.fromhex("11223344"), "bob": bytes.fromhex("99aabbcc"), "carol": bytes.fromhex("01020304")}
    salted = {u: hashlib.sha256(salts[u] + p.encode()).hexdigest() for u, p in users.items()}
    for u, h in salted.items():
        print(f"  {u:6} {h[:16]}…  cracked by the same lookup table: {lookup.get(h, '-')}")
    print("  alice and bob have the same hash:", salted["alice"] == salted["bob"])
    '''),
    P('''The salted version still falls to an attacker who guesses passwords one user at a time, which is why the second ingredient is **slowness**. A **pepper** is an extra secret, the same for every user, kept *outside* the database (in application configuration, a secret manager or an **HSM**, a hardware security module) and mixed in with an HMAC, so a stolen database alone is not enough to start guessing. It is a useful
    extra layer, not a replacement for a salt and a slow hash.'''),
    P('''Argon2id, scrypt, bcrypt and PBKDF2 do **key stretching**: they turn a short, guessable password into a hash that costs the attacker real time and (for the memory-hard ones) real memory *per guess*, which wrecks the economics of GPUs and custom chips. Tune the cost so one login takes roughly 100 to 500 ms on your server, and raise it as hardware gets faster.
    Because the parameters are part of the result, store them with it; the standard layout does:'''),
    ANAT('A stored Argon2id password hash, piece by piece', [
        ('$argon2id', 'the algorithm and variant. Argon2**id** mixes the data-dependent and data-independent modes, and is the recommended one'),
        ('$v=19', 'the Argon2 version (0x13)'),
        ('$m=19456,t=2,p=1', 'the cost: **m**emory in KiB (19 MiB), **t**ime (iterations), **p**arallelism (lanes). Stored so you can raise them later and still verify old hashes'),
        ('$c29tZXNhbHRzYWx0MTIz', 'the **salt**, base64: random, unique per user, not secret'),
        ('$nJc3Nl7vQb2aXHq5mO5t0g…', 'the derived **hash** itself, base64. This is the only part an attacker has to guess against'),
    ]),
    P('''Here is the whole life of a password, from sign-up to login. Step through it, and notice that the password itself is never written down: only the salted, slow hash is.'''),
    WIDGET('cryptoseq', name='login'),
    P('''Two more habits matter as much as the algorithm. **Length beats complexity**: a long passphrase has more entropy than `P@ssw0rd!`, and the policy should allow at least 64 characters and block passwords found in breaches. A common way to check is the Have I Been Pwned *k-anonymity* API: send only the **first five hex characters of the password's SHA-1**,
    receive every leaked hash that starts that way, and compare the rest locally. The service never sees the password, or even its full hash. (SHA-1 is acceptable here because the goal is an index into a list, not security against collisions.)'''),

    H2('MACs: integrity with a shared key', 'macs'),
    P('''A hash alone cannot prove *who* produced it, because anyone can compute one. Mix a secret key in and you get a **MAC**: only
    someone with the key can produce or check the tag. HMAC (RFC 2104) builds a MAC safely from any hash. You already used it to verify
    webhooks in [the APIs chapter](#apis); it also signs AWS API requests, session cookies and JWTs that use `HS256`:'''),
    RUN('''
    import base64, hashlib, hmac, json

    def b64url(b: bytes) -> str:
        return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

    KEY = b"server-side secret, never sent"
    header = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    payload = b64url(json.dumps({"sub": "learner", "role": "viewer"}, separators=(",", ":")).encode())
    sig = b64url(hmac.new(KEY, f"{header}.{payload}".encode(), hashlib.sha256).digest())
    token = f"{header}.{payload}.{sig}"
    print(token)

    def verify(tok: str) -> bool:
        h, p, s = tok.split(".")
        good = b64url(hmac.new(KEY, f"{h}.{p}".encode(), hashlib.sha256).digest())
        return hmac.compare_digest(good, s)

    forged_payload = b64url(json.dumps({"sub": "learner", "role": "admin"}, separators=(",", ":")).encode())
    print("original valid:", verify(token))
    print("role=admin forgery valid:", verify(f"{header}.{forged_payload}.{sig}"))
    '''),
    P('''That is a complete, correct HS256 JWT built by hand. The attacker can read and edit the payload, but without the key cannot make
    a matching signature, so promoting `viewer` to `admin` fails. Real servers must also check `exp`, and must refuse a token whose header
    says `"alg": "none"`: a famous class of bugs came from libraries that believed the header.'''),

    H3('HMAC, built by hand', 'hmac-inside'),
    P('''HMAC is defined for any hash, with a block size *B* (64 bytes for SHA-256): `HMAC(K, m) = H((K′ ⊕ opad) ‖ H((K′ ⊕ ipad) ‖ m))`, where `K′` is the key padded with zeros to *B* bytes (or hashed first if it is longer) and `ipad`, `opad` are the bytes `0x36` and `0x5c` repeated. The nesting is the point:
    the outer hash covers the inner digest, so a length-extension attack has no exposed state to continue from. It fits in six lines, and matches the library:'''),
    ASCII('''
      message ────────────────────┐
      K′ ⊕ ipad ────────────┐     │
                            ▼     ▼
                      ⟪c:H( K′⊕ipad ‖ message )⟫ ──▶ inner digest ──┐
      K′ ⊕ opad ────────────────────────────────────────┐       │
                                                        ▼       ▼
                                                  ⟪c:H( K′⊕opad ‖ inner digest )⟫ ──▶ ⟪g:HMAC tag⟫

      ⟪d:K′ is the key padded with zeros to the hash's block size.⟫
      ⟪d:The nesting hides the inner state, so length extension has nothing to continue from.⟫
    '''),
    RUN('''
    import hashlib, hmac

    def my_hmac(key: bytes, msg: bytes, h=hashlib.sha256, block=64) -> bytes:
        if len(key) > block:
            key = h(key).digest()
        key = key.ljust(block, b"\\x00")
        inner = h(bytes(k ^ 0x36 for k in key) + msg).digest()
        return h(bytes(k ^ 0x5C for k in key) + inner).digest()

    key, msg = b"key", b"The quick brown fox jumps over the lazy dog"
    print("by hand :", my_hmac(key, msg).hex())
    print("hmac.new:", hmac.new(key, msg, hashlib.sha256).hexdigest())
    print("same    :", my_hmac(key, msg) == hmac.new(key, msg, hashlib.sha256).digest())
    print("naive sha256(key + msg) is a different value:", hashlib.sha256(key + msg).hexdigest()[:16] + "…")
    '''),
    H3('Comparing a MAC: the side channel in `==`', 'compare'),
    P('''The second classic MAC bug is not in the hash at all but in how the tag is *checked*. Ordinary string comparison stops at the first byte that differs, so it returns faster the more leading bytes are right. An attacker who can measure that (over a network, with enough samples) guesses the tag one byte at a time. The simulation counts comparisons instead of
    measuring time, so the result is exact:'''),
    RUN('''
    import hmac, hashlib

    secret = b"server-only"
    tag = hmac.new(secret, b"amount=100", hashlib.sha256).digest()[:6]      # a 6-byte tag, to keep the demo short

    def naive_equal(a, b):
        steps = 0
        for x, y in zip(a, b):
            steps += 1
            if x != y:
                return False, steps                               # early exit: the leak
        return len(a) == len(b), steps

    guess = bytearray(6)
    queries = 0
    for pos in range(6):
        best = max(range(256), key=lambda v: naive_equal(bytes(guess[:pos]) + bytes([v]) + bytes(5 - pos), tag)[::-1])
        queries += 256
        guess[pos] = best
    print("forged tag :", bytes(guess).hex())
    print("real tag   :", tag.hex(), "- recovered with", queries, "queries instead of 2^48 guesses")
    print("compare_digest takes the same time for every input; use it:", hmac.compare_digest(tag, bytes(guess)))
    '''),
    TABLE(['Where a MAC is used', 'What it covers', 'Watch out for'], [
        ['**Webhook and API signatures** (GitHub, Stripe, AWS SigV4)', 'the request body, often with a timestamp', 'compare with `compare_digest`; reject old timestamps to stop replays'],
        ['**JWT `HS256`, signed cookies**', 'a token or session value', 'a weak or shared secret; accepting `alg: none`'],
        ['**TLS 1.2 record MAC, IPsec ESP integrity**', 'every packet', 'in new designs use an AEAD, which fuses encryption and the MAC'],
        ['**Key derivation** (HKDF, PBKDF2)', 'turns one secret into many keys', 'use a salt and a distinct `info` for each purpose'],
    ], 'MACs in the wild'),
    P('''A MAC proves the sender knew the key and that the message is intact, but it does **not** prove *which* of two key-holders sent it (both can compute it) and it does not stop **replay**: a valid message is valid every time it is sent again. Replay needs a timestamp or counter *inside* the authenticated data.
    The asymmetric version, where only one party can produce the tag and anyone can check it, is a **digital signature**, covered in [the signatures chapter](#crypto-signatures).'''),

]

blocks += [
    H2('Practice', 'practice'),
    EX('crypto-ex-sha256-in-the-browser', 'SHA-256 in the browser', 'js',
       '''Write `async function sha256hex(text)` that returns the SHA-256 digest of the UTF-8 bytes of `text` as a lowercase hex string,
       using `crypto.subtle.digest`. Inside an `async` function `main`, print the digest of `hello` and call `main()`.''',
       '''
       async function sha256hex(text) {
         const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
         return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('');
       }

       async function main() {
         console.log(await sha256hex('hello'));
       }
       main();
       ''',
       hints=['`new TextEncoder().encode(text)` gives the UTF-8 bytes.', '`digest` returns an `ArrayBuffer`; wrap it in `Uint8Array` and format each byte with `toString(16).padStart(2, \'0\')`.'],
       why='''Web Crypto works on bytes, not strings, and returns raw bytes, so every real use has the same two conversions at the edges.
       `padStart` matters: without it, a byte such as `0x0a` becomes `a` and the hex string is too short and wrong.''',
       starter='''
       async function sha256hex(text) {
         // your code
       }

       async function main() {
         console.log(await sha256hex('hello'));
       }
       main();
       ''',
       check='''
       assert(typeof sha256hex === 'function', 'Define sha256hex.');
       const h = await sha256hex('hello');
       assert(h === '2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824', 'Wrong digest for "hello": ' + h);
       assert((await sha256hex('')).startsWith('e3b0c442'), 'The empty string has a digest too (e3b0c442…).');
       assert((await sha256hex('é')).length === 64, 'Hash the UTF-8 bytes and pad every byte to two hex digits.');
       assert(out.includes('2cf24dba5fb0a30e'), 'Print the digest of hello.');
       '''),
    EX('crypto-ex-verify-manifest', 'Write shasum -c', 'py',
       '''A release ships a manifest that maps file names to SHA-256 digests. Write `verify(manifest, files)` that returns a dict mapping each name **in the manifest** to `"OK"` (the file's digest matches), `"FAILED"` (it does not) or `"MISSING"` (the file is not in `files`). Then print one `name: STATUS` line per
       entry, sorted by name, like `shasum -c`.''',
       '''
       import hashlib

       def sha256(b):
           return hashlib.sha256(b).hexdigest()

       FILES = {"a.txt": b"hello", "b.txt": b"world", "c.txt": b"tampered!"}
       MANIFEST = {"a.txt": sha256(b"hello"), "b.txt": sha256(b"world"), "c.txt": sha256(b"original"), "d.txt": sha256(b"gone")}

       def verify(manifest, files):
           result = {}
           for name, digest in manifest.items():
               if name not in files:
                   result[name] = "MISSING"
               elif sha256(files[name]) == digest:
                   result[name] = "OK"
               else:
                   result[name] = "FAILED"
           return result

       for name, status in sorted(verify(MANIFEST, FILES).items()):
           print(f"{name}: {status}")
       ''',
       hints=['Three cases, in this order: not in `files` (MISSING), digest equal (OK), otherwise FAILED.', '`hashlib.sha256(data).hexdigest()` gives the digest as lowercase hex.'],
       why='''This is all `shasum -c` does. Note what it does *not* do: the manifest is only as trustworthy as the channel it came through. If an attacker can replace the files, they can replace the manifest in the same place, so a real release signs the manifest (see the signatures chapter).''',
       starter='''
       import hashlib

       def sha256(b):
           return hashlib.sha256(b).hexdigest()

       FILES = {"a.txt": b"hello", "b.txt": b"world", "c.txt": b"tampered!"}
       MANIFEST = {"a.txt": sha256(b"hello"), "b.txt": sha256(b"world"), "c.txt": sha256(b"original"), "d.txt": sha256(b"gone")}

       def verify(manifest, files):
           return {}
       ''',
       check='''
       r = verify(MANIFEST, FILES)
       assert r == {"a.txt": "OK", "b.txt": "OK", "c.txt": "FAILED", "d.txt": "MISSING"}, "Unexpected result: " + repr(r)
       assert verify({}, {"x": b"1"}) == {}, "Only names in the manifest are reported"
       assert verify({"x": sha256(b"")}, {"x": b""}) == {"x": "OK"}, "An empty file has a digest too"
       assert out.splitlines() == ["a.txt: OK", "b.txt: OK", "c.txt: FAILED", "d.txt: MISSING"], "Print sorted 'name: STATUS' lines. Got: " + repr(out)
       '''),
    EX('crypto-ex-webhook-signature', 'Verify a signed webhook', 'py',
       '''A provider signs each webhook with `HMAC-SHA256(secret, f"{timestamp}.{body}")`, sent as lowercase hex along with the Unix `timestamp`. Write `verify_webhook(secret, body, timestamp, signature, now, tolerance=300)` that returns `True` only if the timestamp is within `tolerance` seconds of `now` **and** the signature is correct. Compare in constant time.''',
       '''
       import hashlib, hmac

       def sign(secret, timestamp, body):
           return hmac.new(secret, f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()

       def verify_webhook(secret, body, timestamp, signature, now, tolerance=300):
           if abs(now - timestamp) > tolerance:
               return False
           return hmac.compare_digest(sign(secret, timestamp, body), signature)

       sig = sign(b"whsec_demo", 1700000000, b'{"event":"paid"}')
       print(verify_webhook(b"whsec_demo", b'{"event":"paid"}', 1700000000, sig, now=1700000100))
       ''',
       hints=['Check the timestamp first: a valid signature on a stale message is still a replay.', 'Use `hmac.compare_digest(a, b)` with two strings (or two bytes objects), not `==`.'],
       why='''Two defences in nine lines. The MAC stops forgery and tampering, and the timestamp, covered by the MAC so it cannot be changed, limits replay to a few minutes. Real providers also tell you to compare in constant time, because a plain `==` leaks how many leading characters were right.''',
       starter='''
       import hashlib, hmac

       def sign(secret, timestamp, body):
           return hmac.new(secret, f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()

       def verify_webhook(secret, body, timestamp, signature, now, tolerance=300):
           return False
       ''',
       check='''
       import hashlib, hmac
       def mk(secret, ts, body):
           return hmac.new(secret, f"{ts}.".encode() + body, hashlib.sha256).hexdigest()
       body, S, ts = b'{"event":"paid"}', b"whsec_demo", 1700000000
       good = mk(S, ts, body)
       assert verify_webhook(S, body, ts, good, now=ts + 100), "A fresh, correct signature must verify"
       assert not verify_webhook(S, body + b" ", ts, good, now=ts + 100), "A changed body must fail"
       assert not verify_webhook(b"other", body, ts, good, now=ts + 100), "A wrong secret must fail"
       assert not verify_webhook(S, body, ts, good, now=ts + 301), "A timestamp older than the tolerance must fail, even if the MAC is right"
       assert not verify_webhook(S, body, ts + 1, good, now=ts + 100), "The timestamp is part of what is signed"
       assert verify_webhook(S, body, ts, good, now=ts + 1000, tolerance=2000), "tolerance must be a parameter"
       '''),
    CHECK('crypto-ch-hashing-checkpoint', 'Hashing and MACs checkpoint',
          Q('Why is a plain `sha256(password)` a poor way to store passwords?', [('SHA-256 is broken', False), ('It is fast, so stolen hashes can be guessed at billions per second, and without a salt equal passwords share a hash', True), ('Its output is too short', False), ('It cannot handle Unicode', False)],
            'SHA-256 is a fine hash, but password storage needs a per-user salt and a deliberately slow, memory-hard function such as Argon2id, scrypt or bcrypt.'),
          Q('About how many hash evaluations does it take to find a collision in an n-bit digest?', [('2ⁿ', False), ('2ⁿ⁄²', True), ('n²', False), ('2ⁿ⁺¹', False)],
            'The birthday bound: collisions appear after roughly the square root of the number of possible digests. A 128-bit digest therefore gives only about 64 bits of collision resistance.'),
          Q('Why is `sha256(key + message)` not a safe MAC?', [('SHA-256 cannot take a key', False), ('Length extension: from the digest an attacker can continue hashing and forge a valid tag for an extended message', True), ('It is too slow', False), ('The key is sent with the message', False)],
            'SHA-2 outputs its full internal state, so the digest can be extended. HMAC nests two hashes to avoid that. SHA-3 and BLAKE2 do not have the problem.'),
          Q('What does a salt do for password storage?', [('It encrypts the password', False), ('It makes identical passwords hash differently and defeats precomputed tables', True), ('It slows down each guess', False), ('It must be kept secret in the application\'s configuration', False)],
            'A salt is public and unique per user. It stops table lookups and cross-user matching; slowness comes from the cost parameters, and a secret extra input is a pepper.'),
          Q('What does a hash like `$argon2id$v=19$m=19456,t=2,p=1$…$…` contain?', [('Only the hash', False), ('The algorithm, its cost parameters, the salt and the hash, so it can be verified and upgraded later', True), ('The password, encrypted', False), ('A signature', False)],
            'The parameters and salt travel with the hash, so verification needs nothing else and you can raise the cost for new passwords without breaking old ones.'),
          Q('You verify a webhook signature with `signature == expected`. What is the problem?', [('Nothing', False), ('The comparison can return early, leaking how much of the tag was right (a timing side channel); use a constant-time compare', True), ('`==` is slower than `compare_digest`', False), ('Strings cannot be compared', False)],
            'An early-exit comparison lets an attacker recover a valid tag byte by byte. `hmac.compare_digest` takes the same time wherever the difference is.')),
    H2("See it for real: hash a file and verify a download", "real"),
    P("Hashes are everywhere in real life: download pages, package managers and `git`. Compute them yourself."),
    SH("echo -n hello | shasum -a 256"),
    SH("echo -n hellp | shasum -a 256"),
    SH("shasum -a 256 ~/Downloads/some-file.dmg"),
    SH("openssl dgst -sha256 ~/Downloads/some-file.dmg"),
    P("The first two differ in one letter and share nothing (the avalanche effect). The last two give the same answer two ways. To verify a download compare it with the publisher's checksum, published somewhere other than the download link."),
    H3("A keyed hash"),
    SH("echo -n \"message\" | openssl dgst -sha256 -hmac \"secret-key\""),
    P("Change the key or the message by one character and the whole result changes; without the key nobody can produce the right one."),
    H3("Hashes in git"),
    SH("git hash-object README.md"),
    P("Every file and commit in a repository is named by a hash of its content."),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now state the three properties of a cryptographic hash and size a digest with the birthday bound; say why MD5 and SHA-1 are retired and what a length-extension attack is; verify downloads and manifests with SHA-256; store passwords with a salted, memory-hard hash; and build and verify an HMAC, compare tags in constant time and add replay protection to a signed webhook."),
    P("[Web APIs](#apis) already used HMAC to verify signed webhooks. The same construction is what you built here."),
    P("Next: [Hash Collisions](#crypto-collisions) shows exactly how MD5 and SHA-1 were broken, and how a collision becomes two files with one digest. After it, [Symmetric Encryption](#crypto-symmetric) adds what a hash cannot do, keeping data secret under a shared key: DES to AES to ChaCha20, the modes of operation, and why the default today is authenticated encryption, a cipher and a MAC used together."),
]

terms = [
    ('hash', 'a one-way function giving a fixed-size digest; any change to the input changes the digest'),
    ('digest', 'the fixed-size output of a hash function'),
    ('preimage', 'an input that hashes to a given digest; finding one should take about 2 to the power n work'),
    ('collision (cryptography)', 'two different inputs with the same digest; finding one takes only about 2 to the power n/2 work (the birthday bound)'),
    ('length extension', 'an attack on Merkle–Damgård hashes: from H(secret + m) an attacker can compute H(secret + m + padding + more) without the secret'),
    ('salt', 'random bytes stored with a password hash so equal passwords hash differently'),
    ('pepper', 'a secret value, shared by all users and kept outside the database, mixed into password hashes'),
    ('rainbow table', 'a precomputed, compressed table of hashes of likely passwords; defeated by salts'),
    ('key stretching', 'making each password guess expensive with a slow, tunable function such as PBKDF2, bcrypt, scrypt or Argon2'),
    ('Argon2id', 'the recommended memory-hard password hash (RFC 9106), with tunable memory, time and parallelism'),
    ('MAC', 'message authentication code: a tag computed with a shared secret key that proves integrity and origin'),
    ('HMAC', 'a standard way to build a MAC from a hash function such as SHA-256'),
    ('constant-time comparison', 'comparing two secrets in a time that does not depend on where they first differ (hmac.compare_digest)'),
    ('avalanche effect', 'changing one input bit flips about half of the output bits'),
    ('k-anonymity (password lookup)', 'checking a value against a list by sending only a short prefix of its hash, so the service never learns it'),
]

CHAPTER = chapter('crypto-hashing', 'Hashing and MACs',
                  'What a hash promises and how it fails (collisions, the birthday bound, length extension), why passwords need salted slow hashes, and how HMAC proves a message came from a key-holder',
                  'crypto-classical', 120,
                  ['State the three properties of a cryptographic hash, and use the birthday bound to size a digest',
                   'Say why MD5 and SHA-1 are retired, what a length-extension attack is and why HMAC avoids it',
                   'Verify downloads and manifests with SHA-256, and store passwords with a salted, memory-hard hash with sensible parameters',
                   'Build and verify an HMAC, compare tags in constant time, and add replay protection to a signed webhook'],
                  blocks, terms, part='sec', file='41.03-hashing.gm',
                  needs=['crypto', 'apis', 'py-modules'],
                  summary=[
                      'A hash maps any input to a fixed-size digest. Preimage, second-preimage and collision resistance are the three promises, and collisions cost only about 2 to the power n/2 work.',
                      'MD5 and SHA-1 are retired because collisions can be found. Length extension lets an attacker continue a Merkle–Damgård hash from a known digest; HMAC avoids that trap.',
                      'A fast hash is the wrong tool for passwords. Store a salt and a slow, memory-hard hash such as Argon2id.',
                      'A MAC proves the message came from someone who holds the key and was not changed. Compare tags in constant time, and put a timestamp in the signed data to stop replay.',
                  ])
