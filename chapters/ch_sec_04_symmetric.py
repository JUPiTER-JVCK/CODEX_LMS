from lib import *
import corkami

# Security part, section "Encryption", chapter 1 of 2. Symmetric encryption: block and stream ciphers, AES, modes of operation, AEAD.
# The AES-GCM section (nonce-reuse demo, the `age` tip) and the encryption checkpoint (same id) moved here from the old single crypto chapter.

blocks = [
    P('''[Hash Collisions](#crypto-collisions) showed that a digest can be forged when two inputs share it. A hash does not hide the message. **Symmetric** encryption uses one secret key to lock and the same key to unlock. It is the workhorse of cryptography: it protects your disk, your Wi-Fi, every HTTPS download and almost every byte a VPN carries, because symmetric encryption is fast when the processor has AES instructions. AES-GCM also adds a nonce and a tag, so the ciphertext is longer than the plaintext. Its one real difficulty is getting the same key to both ends without anyone else seeing it, which is what the next chapter, on asymmetric cryptography, solves. This chapter covers the algorithms (DES to AES to ChaCha20), the difference between
    block and stream ciphers, how AES works inside, why the **mode of operation** matters as much as the cipher, authenticated encryption, where keys come from, and what encryption costs.'''),

    H2('The symmetric algorithms', 'algorithms'),
    P('''A symmetric cipher is a pair of functions, `encrypt(key, plaintext) → ciphertext` and `decrypt(key, ciphertext) → plaintext`. The ones you will meet fall in two families (block and stream, next section) and span fifty years:'''),
    TABLE(['Algorithm', 'Type', 'Key sizes', 'Block', 'Status', 'Notes'], [
        ['**DES** (1977)', 'block (Feistel)', '56 bits', '64 bits', '**broken**', 'a 56-bit key: the EFF "Deep Crack" machine searched it in about 56 hours in 1998; distributed efforts did it in under a day'],
        ['**3DES** / TDEA', 'block', '112 or 168 bits (strength about 112)', '64 bits', '**deprecated**; NIST disallows it for new encryption', 'DES applied three times; 64-bit blocks leave it open to **Sweet32**; still found in old payment and VPN gear'],
        ['**Blowfish**', 'block', '32 to 448 bits', '64 bits', 'legacy', 'fast, free, widely implemented; its small block is the problem. It lives on inside **bcrypt**'],
        ['**RC4**', 'stream', '40 to 2048 bits', 'n/a', '**broken**; banned in TLS (RFC 7465)', 'biased keystream; the weak spot in WEP and early WPA-TKIP'],
        ['**AES** (Rijndael, 2001)', 'block (substitution-permutation)', '128, 192, 256 bits', '128 bits', '**the standard**', 'hardware instructions in every modern CPU; the default almost everywhere'],
        ['**Twofish**', 'block', '128, 192, 256 bits', '128 bits', 'sound; AES finalist', 'an option in VeraCrypt and GnuPG; slower in practice than AES'],
        ['**Camellia**', 'block', '128, 192, 256 bits', '128 bits', 'sound', 'equal in security to AES; common in Japan and in some TLS stacks'],
        ['**ChaCha20** (2008) + Poly1305', 'stream', '256 bits', 'n/a', '**the modern alternative**', 'fast in software without AES hardware; the AEAD in TLS 1.3, WireGuard and SSH'],
        ['**Ascon** (NIST SP 800-232)', 'stream-like AEAD', '128 bits', 'n/a', 'standardised in 2025', 'built for tiny sensors, tags and implants'],
    ], 'Symmetric algorithms at a glance'),
    P('''**WEP** was the original Wi-Fi encryption; **WPA-TKIP** was the hurried replacement. Both used RC4, and both are broken. [Wi-Fi](#wifi) tells that story. The modern Wi-Fi mode is **CCMP**, which uses AES.'''),
    CALLOUT('tip', 'Rule of thumb', '''Use **AES-256-GCM** or **ChaCha20-Poly1305** through a library or protocol that handles nonces for you. AES-128-GCM is also fine (128 bits is far beyond brute force); the case for 256 is long-lived data and a margin against quantum search. Everything else in the table is of historical interest, or something you must disable.'''),

    H2('Block ciphers and stream ciphers', 'block-stream'),
    P('''A **block cipher** is a keyed permutation on fixed-size blocks: AES takes exactly 16 bytes in and gives exactly 16 bytes out, and each key defines a different scramble of all 2¹²⁸ possible blocks. On its own it can encrypt only 16 bytes, so every real use wraps it in a **mode of operation** (below) that decides how to handle longer
    messages. A **stream cipher** instead generates a long pseudo-random **keystream** from the key and a nonce and XORs it with the data, byte by byte, exactly like the pad in [the classical-ciphers chapter](#crypto-classical), with a short key doing the work of an endless pad. Counter-mode blocks make a stream cipher out of a block cipher.'''),
    TABLE(['', 'Block cipher (with a mode)', 'Stream cipher'], [
        ['**Unit of work**', 'a fixed block (16 bytes for AES); short input needs padding in some modes', 'any number of bytes, with no padding'],
        ['**Error behaviour**', 'depends on the mode; a flipped ciphertext bit garbles one block in CBC', 'a flipped bit flips exactly one plaintext bit (malleable)'],
        ['**Speed**', 'very fast with hardware AES; slower without', 'very fast in software (ChaCha20)'],
        ['**Main danger**', 'a bad mode (ECB), padding oracles (CBC)', 'repeating a (key, nonce) pair: the two-time pad'],
        ['**Examples**', 'AES-CBC, AES-GCM, AES-XTS', 'ChaCha20, RC4 (broken), AES-CTR'],
    ], 'The two families'),
    P('''Most block ciphers repeat a simple **round** many times. DES and many of its relatives use a **Feistel network**: split the block into a left and right half, and in each round replace the left with `left ⊕ F(right, round_key)` and swap. The remarkable property is that `F` does not have to be reversible: undoing the cipher is the same procedure with the round keys in
    reverse order. Here is a toy Feistel cipher with a hash as the round function, enough to see the shape of DES (a real one has 16 rounds and a hand-designed `F`):'''),
    ASCII('''
             ⟪b:L(i)⟫                     ⟪b:R(i)⟫
              │                        │
              │             ┌──────────┤
              │             ▼          │
              │       ⟪c:F( R(i), K(i) )⟫  │    ⟪d:F can be any function:⟫
              ▼             │          │    ⟪d:it never has to be inverted⟫
             (⊕) ◀──────────┘          │
              │                        │
              └────────────┐   ┌───────┘        ⟪d:swap the halves⟫
                           ▼   ▼
              L(i+1) = R(i)    R(i+1) = L(i) ⊕ F( R(i), K(i) )
    '''),
    RUN('''
    import hashlib

    def round_fn(half: int, key: bytes) -> int:                    # any function of (half, key): it need not be invertible
        return int.from_bytes(hashlib.sha256(half.to_bytes(2, "big") + key).digest()[:2], "big")

    def feistel(block: int, keys) -> int:                          # a 32-bit block, split into two 16-bit halves
        left, right = block >> 16, block & 0xFFFF
        for k in keys:
            left, right = right, left ^ round_fn(right, k)
        return (right << 16) | left                                # swap the halves back at the end

    keys = [b"k1", b"k2", b"k3", b"k4"]                             # four rounds, one key each
    plain = 0x48454C4F                                              # the bytes "HELO"
    cipher = feistel(plain, keys)
    print("encrypt:", hex(plain), "->", hex(cipher))
    print("decrypt:", hex(cipher), "->", hex(feistel(cipher, keys[::-1])), " (same code, keys in reverse order)")
    '''),

    H2('AES, round by round', 'aes-inside'),
    P('''AES (Rijndael, chosen by NIST in 2001 from a public competition and published as FIPS 197) is a **substitution-permutation network**, not a Feistel one. It treats the 16-byte block as a 4×4 grid of bytes, the **state**, and runs it through 10 rounds for a 128-bit key (12 for 192 bits, 14 for 256). Each round has four steps,
    and the first two of them are Shannon's two ideas from [the classical-ciphers chapter](#crypto-classical), built into the structure. **GF(2⁸)** is a way to add and multiply bytes so that the result is again a byte:'''),
    ASCII('''
      ⟪w:state: 16 bytes in a 4×4 grid⟫
            │
      ⟪b:SubBytes⟫     every byte goes through a fixed S-box (inverse in GF(2⁸), then a bit shuffle)   ⟪d:confusion: the only non-linear step⟫
            │
      ⟪b:ShiftRows⟫    row r rotates left by r bytes                                                   ⟪d:diffusion across columns⟫
            │
      ⟪b:MixColumns⟫   each column is multiplied by a fixed matrix in GF(2⁸)                           ⟪d:diffusion inside a column⟫
            │
      ⟪b:AddRoundKey⟫  XOR the state with this round's key                                             ⟪d:the only step that uses the key⟫

      ⟪d:round 0 is only AddRoundKey, rounds 1 to 9 do all four steps, and the last round (10) leaves out MixColumns.⟫
      ⟪d:Two rounds are enough for every output byte to depend on every input byte.⟫
    '''),
    P('''Now watch it happen to real bytes. This is the official FIPS 197 test vector: the plaintext `3243f6a8…`, key `2b7e1516…`. Step through the four operations of a round and watch which bytes change; pick any of the ten rounds, and the last one ends on the published ciphertext.'''),
    WIDGET('aesstate'),
    P('''The round keys come from a **key schedule** that stretches the 16-byte key into eleven 16-byte round keys. The whole algorithm is under 50 lines of Python, short enough to read. This version builds the S-box instead of pasting a table, and checks itself against the official test vectors from FIPS 197 (it is for learning: it is slow, and table-driven code like this leaks through
    cache timing, which is why real AES uses hardware instructions):'''),
    RUN('''
    def make_sbox():
        sbox, p, q = [0] * 256, 1, 1
        rotl = lambda x, n: ((x << n) | (x >> (8 - n))) & 0xFF
        while True:
            p = p ^ ((p << 1) & 0xFF) ^ (0x1B if p & 0x80 else 0)          # p *= 3 in GF(2^8)
            q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xFF               # q /= 3
            if q & 0x80: q ^= 0x09
            sbox[p] = q ^ rotl(q, 1) ^ rotl(q, 2) ^ rotl(q, 3) ^ rotl(q, 4) ^ 0x63
            if p == 1: break
        sbox[0] = 0x63
        return sbox

    SBOX = make_sbox()
    xt = lambda a: ((a << 1) ^ 0x11B) & 0xFF if a & 0x80 else a << 1       # multiply by 2 in GF(2^8)

    def expand_key(key):                                                   # 16-byte key -> eleven 16-byte round keys
        w, rcon = [list(key[4 * i:4 * i + 4]) for i in range(4)], 1
        for i in range(4, 44):
            t = w[i - 1][:]
            if i % 4 == 0:
                t = [SBOX[b] for b in t[1:] + t[:1]]
                t[0] ^= rcon
                rcon = xt(rcon)
            w.append([a ^ b for a, b in zip(w[i - 4], t)])
        return [sum(w[4 * r:4 * r + 4], []) for r in range(11)]

    def sub_bytes(s):   return [SBOX[b] for b in s]
    def shift_rows(s):  return [s[r + 4 * ((c + r) % 4)] for c in range(4) for r in range(4)]
    def add_key(s, k):  return [a ^ b for a, b in zip(s, k)]
    def mix_columns(s):
        out = []
        for c in range(4):
            a0, a1, a2, a3 = s[4 * c:4 * c + 4]
            out += [xt(a0) ^ xt(a1) ^ a1 ^ a2 ^ a3, a0 ^ xt(a1) ^ xt(a2) ^ a2 ^ a3,
                    a0 ^ a1 ^ xt(a2) ^ xt(a3) ^ a3, xt(a0) ^ a0 ^ a1 ^ a2 ^ xt(a3)]
        return out

    def encrypt_block(block, key):
        rk = expand_key(key)
        s = add_key(list(block), rk[0])
        for r in range(1, 10):
            s = add_key(mix_columns(shift_rows(sub_bytes(s))), rk[r])
        return bytes(add_key(shift_rows(sub_bytes(s)), rk[10]))

    # FIPS 197, Appendix B and C.1
    key = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")
    plain = bytes.fromhex("3243f6a8885a308d313198a2e0370734")
    print("S-box[0x53] =", hex(SBOX[0x53]), "(FIPS 197 says 0xed)")
    print("Appendix B :", encrypt_block(plain, key).hex())
    print("expected   : 3925841d02dc09fbdc118597196a0b32")
    print("Appendix C :", encrypt_block(bytes.fromhex("00112233445566778899aabbccddeeff"), bytes(range(16))).hex())
    print("expected   : 69c4e0d86a7b0430d8cdb78070b4c55a")
    '''),
    P('''After all that, what is known about the security of AES? No attack on the full cipher is meaningfully better than trying every key: the best published one (a "biclique" attack) trims AES-128 from 2¹²⁸ to about 2¹²⁶·¹, which changes nothing in practice. What *has* broken real systems is everything around it: implementations that leaked through cache timing, bad modes, reused nonces
    and stolen keys. That is what the rest of this chapter is about.'''),
    TABLE(['AES variant', 'Key', 'Rounds', 'Strength', 'Typical use'], [
        ['AES-128', '16 bytes', '10', '128 bits', 'TLS, Wi-Fi, almost everything'],
        ['AES-192', '24 bytes', '12', '192 bits', 'rare'],
        ['AES-256', '32 bytes', '14', '256 bits', 'FileVault on Apple silicon, long-term secrets, government and "top secret" use, quantum margin'],
    ], 'AES key sizes'),

    H2('Modes of operation: how to encrypt more than one block', 'modes'),
    P('''A block cipher turns one 16-byte block into another. A **mode** decides what to do with the second block and the thousandth. The choice of mode can make the same AES either excellent or useless:'''),
    TABLE(['Mode', 'How blocks are combined', 'Needs an IV or nonce?', 'Padding?', 'Authenticated?', 'Use it?'], [
        ['**ECB** (electronic codebook)', 'each block encrypted on its own', 'no', 'yes', 'no', '**never**: equal plaintext blocks give equal ciphertext blocks'],
        ['**CBC** (cipher block chaining)', 'each block is XORed with the previous ciphertext block, then encrypted', 'a random, unpredictable IV', 'yes', 'no', 'legacy; needs a MAC and is exposed to padding oracles'],
        ['**CTR** (counter)', 'encrypt 1, 2, 3, … and XOR the stream with the data', 'a unique nonce', 'no', 'no', 'fine with a separate MAC; it is a stream cipher built from AES'],
        ['**GCM** (Galois/counter)', 'CTR for encryption plus a GHASH-based tag', 'a unique 96-bit nonce', 'no', '**yes** (AEAD)', '**the default**: TLS, IPsec, SSH, cloud storage'],
        ['**CCM**', 'CTR plus CBC-MAC', 'a unique nonce', 'no', '**yes** (AEAD)', 'Wi-Fi (WPA2 CCMP), Bluetooth LE, IoT'],
        ['**XTS**', 'a tweakable mode where the block position is the tweak', 'the sector number', 'no', 'no (length-preserving)', 'disk encryption: FileVault, BitLocker, LUKS'],
    ]),
    P('''**CBC-MAC** is a MAC built from CBC: encrypt the blocks in a chain and keep the last ciphertext block as the tag. **CMAC** (AES-CMAC) is the modern form of that idea, with a fix so the last block may be short. CCM, and later Wi-Fi, Bluetooth and LoRaWAN, use one of the two.'''),
    P('''The difference between the modes is easiest to see as a question: *if one block changes, what else changes?* The first lab lets you try each mode, then switch to the decrypt side and damage a ciphertext block.'''),
    WIDGET('modeviz'),
    P('''The two chaining modes as data-flow pictures. In CBC each block depends on the one before it; in CTR the blocks are independent and the cipher only makes a keystream:'''),
    ASCII('''
      ⟪b:CBC⟫: each block is mixed with the previous ciphertext block before it is encrypted

              P1                P2                P3
                │                 │                 │
        IV ───▶(⊕)       ┌──────▶(⊕)       ┌──────▶(⊕)
                │        │        │        │        │
           ⟪c:[  E(K)  ]⟫    │   ⟪c:[  E(K)  ]⟫    │   ⟪c:[  E(K)  ]⟫
                │        │        │        │        │
                ├────────┘        ├────────┘        │
                ▼                 ▼                 ▼
               C1                C2                C3

      ⟪b:CTR⟫: the cipher makes a keystream from a counter, and the data is only XORed in

       nonce ‖ 1             nonce ‖ 2             nonce ‖ 3
           │                     │                     │
      ⟪c:[  E(K)  ]⟫            ⟪c:[  E(K)  ]⟫            ⟪c:[  E(K)  ]⟫
           │                     │                     │
      P1 ─(⊕)──▶ C1         P2 ─(⊕)──▶ C2         P3 ─(⊕)──▶ C3
    '''),
    P('''ECB is worth seeing once. Identical blocks of plaintext produce identical blocks of ciphertext, so the *structure* of the data survives: encrypt a picture and its outline is still plainly visible. The second lab encrypts a small picture with real AES in your browser, three ways. Look at ECB, then at CBC and CTR:'''),
    WIDGET('ecblab'),
    P('''The third lab shows the same thing in numbers. This runs real AES through the browser's Web Crypto API (which has no ECB, so each 16-byte block is encrypted separately with a zero IV, which is exactly ECB). The first three blocks of the message are identical:'''),
    JSRUN('''
    const hex = (u8) => [...u8].map((b) => b.toString(16).padStart(2, '0')).join('');
    const raw = new Uint8Array(16).map((_, i) => i * 17);                 // a demo key. Never do this for real.
    const cbcKey = await crypto.subtle.importKey('raw', raw, 'AES-CBC', false, ['encrypt']);
    const ctrKey = await crypto.subtle.importKey('raw', raw, 'AES-CTR', false, ['encrypt']);
    const text = new TextEncoder().encode('ATTACK AT DAWN!!'.repeat(3) + 'RETREAT AT DUSK!');   // 4 blocks
    const blocks = (u8) => Array.from({ length: u8.length / 16 }, (_, i) => hex(u8.slice(i * 16, i * 16 + 12)));

    const ecb = [];
    for (let i = 0; i < text.length; i += 16) {                          // one block at a time with a zero IV is exactly ECB
      const c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-CBC', iv: new Uint8Array(16) }, cbcKey, text.slice(i, i + 16)));
      ecb.push(hex(c.slice(0, 12)));
    }
    const cbc = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-CBC', iv: new Uint8Array(16).fill(9) }, cbcKey, text)).slice(0, 64);
    const ctr = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-CTR', counter: new Uint8Array(16).fill(1), length: 64 }, ctrKey, text));

    console.log('plaintext blocks: 1 = 2 = 3 !=  4');
    console.log('ECB', ecb.join('  '));
    console.log('CBC', blocks(cbc).join('  '));
    console.log('CTR', blocks(ctr).join('  '));
    ''', browser=True),
    P('''ECB shows the same ciphertext three times; CBC and CTR hide the repetition. The attacker learned something about the plaintext without touching the key. Real attacks have used this to find repeated fields in encrypted databases and to move encrypted blocks between records (cut-and-paste attacks).'''),
    H3('CBC and the padding oracle', 'cbc'),
    P('''In CBC mode the message is padded to a multiple of 16 bytes (PKCS#7: add *n* bytes each with the value *n*), and each plaintext block is XORed with the previous *ciphertext* block before encryption. Because CBC has no tag, a decryption error is the only feedback, and that is enough. If the server says "bad padding" in one way and "bad data"
    in another, an attacker can send modified ciphertexts and, from the error alone, decrypt a message one byte at a time, about 128 requests per byte, **without the key**. This is a **padding oracle** (Vaudenay, 2002), and it has broken ASP.NET (2010), TLS (Lucky13, 2013; POODLE, 2014) and many applications.'''),
    CALLOUT('warn', 'The fix is not "better error messages"', '''Hiding the error type helps a little (timing still leaks), but the real fix is to stop decrypting data before it is authenticated: use an **AEAD** mode (GCM, ChaCha20-Poly1305), or at least encrypt first and then MAC the ciphertext and verify the MAC before touching the padding.'''),

    H2('Authenticated encryption: AES-GCM and ChaCha20-Poly1305', 'aead'),
    P('''Encryption alone keeps a message secret but does not stop anyone changing it, as you saw with the XOR cipher. Today the right mode is an **AEAD** (authenticated encryption with associated data), such as **AES-GCM** or **ChaCha20-Poly1305**. An AEAD takes a
    key, a **nonce** (number used once) and a message, and optionally some **associated data** that is authenticated but sent in the clear (a header, a sequence number). It returns the ciphertext plus a 16-byte **tag**. Decryption checks the tag first and
    refuses to return anything if a single bit changed.'''),
    ASCII('''
      key (32 bytes, secret) ──┐
      nonce (12 bytes, unique) ┼──▶ ⟪b:AES-GCM encrypt⟫ ──▶ ciphertext (same length) + ⟪g:tag⟫ (16 bytes)
      plaintext ───────────────┘
                                      ⟪b:AES-GCM decrypt⟫ ──▶ plaintext   ⟪d:if the tag verifies⟫
                                                       └──▶ ⟪r:error⟫       ⟪d:otherwise: no partial output⟫
      store or send: nonce ‖ ciphertext ‖ tag   (the nonce is not secret; it must never repeat for the same key)
    '''),
    P('''The lab encrypts a message with a key derived from a password: encrypt, change one bit of the result, and watch decryption refuse to return anything. The packet it produces is `salt.nonce.ciphertext+tag`, which is how most real formats look.'''),
    WIDGET('cipherlab', tabs=['aes']),
    P('The same steps in code, with a fixed key so the output is repeatable:'),
    JSRUN('''
    const enc = new TextEncoder(), dec = new TextDecoder();
    const hex = (u8) => [...u8].map((b) => b.toString(16).padStart(2, '0')).join('');

    const rawKey = new Uint8Array(32).map((_, i) => i);          // demo key 00 01 02 … 1f. Never do this for real.
    const key = await crypto.subtle.importKey('raw', rawKey, 'AES-GCM', false, ['encrypt', 'decrypt']);
    const nonce = new Uint8Array(12).fill(7);                    // must be unique per message: see below

    const msg = enc.encode('nas backup at 02:00');
    const sealed = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce }, key, msg));
    console.log('plaintext ', msg.length, 'bytes');
    console.log('ciphertext', hex(sealed.slice(0, -16)));
    console.log('tag       ', hex(sealed.slice(-16)));
    console.log('decrypted:', dec.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: nonce }, key, sealed)));

    sealed[3] ^= 0x01;                                            // flip one bit in transit
    try {
      await crypto.subtle.decrypt({ name: 'AES-GCM', iv: nonce }, key, sealed);
    } catch (e) {
      console.log('tampered: ', e.name);
    }
    ''', browser=True),
    P('''Why "never reuse a nonce"? [Classical Ciphers](#crypto-classical) already showed the two-time pad: reuse a keystream and XOR cancels the key. GCM encrypts by XORing the message with a keystream that depends only on the key and the nonce.
    Encrypt two messages with the same pair and the keystream cancels out: XORing the two ciphertexts gives the XOR of the two
    plaintexts, and if the attacker knows or guesses one message, they read the other. Reuse also lets them forge tags. Watch it happen:'''),
    JSRUN('''
    const enc = new TextEncoder(), dec = new TextDecoder();
    const key = await crypto.subtle.importKey('raw', new Uint8Array(32).fill(42), 'AES-GCM', false, ['encrypt']);
    const nonce = new Uint8Array(12);                             // the bug: the same nonce twice

    const known = enc.encode('GET /status HTTP/1.1');             // attacker can guess this one
    const secret = enc.encode('password=hunter2-lab!');
    const c1 = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce }, key, known));
    const c2 = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv: nonce }, key, secret));

    const recovered = known.map((p, i) => p ^ c1[i] ^ c2[i]);    // known XOR keystream XOR other ciphertext
    console.log('without the key:', dec.decode(recovered));
    ''', browser=True),
    P('''The attacker recovers as many bytes as they guessed (here all but the final `!`, because the guessed request is one byte
    shorter). The fix is boring and absolute: generate a fresh random 12-byte nonce with `crypto.getRandomValues` (or `os.urandom(12)`) for every
    message, or use a library that does it for you. With random nonces, rotate the key long before 2³² messages.'''),
    CALLOUT('tip', 'Encrypting files on your Mac', '''For a file you want to keep private, use a tool whose defaults are already right. `age` (`brew install age`) encrypts with a
    password (`age -p -o notes.txt.age notes.txt`) or to someone's public key, using modern authenticated encryption. Avoid
    `openssl enc`: its CBC modes have no authentication tag, so a changed file decrypts to garbage instead of being rejected, and its options
    make weak choices easy. FileVault encrypts the whole disk with AES-XTS, which hides the data and does not authenticate it; check `fdesetup status`, because FileVault can be off.'''),
    P('''**ChaCha20-Poly1305** (RFC 8439) gives the same guarantees with a different engine: a stream cipher for the encryption and a one-time authenticator for the tag. It has no AES hardware dependency, so it is constant-time and fast on phones, routers and microcontrollers, which is why TLS 1.3, WireGuard and SSH all offer it. With Python's `cryptography`
    package, both AEADs have the same shape. Note that the header is **authenticated but not encrypted**: change it, and decryption fails:'''),
    FILE('aead.py', '''
    import os
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

    for cls in (AESGCM, ChaCha20Poly1305):
        key = cls.generate_key(bit_length=256) if cls is AESGCM else cls.generate_key()
        aead = cls(key)
        nonce = os.urandom(12)                                  # fresh and random for every message
        header = b"v1|user=alice"                                # associated data: visible, but covered by the tag
        sealed = aead.encrypt(nonce, b"nas backup at 02:00", header)
        print(cls.__name__, len(sealed), "bytes =", len(b"nas backup at 02:00"), "plaintext + 16 tag")
        print("  ok     :", aead.decrypt(nonce, sealed, header))
        try:
            aead.decrypt(nonce, sealed, b"v1|user=mallory")      # change only the header
        except Exception as e:
            print("  header changed ->", type(e).__name__)
    '''),

    H3('One ciphertext, two keys: key commitment', 'commitment'),
    P('''An AEAD tag proves that the message was not changed **under the key you used**. It does not prove that the key you used is the *only* key that works. AES-GCM's tag is a polynomial evaluated at a point derived from the key (GHASH), and for anyone who knows *two* keys, making one ciphertext whose tag verifies under both is a matter of solving
    one linear equation. AES-GCM and ChaCha20-Poly1305 are **not key-committing**. Here is a real example from corkami's [`pocs/aes-gcm`](https://github.com/corkami/pocs/tree/master/aes-gcm), by Ange Albertini and colleagues: one fixed ciphertext and tag.'''),
    WIDGET('gcmtwokeys', **corkami.gcm()),
    P('''Both decryptions pass the tag check, and both plaintexts are valid ZIP archives, because a ZIP is read from its end ([File Formats](#formats)): one says `Good`, the other `Evil`, and each hides the other's bytes in a part its reader skips. The same trick works with PNG, PDF and other formats that skip what they do not understand.'''),
    TABLE(['Where it matters', 'The attack'], [
        ['**Abuse reporting in encrypted messengers**', 'an attachment shows one image to the recipient and a different one to the moderator who checks a report ("invisible salamanders", 2018)'],
        ['**Encrypting to several recipients** with different keys', 'each recipient decrypts a different, valid message from the same ciphertext'],
        ['**Password-based decryption** (partitioning oracles, 2021)', 'one ciphertext that is valid under thousands of candidate keys lets a server that says "decryption failed" or not test many passwords per request'],
        ['**Key rotation and backups**', 'a file "verified" under the old key and the new key may be two different files'],
    ], 'When a non-committing AEAD is a problem'),
    P('''The fix is to **commit to the key**: derive the encryption key and a separate commitment value from the master key with a KDF, store the commitment with the ciphertext and check it before decrypting, or use a scheme designed to be committing. If one ciphertext must mean one message for everyone who can decrypt it, ask whether your AEAD commits; the default ones do not.
    [Hash Collisions](#crypto-collisions) is the same lesson about hashes: a check that two parties agree is only as strong as the uniqueness behind it.'''),

    H2('Where symmetric keys come from: HKDF and envelope encryption', 'keys'),
    P('''An AES key is just random bytes, and the strength of everything above rests on how it was made and kept. There are three honest sources:'''),
    UL('**Generated randomly** by a CSPRNG (`os.urandom(32)`, `crypto.getRandomValues`, `openssl rand`), then stored in a keychain, a secret manager or a hardware module. This is the best source.',
       '**Derived from a password** with a slow KDF (Argon2id, scrypt, PBKDF2), as the cipher lab does. The key is only as strong as the password, so the KDF cost matters (see [the hashing chapter](#crypto-hashing)).',
       '**Derived from another key** with a fast KDF such as **HKDF**: one shared secret (from a Diffie-Hellman exchange, say) is stretched into several independent keys, one per purpose and direction, which is how TLS 1.3 and WireGuard make their traffic keys.'),
    P('''HKDF (RFC 5869) is two HMAC steps: **extract** concentrates the entropy of the input into a fixed-size pseudo-random key, and **expand** produces as many output bytes as you need, labelled by an `info` string so the keys for "client to server" and "server to client" are different. This is RFC 5869's first test case, built by hand:'''),
    RUN('''
    import hashlib, hmac

    def hkdf(ikm: bytes, salt: bytes, info: bytes, length: int):
        prk = hmac.new(salt, ikm, hashlib.sha256).digest()                  # extract
        okm, block = b"", b""
        for i in range(1, -(-length // 32) + 1):                           # expand: T(i) = HMAC(prk, T(i-1) | info | i)
            block = hmac.new(prk, block + info + bytes([i]), hashlib.sha256).digest()
            okm += block
        return prk, okm[:length]

    prk, okm = hkdf(bytes([0x0B]) * 22, bytes(range(13)), bytes(range(0xF0, 0xFA)), 42)
    print("PRK:", prk.hex())
    print("OKM:", okm.hex())
    print("matches RFC 5869 test case 1:", okm.hex() == "3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865")

    c2s = hkdf(b"shared secret", b"", b"client to server", 32)[1]
    s2c = hkdf(b"shared secret", b"", b"server to client", 32)[1]
    print("one secret, two different keys:", c2s != s2c)
    '''),
    P('''Use one key for one purpose. Reusing the same key for encryption and for a MAC, for two directions, or for two different systems opens attacks that no single use would. And encrypt with a **key hierarchy**: a master or "key-encryption" key (kept in an **HSM**, a hardware security module, or a **KMS**, a cloud key management service) wraps many "data" keys, so you can rotate or revoke by re-wrapping a small key and not by re-encrypting terabytes. This is
    **envelope encryption**, and every cloud storage service works this way.'''),
    ASCII('''
      ⟪y:master key (KEK)⟫  in an HSM, a cloud KMS or the Secure Enclave: it only wraps and unwraps
            │
            ├──▶ ⟪b:data key 1⟫ ── stored wrapped, next to the data ──▶ AES-GCM ──▶ file A
            ├──▶ ⟪b:data key 2⟫ ── stored wrapped, next to the data ──▶ AES-GCM ──▶ file B
            └──▶ ⟪b:data key 3⟫ ── stored wrapped, next to the data ──▶ AES-GCM ──▶ database pages

      ⟪d:Rotate the master key: re-wrap three small keys, not terabytes of data.⟫
      ⟪d:Revoke access: disable the master key, and every data key becomes useless.⟫
    '''),

    H2('What symmetric encryption costs', 'overhead'),
    TABLE(['Choice', 'Bytes added per message', 'Speed and hardware', 'Remarks'], [
        ['**AES-GCM**', '12-byte nonce (often implicit) + 16-byte tag', 'several GB/s per core with AES-NI or ARM crypto extensions; slow and cache-leaky without them', 'at most 2³² random-nonce messages per key; never repeat a nonce'],
        ['**ChaCha20-Poly1305**', '12-byte nonce + 16-byte tag', 'about as fast as hardware AES on a recent CPU, and much faster than software AES on a CPU without AES instructions', 'constant-time by design; the right choice for phones, routers and IoT'],
        ['**AES-CBC + HMAC-SHA256**', '16-byte IV + up to 16 bytes padding + 32-byte MAC', 'two passes over the data', 'legacy; do the MAC *over the ciphertext*, and check it first'],
        ['**AES-CTR** (alone)', 'the nonce only', 'fast, parallel', 'no integrity: do not use without a MAC'],
        ['**AES-XTS**', '0 (length-preserving)', 'fast; random access to any sector', 'no integrity: protects a powered-off disk, not against tampering'],
    ], 'Overhead of the common choices'),
    P('''Two things follow. First, hardware support decides the right algorithm: on any Mac, iPhone or modern PC, AES-GCM is essentially free; on a router or sensor without AES instructions, ChaCha20 wins. Second, **small messages feel the per-message overhead**: 28 bytes of nonce and tag on a 20-byte sensor reading more than doubles it, which is why constrained protocols use counters
    as nonces and short or implicit fields. The benchmark in [the foundations chapter](#crypto) measures AES-GCM on your own machine; run it again if you want to compare.'''),

    H2('Encrypting data on your Mac', 'mac'),
    P('''You rarely call AES yourself; you choose a *level* (see [the foundations chapter](#crypto)) and let a tool do it. On macOS:'''),
    UL('**The whole disk: FileVault.** It uses AES in XTS mode, done in hardware (with 256-bit AES keys on Apple silicon), and the Secure Enclave guards the keys. `fdesetup status` tells you if it is on (it is the first thing to check on a laptop).',
       '**A folder or container: an encrypted disk image.** `hdiutil create` makes a `.dmg` that is encrypted with AES-256 and that mounts like a disk when you give the passphrase.',
       '**A single file: `age`.** One command, authenticated encryption underneath, no options to get wrong.',
       '**What not to use:** `openssl enc` (no authentication, weak defaults), home-made scripts, "password-protect" in an app whose crypto you cannot inspect.'),
    TERM('''
    $ fdesetup status
    FileVault is On.
    $ hdiutil create -size 20m -fs APFS -encryption AES-256 -volname Vault vault.dmg
    Enter a new password to secure "vault.dmg":
    Re-enter new password:
    created: /Users/learner/vault.dmg
    $ hdiutil attach vault.dmg
    Enter password to access "vault.dmg":
    /dev/disk5s1        	41504653-0000-11AA-AA11-00306543ECAC	/Volumes/Vault
    $ age -p -o notes.txt.age notes.txt
    Enter passphrase (leave empty to autogenerate a secure one):
    Confirm passphrase:
    '''),

]

