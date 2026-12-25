from lib import *

# Security part, section "Trust and PKI", chapter 1 of 2. Digital signatures.
# The Ed25519 demo, the SSH signing transcript and the `ssh-keygen -Y` command card moved here from the old single crypto chapter.

blocks = [
    P('''[Asymmetric Cryptography](#crypto-asymmetric) used key pairs to agree on a secret and to wrap a key. A **digital signature** is the other job of those pairs, and the asymmetric answer to a MAC. Only the holder of a private key can produce it, and anyone with the matching public key can check it. It is how your Mac knows an app came from its developer, how a Git host marks a commit "verified", how package managers trust updates, how a firmware image is checked at boot, how a TLS server proves its identity, and how every
    transaction on a blockchain is authorised. This chapter explains what a signature does and does not prove, the algorithms behind it (RSA-PSS, ECDSA, EdDSA and the post-quantum ones), a famous way ECDSA fails (a repeated nonce hands over the private key), the real-world places you will meet signatures on a Mac, and the traps around using them (canonicalisation, algorithm confusion, and trusting the wrong key).'''),

    H2('What a signature proves', 'what'),
    P('''Signing a long message directly would be slow and would produce a long signature, so the message is first hashed, and the **hash** is signed. Verification recomputes the hash and checks the signature against it with the public key:'''),
    ASCII('''
      ⟪b:SIGN⟫ (the signer, with the private key)
        message ──▶ ⟪c:hash⟫ ──▶ digest ──▶ ⟪g:sign with PRIVATE key⟫ ──▶ ⟪y:signature⟫        ⟪d:the message and signature travel together⟫

      ⟪b:VERIFY⟫ (anyone, with the public key)
        message ──▶ ⟪c:hash⟫ ──▶ digest ─┐
                                     ├──▶ ⟪g:check with PUBLIC key⟫ ──▶ ⟪g:valid⟫ or ⟪r:invalid⟫
        ⟪y:signature⟫ ───────────────────┘
    '''),
    P('''A valid signature tells you three things, each of which depends on the others:'''),
    UL('**Integrity:** the bytes you hold are exactly the bytes that were signed. Change one bit and verification fails.',
       '**Authenticity:** the signature was made by whoever holds the private key that matches this public key.',
       '**Non-repudiation:** the holder cannot easily deny it, because nobody else has the private key and a MAC (which both sides could have produced) could not offer that. In practice this is a legal and operational claim as well as a mathematical one: it needs a key that only one party controls, a record of *when* it was signed, and a way to know the key is theirs.'),
    TABLE(['Tool', 'Key', 'Who can produce it', 'Who can check it', 'Integrity', 'Authentic', 'Non-repudiation'], [
        ['**Hash**', 'none', 'anyone', 'anyone', 'only if the hash itself is trusted', 'no', 'no'],
        ['**MAC (HMAC)**', 'one shared secret', 'either party', 'either party', 'yes', 'to the other party only', 'no (either could have made it)'],
        ['**Signature**', 'a private/public pair', '**only** the private-key holder', 'anyone with the public key', 'yes', 'yes, if the key is really theirs', '**yes**'],
    ], 'Hash, MAC and signature compared'),
    CALLOUT('gotcha', 'What a signature does not prove', '''A signature says nothing about **confidentiality** (the message is still readable unless you also encrypt it), about **freshness** (a valid signed message is valid every time it is replayed, so include a timestamp or a counter in what you sign) or about **whose key it is**. "This was signed by key K" is not the same as "this was signed by the Acme Corporation". Closing that gap is
    the job of certificates, covered in the next chapter.'''),

    H2('Signing and verifying in practice', 'practice'),
    P('''Ed25519 is the modern default for signing, and the Web Crypto API in your browser has it. Signatures are how your Mac knows an app came from its developer, how Git hosts mark commits as verified, how package
    managers trust updates, and how a TLS server proves its identity. This signs and verifies a release note:'''),
    JSRUN('''
    const enc = new TextEncoder();
    const { privateKey, publicKey } = await crypto.subtle.generateKey({ name: 'Ed25519' }, true, ['sign', 'verify']);
    const pub = new Uint8Array(await crypto.subtle.exportKey('raw', publicKey));
    console.log('public key:', pub.length, 'bytes');

    const release = enc.encode('netkit 1.4.2 sha256=9f2ce71a');
    const sig = await crypto.subtle.sign('Ed25519', privateKey, release);
    console.log('signature: ', sig.byteLength, 'bytes');

    const verify = (data) => crypto.subtle.verify('Ed25519', publicKey, sig, enc.encode(data));
    console.log('genuine:  ', await verify('netkit 1.4.2 sha256=9f2ce71a'));
    console.log('tampered: ', await verify('netkit 1.4.2 sha256=0bad0bad'));
    ''', browser=True),
    P('''The lab below uses your browser's real Web Crypto implementations. Choose an algorithm, sign a message, and then change the message by one character or swap in a different key. Compare the **key and signature sizes** and the **time** for each algorithm, which are the practical differences between them.'''),
    WIDGET('sigflow'),

    P('''Your SSH key is an Ed25519 key pair too, and OpenSSH can sign and verify files with it (`ssh-keygen -Y`), the same mechanism
    Git uses to sign commits with `git config gpg.format ssh`. This transcript is a real run; your fingerprint will differ:'''),
    TERM('''
    $ ssh-keygen -t ed25519 -C "learner@mac" -f ~/.ssh/id_lab
    Generating public/private ed25519 key pair.
    Enter passphrase (empty for no passphrase):
    Enter same passphrase again:
    Your identification has been saved in /Users/learner/.ssh/id_lab
    Your public key has been saved in /Users/learner/.ssh/id_lab.pub
    The key fingerprint is:
    SHA256:D3GZuVzJm2EQTXV4Jl0NxcA6rISiWMZInk9GkZZ5EEA learner@mac
    $ ssh-keygen -Y sign -f ~/.ssh/id_lab -n file notes.txt
    Signing file notes.txt
    Write signature to notes.txt.sig
    $ echo "learner@mac $(cat ~/.ssh/id_lab.pub)" > allowed_signers
    $ ssh-keygen -Y verify -f allowed_signers -I learner@mac -n file -s notes.txt.sig < notes.txt
    Good "file" signature for learner@mac with ED25519 key SHA256:D3GZuVzJm2EQTXV4Jl0NxcA6rISiWMZInk9GkZZ5EEA
    $ echo 'one more line' >> notes.txt
    $ ssh-keygen -Y verify -f allowed_signers -I learner@mac -n file -s notes.txt.sig < notes.txt
    Signature verification failed: incorrect signature
    Could not verify signature.
    '''),
    P('''`ssh-keygen -Y sign` writes the detached signature, and `ssh-keygen -Y verify` checks it. The `-n file` **namespace** is part of what gets signed, so a signature made for one purpose (say `git`) cannot be replayed as a
    signature for another. Protect a private key with a passphrase, and on a Mac let the Keychain remember it (`ssh-add --apple-use-keychain`).'''),
    CMD('ssh-keygen -Y', 'sec-crypto', 'mac', 'Sign files with an SSH key and verify those signatures, with no extra tools.',
        'ssh-keygen -Y sign -f KEY -n NAMESPACE FILE\nssh-keygen -Y verify -f ALLOWED_SIGNERS -I IDENTITY -n NAMESPACE -s FILE.sig < FILE',
        ['OpenSSH (built into macOS) can make detached signatures with the same Ed25519 key you use to log in. `sign` writes `FILE.sig`; `verify` reads the data on standard input and checks the signature against an **allowed signers** file that maps identities to public keys.',
         'The **namespace** (`-n file`, `-n git`, or your own) is signed too, so a signature made for one purpose cannot be reused for another. Git uses exactly this mechanism when you set `gpg.format ssh` and sign commits.'],
        flags=[('-Y sign -f KEY -n NS FILE', 'sign FILE with private key KEY in namespace NS'), ('-Y verify -f SIGNERS -I ID -n NS -s SIG', 'verify standard input against SIG for identity ID'),
               ('-Y find-principals -s SIG -f SIGNERS', 'find which identity in SIGNERS made a signature'), ('-t ed25519 -C COMMENT', 'generate a new Ed25519 key pair')],
        examples=[('ex', 'Sign a release note', 'ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n file notes.txt'),
                  ('pipe', 'Verify it and print only the result line', 'ssh-keygen -Y verify -f allowed_signers -I {{user}}@mac -n file -s notes.txt.sig < notes.txt 2>&1 | head -1')],
        gotchas=['`verify` reads the signed data from standard input, not from a file argument: forgetting the `< FILE` makes it wait for typing.'],
        see=['shasum', 'ssh'], tags=['signatures']),
    H2('The algorithms', 'algorithms'),
    TABLE(['Algorithm', 'Based on', 'Public key', 'Signature', 'Deterministic?', 'Notes'], [
        ['**RSA PKCS#1 v1.5**', 'factoring', '256 B (2048-bit)', '256 B', 'yes', 'the legacy scheme in most certificates; fine if implemented carefully; careless padding checks have let attackers forge signatures (Bleichenbacher, 2006)'],
        ['**RSA-PSS**', 'factoring', '256 B (2048-bit)', '256 B', 'no (random salt)', 'the modern RSA scheme, with a security proof; used in TLS 1.3'],
        ['**DSA**', 'discrete log', '256 B', '40–64 B', 'no', 'legacy: gone from TLS 1.3 and, since version 10, from OpenSSH; needs a good nonce'],
        ['**ECDSA** (P-256)', 'elliptic curves', '64 B', '64 B', 'no, unless RFC 6979', 'the web default for certificates; **a repeated or biased nonce leaks the private key**'],
        ['**EdDSA** (Ed25519)', 'elliptic curves', '32 B', '64 B', '**yes**', 'fast, small, no nonce to get wrong; SSH, Git, Signal, many APIs'],
        ['**ML-DSA** (FIPS 204)', 'lattices', '1,952 B (65)', '3,309 B', 'optional', 'post-quantum; the successor for general signing'],
        ['**SLH-DSA** (FIPS 205)', 'hash functions', '32 B', '7,856 B and up', 'optional', 'post-quantum; only needs a secure hash, conservative but large and slow'],
    ], 'Signature algorithms compared'),
    P('''A **lattice** here is a regular grid of points in hundreds of dimensions. ML-DSA rests on problems about finding points in such a grid, believed hard even for a quantum computer. [Modern Cryptography](#crypto-modern) explains the post-quantum schemes.'''),
    P('''Signature sizes to scale. Elliptic-curve signatures are tiny; the post-quantum ones are tens of times larger, and every certificate chain and handshake carries several of them.'''),
    ASCII('''
      Ed25519                    ▍ 64 bytes
      ECDSA P-256                ▍ 64 bytes
      RSA-2048                   █▎ 256 bytes
      ML-DSA-44 (post-quantum)   ████████████▏ 2420 bytes
      ML-DSA-65                  ████████████████▌ 3309 bytes
      SLH-DSA-128s               ███████████████████████████████████████▎ 7856 bytes

      ⟪d:one block = 200 bytes.⟫
      ⟪d:Every TLS handshake and certificate carries signatures: post-quantum sizes are a real cost.⟫
    '''),
    P('''Two reasons the table matters. **Size**: a certificate chain carries several signatures and several public keys, so replacing 64-byte ECDSA with 3,309-byte ML-DSA adds kilobytes to every TLS handshake. **Speed**: RSA verification is very fast (small `e`) and RSA *signing* is slow; ECDSA and Ed25519 are the other way round for signing but fast enough on both sides; the lab shows the difference on your machine.
    Reading the signing code, you will notice one more thing: the hash is part of the scheme, and its strength limits the signature's. A signature over a hash with collisions (MD5, SHA-1) can be transplanted to a second, malicious document with the same hash: [Hash Collisions](#crypto-collisions) builds two such documents.'''),
    P('''Signing is the RSA operation from the previous chapter in reverse: raise the hash to the *private* exponent, and let anyone undo it with the *public* one. Without the padding that real RSA signatures use, anyone can forge a "signature" on a message they did not choose:'''),
    RUN('''
    n, e, d = 3233, 17, 2753                              # the toy RSA key (p=61, q=53)

    h = 65                                                 # pretend this is the hash of a document
    s = pow(h, d, n)                                       # sign: only the key holder can do this
    print(f"signature on hash {h}: {s};  verification gives {pow(s, e, n)}")

    # Existential forgery on textbook RSA: pick ANY number as the "signature", and "verify" it to get a message that it signs.
    fake_sig = 1234
    fake_hash = pow(fake_sig, e, n)                        # the hash this signature happens to "sign"
    print(f"forged: signature {fake_sig} verifies as hash {fake_hash}, with no private key used")
    print("The attacker cannot choose the hash, but with unpadded RSA they can produce a valid pair. PSS padding closes this.")
    '''),

    H2('ECDSA and the nonce that must never repeat', 'nonce'),
    P('''An ECDSA signature is a pair of numbers `(r, s)`. To sign a hash `z` with private key `d` on a curve whose base point `G` has order `n`, the signer picks a random secret **nonce** `k` and computes `r = (k·G).x mod n` and `s = k⁻¹ (z + r·d) mod n`. To verify, anyone with the public key `Q = d·G` checks that a combination of `G` and `Q` lands on a point whose x-coordinate is `r`.
    The nonce `k` must be **unpredictable and never reused**, because of what happens if it is not. This code is a complete, real ECDSA over secp256k1 (the curve from the previous chapter):'''),
    RUN('''
    import hashlib

    p = 2**256 - 2**32 - 977
    n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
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

    z_of = lambda msg: int.from_bytes(hashlib.sha256(msg).digest(), "big") % n

    def sign(msg, d, k):
        r = mul(k, G)[0] % n
        return r, pow(k, -1, n) * (z_of(msg) + r * d) % n

    def verify(msg, sig, Q):
        r, s = sig
        if not (1 <= r < n and 1 <= s < n):
            return False
        w = pow(s, -1, n)
        X = add(mul(z_of(msg) * w % n, G), mul(r * w % n, Q))
        return X is not None and X[0] % n == r

    d = 0xC0FFEE1234567890ABCDEF1234567890ABCDEF1234567890ABCDEF1234567890 % n       # the private key
    Q = mul(d, G)                                                                       # the public key
    sig = sign(b"pay alice 10", d, k=0x1234567890ABCDEF)
    print("genuine message verifies:", verify(b"pay alice 10", sig, Q))
    print("changed message verifies:", verify(b"pay mallory 9000", sig, Q))

    # Now the bug: two different messages signed with the SAME nonce k.
    k = 0xDEADBEEF12345678DEADBEEF12345678
    m1, m2 = b"pay alice 10", b"pay mallory 9000"
    (r1, s1), (r2, s2) = sign(m1, d, k), sign(m2, d, k)
    print("the two signatures share r:", r1 == r2, "  <- the giveaway")

    z1, z2 = z_of(m1), z_of(m2)
    k_found = (z1 - z2) * pow(s1 - s2, -1, n) % n          # subtract the two s equations: k falls out
    d_found = (s1 * k_found - z1) * pow(r1, -1, n) % n     # then solve s = (z + r*d)/k for d
    print("recovered the nonce:", k_found == k)
    print("recovered the PRIVATE KEY:", d_found == d)
    '''),
    P('''Two signatures with the same `k` have the same `r`, and from `s₁ = k⁻¹(z₁ + r·d)` and `s₂ = k⁻¹(z₂ + r·d)` the attacker solves for `k` (subtract), then for `d`. This is not a theory. In 2010 the hackers of fail0verflow showed that Sony had used a **constant** `k` for every PlayStation 3 firmware signature, and they computed Sony's private signing key; in 2013 a flaw in Android's `SecureRandom` made wallets repeat nonces and
    Bitcoin was stolen; and even a *slightly biased* `k` (a few predictable bits across many signatures) leaks the key to **lattice attacks**, which recover a secret from many approximate equations. The defences:'''),
    UL('**Deterministic nonces** (RFC 6979): derive `k` from the private key and the message with HMAC, so it is unique per message and needs no random-number generator at signing time. Most libraries now do this.',
       '**EdDSA (Ed25519)**, which is deterministic by design: the nonce is a hash of a secret prefix and the message.',
       '**A hardware module or a library you trust**, and never a hand-written signer with a clock-seeded `k`.'),

    H2('Where signatures protect you on a Mac', 'real-world'),
    TABLE(['What is signed', 'Signed by', 'Checked by', 'Try it'], [
        ['**Apps and installers**', 'the developer\'s certificate (Apple Developer ID), plus Apple\'s **notarization** ticket', 'Gatekeeper, at first launch', '`codesign -dv --verbose=2 /Applications/Safari.app`, `spctl -a -vv /Applications/Safari.app`'],
        ['**Installer packages**', 'a Developer ID Installer certificate', '`installer`, Gatekeeper', '`pkgutil --check-signature file.pkg`'],
        ['**Git commits and tags**', 'your SSH or GPG key', 'GitHub ("Verified"), `git log --show-signature`', '`git config gpg.format ssh`, `git commit -S`'],
        ['**Package indexes and updates**', 'the publisher or a transparency log (a public, append-only record of issued signatures or certificates)', 'Homebrew, apt, pip, Sigstore', '`brew install` checks hashes; `cosign verify`'],
        ['**TLS handshakes**', 'the server\'s certificate key (CertificateVerify)', 'every browser and `curl`', '`openssl s_client -connect host:443`'],
        ['**JWTs and API requests**', 'the identity provider\'s key (RS256, ES256, EdDSA)', 'the API server', 'the JWT lab in [the APIs chapter](#apis)'],
        ['**Email**', 'DKIM (the domain\'s key), S/MIME or PGP (the sender\'s)', 'the receiving mail server or client', '[DNS Through an Attacker’s Eyes](#hack-dns)'],
        ['**Firmware and boot**', 'the manufacturer\'s key', 'the boot ROM (Secure Boot, Apple\'s secure boot chain)', '`csrutil status`, `bputil`'],
        ['**Blockchain transactions**', 'the sender\'s private key', 'every node', '[the blockchain chapter](#blockchain)'],
    ], 'Signatures you rely on every day'),
    TERM('''
    $ codesign -dv --verbose=2 /Applications/Safari.app 2>&1 | grep -E "Identifier|Authority|TeamIdentifier|Timestamp"
    Identifier=com.apple.Safari
    Authority=Software Signing
    Authority=Apple Code Signing Certification Authority
    Authority=Apple Root CA
    $ spctl -a -vv /Applications/Safari.app
    /Applications/Safari.app: accepted
    source=Apple System
    $ git log -1 --show-signature
    commit a41c9e2…
    Good "git" signature for learner@mac with ED25519 key SHA256:D3GZuVzJm2EQTXV4Jl0NxcA6rISiWMZInk9GkZZ5EEA
    '''),
    P('''Look at the `Authority` lines: Safari's signature is checked against a **chain** (a signing certificate, an intermediate, and Apple's root), which is the subject of the next chapter. On this Mac, Safari’s signature prints `TeamIdentifier=not set` and no timestamp; a Developer ID app from another publisher is the example that shows the timestamp line. A signature made while the certificate was valid stays valid after the certificate expires when a trusted timestamping service (RFC 3161) vouches for *when* it was made. Without one, every signature would die with its key's certificate.'''),

    H2('Pitfalls: signing the wrong thing, or trusting the wrong key', 'pitfalls'),
    UL('**Sign exactly what you verify.** Signing a parsed or re-encoded form (JSON re-serialised, XML canonicalised in a different way) invites attacks where the verifier and the application see different content. XML signature wrapping and JSON key-order tricks have exploited this; sign the raw bytes, or a precisely specified canonical form.',
       '**Order of signing and encrypting.** Signing, then encrypting, hides who signed; encrypting, then signing proves the signer saw the ciphertext only. Modern designs use an AEAD to bind the ciphertext and sign or authenticate the header too.',
       '**Detached or embedded.** A detached signature (a `.sig` next to the file) is easy to strip and to forget to check; an embedded one travels with the data. Either way, the *verifier* must insist on it.',
       '**Pin the algorithm.** Let the verifier decide which algorithm is acceptable. Do not let the message choose it, as the next example shows.',
       '**Key trust.** A signature is only as good as your belief that the public key belongs to who you think. A key you copied from the same page as the file proves nothing; a key you verified out of band, or a certificate that chains to a root you trust, does.'),
    P('''The best-known "let the message choose" bug is **algorithm confusion** in JSON Web Tokens. A server expects `RS256` (an RSA signature) and holds the public key. A careless library reads `alg` from the token's own header. The attacker sets `alg: HS256` and signs the token with HMAC using the *public key* as the HMAC secret, which they have, because it is public. The server, told to use HS256, uses the same public key as the secret and accepts the forged token:'''),
    RUN('''
    import base64, hashlib, hmac, json

    b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
    unb64 = lambda s: base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
    PUBLIC_KEY = b"-----BEGIN PUBLIC KEY-----\\nMFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAE...\\n-----END PUBLIC KEY-----\\n"   # public: everybody has it

    def vulnerable_verify(token, key):
        header, payload, sig = token.split(".")
        alg = json.loads(unb64(header))["alg"]              # BUG: the attacker chooses the algorithm
        if alg == "HS256":
            good = b64(hmac.new(key, f"{header}.{payload}".encode(), hashlib.sha256).digest())
            if hmac.compare_digest(good, sig):
                return json.loads(unb64(payload))
        raise ValueError("bad token")                        # (the RS256 branch is omitted here)

    def safe_verify(token, key, allowed=("RS256",)):
        alg = json.loads(unb64(token.split(".")[0]))["alg"]
        if alg not in allowed:                               # the SERVER decides what is acceptable
            raise ValueError("algorithm not allowed: " + alg)
        raise NotImplementedError("RS256 signature check goes here")

    h = b64(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    p = b64(json.dumps({"sub": "mallory", "role": "admin"}, separators=(",", ":")).encode())
    forged = f"{h}.{p}." + b64(hmac.new(PUBLIC_KEY, f"{h}.{p}".encode(), hashlib.sha256).digest())

    print("vulnerable server accepts:", vulnerable_verify(forged, PUBLIC_KEY))
    try:
        safe_verify(forged, PUBLIC_KEY)
    except ValueError as e:
        print("pinned server rejects:    ", e)
    '''),

]

