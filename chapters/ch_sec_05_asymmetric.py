from lib import *

# Security part, section "Encryption", chapter 2 of 2. Asymmetric cryptography: RSA, Diffie-Hellman, elliptic curves, hybrid encryption, post-quantum.
# The Diffie-Hellman explanation, its lab and its code moved here from the old single crypto chapter.

blocks = [
    P('''Symmetric encryption has one big problem: both sides need the same secret key, and you cannot send it over the network you are trying to protect. **Asymmetric** (or *public-key*) cryptography solves it with key **pairs**: a **private key** you never share and a **public key** you give to everyone. What one key does, only the other can undo. This chapter builds the three
    big constructions from first principles, with code you can run: **RSA**, **Diffie-Hellman key exchange**, and **elliptic-curve** cryptography. It then shows how they combine with symmetric encryption (**hybrid** encryption, which is what every real protocol does) and what the arrival of quantum computers does to all of them. The next chapter covers the other thing key pairs do, digital signatures.'''),

    H2('The idea: two keys, one trapdoor', 'idea'),
    P('''Public-key cryptography rests on **one-way functions with a trapdoor**: operations that are easy in one direction and infeasible to reverse, unless you know a secret. Multiplying two large primes is easy; factoring the product is not (RSA). Raising a number to a power modulo a prime is easy; recovering the exponent is not (Diffie-Hellman). Adding a point to itself *k* times on an elliptic curve is easy; recovering *k* is not (ECC).
    The secret that makes the hard direction easy is the private key. Three operations come out of that:'''),
    TABLE(['Operation', 'Who uses which key', 'What it gives you', 'Example'], [
        ['**Encrypt to someone**', 'encrypt with the recipient\'s **public** key; decrypt with their **private** key', 'confidentiality without a shared secret', 'RSA-OAEP, or the key-wrapping step of hybrid encryption'],
        ['**Sign**', 'sign with your **private** key; anyone verifies with your **public** key', 'integrity, authenticity, non-repudiation', 'Ed25519, RSA-PSS, ECDSA (next chapter)'],
        ['**Agree on a key**', 'each side combines its **private** key with the other\'s **public** key and gets the same secret', 'a fresh shared key over an open channel', 'Diffie-Hellman, X25519, ECDH'],
    ], 'What a key pair is used for'),
    TABLE(['', 'Symmetric (AES, ChaCha20)', 'Asymmetric (RSA, ECC)'], [
        ['**Keys**', 'one shared secret per pair of parties', 'a public/private pair per party'],
        ['**Keys for n parties**', 'n(n−1)/2: 1,000 people need 499,500 shared keys', '2n: 1,000 people need 1,000 pairs'],
        ['**Key distribution**', 'the hard part: a secret must travel safely', 'the public key can be published, but you must be sure *whose* it is (certificates, next chapters)'],
        ['**Speed**', 'very fast (GB/s)', 'hundreds to thousands of times slower'],
        ['**Key size for 128-bit strength**', '128 bits', '3072-bit RSA or 256-bit elliptic curve'],
        ['**Data size**', 'any length', 'tiny: RSA encrypts less than its modulus size'],
        ['**In practice**', 'carries the data', 'sets up the keys and proves identity'],
    ], 'Symmetric versus asymmetric'),

    H2('RSA from first principles', 'rsa'),
    P('''RSA (Rivest, Shamir and Adleman, 1977) is built on the difficulty of factoring. Everything is arithmetic on whole numbers. Key generation takes five steps:'''),
    OL('Pick two large secret **primes**, `p` and `q`, and multiply: `n = p·q`. The number `n` (the **modulus**) goes in the public key; `p` and `q` are thrown away or kept secret.',
       'Compute `φ(n) = (p−1)(q−1)`, the count of numbers below `n` that share no factor with it.',
       'Choose the **public exponent** `e`, coprime to φ(n). Almost everyone uses **65537** (2¹⁶+1): it is prime, and it makes encryption and signature checking fast.',
       'Compute the **private exponent** `d`, the modular inverse of `e`: `d·e ≡ 1 (mod φ(n))`.',
       'The **public key** is `(n, e)`; the **private key** is `d` (with `p` and `q` for speed).'),
    P('''To encrypt a number `m < n`, compute `c = mᵉ mod n`. To decrypt, compute `m = cᵈ mod n`. It works because of Euler's theorem: `mᵉᵈ = m¹⁺ᵏᵠ(ⁿ⁾ ≡ m`. An attacker who could factor `n` would find `p` and `q`, compute `φ(n)` and `d`, and break it; nobody knows how to do that for a large `n` in feasible time. This is the classic textbook example, with numbers small enough to follow by hand:'''),
    RUN('''
    p, q = 61, 53
    n = p * q                      # 3233: the public modulus
    phi = (p - 1) * (q - 1)        # 3120
    e = 17                         # public exponent, coprime to 3120
    d = pow(e, -1, phi)            # 2753: the private exponent (modular inverse)
    print(f"public key (n, e) = ({n}, {e})   private key d = {d}")

    m = 65                         # the "message": a number below n
    c = pow(m, e, n)               # encrypt: c = m^e mod n
    print(f"encrypt {m} -> {c}")
    print(f"decrypt {c} -> {pow(c, d, n)}")

    # signing is the same operation in reverse: "encrypt" with d, anyone checks with e
    s = pow(m, d, n)
    print(f"sign {m} -> {s};  anyone verifies: {pow(s, e, n)}")
    '''),
    P('''Try your own primes in the lab. It shows every number in the key, encrypts a short message, and then plays the attacker: it factors `n` by trial division and recovers the private key. Watch what happens to the attacker's time as the primes grow, and why real moduli have 2048 bits or more:'''),
    WIDGET('rsalab'),
    H3('Real key sizes, and how a real key is made', 'rsa-size'),
    P('''Real RSA works with numbers of 2048 bits or more. Generating a key means finding two random primes of about 1024 bits, which is done by picking random odd numbers and testing them with the **Miller-Rabin** probabilistic test until two pass. The code below does exactly that, with a seeded generator so the output is repeatable (a real key
    pair must use a CSPRNG), and makes a 512-bit key, enough to see the shape of the operations:'''),
    RUN('''
    import math, random

    def is_probable_prime(n, rng, rounds=20):                       # Miller-Rabin
        if n < 4:
            return n in (2, 3)
        if n % 2 == 0:
            return False
        d, s = n - 1, 0
        while d % 2 == 0:
            d, s = d // 2, s + 1
        for _ in range(rounds):
            x = pow(rng.randrange(2, n - 1), d, n)
            if x in (1, n - 1):
                continue
            for _ in range(s - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else:
                return False
        return True

    def random_prime(bits, rng):
        while True:
            candidate = rng.getrandbits(bits) | (1 << (bits - 1)) | 1     # right size, odd
            if is_probable_prime(candidate, rng):
                return candidate

    rng = random.Random(2026)                                      # demo only. Real keys need a CSPRNG
    p, q = random_prime(256, rng), random_prime(256, rng)
    n, e = p * q, 65537
    d = pow(e, -1, math.lcm(p - 1, q - 1))
    print("modulus size:", n.bit_length(), "bits   p:", p.bit_length(), "bits   q:", q.bit_length(), "bits")

    m = int.from_bytes(b"attack at dawn", "big")
    c = pow(m, e, n)
    print("ciphertext size:", (c.bit_length() + 7) // 8, "bytes: the whole modulus, however short the message")
    print("decrypted:", pow(c, d, n).to_bytes(14, "big"))
    '''),
    TABLE(['RSA key size', 'Strength', 'Status'], [
        ['512, 768 bits', 'broken', 'factored routinely; "export-grade" RSA was the FREAK downgrade attack'],
        ['1024 bits', 'about 80 bits', 'retired: do not use. Believed within reach of a nation-state'],
        ['**2048 bits**', 'about 112 bits', 'the minimum accepted today; fine until about 2030 by NIST\'s plans'],
        ['**3072 bits**', 'about 128 bits', 'the sensible choice for new long-lived keys'],
        ['4096 bits', 'about 140 bits', 'much slower for modest gain; chosen by habit more than need'],
    ], 'RSA key sizes'),
    P('''The largest RSA number publicly factored is 829 bits (RSA-250, in 2020), after years of computing time on a large cluster, and the cost of the best algorithm (the general number field sieve) grows slowly with size, which is why doubling the bits does *not* double the strength. Two more costs: key generation is slow
    (finding primes), and the **private-key operation** is far slower than the public one: with `e = 65537` checking or encrypting is cheap, but decrypting or signing does a full-size exponentiation, roughly cubic in the key length.'''),
    H3('Why "textbook" RSA must never be used as is', 'rsa-padding'),
    P('''The formula `c = mᵉ mod n` has no randomness and no structure, and that causes two problems you can see directly:'''),
    RUN('''
    n, e, d = 3233, 17, 2753                        # the toy key again

    # 1. Deterministic: the same message always gives the same ciphertext, so an attacker can try every candidate.
    answers = {"YES": 1, "NO": 2}                   # a message space of two
    intercepted = pow(1, e, n)
    print("attacker re-encrypts each candidate and compares:", [a for a, v in answers.items() if pow(v, e, n) == intercepted])

    # 2. Malleable: multiplying the ciphertext by 2^e multiplies the plaintext by 2, with no key.
    m = 65
    c = pow(m, e, n)
    forged = (c * pow(2, e, n)) % n
    print("receiver decrypts the tampered ciphertext to:", pow(forged, d, n), "(twice", m, ")")
    '''),
    P('''Real systems **pad** the message with randomness and structure before the exponentiation, so equal messages encrypt differently and a tampered ciphertext no longer decrypts to something valid. The standard schemes are **OAEP** (for encryption) and **PSS** (for signatures), both of which hash and mask the message with a random seed. The older **PKCS#1 v1.5** padding is deterministic enough
    to be attacked by a *padding oracle* (Bleichenbacher, 1998, and again as ROBOT in 2017). OAEP also limits the message: a 2048-bit key with SHA-256 can encrypt at most `256 − 2·32 − 2 = 190` bytes. That is the reason RSA never encrypts bulk data: it encrypts a short symmetric key, the hybrid pattern below.'''),
    CALLOUT('danger', 'Randomness is part of the key', '''RSA fails badly when the primes are not random. If two devices ever generate keys with a common prime, anyone can compute `gcd(n₁, n₂)`, which is a prime factor of both, and both keys are broken without a single factoring operation. Researchers found exactly this on the internet in 2012, in routers and embedded devices that generated keys at first boot before they had collected entropy. You can do it yourself in the exercise below.'''),
    EX('crypto-ex-toy-rsa', 'Build RSA', 'py',
       '''Write `make_keys(p, q, e)` that returns `(n, d)`, and `rsa(m, key, n)` that computes `m` raised to `key` modulo `n` (the same operation encrypts, with `e`, and decrypts, with `d`). Check it with `p=61, q=53, e=17`, then with larger primes. Print the ciphertext of 65 and the decrypted result.''',
       '''
       def make_keys(p, q, e):
           n = p * q
           phi = (p - 1) * (q - 1)
           d = pow(e, -1, phi)
           return n, d

       def rsa(m, key, n):
           return pow(m, key, n)

       n, d = make_keys(61, 53, 17)
       c = rsa(65, 17, n)
       print(c, rsa(c, d, n))
       ''',
       hints=['`pow(e, -1, phi)` is the modular inverse in Python 3.8 and later.', 'Encryption and decryption are the same function: `pow(m, exponent, n)`.'],
       why='''That is the whole of textbook RSA. Everything a real library adds is *around* these three lines: choosing the primes safely, the padding, and constant-time arithmetic. When you read about an RSA flaw, ask which of those three it was in.''',
       starter='''
       def make_keys(p, q, e):
           return 0, 0

       def rsa(m, key, n):
           return 0
       ''',
       check='''
       n, d = make_keys(61, 53, 17)
       assert (n, d) == (3233, 2753), "For p=61, q=53, e=17 the key is n=3233, d=2753. Got " + repr((n, d))
       assert rsa(65, 17, n) == 2790, "65 encrypts to 2790"
       assert rsa(2790, d, n) == 65, "and decrypts back"
       n2, d2 = make_keys(1009, 1013, 65537)
       assert rsa(rsa(123456, 65537, n2), d2, n2) == 123456, "Must work for other primes and for e=65537"
       assert "2790" in out and "65" in out, "Print the ciphertext and the decrypted message"
       '''),
    EX('crypto-ex-shared-prime', 'Break two keys with one GCD', 'py',
       '''Two servers generated RSA keys from a weak random-number generator, and their moduli `N1` and `N2` share a prime. You intercepted `C`, encrypted to the first server with `e = 65537`. Write `break_rsa(n1, n2, e, c)` that uses `math.gcd` to factor `n1`, computes the private exponent and returns the plaintext bytes. Print them.''',
       '''
       import math

       N1 = 32764645244718654287636545541
       N2 = 31436305194763553379558337859
       E = 65537
       C = 11531582862813410050354107462

       def break_rsa(n1, n2, e, c):
           p = math.gcd(n1, n2)                      # the shared prime
           q = n1 // p
           d = pow(e, -1, (p - 1) * (q - 1))
           m = pow(c, d, n1)
           return m.to_bytes((m.bit_length() + 7) // 8, "big")

       print(break_rsa(N1, N2, E, C))
       ''',
       hints=['`math.gcd(n1, n2)` returns the prime the two moduli share; divide `n1` by it for the other prime.', 'Then do ordinary RSA key recovery: `φ = (p−1)(q−1)`, `d = pow(e, -1, φ)`, `m = pow(c, d, n1)`; convert with `m.to_bytes(length, "big")`.'],
       why='''No factoring algorithm was needed: a GCD of two 95-bit numbers took microseconds. At internet scale the same idea (take the GCD of every pair of public keys you can collect) is what exposed tens of thousands of weak keys. The lesson is the one from [Cryptography Foundations](#crypto): the strength of a key is limited by how it was generated.''',
       starter='''
       import math

       N1 = 32764645244718654287636545541
       N2 = 31436305194763553379558337859
       E = 65537
       C = 11531582862813410050354107462

       def break_rsa(n1, n2, e, c):
           return b""
       ''',
       check='''
       assert break_rsa(N1, N2, E, C) == b"vault: 4471", "The plaintext is 'vault: 4471'. Got " + repr(break_rsa(N1, N2, E, C))
       assert "vault: 4471" in out, "Print the recovered plaintext"
       import math
       p, q, r = 1000003, 1000033, 1000037
       m = int.from_bytes(b"hi", "big")
       assert break_rsa(p * q, p * r, 65537, pow(m, 65537, p * q)) == b"hi", "Must work for any pair of moduli that share a prime"
       '''),

    H2('Diffie-Hellman: agreeing on a secret in public', 'dh'),
    P('''Diffie-Hellman lets two parties who have never met agree on a shared secret while an eavesdropper watches every message. Each side
    keeps a secret number, sends a value derived from it, and combines the other side's value with its own secret. Both reach the same
    result; the eavesdropper would have to solve the discrete logarithm problem. Try it with small numbers, then let Eve attack:'''),
    WIDGET('dhmix'),
    RUN('''
    import secrets

    p = 2**127 - 1                       # a Mersenne prime, big enough for a demo, far too small for real use
    g = 3
    a = secrets.randbelow(p - 3) + 2     # Alice's secret
    b = secrets.randbelow(p - 3) + 2     # Bob's secret
    A, B = pow(g, a, p), pow(g, b, p)    # sent in public
    alice_key, bob_key = pow(B, a, p), pow(A, b, p)
    print("A and B fit in 127 bits:", A.bit_length() <= 127 and B.bit_length() <= 127)
    print("same secret on both sides:", alice_key == bob_key)
    '''),
    P('''Diffie-Hellman does *not* encrypt anything. It produces the same shared secret on two machines that have never met, which then becomes the key for a symmetric cipher. Alice and Bob agree on public numbers (a prime `p` and a base `g`) and each keeps one number secret. The code and lab above show the symmetry: both compute `g^(ab) mod p`.
    The second property to understand is what it does **not** give you: any idea *who* you are talking to.'''),
    WIDGET('cryptoseq', name='dh'),
    RUN('''
    p, g = 2**127 - 1, 3
    a, b, m = 123456789, 987654321, 55555555                   # Alice's, Bob's and Mallory's secrets
    A, B, M = pow(g, a, p), pow(g, b, p), pow(g, m, p)

    # Mallory sits on the wire, and replaces both public values with her own:
    alice_key = pow(M, a, p)                                   # Alice thinks this is a key shared with Bob
    bob_key = pow(M, b, p)                                     # Bob thinks this is a key shared with Alice
    mallory_with_alice, mallory_with_bob = pow(A, m, p), pow(B, m, p)

    print("Alice and Mallory share a key:", alice_key == mallory_with_alice)
    print("Bob and Mallory share a key:  ", bob_key == mallory_with_bob)
    print("Alice and Bob share a key:    ", alice_key == bob_key)
    print("Mallory can read and re-encrypt everything in both directions.")
    '''),
    P('''The same exchange with an attacker on the path, as a picture:'''),
    WIDGET('cryptoseq', name='mitm'),
    P('''Unauthenticated Diffie-Hellman is defeated by a **man in the middle** who runs two exchanges, one with each side. The cure is to *sign* the exchange, or authenticate it with a certificate, so each side knows whose public value it received. That is exactly what TLS and IKE (IPsec) do. Three more properties are worth knowing:'''),
    UL('**Ephemeral keys give forward secrecy.** If both sides generate a *fresh* DH pair for every session (**DHE** or **ECDHE**) and delete it afterwards, then stealing a server\'s long-term key next year does not let anyone decrypt a session recorded today. TLS 1.3 requires this.',
       '**The group matters.** Classic DH works modulo a prime; 2048-bit is the minimum (RFC 3526 group 14, RFC 7919 `ffdhe2048`), and **Logjam** (2015) showed that 512-bit "export" groups can be broken in minutes and that the widely shared 1024-bit primes were within reach of a state with a large precomputation. Use a group of 2048 bits or larger, or an elliptic curve.',
       '**Validate what you receive.** A peer\'s public value that is 0, 1 or in a small subgroup can force a predictable shared secret; libraries check this, hand-written code often does not.'),
    P('''The shared secret is not used as a key directly. Both sides run it through a key-derivation function (HKDF, in [the symmetric chapter](#crypto-symmetric)) together with a transcript of the exchange, and take as many independent keys from the result as they need.'''),

    H2('Elliptic-curve cryptography', 'ecc'),
    P('''An **elliptic curve** over a prime field is the set of points `(x, y)` that satisfy `y² = x³ + ax + b (mod p)`, together with a "point at infinity". The remarkable fact is that you can **add** two points on the curve and land on another point on the curve, with the usual rules of arithmetic. Repeated addition gives **scalar multiplication**: `k·G = G + G + … + G` (k times). With the double-and-add method that takes about log₂(k) steps,
    so it is fast even for a 256-bit `k`. The reverse, finding `k` from `G` and `k·G` (the **elliptic-curve discrete logarithm problem**), has no known shortcut, which is the trapdoor. A private key is a random number `k`; the public key is the point `k·G`. Here is a toy curve small enough to list every point:'''),
    P('''Before the code, see it. The first tab draws the real curve and the geometric rule for adding two points. The second shows the toy curve below, with its 18 points scattered over the grid and *k·G* hopping from point to point.'''),
    WIDGET('eclab'),
    RUN('''
    p, a = 17, 2                                         # the curve y^2 = x^3 + 2x + 2 over the integers mod 17
    G = (5, 1)                                           # a base point

    def add(P, Q):
        if P is None: return Q                           # None is the point at infinity: the zero of the group
        if Q is None: return P
        (x1, y1), (x2, y2) = P, Q
        if x1 == x2 and (y1 + y2) % p == 0:
            return None                                  # P + (-P) = infinity
        if P == Q:
            s = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p     # slope of the tangent
        else:
            s = (y2 - y1) * pow(x2 - x1, -1, p) % p            # slope of the chord
        x3 = (s * s - x1 - x2) % p
        return x3, (s * (x1 - x3) - y1) % p

    def mul(k, P):                                       # double and add
        result = None
        while k:
            if k & 1: result = add(result, P)
            P = add(P, P)
            k >>= 1
        return result

    print("k*G for k = 1..19:", [mul(k, G) for k in range(1, 20)])
    print("order of G:", next(k for k in range(1, 40) if mul(k, G) is None), " (19 points plus infinity)")

    alice, bob = 3, 7                                    # private keys
    A, B = mul(alice, G), mul(bob, G)                    # public keys, sent in the open
    print("ECDH: Alice computes", mul(alice, B), "and Bob computes", mul(bob, A))
    '''),
    P('''Because both sides compute `ab·G`, the exchange is Diffie-Hellman on a curve: **ECDH**. The same arithmetic on a standard 256-bit curve gives 128-bit strength with a 32-byte key. This is the **real secp256k1** curve used by Bitcoin and Ethereum (a 256-bit prime, `a = 0`, `b = 7`), using the *same* code; checking that doubling the base point gives the published coordinates:'''),
    RUN('''
    p = 2**256 - 2**32 - 977                              # secp256k1: y^2 = x^3 + 7 over this prime
    n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141     # the number of points (the order of G)
    G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
         0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

    def add(P, Q):
        if P is None: return Q
        if Q is None: return P
        (x1, y1), (x2, y2) = P, Q
        if x1 == x2 and (y1 + y2) % p == 0: return None
        s = (3 * x1 * x1) * pow(2 * y1, -1, p) % p if P == Q else (y2 - y1) * pow(x2 - x1, -1, p) % p
        x3 = (s * s - x1 - x2) % p
        return x3, (s * (x1 - x3) - y1) % p

    def mul(k, P):
        result = None
        while k:
            if k & 1: result = add(result, P)
            P = add(P, P)
            k >>= 1
        return result

    x2, y2 = mul(2, G)
    print("2G x:", hex(x2))
    print("2G y:", hex(y2))
    print("matches the published value:", x2 == 0xC6047F9441ED7D6D3045406E95C07CD85C778E4B8CEF3CA7ABAC09B95C709EE5)
    print("n * G is the point at infinity:", mul(n, G) is None)
    private = 0x1E99423A4ED27608A15A2616A2B0E9E52CED330AC530EDCC32C8FFC6A526AEDD     # a 256-bit private key (a random number)
    public = mul(private, G)
    print("the public key is a 64-byte point:", (public[0].bit_length() <= 256 and public[1].bit_length() <= 256))
    '''),
    TABLE(['Curve', 'Used for', 'Notes'], [
        ['**P-256** (secp256r1, prime256v1)', 'ECDSA and ECDH in TLS, certificates, Apple and Android hardware keys', 'NIST curve with broad hardware support; the usual web default'],
        ['**P-384, P-521**', 'higher assurance (government, CNSA)', 'larger and slower; P-384 for 192-bit strength'],
        ['**Curve25519 / X25519**', 'key exchange: TLS 1.3, SSH, WireGuard, Signal', 'designed by Daniel J. Bernstein for speed, constant-time code and no suspicious constants (RFC 7748)'],
        ['**Ed25519**', 'signatures: SSH keys, Git signing, many APIs', 'the same curve family, deterministic signatures (RFC 8032)'],
        ['**secp256k1**', 'Bitcoin, Ethereum, other blockchains', 'a Koblitz curve; same field size as P-256, different curve'],
        ['**Brainpool, SM2**', 'regional standards (EU, China)', 'only when a regulation requires them'],
    ], 'Curves you will meet'),
    P('''Elliptic curves win on size and speed, but they bring their own ways to fail. A point that is not on the curve (an **invalid-curve attack**), or a bad random number, breaks them; the **parameters** must come from a trustworthy source (the Dual_EC_DRBG affair showed what happens when they do not); and, as the next chapter shows, ECDSA signatures need a fresh unpredictable nonce for every signature.'''),

    H2('Hybrid encryption: the pattern behind every protocol', 'hybrid'),
    P('''Asymmetric operations are slow and tiny, symmetric ones fast and unlimited. Real systems use each for what it is good at. A random **data key** `K` encrypts the message with an AEAD; the asymmetric part only protects `K`. A protocol does it either by *wrapping* `K` with the recipient's public key (RSA-OAEP), or by *agreeing* `K` with a key exchange (ECDH) and feeding the result to a KDF. PGP, age, S/MIME, TLS, SSH, Signal
    and the HPKE standard (RFC 9180) all follow this shape:'''),
    ASCII('''
      sender                                                                recipient
      ⟪b:random data key K⟫ ──▶ AES-256-GCM(K, message) ──▶ ⟪y:ciphertext + tag⟫ ───────┐
            │                                                                   ├──▶ sent together
            └──▶ ⟪g:encrypt K to the recipient's PUBLIC key⟫ ──▶ ⟪y:wrapped key⟫ ───────┘
                                                                  recipient: ⟪g:PRIVATE key⟫ unwraps K, K decrypts the message
    '''),
    WIDGET('cryptoseq', name='hybrid'),
    P('''The browser can do the key-agreement variant in a few lines: two parties each generate an ECDH key pair (P-256), exchange *only the public halves*, and each derives the same AES key. Alice encrypts a message for Bob; Bob decrypts it. Nothing secret was sent:'''),
    JSRUN('''
    const enc = new TextEncoder(), dec = new TextDecoder();
    const ecdh = { name: 'ECDH', namedCurve: 'P-256' };
    const alice = await crypto.subtle.generateKey(ecdh, false, ['deriveKey']);
    const bob = await crypto.subtle.generateKey(ecdh, false, ['deriveKey']);

    // each side combines ITS private key with the OTHER side's public key
    const aes = { name: 'AES-GCM', length: 256 };
    const keyA = await crypto.subtle.deriveKey({ name: 'ECDH', public: bob.publicKey }, alice.privateKey, aes, true, ['encrypt', 'decrypt']);
    const keyB = await crypto.subtle.deriveKey({ name: 'ECDH', public: alice.publicKey }, bob.privateKey, aes, true, ['encrypt', 'decrypt']);
    const rawA = new Uint8Array(await crypto.subtle.exportKey('raw', keyA));
    const rawB = new Uint8Array(await crypto.subtle.exportKey('raw', keyB));
    console.log('both sides derived the same 256-bit key:', rawA.length * 8, rawA.every((v, i) => v === rawB[i]));

    const iv = crypto.getRandomValues(new Uint8Array(12));
    const sealed = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, keyA, enc.encode('meet at the NAS at 21:00'));
    console.log('Bob decrypts:', dec.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, keyB, sealed)));
    const pub = new Uint8Array(await crypto.subtle.exportKey('raw', alice.publicKey));
    console.log('what crossed the wire from Alice:', pub.length, 'bytes (a P-256 point)');
    ''', browser=True),

    H2('Quantum computers and post-quantum cryptography', 'pqc'),
    P('''Everything in this chapter rests on two problems, factoring and discrete logarithms (in numbers or on a curve). In 1994 Peter Shor showed that a large, fault-tolerant **quantum computer** would solve both in polynomial time, which would break RSA, Diffie-Hellman and elliptic-curve cryptography **at any key size**. No machine today can do it, but the data you encrypt now can be recorded now
    and decrypted later ("harvest now, decrypt later"), so the transition has already started. The symmetric side is much safer: Grover's algorithm only halves the strength of a key, so AES-256 and SHA-384 or SHA-512 stay comfortable.'''),
    P('''In August 2024 NIST published the first **post-quantum** standards, built on problems believed hard even for quantum computers:'''),
    TABLE(['Standard', 'Algorithm', 'Replaces', 'Based on', 'Public key', 'Ciphertext or signature'], [
        ['FIPS 203', '**ML-KEM** (Kyber)', 'ECDH, RSA key transport', 'module lattices', '1,184 bytes (ML-KEM-768)', '1,088 bytes'],
        ['FIPS 204', '**ML-DSA** (Dilithium)', 'ECDSA, RSA signatures', 'module lattices', '1,952 bytes (ML-DSA-65)', '3,309 bytes'],
        ['FIPS 205', '**SLH-DSA** (SPHINCS+)', 'a conservative backup for signatures', 'hash functions only', '32 bytes', '7,856 bytes (smallest variant) and up'],
        ['for comparison', 'X25519 / Ed25519', '', 'elliptic curves', '32 bytes', '32 bytes / 64 bytes'],
    ], 'Post-quantum standards and their sizes'),
    P('''Look at the last two columns. Post-quantum keys and signatures are tens of times larger than elliptic-curve ones, which is a direct cost in TLS handshakes, certificates and DNSSEC. For key exchange, the internet is moving to **hybrid** key exchange: X25519 combined with ML-KEM, so a session is safe unless *both* are broken. Chrome, Edge and Firefox already offer `X25519MLKEM768` in TLS, and Apple's TLS stack, which Safari uses, has offered it since macOS 26 and iOS 26. NIST's transition
    plan ([IR 8547](https://csrc.nist.gov/pubs/ir/8547/final), final since October 2026) deprecates RSA and elliptic-curve public-key algorithms after 2030 and disallows them after 2035, so any system you build with a long life should be **crypto-agile**: able to swap algorithms without a redesign. A backup key-encapsulation method (HQC) was also selected in 2025.'''),

    H2('Generating and inspecting keys on your Mac', 'tools'),
    P('''`openssl genpkey` makes keys of any type and `openssl pkey` prints them. Compare the sizes the chapter has been talking about. (The transcript uses OpenSSL 3 from Homebrew; macOS's own `openssl` is LibreSSL and has slightly different output.)'''),
    TERM('''
    $ ossl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out rsa.pem
    $ ossl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ec.pem
    $ ossl genpkey -algorithm ed25519 -out ed.pem
    $ wc -c rsa.pem ec.pem ed.pem
        2484 rsa.pem
         241 ec.pem
         119 ed.pem
    $ ossl pkey -in ed.pem -pubout -outform DER | wc -c
          44
    $ ossl pkey -in rsa.pem -noout -text | head -3
    Private-Key: (3072 bit, 2 primes)
    modulus:
        00:b6:59:c4:...
    '''),
    CMD('openssl genpkey', 'sec-crypto', 'brew:openssl@3', 'Generate a private key of any type: RSA, elliptic curve, Ed25519, X25519.',
        'openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out KEY\nopenssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out KEY\nopenssl genpkey -algorithm ed25519 -out KEY\nopenssl pkey -in KEY -pubout -out PUB',
        ['`genpkey` is the current way to make any key (older `genrsa`, `ecparam -genkey` still work). It writes a PEM-encoded private key that is **not encrypted** unless you add `-aes-256-cbc` (or use `-pass`), so protect the file with `chmod 600`.',
         '`openssl pkey` reads any key type: `-pubout` writes the public half to share, `-text -noout` prints the key\'s numbers, and `-check` validates an RSA key.'],
        flags=[('-algorithm RSA -pkeyopt rsa_keygen_bits:3072', 'an RSA key of that size'), ('-algorithm EC -pkeyopt ec_paramgen_curve:P-256', 'an elliptic-curve key on a named curve'), ('-algorithm ed25519', 'an Ed25519 signing key'), ('-aes-256-cbc', 'encrypt the key file with a passphrase'), ('pkey -pubout', 'extract the public key'), ('pkey -noout -text', 'print the key\'s fields')],
        examples=[('ex', 'A P-256 key and its public half', 'openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out ec.pem && openssl pkey -in ec.pem -pubout -out ec.pub'),
                  ('pipe', 'How many bits is this RSA key?', 'openssl pkey -in rsa.pem -noout -text | head -1')],
        gotchas=['A generated key file is an unencrypted secret. Anything that can read the file can use the key; never commit it to Git.',
                 'For SSH use `ssh-keygen -t ed25519`, which writes keys in OpenSSH\'s own format with a passphrase prompt.'],
        see=['openssl req', 'openssl x509', 'ssh-keygen'], tags=['keys', 'rsa', 'ecc']),

    EX('crypto-ex-ecdh-toy', 'Scalar multiplication and ECDH', 'py',
       '''The toy curve `y² = x³ + 2x + 2 (mod 17)` has base point `G = (5, 1)` of order 19. The function `add` is given. Write `mul(k, P)` using double-and-add, and `shared_secret(my_private, their_public)`. Print the shared secret when Alice (private key 3) and Bob (private key 7) exchange public keys.''',
       '''
       p, a = 17, 2
       G = (5, 1)

       def add(P, Q):
           if P is None: return Q
           if Q is None: return P
           (x1, y1), (x2, y2) = P, Q
           if x1 == x2 and (y1 + y2) % p == 0:
               return None
           s = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p if P == Q else (y2 - y1) * pow(x2 - x1, -1, p) % p
           x3 = (s * s - x1 - x2) % p
           return x3, (s * (x1 - x3) - y1) % p

       def mul(k, P):
           result = None
           while k:
               if k & 1:
                   result = add(result, P)
               P = add(P, P)
               k >>= 1
           return result

       def shared_secret(my_private, their_public):
           return mul(my_private, their_public)

       A, B = mul(3, G), mul(7, G)
       print(shared_secret(3, B), shared_secret(7, A))
       ''',
       hints=['Double-and-add: while `k` is non-zero, if its lowest bit is 1 add the current point to the result, then double the point and shift `k` right.', 'ECDH is just `mul(my_private, their_public)`; both sides end on the same point.'],
       why='''Notice that `shared_secret` is the same one line for both sides. The security is in how hard it is to get from the public point back to the private number. On this 19-point toy curve you could try every `k`; on P-256 there are about 2²⁵⁶ of them.''',
       starter='''
       p, a = 17, 2
       G = (5, 1)

       def add(P, Q):
           if P is None: return Q
           if Q is None: return P
           (x1, y1), (x2, y2) = P, Q
           if x1 == x2 and (y1 + y2) % p == 0:
               return None
           s = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p if P == Q else (y2 - y1) * pow(x2 - x1, -1, p) % p
           x3 = (s * s - x1 - x2) % p
           return x3, (s * (x1 - x3) - y1) % p

       def mul(k, P):
           return None

       def shared_secret(my_private, their_public):
           return None
       ''',
       check='''
       assert mul(1, G) == (5, 1) and mul(2, G) == (6, 3) and mul(3, G) == (10, 6), "The first multiples of G are (5,1), (6,3), (10,6)"
       assert mul(19, G) is None, "G has order 19, so 19*G is the point at infinity"
       assert mul(20, G) == G, "and the multiples repeat"
       A, B = mul(3, G), mul(7, G)
       assert shared_secret(3, B) == shared_secret(7, A) == (6, 3), "Both sides must derive (6, 3)"
       assert "(6, 3)" in out, "Print the shared secret"
       '''),

    CHECK('crypto-ch-asymmetric-checkpoint', 'Asymmetric cryptography checkpoint',
          Q('Why do real systems use RSA or ECDH only to set up a key and then switch to AES?', [('AES is more secure', False), ('Asymmetric operations are hundreds of times slower and RSA can only encrypt a short message', True), ('RSA cannot be used over a network', False), ('AES keys are public', False)],
            'Hybrid encryption uses each tool for what it is good at: public-key for agreeing on or wrapping a key, symmetric for the data.'),
          Q('Why is a 3072-bit RSA key about as strong as a 256-bit elliptic-curve key?', [('They use the same prime', False), ('The best attack on RSA (factoring) is sub-exponential, so RSA needs a far longer key than a curve for the same strength', True), ('RSA keys are compressed', False), ('Elliptic curves have no known attack', False)],
            'Strength is the work of the best known attack. NIST pairs RSA-3072 with 128 bits, the same as P-256.'),
          Q('Textbook RSA encrypts the message "YES" to the same ciphertext every time. What is the practical consequence?', [('Nothing', False), ('An attacker can encrypt every candidate message and compare, and tampering can be undetectable; padding (OAEP) with randomness fixes it', True), ('The key leaks', False), ('The modulus changes', False)],
            'Determinism and malleability are why RSA is always used with OAEP (encryption) or PSS (signatures).'),
          Q('Diffie-Hellman agrees on a key over an open channel. What does it NOT provide on its own?', [('A shared secret', False), ('Authentication: a man in the middle can run two exchanges unless the values are signed or certified', True), ('Forward secrecy when ephemeral keys are used', False), ('Speed', False)],
            'DH has no idea who is on the other end. TLS and IKE authenticate the exchange with certificates or signatures.'),
          Q('What does forward secrecy protect against?', [('A weak password', False), ('Decryption of recorded past sessions after a long-term key is stolen later', True), ('Packet loss', False), ('Phishing', False)],
            'With ephemeral (EC)DH, each session key is derived from keys that are deleted afterwards, so a stolen certificate key reveals nothing about old traffic.'),
          Q('Which statement about quantum computers is correct?', [('They halve RSA key length requirements', False), ('Shor\'s algorithm would break RSA and elliptic curves at any size, while Grover only halves symmetric strength, so AES-256 stays safe', True), ('They break all hashes', False), ('They only affect Wi-Fi', False)],
            'Public-key schemes based on factoring and discrete logs need replacing (ML-KEM, ML-DSA). Symmetric keys and hashes just need a larger size.')),
]