blocks += [
    H2('Practice', 'practice'),
    EX('crypto-ex-detect-ecb', 'Spot the ECB ciphertext', 'py',
       '''Four captured messages are 64 bytes each (hex below). Three were encrypted with a good mode; one was encrypted with AES-ECB. Write `has_repeated_block(data, size=16)` that returns `True` if any 16-byte block appears twice, and `find_ecb(hex_list)` that returns the index of the first ciphertext that has one. Print that index.''',
       '''
       CIPHERTEXTS = [
           "c31cd02cd40ea9c2e76f5006423b278967a4c298a1be5420efece425792ae33e8fe4bc9f13babbda6dfaa9593725a4557c799b009d99c815a0efe179c5a8df8e",
           "b5d93f2785c58d1678268abfb11e7b5098b06d12d5f2e461edb42f80908caec8596b88baac76c0ca4d476bf72a81f31b596b88baac76c0ca4d476bf72a81f31b",
           "45d26624b30a5c5cf587e9a6c1314dcdb2befe4fedfb233de287265723a7c69ff0ec22856eadfc148300ed114df02ba99fd6b2d550460cceef27b3830a34f6be",
           "1f676a153d10cc6638b5fae0d04a59ae20f7ce38f057930181f2cde30f1b41e425a322edcdaa6e55c88c5d72e3aaffc85861ea4a1378fa658d57942ac34ac4da",
       ]

       def has_repeated_block(data, size=16):
           blocks = [data[i:i + size] for i in range(0, len(data), size)]
           return len(blocks) != len(set(blocks))

       def find_ecb(hex_list):
           for i, h in enumerate(hex_list):
               if has_repeated_block(bytes.fromhex(h)):
                   return i
           return None

       print(find_ecb(CIPHERTEXTS))
       ''',
       hints=['Cut the bytes into blocks with a slice step of 16, then compare `len(blocks)` with `len(set(blocks))`.', '`bytes.fromhex(h)` turns the hex text into bytes.'],
       why='''You detected the weak mode from ciphertext alone, no key needed. Any time two 16-byte blocks of a ciphertext are equal, ECB is almost certainly in use (random blocks collide with probability about 2⁻¹²⁸). The same one-line test is how security scanners flag ECB in captured data.''',
       starter='''
       CIPHERTEXTS = [
           "c31cd02cd40ea9c2e76f5006423b278967a4c298a1be5420efece425792ae33e8fe4bc9f13babbda6dfaa9593725a4557c799b009d99c815a0efe179c5a8df8e",
           "b5d93f2785c58d1678268abfb11e7b5098b06d12d5f2e461edb42f80908caec8596b88baac76c0ca4d476bf72a81f31b596b88baac76c0ca4d476bf72a81f31b",
           "45d26624b30a5c5cf587e9a6c1314dcdb2befe4fedfb233de287265723a7c69ff0ec22856eadfc148300ed114df02ba99fd6b2d550460cceef27b3830a34f6be",
           "1f676a153d10cc6638b5fae0d04a59ae20f7ce38f057930181f2cde30f1b41e425a322edcdaa6e55c88c5d72e3aaffc85861ea4a1378fa658d57942ac34ac4da",
       ]

       def has_repeated_block(data, size=16):
           return False

       def find_ecb(hex_list):
           return None
       ''',
       check='''
       assert find_ecb(CIPHERTEXTS) == 1, "The second ciphertext repeats a block. Got " + repr(find_ecb(CIPHERTEXTS))
       assert has_repeated_block(b"A" * 16 + b"B" * 16 + b"A" * 16), "A repeated block does not have to be adjacent"
       assert not has_repeated_block(bytes(range(64))), "64 distinct bytes in 16-byte blocks have no repeat"
       assert not has_repeated_block(b"x" * 15), "A message shorter than one block cannot repeat"
       assert has_repeated_block(b"abcd" * 4, 4) and not has_repeated_block(b"abcdefgh", 4), "The block size must be a parameter"
       assert find_ecb([bytes(range(48)).hex(), "ab" * 16 + "cd" * 16]) is None, "Return None when no ciphertext repeats a block"
       assert out.strip() == "1", "Print the index"
       '''),
    EX('crypto-ex-pkcs7', 'PKCS#7 padding, and refusing bad padding', 'py',
       '''CBC needs the message padded to a multiple of the block size. Write `pad(data, block=16)`, which appends *n* bytes of value *n* (a full extra block if the length is already a multiple), and `unpad(data, block=16)`, which removes the padding and raises `ValueError("bad padding")`
       if the last byte is 0 or larger than the block size, or the last *n* bytes are not all equal to *n*.''',
       '''
       def pad(data, block=16):
           n = block - len(data) % block
           return data + bytes([n]) * n

       def unpad(data, block=16):
           if not data or len(data) % block:
               raise ValueError("bad padding")
           n = data[-1]
           if not 1 <= n <= block or data[-n:] != bytes([n]) * n:
               raise ValueError("bad padding")
           return data[:-n]

       print(pad(b"YELLOW SUBMARINE!!"))
       print(unpad(pad(b"x" * 16)) == b"x" * 16)
       ''',
       hints=['`block - len(data) % block` is the number of padding bytes, and it is `block` (not 0) when the data already fills a block.', 'Validate before you slice: the last byte says how many bytes to remove, so check that they are all that value.'],
       why='''Every `unpad` that is slightly too forgiving, or that reports *which* check failed, can become an oracle. Padding is also why the first rule of CBC is to authenticate the ciphertext before you unpad it.''',
       starter='''
       def pad(data, block=16):
           return data

       def unpad(data, block=16):
           return data
       ''',
       check='''
       assert pad(b"YELLOW SUBMARINE!!") == b"YELLOW SUBMARINE!!" + bytes([14]) * 14, "18 bytes need 14 bytes of padding"
       assert pad(b"x" * 16) == b"x" * 16 + bytes([16]) * 16, "A full block of data gets a full block of padding"
       assert pad(b"") == bytes([16]) * 16, "Empty data is padded to one block"
       assert unpad(pad(b"hello")) == b"hello", "unpad must undo pad"
       for bad in (b"x" * 15 + b"\\x00", b"x" * 14 + b"\\x03\\x03", b"x" * 15 + b"\\x11", b"short"):
           try:
               unpad(bad)
           except ValueError:
               continue
           raise AssertionError("unpad must reject " + repr(bad))
       '''),
    EX('crypto-ex-choose-the-mode', 'Choose the mode', 'think',
       '''Choose a cipher or mode for each, and say what could go wrong with the obvious alternative: (a) a 2 TB laptop disk that needs random access to any sector and has no room for per-sector tags; (b) messages sent between two services over a socket; (c) a legacy system that stores records with AES-CBC and no MAC, and cannot be rewritten this quarter;
       (d) a database column holding a 16-byte customer number that you need to look up by value.''',
       '''(a) AES-XTS (what FileVault, BitLocker and LUKS use). It is length-preserving and tweaked by sector number. The catch is that it has no integrity, so it protects a stolen powered-off disk, not against someone modifying it
(b) an AEAD: AES-256-GCM or ChaCha20-Poly1305 (or just use TLS). Alternative CBC or CTR alone would let an attacker modify the traffic undetected
(c) put a MAC over the ciphertext (encrypt-then-MAC), verify it *before* decrypting, and return one uniform error: that closes the padding oracle. Then plan the move to an AEAD
(d) deterministic encryption, because the same input must give the same output, so it will reveal which records are equal: use a purpose-built mode (AES-SIV) or a keyed hash (HMAC) of the value for the lookup column, and keep real encryption for the data; plain ECB or CBC with a fixed IV is not the answer''',
       hints=['For each case ask: does it need random access? integrity? to be searchable? Then ask what the attacker gains if the cipher is deterministic or unauthenticated.'],
       why='''There is no best mode, only the mode that fits the constraint without giving something away. XTS gives up integrity to be length-preserving, deterministic encryption gives up equality privacy to be searchable, and an AEAD gives up nothing but a few bytes. Name what you are giving up.'''),
    CHECK('crypto-ch-encryption-checkpoint', 'Symmetric encryption checkpoint',
          Q('What does AES-GCM decryption do if one bit of the ciphertext changed?', [('Returns plaintext with one wrong character', False), ('Returns plaintext with one wrong block', False), ('Refuses: the tag check fails and no plaintext is returned', True), ('Silently ignores the change', False)],
            'GCM is authenticated encryption. The tag covers every bit, and decryption is all or nothing.'),
          Q('Two messages were encrypted with AES-GCM using the same key and the same nonce. What can an attacker do?', [('Nothing; the key is still secret', False), ('XOR the ciphertexts to get the XOR of the plaintexts, and forge tags', True), ('Only learn the message lengths', False), ('Decrypt any past message with the key', False)],
            'The keystream depends only on key and nonce, so it cancels out. Never reuse a nonce with the same key.'),
          Q('Why is ECB mode never acceptable for real data?', [('It is too slow', False), ('Equal plaintext blocks produce equal ciphertext blocks, so patterns in the data show through', True), ('It needs a 256-bit key', False), ('It cannot encrypt more than one block', False)],
            'ECB encrypts every block independently with the same key. The structure of the plaintext (an image outline, repeated fields) is visible in the ciphertext.'),
          Q('Why was 3DES deprecated even though its effective key strength is about 112 bits?', [('Its key is too long', False), ('Its 64-bit block lets repeats start after about 2^32 blocks, which is 32 GiB, about 34.4 GB, under one key (Sweet32), and it is slow', True), ('It was never standardised', False), ('It has no hardware support', False)],
            'A 64-bit block means a birthday collision after about 2³² blocks, which a long-lived TLS or VPN connection can reach. AES has a 128-bit block.'),
          Q('Which statement about a padding oracle is correct?', [('It affects AES-GCM', False), ('It lets an attacker decrypt CBC ciphertext by observing whether padding is valid, without the key', True), ('It needs the attacker to know the key size', False), ('It is fixed by using a longer key', False)],
            'A padding oracle abuses CBC with PKCS#7 padding when the server reveals whether the padding was valid. Authenticated encryption, or a MAC checked before decryption, removes it.'),
          Q('You must pick for a battery-powered sensor with no AES hardware. Which is the best default?', [('AES-256-ECB', False), ('ChaCha20-Poly1305 or Ascon-AEAD128', True), ('DES', False), ('RC4', False)],
            'A stream-style AEAD that is fast in software and constant-time fits constrained hardware; the others are unsafe or broken.')),
    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now compare DES, 3DES, AES and ChaCha20 and say which to use; describe an AES round and run a verified AES-128 in Python; choose a mode of operation, recognise ECB and a padding oracle, and say why an AEAD is the default; derive keys with HKDF and explain envelope encryption; and encrypt data on a Mac at the right level."),
    P("Next: [Asymmetric Cryptography](#crypto-asymmetric) solves the problem this chapter leaves open: both sides of a symmetric cipher need the same key, so how do two strangers agree on one? Key pairs, RSA, Diffie-Hellman and elliptic curves answer it, and hybrid encryption (an asymmetric exchange that sets up a symmetric key) is the pattern behind most protocols."),
]