blocks += [
    H2('Practice', 'exercises'),
    EX('crypto-ex-nonce-reuse', 'Recover the key from a repeated nonce', 'py',
       '''A device signed two different messages with ECDSA and the **same nonce**. You have the group order `n`, the shared `r`, the two `s` values and the two message hashes `z`. Write `recover_private_key(n, r, s1, s2, z1, z2)` that returns the private key `d`. (You need only modular arithmetic: `pow(x, -1, n)` is the modular inverse.) Print it.''',
       '''
       N = 115792089237316195423570985008687907852837564279074904382605163141518161494337
       R = 74897732465143094276979083254536394630781075258085975190299170099215672812274
       S1 = 7168185036467884594779033037245756485161501175521868444161828190572945149495
       S2 = 88603114119448696951518582813304705341882523107400397801788524402559114349456
       Z1 = 25325245140422720875810190435798506203472935593188432946382717536084028553083
       Z2 = 8207874489617734945738200562610634854930649565017350172432069091062617131835

       def recover_private_key(n, r, s1, s2, z1, z2):
           k = (z1 - z2) * pow(s1 - s2, -1, n) % n
           return (s1 * k - z1) * pow(r, -1, n) % n

       print(recover_private_key(N, R, S1, S2, Z1, Z2))
       ''',
       hints=['Subtract the two equations `s = (z + r·d)/k`: `s1 − s2 = (z1 − z2)/k`, so `k = (z1 − z2)/(s1 − s2) mod n`.', 'Then from `s1·k = z1 + r·d` get `d = (s1·k − z1)/r mod n`. Division mod `n` is multiplication by `pow(x, -1, n)`.'],
       why='''Four lines of arithmetic turned two public signatures into the secret that makes every future signature forgeable. The signer did nothing visibly wrong: both signatures verified. That is what makes nonce bugs so dangerous, and why the safe designs remove the choice entirely.''',
       starter='''
       N = 115792089237316195423570985008687907852837564279074904382605163141518161494337
       R = 74897732465143094276979083254536394630781075258085975190299170099215672812274
       S1 = 7168185036467884594779033037245756485161501175521868444161828190572945149495
       S2 = 88603114119448696951518582813304705341882523107400397801788524402559114349456
       Z1 = 25325245140422720875810190435798506203472935593188432946382717536084028553083
       Z2 = 8207874489617734945738200562610634854930649565017350172432069091062617131835

       def recover_private_key(n, r, s1, s2, z1, z2):
           return 0
       ''',
       check='''
       D = 87296256035927021990042878353868452844939942663449815647863200320972867926160
       assert recover_private_key(N, R, S1, S2, Z1, Z2) == D, "Wrong private key"
       assert str(D) in out, "Print the recovered key"
       # works for any values that obey the signing equations, not just this data
       import random
       rng = random.Random(3)
       d2, k2, r2 = (rng.randrange(2, N) for _ in range(3))
       za, zb = rng.randrange(2, N), rng.randrange(2, N)
       sa = pow(k2, -1, N) * (za + r2 * d2) % N
       sb = pow(k2, -1, N) * (zb + r2 * d2) % N
       assert recover_private_key(N, r2, sa, sb, za, zb) == d2, "Must follow the algebra, not special-case the sample"
       '''),
    EX('crypto-ex-sign-and-verify', 'Sign and verify with ECDSA in the browser', 'js',
       '''Write `async function demo(message)` that generates an ECDSA P-256 key pair with Web Crypto (`{ name: 'ECDSA', namedCurve: 'P-256' }`), signs the UTF-8 bytes of `message` with SHA-256, and returns an object `{ ok, tampered, size }`: `ok` is whether the signature verifies for `message`, `tampered` is whether it verifies for `message + '!'`, and `size` is the signature length in bytes. Print the result of `demo('release 1.4.2')` and call it.''',
       '''
       async function demo(message) {
         const enc = new TextEncoder();
         const algo = { name: 'ECDSA', hash: 'SHA-256' };
         const { privateKey, publicKey } = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign', 'verify']);
         const sig = await crypto.subtle.sign(algo, privateKey, enc.encode(message));
         const ok = await crypto.subtle.verify(algo, publicKey, sig, enc.encode(message));
         const tampered = await crypto.subtle.verify(algo, publicKey, sig, enc.encode(message + '!'));
         return { ok, tampered, size: sig.byteLength };
       }

       async function main() {
         console.log(JSON.stringify(await demo('release 1.4.2')));
       }
       main();
       ''',
       hints=['`crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, privateKey, bytes)` returns an ArrayBuffer; `verify` takes the public key, the signature and the data.', 'Encode text with `new TextEncoder().encode(text)`.'],
       why='''Notice what you did not write: no hashing code and no nonce. The browser hashes with SHA-256 and chooses a fresh random `k` for every signature. The signature is 64 bytes (the raw `r‖s` form Web Crypto uses), and changing the message by one character makes verification fail.''',
       starter='''
       async function demo(message) {
         // your code
       }

       async function main() {
         console.log(JSON.stringify(await demo('release 1.4.2')));
       }
       main();
       ''',
       check='''
       assert(typeof demo === 'function', 'Define demo.');
       const r = await demo('release 1.4.2');
       assert(r.ok === true, 'The signature must verify for the original message.');
       assert(r.tampered === false, 'It must not verify once a character is added.');
       assert(r.size === 64, 'A P-256 signature in Web Crypto is 64 bytes. Got ' + r.size);
       assert(out.includes('"ok":true') && out.includes('"tampered":false'), 'Print the JSON result.');
       '''),
    EX('crypto-ex-what-does-it-prove', 'What does this signature prove?', 'think',
       '''A download page offers `tool.dmg`, a `tool.dmg.sig` and a `tool.pub` public key, all on the same web server. (a) You verify the signature with `tool.pub` and it is valid. What have you learned? (b) What extra step would make the check worth something? (c) The same key signs a release made last year, and the signing certificate expired in March. Is the old signature now worthless?''',
       '''(a) only that the file and the signature are consistent with *that* key. If an attacker controls the server, they can replace the file, the signature and the key together, so the check proves nothing about who published it
(b) get the public key through a channel the attacker does not control: the publisher's key fingerprint printed in a different place, a package manager that ships the key, a certificate that chains to a trusted root, or a transparency log. Then compare the fingerprint
(c) no. If the signature carries a trusted timestamp (RFC 3161), it proves the signature was made while the certificate was valid; an unexpired key plus a timestamp keeps it good. Without a timestamp, verifiers often reject it once the certificate has expired''',
       hints=['A signature moves the trust from "the file" to "the key". Ask where your belief about the key comes from.'],
       why='''Verification answers "was this signed by this key", never "is this key the right one". Keeping those two questions apart is the whole reason PKI (the next chapter) exists.'''),
    CHECK('crypto-ch-signatures-checkpoint', 'Digital signatures checkpoint',
          Q('What does a valid digital signature prove that a MAC does not?', [('That the message is secret', False), ('That only the private-key holder could have produced it, so a third party can verify it and the signer cannot easily deny it', True), ('That the message is fresh', False), ('That the hash is collision-resistant', False)],
            'A MAC is made and checked with one shared key, so either party could have made it. A signature adds non-repudiation: only one party holds the private key.'),
          Q('Why do you sign the hash of a message, not the message?', [('Hashes are secret', False), ('It is faster and the signature stays small, and the hash binds the whole message', True), ('Signatures cannot be longer than 16 bytes', False), ('To encrypt the message', False)],
            'Public-key operations are slow and sized to the key; hashing the message first keeps the signature fixed in size and cheap, as long as the hash is collision-resistant.'),
          Q('A device signs two messages with ECDSA using the same nonce k. What can an attacker do?', [('Nothing', False), ('Compute k and then the private key from the two signatures', True), ('Only forge one of the two messages', False), ('Change the hash', False)],
            'Two signatures with the same k share r, and subtracting their s equations gives k, then d. This broke the PlayStation 3 signing key.'),
          Q('Why is Ed25519 considered safer to implement than ECDSA?', [('It has a longer key', False), ('It derives its nonce deterministically from the key and message, so there is no random value to get wrong', True), ('It is not based on a curve', False), ('It is not affected by quantum computers', False)],
            'Ed25519 hashes a secret prefix with the message to get the nonce: unique per message, no RNG needed at signing time. It is still broken by quantum computers.'),
          Q('A JWT library reads `alg` from the token header to decide how to verify. What is the danger?', [('None', False), ('An attacker can switch to HS256 and sign with the public key as the HMAC secret, or to "none", and forge tokens', True), ('The token will be too large', False), ('The key will expire', False)],
            'Never let the message choose the algorithm. The server should pin the allowed algorithm(s) for each key.'),
          Q('You verified a signature using a public key downloaded from the same web page as the file. What have you shown?', [('The file is genuine', False), ('Only that the file matches that key; an attacker who controls the page can replace both', True), ('The key is revoked', False), ('The signature is forged', False)],
            'Trust in a signature comes from trust in the key. That is established by out-of-band verification or by a certificate chain, not by the same channel.')),
    H2("See it for real: signatures on software and commits", "real"),
    P("A signature is checked every time you open an app. See the real ones."),
    H3("An app signature"),
    SH("codesign -dv --verbose=2 /System/Applications/Calculator.app 2>&1 | head -15"),
    SH("codesign --verify --verbose /System/Applications/Calculator.app"),
    SH("spctl --assess -vv /System/Applications/Calculator.app"),
    P("The first names the signer and the certificate chain (`Authority=` lines) up to Apple's root, the second checks the signature still matches the files and the third asks Gatekeeper whether it would allow it."),
    H3("A signed commit"),
    SH("git log --show-signature -1"),
    P("In a repository that uses signed commits this prints who signed and whether the signature checks out."),
    H3("A signed installer"),
    SH("pkgutil --check-signature ~/Downloads/some-installer.pkg"),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now say what a signature proves (integrity, authenticity, non-repudiation) and what it does not (confidentiality, freshness, whose key); compare RSA-PSS, ECDSA, Ed25519 and the post-quantum schemes; explain how a repeated ECDSA nonce reveals a private key; find the signatures that protect a Mac; and avoid algorithm confusion and signing the wrong thing."),
    P("Next: [Digital Certificates and PKI](#crypto-pki) takes on the question this chapter ends with, trusting the key: how a certificate binds a public key to a name, how a chain leads to a root you already trust, and what happens when that system fails. You build a small certificate authority of your own there."),
]