blocks += [
    H2("See it for real: your own key pair", "real"),
    P("Make a throwaway key pair and look at it, then at the keys you already have."),
    H3("A throwaway key"),
    SH("ssh-keygen -t ed25519 -f /tmp/demo -N \"\""),
    SH("ssh-keygen -lf /tmp/demo.pub"),
    SH("cat /tmp/demo.pub"),
    SH("openssl genpkey -algorithm ed25519 -out /tmp/demo.pem"),
    SH("openssl pkey -in /tmp/demo.pem -pubout"),
    SH("rm /tmp/demo /tmp/demo.pub /tmp/demo.pem"),
    P("The `.pub` file and the `-pubout` output are the public halves: safe to share. The other files are the private halves: never paste or send them. The last command deletes the demo keys."),
    H3("The keys you already use"),
    SH("ls ~/.ssh"),
    SH("ssh-keygen -lf ~/.ssh/id_ed25519.pub"),
    SH("ssh-add -l"),
    P("Only ever display `.pub` files."),

    H2('Glossary and next steps'),
    P("You can now explain public and private keys and the three jobs they do (encrypting, signing and agreeing on a key); generate and use a toy RSA key by hand and say why textbook RSA needs padding; run a Diffie-Hellman exchange and show how a man in the middle defeats it; do scalar multiplication on an elliptic curve and compare P-256, X25519, Ed25519 and secp256k1; and describe hybrid encryption and what quantum computers change."),
    P("Next: [Digital Signatures](#crypto-signatures) uses the same key pairs in the other direction: the private key signs and anyone with the public key can check it. Diffie-Hellman's weakness, not knowing whose key you are talking to, is the problem that signatures and then [certificates](#crypto-pki) address."),
]