terms = [
    ('symmetric encryption', 'encryption where one secret key both encrypts and decrypts'),
    ('block cipher', 'a keyed permutation on fixed-size blocks (AES: 16 bytes), used through a mode of operation'),
    ('stream cipher', 'a cipher that XORs the data with a keystream produced from a key and a nonce'),
    ('Feistel network', 'a block-cipher structure (DES) that splits a block in halves and mixes one half into the other each round'),
    ('AES', 'the Advanced Encryption Standard (Rijndael): 128-bit blocks, 128, 192 or 256-bit keys'),
    ('S-box', 'a substitution table that gives a cipher its non-linearity; in AES, SubBytes applies one to every byte'),
    ('mode of operation', 'how a block cipher is applied to many blocks: ECB, CBC, CTR, GCM, XTS and others'),
    ('ECB', 'electronic codebook: each block encrypted independently; equal blocks give equal ciphertext. Never use it'),
    ('IV', 'initialisation vector: a random or unpredictable starting value for CBC and similar modes'),
    ('padding oracle', 'an attack that decrypts CBC data by observing whether padding was valid'),
    ('AEAD', 'authenticated encryption with associated data, such as AES-GCM: encrypts and detects tampering'),
    ('nonce', 'a number used once; must never repeat with the same key in AES-GCM'),
    ('associated data', 'data that is authenticated but not encrypted, such as a packet header'),
    ('HKDF', 'HMAC-based key derivation function: turns one secret into several independent keys'),
    ('envelope encryption', 'protecting data keys by wrapping them with a master key held in hardware or a KMS'),
    ('Sweet32', 'an attack that exploits the 64-bit blocks of 3DES and Blowfish after about 2^32 blocks, which is 32 GiB, about 34.4 GB, under one key'),
]