terms = [
    ('digital signature', 'a value made with a private key that anyone can verify with the matching public key, proving integrity, authenticity and non-repudiation'),
    ('non-repudiation', 'the signer cannot plausibly deny having signed; needs a key under the signer\'s sole control and a trusted record of time'),
    ('RSA-PSS', 'the modern, randomised padding scheme for RSA signatures'),
    ('ECDSA', 'the elliptic-curve digital signature algorithm; needs a unique, unpredictable nonce for every signature'),
    ('EdDSA / Ed25519', 'a deterministic elliptic-curve signature scheme with small keys and signatures and no nonce to manage'),
    ('nonce (signature)', 'the per-signature secret k in ECDSA; reuse or bias leaks the private key'),
    ('RFC 6979', 'deterministic ECDSA nonces derived from the key and message with HMAC'),
    ('detached signature', 'a signature stored separately from the data it signs, such as a .sig file'),
    ('timestamping', 'a trusted third party signs the time at which something was signed, so the signature outlives the signing certificate (RFC 3161)'),
    ('notarization', 'Apple\'s scan-and-sign service that gives a developer-signed app a ticket Gatekeeper accepts'),
    ('algorithm confusion', 'a verification bug where the attacker\'s message chooses the algorithm, such as switching a JWT from RS256 to HS256'),
    ('canonicalisation', 'converting data to one exact byte form before signing, so verifier and signer see the same content'),
]