terms = [
    ('public-key cryptography', 'cryptography with key pairs: a private key kept secret and a public key shared with everyone (also asymmetric cryptography)'),
    ('trapdoor function', 'a function easy to compute but infeasible to invert without a secret (the private key)'),
    ('RSA', 'a public-key system based on the difficulty of factoring the product of two large primes'),
    ('modulus', 'the number n = p·q that is part of an RSA public key; its size in bits is the key size'),
    ('OAEP', 'optimal asymmetric encryption padding: the randomised padding that makes RSA encryption safe'),
    ('Diffie-Hellman', 'a key exchange in which two parties derive the same secret from public values, with no secret sent'),
    ('man in the middle', 'an attacker who relays and alters a connection, running separate exchanges with each side'),
    ('DHE / ECDHE', 'Diffie-Hellman (or its elliptic-curve form) with a fresh ephemeral key pair for each session'),
    ('forward secrecy', 'stealing a long-term key later does not expose sessions recorded earlier, because each session used an ephemeral key'),
    ('elliptic curve', 'a curve y² = x³ + ax + b over a finite field whose points form a group; the basis of ECDH, ECDSA and EdDSA'),
    ('ECDH', 'elliptic-curve Diffie-Hellman key agreement, for example X25519'),
    ('hybrid encryption', 'using a public-key method to agree on or wrap a symmetric key, which then encrypts the data'),
    ('post-quantum cryptography', 'algorithms believed hard for quantum computers: ML-KEM, ML-DSA and SLH-DSA'),
    ('harvest now, decrypt later', 'recording encrypted traffic today to decrypt it once quantum computers exist'),
]

CHAPTER = chapter('crypto-asymmetric', 'Asymmetric Cryptography',
                  'Key pairs and trapdoor functions, RSA built from scratch, Diffie-Hellman and its man-in-the-middle, elliptic curves, hybrid encryption and the post-quantum algorithms that replace them',
                  'crypto-symmetric', 120,
                  ['Explain public and private keys, and the three things they are used for: encrypting, signing and agreeing on a key',
                   'Generate and use an RSA key by hand, and say why textbook RSA needs padding and why random primes matter',
                   'Run a Diffie-Hellman exchange, show how a man in the middle defeats it, and explain forward secrecy',
                   'Do scalar multiplication on an elliptic curve, and compare P-256, X25519, Ed25519 and secp256k1',
                   'Describe hybrid encryption, and what Shor and Grover mean for key sizes and for the post-quantum standards'],
                  blocks, terms, part='sec', file='41.05-asymmetric.gm')
