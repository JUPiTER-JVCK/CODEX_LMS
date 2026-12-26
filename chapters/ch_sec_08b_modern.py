from more import *

blocks = [
    P('[Private Messages and Hidden Paths](#sec-privacy) ended with recorded messages that a future quantum computer could open. Cryptography used to have one job: keep a message secret between two people. The tools of the last decades do things that sound impossible. Split a key so that any three of five directors can use it and no two can. Add up salaries nobody is allowed to see. Convince a doorman that you know the password without saying it. And, less pleasant, prepare for a machine that would open most of the locks from [Asymmetric Cryptography](#crypto-asymmetric). This chapter lets you try each of them with small numbers.'),
    H2('Quantum computers: the machine that does not exist yet', 'quantum'),
    P('RSA, Diffie-Hellman and elliptic curves rest on two problems, factoring and discrete logarithms, that take ordinary computers longer than the age of the universe. In 1994 Peter Shor showed that a large, fault-tolerant **quantum computer** could solve both quickly, at any key size. His trick is to turn “which numbers divide N?” into “after how many steps does this sequence repeat?”. Repetition is something waves are good at finding.'),
    LAB('shor', 'Factor 15 by hand: choose a number, find the length of the repetition, and get the factors with a calculation from school. The quantum part only speeds up the middle step.'),
    RUN('''
    from math import gcd

    def factor_by_period(n, a):
        x, period = a % n, 1
        while x != 1:                                   # this loop is what a quantum computer would shorten
            x, period = x * a % n, period + 1
        if period % 2:
            return period, None
        half = pow(a, period // 2, n)
        return period, sorted({gcd(half - 1, n), gcd(half + 1, n)})

    for n, a in [(15, 7), (21, 2), (3233, 3)]:
        period, factors = factor_by_period(n, a)
        print(f"{n}: powers of {a} repeat after {period} steps -> {factors}")
    '''),
    P('Today’s quantum computers have some hundreds to a few thousand unreliable building blocks. Breaking RSA-2048 is estimated to need around a million, and the estimates have been falling. Nobody knows the year. The trouble starts earlier, though.'),
    H2('Harvest now, decrypt later: recorded today, read in 2035', 'harvest'),
    LAB('harvest', 'Enter how long your data must stay secret and how long your organisation takes to change its systems. For medical records and state secrets the answer is often: you are already late.'),
    P('Whoever records encrypted traffic now can open it later. Key **agreement** is therefore urgent, and it is changing quickly: by the end of 2025 more than half of the human web traffic seen by Cloudflare was already protected this way. **Signatures** are less urgent, because nobody can forge a login in the past. NIST’s transition plan ([IR 8547](https://csrc.nist.gov/pubs/ir/8547/final), final since October 2026) deprecates RSA and elliptic-curve public-key algorithms after 2030 and disallows them after 2035. Any system you build with a long life should therefore be able to swap its algorithms without a redesign.'),
    P('Symmetric encryption and hashes lose much less. Grover’s algorithm only halves the strength of a key ([Cryptography Foundations](#crypto/keylength)), so AES-256 and SHA-256 stay safe, and SHA-384 or SHA-512 leave an even wider margin. The table sums it up.'),
    TABLE(['What you use', 'Against a quantum computer', 'Do'], [
        ['RSA, Diffie–Hellman, elliptic curves', 'broken', 'replace'],
        ['AES-128', 'weakened in theory, no practical attack in sight', 'prefer AES-256 for long secrets'],
        ['AES-256, SHA-256, HMAC', 'fine', 'nothing'],
    ]),
    H2('Learning with errors and ML-KEM: hide a secret in noise', 'lattice'),
    P('A **lattice** is a regular grid of points. A **basis** is a set of directions that generate that grid. With a good basis the nearest point is easy to find; without one, not even a quantum computer is known to find it. The replacements rest on another problem. Take a table of random numbers, multiply by a secret, and add a small random error to every result. Without the errors, school algebra finds the secret. With them, nobody knows a fast way, not even with a quantum computer. The problem is called **learning with errors**.'),
    LAB('pqc', 'Encrypt a bit. It is buried near zero or near the middle of the circle. Raise the noise until the receiver begins to guess wrong.'),
    RUN('''
    import random
    random.seed(11)
    Q, N, ROWS = 257, 8, 24
    secret = [random.randrange(Q) for _ in range(N)]
    A = [[random.randrange(Q) for _ in range(N)] for _ in range(ROWS)]
    noisy = [(sum(a * s for a, s in zip(row, secret)) + random.choice([-1, 0, 1])) % Q for row in A]      # A and noisy are public

    def encrypt(bit):
        chosen = [i for i in range(ROWS) if random.random() < 0.5]            # a random selection of rows
        return [sum(A[i][j] for i in chosen) % Q for j in range(N)], (sum(noisy[i] for i in chosen) + bit * (Q // 2)) % Q

    def decrypt(u, v):
        rest = (v - sum(a * s for a, s in zip(u, secret))) % Q                # only the small errors remain, plus the bit
        return 1 if Q // 4 < rest < 3 * Q // 4 else 0

    message = [1, 0, 1, 1, 0, 0, 1]
    print("sent     ", message)
    print("received ", [decrypt(*encrypt(b)) for b in message])
    print("one bit became", len(encrypt(1)[0]) + 1, "numbers")
    '''),
    P('The last line shows the price. **ML-KEM**, the standard from 2024, packs this much better by calculating with polynomials, and still needs 1,184 bytes for a public key where a curve needs 32.'),
    LAB('mlkem', 'The real algorithm. Generate keys, agree on a secret, then change one bit of the parcel and see that the receiver gets a different secret and no error message.'),
    P('In practice it is used **together** with a classical curve, as `X25519MLKEM768`. This is called **hybrid** key exchange, and an attacker has to break both. The internet is moving to the hybrid: Chrome, Edge and Firefox already offer it in TLS, and Apple’s TLS stack, which Safari uses, has offered it since macOS 26 and iOS 26. The new methods are young, and one of the finalists was broken in 2022 with an ordinary laptop over a weekend.'),
    P('ML-KEM is one of the first three **post-quantum** standards, which NIST published in August 2024. All three rest on problems believed hard even for quantum computers. A **lattice** is a regular grid of points, here in hundreds of dimensions, and learning with errors is a problem about such grids. “Module lattices” in the table means the variant that calculates with polynomials instead of single numbers.'),
    TABLE(['Standard', 'Algorithm', 'Replaces', 'Based on', 'Public key', 'Ciphertext or signature'], [
        ['FIPS 203', '**ML-KEM** (Kyber)', 'ECDH, RSA key transport', 'module lattices', '1,184 bytes (ML-KEM-768)', '1,088 bytes'],
        ['FIPS 204', '**ML-DSA** (Dilithium)', 'ECDSA, RSA signatures', 'module lattices', '1,952 bytes (ML-DSA-65)', '3,309 bytes'],
        ['FIPS 205', '**SLH-DSA** (SPHINCS+)', 'a conservative backup for signatures', 'hash functions only', '32 bytes', '7,856 bytes (smallest variant) and up'],
        ['for comparison', 'X25519 / Ed25519', '', 'elliptic curves', '32 bytes', '32 bytes / 64 bytes'],
    ], 'Post-quantum standards and their sizes'),
    P('Look at the last two columns. ML-KEM and ML-DSA keys and signatures are much larger; SLH-DSA keeps a 32-byte public key and a much larger signature, which is a direct cost in TLS handshakes, certificates and DNSSEC. A backup for ML-KEM, called HQC, was also selected in 2025.'),
    H2('Quantum key distribution: a key from physics', 'bb84'),
    P('There is another way, without mathematical assumptions. Send single particles of light. Whoever measures them on the way changes them, and the change can be noticed.'),
    LAB('bb84', 'Exchange a key without a listener and count the errors. Then let Eve measure. She cannot hide.'),
    P('It works, in laboratories and on some special lines. It needs dedicated equipment, limited distances, and you still have to know that you are talking to the right person. For nearly all purposes ML-KEM is the practical answer.'),
    H2('Secret sharing: three of five', 'sharing'),
    P('Who keeps the master key? One person can be ill, bribed or run over. Five copies are five places to steal it from. **Secret sharing** splits a key into five parts so that any three restore it, and two reveal nothing at all. Not “very little”: nothing.'),
    LAB('shamir', 'Collect two shares and look at the curves that would still fit: one for every possible secret. The third share picks one.'),
    P('The lab shows **Shamir’s secret sharing**, the classic way to do it. It splits a secret into *n* shares so that any *k* of them restore it, and any *k − 1* reveal nothing. It hides the secret as the constant term of a random polynomial of degree *k − 1*, and the shares are points on that polynomial. Here the passphrase of a certificate authority’s key is split for five custodians, with *k* = 3. Putting it together again is the exercise below:'),
    RUN('''
    import random

    P = 2**127 - 1                                                   # all arithmetic is modulo a prime

    def split(secret, k, n, rng):
        coeffs = [secret] + [rng.randrange(P) for _ in range(k - 1)]      # a random polynomial whose value at 0 is the secret
        return [(x, sum(c * pow(x, i, P) for i, c in enumerate(coeffs)) % P) for x in range(1, n + 1)]

    secret = int.from_bytes(b"root-ca-key-pass", "big")              # the CA key's passphrase
    for x, y in split(secret, k=3, n=5, rng=random.Random(7)):       # five custodians, any three can recover
        print(f"share {x}: {y}")
    '''),
    EX('crymod-ex-shamir', 'Bring the shares together', 'py',
       'The secret is the value at x = 0 of a polynomial over the numbers modulo a prime p. A share is a point `(x, y)` on it. Write `combine(shares, p)` with Lagrange interpolation: for each share, multiply y by the product of `(0 - xj) / (xi - xj)` over all other shares, and add everything modulo p. To divide, multiply by `pow(d, -1, p)`.',
       '''
       def combine(shares, p):
           total = 0
           for i, (xi, yi) in enumerate(shares):
               top = bottom = 1
               for j, (xj, _) in enumerate(shares):
                   if i != j:
                       top = top * -xj % p
                       bottom = bottom * (xi - xj) % p
               total += yi * top * pow(bottom, -1, p)
           return total % p
       ''',
       hints=['Two loops: one over the shares, one over all others.', '`pow(d, -1, p)` is the inverse of d modulo p.'],
       starter='def combine(shares, p):\n    return sum(y for _, y in shares) % p',
       check='''
       import random
       r, p = random.Random(3), 2**61 - 1
       def split(secret, k, n):
           c = [secret] + [r.randrange(p) for _ in range(k - 1)]
           return [(x, sum(a * pow(x, i, p) for i, a in enumerate(c)) % p) for x in range(1, n + 1)]
       s = split(123456789, 3, 5)
       assert combine(s[:3], p) == 123456789 and combine([s[4], s[0], s[2]], p) == 123456789
       assert combine(s, p) == 123456789 and combine(s[:2], p) != 123456789
       assert combine([(1, 7)], p) == 7
       ''',
       why='With one share too few, every secret is still equally possible, because a matching polynomial exists for each. That is not “hard to calculate” but “impossible to know”, and no future computer changes it.'),
    P('One weakness remains: at the moment of use the key is whole again, on one computer. **Threshold signatures** avoid even that. Each director signs with their part, and the partial signatures are combined. The key never exists in one place.'),
    LAB('threshsig', 'Choose any coalition that is large enough and get a valid signature. Then try with one person too few.'),
    H2('Zero-knowledge proofs: prove it without saying it', 'zk'),
    P('How do you show that you know a secret without revealing it? Imagine a round cave with a locked door at the back. You go in, left or right, unseen. A friend shouts from which side you should come out. If you can open the door, you always succeed. If not, you are caught half of the time. After twenty rounds your friend is convinced and has learned nothing about the key. That is a **zero-knowledge proof**.'),
    LAB('schnorr', 'Commit, receive the challenge, answer. Then turn the order round, let the liar see the challenge first, and watch the proof become worthless.'),
    RUN('''
    import random
    random.seed(6)
    p, q, g = 2039, 1019, 4                    # small numbers for reading; real ones have 256 bits
    x = 777                                    # the secret
    y = pow(g, x, p)                           # public

    def convinced(prover, rounds=20):
        return all(prover() for _ in range(rounds))

    def honest():
        r = random.randrange(q); t = pow(g, r, p)          # commit
        c = random.randrange(q)                            # challenge
        s = (r + c * x) % q                                # answer
        return pow(g, s, p) == t * pow(y, c, p) % p

    def liar():
        guess = random.randrange(2)                        # hopes for this challenge, prepares for it
        s = random.randrange(q); t = pow(g, s, p) * pow(y, -guess, p) % p
        c = random.randrange(2)
        return c == guess and pow(g, s, p) == t * pow(y, c, p) % p

    print("knows x:      ", convinced(honest))
    print("does not know:", convinced(liar), " single rounds passed:", sum(liar() for _ in range(1000)), "of 1000")
    '''),
    P('Your SSH key and every passkey do something closely related: a signature is such a proof in which the challenge is computed from the message. Newer systems prove whole statements, for example “I am over 18, according to a valid passport”, without showing the birthday or the name.'),
    H2('Homomorphic encryption and multi-party computation: calculate with what you cannot see', 'compute'),
    P('Three people want to know their average salary, and nobody wants to say theirs. A server is to add up votes without learning any of them. A clinic wants to use a cloud without showing it a patient. There are several ways. **Paillier** encryption lets a server add sealed numbers. **Oblivious transfer** lets you take one of two secrets without the sender learning which. A **garbled circuit** is a table of locked boxes of which exactly one opens, so two people can compute a function of two private inputs.'),
    LAB('paillier', 'Multiply two sealed envelopes, and the result contains the **sum** of what was inside. The server that did it knows neither.'),
    LAB('ot', 'The strangest building block: the sender offers two secrets, you take one, and the sender never finds out which.'),
    LAB('garbled', 'Two people compute a function of two private inputs with a table of locked boxes, of which exactly one opens.'),
    LAB('pir', 'Fetch a record without the database learning which. Look at the two questions sent: each of them alone is pure noise.'),
    TABLE(['Method', 'Idea', 'In use for'], [
        ['Partly homomorphic encryption', 'one operation on sealed numbers', 'electronic voting, totals'],
        ['Fully homomorphic encryption', 'any calculation on sealed data', 'small tasks such as looking up a caller’s name, slow for more'],
        ['Multi-party computation', 'several parties calculate together with shares', 'auctions, custody of keys, joint statistics'],
        ['Private lookup', 'ask without revealing the question', 'checking passwords against leaked lists'],
    ]),
    RUN('''
    import random
    random.seed(9)
    M = 10 ** 9
    salaries = {"Ari": 58000, "Noor": 61000, "Leo": 47500}
    names = list(salaries)

    # everybody splits their number into three random parts and gives one to each person
    parts = {n: [random.randrange(M) for _ in names[1:]] for n in names}
    parts = {n: p + [(salaries[n] - sum(p)) % M] for n, p in parts.items()}
    sums = [sum(parts[n][i] for n in names) % M for i in range(3)]         # each person adds what they received
    print("Noor sees from Ari only:", parts["Ari"][1])
    print("announced sums:", sums)
    print("average:", round(sum(sums) % M / 3))
    '''),
    P('That is multi-party computation in its simplest form, and you can do it with paper slips. It protects against curious participants. It does not protect against two who compare notes about the third.'),
    H2('Verifiable random functions: dice nobody can load', 'vrf'),
    P('A lottery on the internet: how can the organiser prove that the winning number was not chosen by hand? With a **verifiable random function** the number follows from a public input and a secret key. Nobody can predict it, and afterwards anybody can check it.'),
    LAB('vrf', 'Draw, check the proof, then try to announce another number for the same input.'),
    H2('Use it, do not build it', 'advice'),
    UL('For key agreement and signatures use current TLS and SSH libraries and switch on their hybrid modes.',
       'Make a list of where you use which method. It is called crypto-agility, and it means being able to change a method without rewriting the program.',
       'The clever protocols have audited libraries. The small programs here are for understanding. They leak through timing and use tiny numbers.',
       'If somebody sells you “quantum-safe” without naming ML-KEM, ML-DSA or SLH-DSA, ask further.'),
    H2('Practice', 'practice'),
    EX('crymod-ex-split', 'Split the secret', 'py',
       '''Write `split(secret, k, n, rng, p)` that returns *n* shares `(x, y)` with `x` from 1 to *n*, for Shamir secret sharing modulo prime `p`: the secret is the constant term of a random polynomial of degree `k - 1`. Follow the **Secret sharing** program printed earlier in this chapter.''',
       '''
       def split(secret, k, n, rng, p):
           coeffs = [secret] + [rng.randrange(p) for _ in range(k - 1)]
           return [(x, sum(c * pow(x, i, p) for i, c in enumerate(coeffs)) % p) for x in range(1, n + 1)]

       import random
       p = 2**127 - 1
       shares = split(42, 3, 5, random.Random(1), p)
       print(len(shares), shares[0][0], shares[-1][0])
       ''',
       hints=['Count how many coefficients the earlier `split` uses for threshold `k`.', 'Each share is a point; match the `x` values that program prints.'],
       why='''Splitting is the easy direction of secret sharing; the security property is that any *k - 1* shares fit every possible secret, which is what the `combine` exercise recovers.''',
       starter='''
       def split(secret, k, n, rng, p):
           return [(1, secret)]
       ''',
       check='''
       import random
       def combine(shares, p):
           total = 0
           for i, (xi, yi) in enumerate(shares):
               top = bottom = 1
               for j, (xj, _) in enumerate(shares):
                   if i != j:
                       top = top * -xj % p
                       bottom = bottom * (xi - xj) % p
               total += yi * top * pow(bottom, -1, p)
           return total % p
       r, p = random.Random(8), 2**61 - 1
       s = split(999, 3, 5, r, p)
       assert len(s) == 5 and [x for x, _ in s] == [1, 2, 3, 4, 5]
       assert combine(s[:3], p) == combine(s[1:], p) == 999, "Three shares among five restore the secret"
       assert combine(s[:2], p) != 999, "Two shares must not pin down the secret"
       '''),
    EX('crymod-ex-lwe-decrypt', 'Read the hidden bit', 'py',
       '''Write `decrypt(u, v, secret, Q)` with the same behaviour as `decrypt` in the learning-with-errors **RUN** block (recover 0 or 1 from a published `(u, v)` pair and the secret vector). Then test it: with `Q = 257`, `secret = [3, 11, 5, 7, 2, 13, 9, 1]` and `u = [10, 4, 0, 1, 0, 6, 0, 12]`, print `decrypt(u, v, secret, Q)` and the intended bit for `v = 236` (bit 1) and `v = 221` (bit 0), one pair per line.''',
       '''
       def decrypt(u, v, secret, Q):
           rest = (v - sum(a * s for a, s in zip(u, secret))) % Q
           return 1 if Q // 4 < rest < 3 * Q // 4 else 0

       Q, secret = 257, [3, 11, 5, 7, 2, 13, 9, 1]
       u = [10, 4, 0, 1, 0, 6, 0, 12]
       for v, bit in [(236, 1), (221, 0)]:
           print(decrypt(u, v, secret, Q), bit)
       ''',
       hints=['After subtracting the secret contribution from `v`, work modulo `Q`.', 'The **RUN** block names this function and uses it on pairs from `encrypt`.'],
       why='''Decryption is ordinary algebra once you hold the secret; the hardness assumption is that without it, the noisy equations look random.''',
       starter='''
       def decrypt(u, v, secret, Q):
           return 0
       ''',
       check='''
       import random
       random.seed(11)
       Q, N, ROWS = 257, 8, 12
       secret = [random.randrange(Q) for _ in range(N)]
       A = [[random.randrange(Q) for _ in range(N)] for _ in range(ROWS)]
       noisy = [(sum(a * s for a, s in zip(row, secret)) + random.choice([-1, 0, 1])) % Q for row in A]
       def encrypt(bit):
           chosen = [i for i in range(ROWS) if random.random() < 0.5]
           return [sum(A[i][j] for i in chosen) % Q for j in range(N)], (sum(noisy[i] for i in chosen) + bit * (Q // 2)) % Q
       message = [1, 0, 1, 0, 1, 1, 0, 0]
       assert [decrypt(*encrypt(b), secret, Q) for b in message] == message
       '''),
    EX('crymod-ex-pq-survives', 'What survives a quantum computer?', 'py',
       '''Use the three-column table in **Harvest now, decrypt later** (**What you use**, **Against a quantum computer**, **Do**). Write `survives_quantum(name)` for `rsa`, `ecdh`, `aes128`, `aes256`, `sha256`, `hmac` (treat `ecdh` as the elliptic-curves row). Return `True` when that row is still usable for this exercise; a **weakened in theory** note in the middle column still counts as `True`. Return `False` when the table treats the row as broken outright for a quantum computer. Print each name with the result, in that order, one per line.''',
       '''
       NAMES = ("rsa", "ecdh", "aes128", "aes256", "sha256", "hmac")

       def survives_quantum(name):
           return name not in ("rsa", "ecdh")

       for name in NAMES:
           print(name, survives_quantum(name))
       ''',
       hints=['Each name matches one row in the **What you use** column (sometimes a phrase in that cell).', 'Read **Against a quantum computer** for that row, then decide `True` or `False`.'],
       why='''Harvest-now-decrypt-later makes the split urgent for key agreement, but symmetric tools with long keys remain the backbone while post-quantum standards replace the public-key pieces.''',
       starter='''
       NAMES = ("rsa", "ecdh", "aes128", "aes256", "sha256", "hmac")

       def survives_quantum(name):
           return False
       ''',
       check='''
       assert not survives_quantum("rsa") and not survives_quantum("ecdh")
       assert survives_quantum("aes128") and survives_quantum("aes256") and survives_quantum("sha256") and survives_quantum("hmac")
       assert out.splitlines() == ["rsa False", "ecdh False", "aes128 True", "aes256 True", "sha256 True", "hmac True"], repr(out)
       '''),
    EX('crymod-ex-harvest-late', 'Are you already late?', 'py',
       '''The **harvest** lab uses **Mosca's inequality** with three year counts: how long data must stay secret, how long migration to post-quantum key agreement takes, and how many years until a cryptographically relevant quantum computer might arrive. Use **Z = 15** for that last estimate. Write `already_late(data_years, migration_years)` that applies the lab's rule with this fixed **Z**. Print `already_late(10, 5)` and `already_late(5, 15)`.''',
       '''
       Z = 15

       def already_late(data_years, migration_years):
           return data_years + migration_years > Z

       print(already_late(10, 5), already_late(5, 15))
       ''',
       hints=['The lab labels the three inputs X, Y and Z; this exercise fixes Z.', 'Use the same at-risk test the **harvest** timeline shows for Mosca's inequality.'],
       why='''A long migration plus a long confidentiality requirement can expose recorded traffic even when the data lifetime alone looks shorter than the migration window; Mosca's inequality is how the lab makes that visible.''',
       starter='''
       Z = 15

       def already_late(data_years, migration_years):
           return False
       ''',
       check='''
       assert already_late(10, 5) is False, "Comparing only the two year counts would say True; Mosca's rule does not"
       assert already_late(5, 15) is True, "Comparing only the two year counts would say False; Mosca's rule says at risk"
       assert already_late(50, 8) and already_late(25, 25) is True and already_late(1, 3) is False
       assert out.strip() == "False True", repr(out)
       '''),
    CHECK('crymod-check', 'Check your understanding',
          Q('Why is key agreement more urgent to replace than signatures?', [('Traffic recorded today can be opened later', True), ('Signatures are never used', False)], 'A signature only has to hold until it has been checked.'),
          Q('You hold two of the three shares needed. What do you know about the secret?', [('Nothing', True), ('Two thirds of it', False)], 'For every possible secret there is a polynomial through your two points.'),
          Q('In a zero-knowledge proof, why must the commitment come before the challenge?', [('Otherwise a liar can prepare an answer that fits', True), ('For speed', False)], 'You saw it in the lab.'),
          Q('What does AES-256 need because of quantum computers?', [('Nothing', True), ('Replacement by ML-KEM', False)], 'ML-KEM replaces key agreement. Symmetric encryption with long keys stays.')),
    H2('See it for real: is your connection already hybrid?', 'real'),
    SH('''
    brew install openssl@3
    $(brew --prefix openssl@3)/bin/openssl s_client -connect cloudflare.com:443 -groups X25519MLKEM768 -brief </dev/null
    '''),
    P('Look for the line with the negotiated group. The `openssl` that comes with macOS is LibreSSL and does not know the name. In Python, the package `cryptography` has the real algorithm:'),
    FILE('kem.py', '''
    # python3 -m pip install cryptography
    from cryptography.hazmat.primitives.asymmetric.mlkem import MLKEM768PrivateKey

    private = MLKEM768PrivateKey.generate()
    public = private.public_key()                          # goes to the other side
    shared, parcel = public.encapsulate()                  # the other side makes a secret and packs it
    print(len(public.public_bytes_raw()), "bytes of public key,", len(parcel), "bytes of parcel,", len(shared), "bytes of shared secret")
    print("same secret on both sides:", private.decapsulate(parcel) == shared)
    '''),
    TEXT('''
    1184 bytes of public key, 1088 bytes of parcel, 32 bytes of shared secret
    same secret on both sides: True
    '''),
    P('Your browser can tell you as well: [pq.cloudflareresearch.com](https://pq.cloudflareresearch.com/) says whether this connection uses post-quantum key agreement. The standard itself is [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final).'),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('In this chapter the people who share a secret know each other. What if nobody does, and nobody is in charge? Next: [Blockchain](#blockchain) lets strangers agree on one history with hashes and signatures, and shows what that costs. Later, [Network Security Fundamentals](#netsec) applies the tools of this part to a network: which protection lives at which layer, how firewalls decide, why we segment and what zero trust changes.'),
]

CHAPTER = chapter('crypto-modern', 'Modern Cryptography: Post-Quantum, Shares and Proofs',
                  'Locks for a computer that does not exist yet, and protocols that calculate with secrets nobody sees.', 'sec-privacy', 105,
                  ['Explain what a quantum computer breaks, what it does not, and which standards replace the broken methods', 'Hide a bit in noise and find it again', 'Split a secret so that any k of n people can use it', 'Run a zero-knowledge proof and a joint calculation'],
                  blocks, [('post-quantum cryptography', 'methods believed to resist quantum computers and run on ordinary ones'),
                           ('learning with errors', 'finding a secret from equations that are all slightly wrong'),
                           ('ML-KEM', 'the standard for post-quantum key agreement, FIPS 203'),
                           ('ML-DSA', 'the standard for post-quantum signatures, FIPS 204'),
                           ('SLH-DSA', 'a backup standard for post-quantum signatures that needs only hash functions, FIPS 205'),
                           ('harvest now, decrypt later', 'recording encrypted traffic in order to open it in the future'),
                           ('secret sharing', 'splitting a secret into n shares so that any k of them restore it and fewer reveal nothing (also Shamir’s secret sharing)'),
                           ('threshold signature', 'a signature made by several key holders without assembling the key'),
                           ('zero-knowledge proof', 'convincing somebody of a statement without revealing why it is true'),
                           ('multi-party computation', 'computing a result together while every input stays private')],
                  part='sec', file='41.09-modern.gm',
                  needs=['crypto-asymmetric', 'crypto-signatures', 'crypto-symmetric'],
                  summary=[
                      'A large quantum computer would break RSA, Diffie-Hellman and elliptic curves. AES-256 and SHA-256 stay safe, because Grover only halves the strength of a key.',
                      'A lattice is a regular grid of points. ML-KEM hides a secret in noise on such a grid. Hybrid key exchange uses it together with a classical curve, and both have to be broken.',
                      'Secret sharing splits a key so that any k of n shares restore it and fewer reveal nothing. A threshold signature never assembles the key in one place.',
                      'A zero-knowledge proof convinces a listener without revealing why the statement is true.',
                      'Paillier encryption, oblivious transfer and a garbled circuit let people calculate with values they cannot see. Multi-party computation does the same with shares.',
                  ])