CHAPTER = chapter('crypto-signatures', 'Digital Signatures',
                  'What a signature proves and does not prove, RSA-PSS, ECDSA and Ed25519, the repeated-nonce attack that leaks private keys, signatures on a Mac, and the pitfalls of trusting the wrong key',
                  'crypto-asymmetric', 75,
                  ['Explain what a digital signature proves (integrity, authenticity, non-repudiation) and what it does not (confidentiality, freshness, whose key)',
                   'Compare RSA-PSS, ECDSA, Ed25519 and the post-quantum signature schemes by key size, signature size and failure modes',
                   'Show how a repeated ECDSA nonce reveals the private key, and name the defences',
                   'Find the signatures that protect a Mac: code signing, notarization, Git commits, TLS and tokens',
                   'Avoid algorithm confusion and signing the wrong thing, and say why trusting the key is a separate question'],
                  blocks, terms, part='sec', file='41.06-signatures.gm',
                  needs=['crypto-asymmetric', 'crypto-hashing', 'apis'],
                  summary=[
                      'A signature proves integrity, authenticity and non-repudiation. It does not prove confidentiality, freshness, or whose key it is.',
                      'Sign the hash, not the long message. RSA-PSS, ECDSA and Ed25519 are the schemes in daily use; ML-DSA and SLH-DSA are the post-quantum ones.',
                      'A repeated or biased ECDSA nonce leaks the private key. Deterministic nonces, Ed25519, or a library you trust are the defences.',
                      'On a Mac, code signing, notarization, Git and TLS all check signatures. Algorithm confusion and signing a re-encoded form are the traps.',
                      'Trust in a signature comes from trust in the key. Digital Certificates and PKI binds a public key to a name.',
                  ])