CHAPTER = chapter('crypto-symmetric', 'Symmetric Encryption',
                  'DES to AES to ChaCha20, how AES works round by round, why the mode of operation matters (ECB, CBC, CTR, GCM, XTS), authenticated encryption, key derivation and what encryption costs',
                  'crypto-collisions', 150,
                  ['Compare DES, 3DES, AES and ChaCha20 by key size, block size and status, and say which to use',
                   'Describe an AES round (SubBytes, ShiftRows, MixColumns, AddRoundKey) and run a verified AES-128 in Python',
                   'Choose a mode of operation, recognise ECB and a padding oracle, and say why an AEAD is the default',
                   'Derive keys with HKDF, explain envelope encryption, and weigh the per-message overhead of each mode',
                   'Encrypt data on a Mac at the right level (disk, volume, file) with a tool that gets the details right'],
                  blocks, terms, part='sec', file='41.04-symmetric.gm',
                  needs=['crypto', 'crypto-classical', 'crypto-hashing'],
                  summary=[
                      'AES is the standard block cipher; ChaCha20 is the modern stream cipher when AES hardware is missing. DES, 3DES and RC4 are retired.',
                      'An AES round substitutes, shifts, mixes and adds a round key. GF(2⁸) is the byte arithmetic those steps use.',
                      'The mode matters as much as the cipher. ECB leaks structure, CBC needs a MAC, and an AEAD such as AES-GCM is the default because it encrypts and detects tampering.',
                      'Never reuse a nonce with the same key. Reuse cancels the keystream, the same two-time pad as in classical ciphers, and lets an attacker forge tags.',
                      'Make keys with a CSPRNG or a KDF, wrap data keys with a master key, and encrypt files with a tool whose defaults already authenticate.',
                  ])
