from lib import *

# Cryptography part, section "Protocols". TLS in depth. The TLS 1.3 handshake widget, the CertificateVerify question
# and the SNI definition moved here from the old single crypto chapter; the lab server it uses is the one built in the PKI chapter.

blocks = [
    P('''[Digital Certificates and PKI](#crypto-pki) left you with a certificate and a lab server that shows it. **TLS** (Transport Layer Security) is the protocol behind the padlock: it puts an encrypted, authenticated channel between two programs on top of TCP, and it is what almost every other protocol now rides on, from HTTPS and email to databases, APIs and
    QUIC (HTTP/3). It is also the place where every earlier chapter of this part meets: a key exchange (asymmetric), a certificate chain (PKI), signatures, an AEAD cipher (symmetric), HKDF (key derivation), and a hash-based transcript. This chapter walks through a TLS 1.3 handshake message by message, shows how to read a **cipher suite**, explains forward secrecy,
    resumption and 0-RTT, surveys the attacks that taught the protocol its current shape, and then has you inspect and configure real TLS from your Mac.'''),

    H2('What TLS provides, and its history', 'what'),
    P('''TLS gives a connection three properties: **confidentiality** (the data is encrypted with a fresh symmetric key), **integrity** (every record is authenticated, so tampering is detected) and **authentication** (the client verifies the server's certificate, and optionally the server verifies the client's). It does *not* hide who you are talking to (IP addresses are visible, and so is the server name in the ClientHello unless ECH is used), it does not protect the endpoints, and it does not tell you whether a site is *honest*, only that you reached the one that holds the certificate's key.'''),
    TABLE(['Version', 'Year', 'Status', 'Notes'], [
        ['SSL 2.0', '1995', '**prohibited**', 'fundamentally broken; DROWN (2016) attacked servers that still allowed it'],
        ['SSL 3.0', '1996', '**prohibited** (RFC 7568)', 'POODLE (2014): a padding-oracle attack on CBC'],
        ['TLS 1.0', '1999', '**deprecated** (RFC 8996, 2021)', 'BEAST (2011); browsers removed it'],
        ['TLS 1.1', '2006', '**deprecated** (RFC 8996)', 'adds explicit IVs; no AEAD, little use'],
        ['**TLS 1.2**', '2008', 'still widely used; fine when configured well', 'AEAD and ECDHE are possible but not mandatory; long list of weak legacy suites'],
        ['**TLS 1.3**', '2018', '**the current version** (RFC 9846, 2026, which replaced RFC 8446)', 'one round trip; only AEAD ciphers; forward secrecy mandatory; most of the handshake encrypted; the old mistakes removed'],
    ], 'TLS versions'),
    P('''The pattern across the table is that every deprecation comes from a *cryptographic flaw in an option that was left in for compatibility*. TLS 1.3 is mostly a deletion exercise: it **removed** RSA key transport, static Diffie-Hellman, CBC and RC4 and 3DES, SHA-1, compression, **renegotiation** (a second handshake on a connection that is already open, and a source of attacks) and custom DH groups, leaving few ways to choose badly.'''),

    H2('The TLS 1.3 handshake, message by message', 'handshake'),
    P('''After TCP connects, the client and server exchange a handful of messages. Everything after `ServerHello` is encrypted. Step through it and watch what an eavesdropper can see at each point:'''),
    WIDGET('tls13'),
    P('''Behind the messages is a **key schedule**. The two key shares (X25519, for instance) give a shared secret; it is fed through **HKDF** ([the symmetric chapter](#crypto-symmetric)) together with a hash of the whole conversation so far, to produce *separate keys for separate purposes*: handshake traffic keys (each direction), then application traffic keys, plus a resumption secret. Each key is derived from everything that came before, which is
    what makes a tampered handshake fail at the `Finished` messages: both sides compute a MAC over the same transcript, and any difference means someone changed something. The server's `CertificateVerify` is a **signature over that transcript**, proving it holds the private key for the certificate it sent. Compare with the older protocol:'''),
    TABLE(['', 'TLS 1.2', 'TLS 1.3'], [
        ['**Round trips before data**', '2', '**1** (0 with resumption and 0-RTT)'],
        ['**Key exchange**', 'RSA key transport *or* (EC)DHE, the client\'s choice among many', '(EC)DHE only: forward secrecy always; fewer groups (X25519, P-256, …)'],
        ['**Server certificate**', 'sent in clear', 'sent **encrypted**'],
        ['**Ciphers**', 'AEAD, CBC with a MAC, RC4, 3DES: dozens of suites', 'AEAD only: 5 suites (AES-GCM, ChaCha20-Poly1305, AES-CCM)'],
        ['**Signature**', 'the server signs the key-exchange parameters', 'the server signs the **entire transcript**'],
        ['**Renegotiation, compression**', 'present (and the source of attacks)', 'removed'],
    ], 'TLS 1.2 and TLS 1.3'),
    P('''After the handshake, every byte of the application travels in **records**. This is what one record looks like on the wire, and why a packet capture shows only lengths:'''),
    ASCII('''
      ⟪b:HTTP request (plaintext)⟫       GET /account HTTP/1.1 ...
            │   split into fragments of up to 16 KB
            ▼
      ⟪c:AEAD seal⟫  key from the handshake · nonce = IV ⊕ sequence number · authenticated header

            ▼
      ┌──────────────┬──────────────────────────────────────────────────┐
      │ 17 03 03  len│ ⟪y:ciphertext ‖ 16-byte tag⟫                         │
      └──────────────┴──────────────────────────────────────────────────┘
       ⟪d:5-byte header⟫     ⟪d:the real content type is hidden inside; a sniffer sees only a length⟫
       ⟪d:(always type 17)⟫  ⟪d:the sequence number is not sent: both ends count records⟫
    '''),

    H2('Cipher suites: reading the alphabet soup', 'suites'),
    P('''A **cipher suite** is a name that bundles the algorithms a connection uses. In TLS 1.2 it lists four things in one string; in TLS 1.3 key exchange and authentication are negotiated separately (as *groups* and *signature algorithms*), so the suite shrinks to the cipher and a hash:'''),
    ANAT('TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384 (TLS 1.2), piece by piece', [
        ('TLS_', 'the protocol family'),
        ('ECDHE', '**key exchange**: ephemeral elliptic-curve Diffie-Hellman. The "E" at the end means a fresh key per session, which is **forward secrecy**'),
        ('_ECDSA', '**authentication**: the server proves itself with an ECDSA signature, so its certificate holds an elliptic-curve key (RSA here would mean an RSA certificate)'),
        ('_WITH_AES_256_GCM', '**bulk encryption**: AES with a 256-bit key in Galois/counter mode, an AEAD that also authenticates'),
        ('_SHA384', 'the **hash** for the handshake pseudo-random function and key derivation (in older CBC suites it named the MAC)'),
    ]),
    P('''In TLS 1.3, `TLS_AES_256_GCM_SHA384` says only "AES-256-GCM, with SHA-384 as the HKDF hash". Paste any suite into the decoder, or pick one from the list, and see what each part means, whether it gives forward secrecy and authenticated encryption, and whether it is something to keep or to switch off:'''),
    WIDGET('tlssuite'),
    TABLE(['Look for', 'Avoid'], [
        ['AEAD ciphers: **GCM**, **ChaCha20-Poly1305**, CCM', '**CBC** modes (padding oracles), RC4, 3DES (64-bit blocks, Sweet32), DES, **NULL**, export-grade suites (suites with deliberately small keys, left in for old export rules)'],
        ['ephemeral key exchange: **ECDHE** (best), DHE with a large group', 'static **RSA** key transport (no forward secrecy: a stolen key decrypts recorded traffic), **anonymous** DH'],
        ['**ECDSA** or **RSA** signatures with SHA-256 or better', 'MD5 and SHA-1 signatures; `TLS_*_SHA` CBC suites'],
        ['protocol **TLS 1.3** and **TLS 1.2**', 'SSL 3.0, TLS 1.0 and 1.1'],
    ], 'A short rule for reading a server\'s offer'),

    H2('Forward secrecy, resumption and 0-RTT', 'fs'),
    P('''**Forward secrecy** means that stealing a server's long-term key next year does not decrypt traffic someone recorded today. [Asymmetric Cryptography](#crypto-asymmetric/dh) is the home of that idea: a fresh Diffie-Hellman pair for every session. In TLS 1.3 it is automatic, because the session keys come from an *ephemeral* key exchange, and the long-term key is used only to **sign**, never to decrypt. In TLS 1.2 with static RSA key transport, by contrast, the client encrypted the session secret to the server's certificate key, so one stolen key (Heartbleed made that a live fear in 2014) unlocked every recorded session. That is why `TLS_RSA_WITH_*` suites are on the "avoid" list. A stolen long-term key does not open recorded TLS 1.3 sessions; a future quantum computer still can, unless the key exchange is a hybrid group.'''),
    P('''**Session resumption** avoids repeating the full handshake: after the first connection the server gives the client a **session ticket**, an encrypted blob holding the resumption secret, which the client can present next time. It saves latency and CPU. In TLS 1.3 a resumed session normally runs a new key exchange, so a stolen **ticket key** does not open that session; only 0-RTT data is protected by the ticket alone. **0-RTT** (early data) lets a returning client send its first request in the very first flight, saving a round trip, but that data can be **replayed** by an attacker, so a server must accept it only for requests that are safe to repeat (a `GET`, never a payment).'''),

    H2('SNI, ECH, HSTS and mutual TLS: identity, names and policy', 'identity'),
    UL('**Certificate validation** is [the PKI chapter](#crypto-pki) in action: the client builds the chain, checks signatures, dates, name and revocation, then confirms the server holds the key through `CertificateVerify`. A client that skips any step (`curl -k`, `verify=False`, a disabled host name check in an app) has thrown away authentication, and with it the whole point of TLS.',
       '**SNI** (Server Name Indication) is the host name the client asks for, sent in the ClientHello so one IP address can serve many sites. [HTTP](#http/tls) already showed it in the first message. It is sent in clear, so a network observer sees *which site* you visit even though the contents are encrypted. **ECH** (Encrypted Client Hello, RFC 9849 since 2026) encrypts it; the large browsers and some CDNs support it.',
       '**ALPN** negotiates the application protocol inside TLS (`h2`, `http/1.1`, `h3`), so HTTP/2 needs no extra round trip. The same HTTP section names it.',
       '**Mutual TLS** adds a client certificate; services in a zero-trust network (one that authenticates every caller, even inside the organisation) use it to authenticate every caller.',
       '**HSTS** (`Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`) tells the browser to use only HTTPS for the site, which stops a downgrade to plain HTTP on the first request after the first visit (the preload list covers the very first visit).',
       '**Pinning**, of a key or CA for your own app\'s backend, defeats a rogue CA, at the price of lock-out if you rotate carelessly; browsers abandoned public pinning for that reason.'),

    H2('How TLS has been attacked', 'attacks'),
    P('''Each of these is worth knowing less for the details than for the root cause, which is always one of the topics of this part: a weak or small key, a reused or predictable value, an unauthenticated mode, or a bug in code that handled secrets.'''),
    TABLE(['Attack', 'Year', 'What it exploited', 'Root cause and fix'], [
        ['**BEAST**', '2011', 'predictable IVs in TLS 1.0 CBC', 'a CBC IV that was not unpredictable; TLS 1.1+ and AEAD'],
        ['**CRIME / BREACH**', '2012–13', 'compression leaks secret lengths into encrypted size', 'compress-then-encrypt with attacker-influenced data; turn off TLS compression to stop CRIME; BREACH uses HTTP compression of the page, which TLS 1.3 does not remove'],
        ['**Lucky13, POODLE**', '2013–14', 'padding oracles on CBC (MAC-then-encrypt)', 'unauthenticated padding; AEAD, and disabling SSL 3.0'],
        ['**Heartbleed**', '2014', 'an OpenSSL bounds-check bug leaked server memory, including private keys', 'an implementation bug, not a protocol flaw: patch, then **rotate keys and certificates**'],
        ['**"goto fail"**', '2014', 'a duplicated line in Apple\'s TLS code skipped the signature check', 'a single bug turned off authentication on iOS and macOS until patched'],
        ['**FREAK, Logjam**', '2015', 'a downgrade to 512-bit "export" RSA or DH, then factoring or precomputation', 'small keys left in for old export rules; remove export suites and use 2048-bit or larger groups'],
        ['**DROWN**', '2016', 'A server that still allowed SSL 2.0, or that shared its key with one that did, let an attacker decrypt recorded TLS sessions; the private key itself was not revealed.', 'legacy protocols left enabled; turn them off everywhere the key is used'],
        ['**Sweet32**', '2016', 'birthday collisions on 64-bit block ciphers (3DES) after 32 GB', 'a small block size; use AES'],
        ['**ROBOT**', '2017', 'Bleichenbacher\'s 1998 padding oracle, still present in RSA key transport', 'static RSA key exchange; use ECDHE (and TLS 1.3 removed RSA transport)'],
        ['**Raccoon**', '2020', 'a timing leak in DH shared-secret handling', 'a side channel; TLS 1.3 and constant-time code'],
    ], 'TLS attacks and what they teach'),

    H2('Lab: look at TLS from your Mac', 'lab'),
    P('''You can see every item above with tools you already have. Start with the lab server you built in [the PKI chapter](#crypto-pki) (`localhost:8443`, signed by your own CA): run it in one tab, then probe it from another. The first command shows what was negotiated; the next forces TLS 1.2 so you can compare; the last asks for a cipher the server's certificate cannot support, and is refused:'''),
    TERM('''
    $ echo | ossl s_client -connect localhost:8443 -servername localhost -CAfile ca.crt -brief
    CONNECTION ESTABLISHED
    Protocol version: TLSv1.3
    Ciphersuite: TLS_AES_256_GCM_SHA384
    Peer certificate: CN=lab.localhost
    Hash used: SHA256
    Signature type: ecdsa_secp256r1_sha256
    Verification: OK
    Negotiated TLS1.3 group: X25519MLKEM768
    $ echo | ossl s_client -connect localhost:8443 -servername localhost -CAfile ca.crt -tls1_2 -brief
    CONNECTION ESTABLISHED
    Protocol version: TLSv1.2
    Ciphersuite: ECDHE-ECDSA-AES256-GCM-SHA384
    Peer certificate: CN=lab.localhost
    Hash used: SHA256
    Signature type: ecdsa_secp256r1_sha256
    Verification: OK
    Supported Elliptic Curve Point Formats: uncompressed:ansiX962_compressed_prime:ansiX962_compressed_char2
    Peer Temp Key: X25519, 253 bits
    $ echo | ossl s_client -connect localhost:8443 -servername localhost -CAfile ca.crt -tls1_2 -cipher AES128-SHA -brief
    ...:error:0A000410:SSL routines:ssl3_read_bytes:ssl/tls alert handshake failure:...:SSL alert number 40
    '''),
    P('''Three things to notice. TLS 1.3 shows an AEAD suite and a key exchange made for this connection alone, here the post-quantum hybrid `X25519MLKEM768`: forward secrecy. TLS 1.2 chose `ECDHE-ECDSA-AES256-GCM-SHA384`, a good suite, with an *ephemeral* `Peer Temp Key`. The last command asked for `AES128-SHA`, a static-RSA suite, and the server refused: the right behaviour. Now let Nmap try the whole range of suites (see [the Nmap chapter](#nmap)), and compare the list to the table above:'''),
    TERM('''
    $ nmap --script ssl-enum-ciphers -p 8443 localhost
    PORT     STATE SERVICE
    8443/tcp open  https-alt
    | ssl-enum-ciphers:
    |   TLSv1.2:
    |     ciphers:
    |       TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384 (ecdh_x25519) - A
    |       TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256 (ecdh_x25519) - A
    |       TLS_ECDHE_ECDSA_WITH_CHACHA20_POLY1305_SHA256 (ecdh_x25519) - A
    |       TLS_ECDHE_ECDSA_WITH_AES_256_CBC_SHA384 (ecdh_x25519) - A
    |       TLS_ECDHE_ECDSA_WITH_AES_128_CBC_SHA256 (ecdh_x25519) - A
    |     compressors:
    |       NULL
    |     cipher preference: server
    |   TLSv1.3:
    |     ciphers:
    |       TLS_AKE_WITH_AES_256_GCM_SHA384 (X25519MLKEM768) - A
    |       TLS_AKE_WITH_CHACHA20_POLY1305_SHA256 (X25519MLKEM768) - A
    |       TLS_AKE_WITH_AES_128_GCM_SHA256 (X25519MLKEM768) - A
    |     cipher preference: server
    |_  least strength: A
    '''),
    P('Nmap gives every line an A, and still two of them belong in the “avoid” column: the suites with `CBC`. The grade rates the key exchange and the cipher, not the mode. Python offers them for old clients. One line in `tls_server.py`, `ctx.set_ciphers("ECDHE+AESGCM:ECDHE+CHACHA20")`, removes them; run the scan again to see it. Point the same command only at servers that you run yourself or may test.'),
    P('''In Wireshark, [the packet-analysis chapter](#wireshark) shows the same handshake on the wire: filter `tls.handshake.type == 1` for ClientHellos and read the offered suites and the SNI, and `tls.handshake.type == 2` for the suite the server chose. [With a key log](#wireshark/tls) (`SSLKEYLOGFILE`) it can decrypt your own browser's session.'''),
    FILE('nginx TLS settings (a "Mozilla intermediate" style baseline)', '''
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305;
    ssl_prefer_server_ciphers off;                 # modern clients choose well; let them
    ssl_session_timeout 1d;
    ssl_session_cache shared:SSL:10m;
    ssl_session_tickets off;                       # or rotate ticket keys often, to keep forward secrecy
    ssl_stapling on;                               # server fetches and staples the OCSP response (where the CA offers one)
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains" always;
    '''),
    P('''Use Mozilla's **Server Side TLS** profiles as the baseline rather than inventing a list: *Modern* (TLS 1.3 only) when every client you care about supports it, *Intermediate* (TLS 1.2 and 1.3, as above) otherwise. Re-test after every change with `nmap --script ssl-enum-ciphers`, `testssl.sh` or an online grader, and set a calendar reminder or an alert on certificate expiry, because the most common TLS outage is not an attack but an expired certificate.'''),

    H2('Other ways data is protected in transit', 'beyond'),
    TABLE(['Protocol', 'Layer', 'Authenticates with', 'Typical use'], [
        ['**TLS / DTLS / QUIC**', 'transport, over TCP, UDP', 'X.509 certificates (and optionally a client certificate)', 'HTTPS, mail, APIs, VoIP and games (DTLS), HTTP/3'],
        ['**SSH**', 'application', 'host keys (TOFU) and user keys or passwords', 'remote shells, `scp`, tunnelling'],
        ['**IPsec**', 'network (IP)', 'certificates, pre-shared keys or EAP, via IKE', 'site-to-site and remote-access VPNs: the next chapter'],
        ['**WireGuard**', 'network (a UDP tunnel)', 'Curve25519 public keys', 'modern VPNs'],
        ['**WPA2 / WPA3**', 'link (Wi-Fi)', 'a passphrase, SAE (the WPA3 handshake that replaces a shared password proof), or 802.1X (a login at the network port)', 'protects only the wireless hop'],
        ['**MACsec (802.1AE)**', 'link (Ethernet)', 'pre-shared keys or 802.1X', 'encrypting switch-to-switch and server links'],
        ['**S/MIME, PGP**', 'message', 'certificates, or the web of trust', 'encrypted and signed email: protects the message after delivery, which TLS does not'],
    ], 'The protocols that protect data in transit'),

    ]

blocks += [
    H2('Practice', 'practice'),
    EX('tls-ex-parse-suite', 'Decode a cipher suite', 'py',
       '''Write `parse_suite(name)` that takes a name such as `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256` (TLS 1.2 style) or `TLS_AES_256_GCM_SHA384` (TLS 1.3 style) and returns a dict with `kex`, `auth`, `cipher`, `mode`, `hash`, `forward_secrecy` and `aead`. For TLS 1.3 names, `kex` and `auth` are `None` and `forward_secrecy` is `True`. Forward secrecy is true for `DHE` and `ECDHE`; `aead` is true for modes `GCM`, `CCM`, `CCM_8` and `POLY1305`. Print the result for `TLS_RSA_WITH_AES_256_CBC_SHA`.''',
       '''
       def parse_suite(name):
           rest = name[4:] if name.startswith("TLS_") else name
           if "_WITH_" in rest:
               left, right = rest.split("_WITH_")
               toks = left.split("_")
               kex = toks[0]
               auth = toks[1] if len(toks) > 1 else toks[0]
               tls13 = False
           else:
               right, kex, auth, tls13 = rest, None, None, True
           parts = right.split("_")
           digest, mid = parts[-1], parts[:-1]
           mode = None
           for m in ("CCM_8", "GCM", "CBC", "CCM", "POLY1305"):
               width = len(m.split("_"))
               if "_".join(mid[-width:]) == m:
                   mode, mid = m, mid[:-width]
                   break
           return {"kex": kex, "auth": auth, "cipher": "_".join(mid), "mode": mode, "hash": digest,
                   "forward_secrecy": tls13 or kex in ("DHE", "ECDHE"),
                   "aead": mode in ("GCM", "CCM", "CCM_8", "POLY1305")}

       print(parse_suite("TLS_RSA_WITH_AES_256_CBC_SHA"))
       ''',
       hints=['Split on `_WITH_` first. Everything before it is the key exchange and authentication; everything after is cipher, mode and hash. A name with no `_WITH_` is a TLS 1.3 suite.', 'The hash is the last `_`-separated token; the mode is a known word just before it (`GCM`, `CBC`, `CCM`, `CCM_8`, `POLY1305`).'],
       why='''Parsing the name is exactly what scanners (`nmap --script ssl-enum-ciphers`, SSL Labs) do before they grade a server. The two properties the question really asks are the ones in the dict: `forward_secrecy` (is a recorded session safe if the key leaks later?) and `aead` (does the cipher detect tampering?). A suite with `kex = RSA` fails the first, and one with `mode = CBC` fails the second.''',
       starter='''
       def parse_suite(name):
           return {}
       ''',
       check='''
       r = parse_suite("TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256")
       assert r == {"kex": "ECDHE", "auth": "RSA", "cipher": "AES_128", "mode": "GCM", "hash": "SHA256", "forward_secrecy": True, "aead": True}, "TLS 1.2 GCM suite wrong: " + repr(r)
       r = parse_suite("TLS_RSA_WITH_AES_256_CBC_SHA")
       assert (r["kex"], r["auth"], r["mode"], r["hash"], r["forward_secrecy"], r["aead"]) == ("RSA", "RSA", "CBC", "SHA", False, False), "Static RSA with CBC: no forward secrecy, not AEAD. Got " + repr(r)
       r = parse_suite("TLS_AES_256_GCM_SHA384")
       assert (r["kex"], r["auth"], r["cipher"], r["mode"], r["hash"], r["forward_secrecy"], r["aead"]) == (None, None, "AES_256", "GCM", "SHA384", True, True), "TLS 1.3 suite wrong: " + repr(r)
       r = parse_suite("TLS_ECDHE_ECDSA_WITH_CHACHA20_POLY1305_SHA256")
       assert (r["auth"], r["cipher"], r["mode"], r["aead"]) == ("ECDSA", "CHACHA20", "POLY1305", True), "ChaCha20-Poly1305 wrong: " + repr(r)
       r = parse_suite("TLS_DHE_RSA_WITH_3DES_EDE_CBC_SHA")
       assert (r["cipher"], r["forward_secrecy"], r["aead"]) == ("3DES_EDE", True, False), "3DES suite wrong: " + repr(r)
       assert "'kex': 'RSA'" in out, "Print the parsed dict"
       '''),

    EX('tls-ex-grade-suites', 'Pick the strongest suite', 'py',
       '''You are tightening a TLS 1.2 server's list. Write `best_suite(names)` that returns one cipher suite string from `names`, chosen the way the **Look for / Avoid** table in this chapter would: keep the strong combinations, drop the weak ones, and on a tie return the lexicographically first name. Test on these four suites and print the winner:

- `TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384`
- `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256`
- `TLS_RSA_WITH_AES_256_CBC_SHA`
- `TLS_DHE_RSA_WITH_3DES_EDE_CBC_SHA`''',
       '''
       def rank(name):
           fs = "ECDHE" in name or "DHE_RSA" in name or "DHE_ECDSA" in name
           aead = "GCM" in name or "POLY1305" in name or "CCM" in name
           weak = "RC4" in name or "3DES" in name or "_CBC_" in name
           return (-int(fs), -int(aead), int(weak), name)

       def best_suite(names):
           return min(names, key=rank)

       options = (
           "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384",
           "TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256",
           "TLS_RSA_WITH_AES_256_CBC_SHA",
           "TLS_DHE_RSA_WITH_3DES_EDE_CBC_SHA",
       )
       print(best_suite(options))
       ''',
       hints=['Use the **Avoid** column to rule names out before you rank what remains.', 'If two names are equally good on those rules, compare the strings.'],
       why='''This is the decision scanners automate: drop RSA key transport and CBC, keep ECDHE with GCM or ChaCha20-Poly1305, and only then worry about symmetric key length.''',
       starter='''
       def best_suite(names):
           return names[0]
       ''',
       check='''
       options = (
           "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384",
           "TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256",
           "TLS_RSA_WITH_AES_256_CBC_SHA",
           "TLS_DHE_RSA_WITH_3DES_EDE_CBC_SHA",
       )
       assert best_suite(options) == "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384"
       assert best_suite(("TLS_RSA_WITH_AES_256_CBC_SHA", "TLS_DHE_RSA_WITH_AES_128_CBC_SHA")) == "TLS_DHE_RSA_WITH_AES_128_CBC_SHA"
       assert best_suite(("TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256", "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384")) == "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384"
       assert best_suite(("TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384", "TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256")) == "TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256"
       assert best_suite((
           "TLS_RSA_WITH_AES_256_CBC_SHA",
           "TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384",
           "TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256",
       )) == "TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256"
       assert out.strip() == "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384", repr(out)
       '''),

    EX('tls-ex-observer', 'What the path can still see', 'py',
       '''A capture of one TLS 1.3 visit holds `client`, `server`, `sni`, `lengths` and `gaps`. The key `body` is present and empty, because the page text was encrypted. ECH was not used. Write `observer_notes(capture)` that returns a **sorted** tuple naming what that capture still reveals. Use `client_ip`, `server_ip`, `sni`, `record_lengths`, `packet_timing` and `http_body`. Leave out a name whose value is missing. Print the length of the tuple and its first name.''',
       '''
       def observer_notes(capture):
           names = []
           if capture.get("client"):
               names.append("client_ip")
           if capture.get("server"):
               names.append("server_ip")
           if capture.get("sni"):
               names.append("sni")
           if capture.get("lengths"):
               names.append("record_lengths")
           if capture.get("gaps"):
               names.append("packet_timing")
           if capture.get("body"):
               names.append("http_body")
           return tuple(sorted(names))

       capture = {"client": "203.0.113.8", "server": "198.51.100.4", "sni": "shop.example", "lengths": [120, 840], "gaps": [4, 7], "body": None}
       notes = observer_notes(capture)
       print(len(notes), notes[0])
       ''',
       hints=['Walk the capture and keep only what is written there in the clear.', 'A missing body means the observer does not have the page contents. Do not invent a field the capture does not show.'],
       why='''Threat modelling for TLS must separate confidentiality of content from the destination and the shape of the traffic.''',
       starter='''
       def observer_notes(capture):
           return ("http_body",)
       ''',
       check='''
       capture = {"client": "203.0.113.8", "server": "198.51.100.4", "sni": "shop.example", "lengths": [120, 840], "gaps": [4, 7], "body": None}
       notes = observer_notes(capture)
       assert notes == ("client_ip", "packet_timing", "record_lengths", "server_ip", "sni")
       assert observer_notes({"client": "203.0.113.8", "body": None}) == ("client_ip",)
       assert "http_body" not in notes
       '''),

    EX('tls-ex-read-the-error', 'Diagnose the handshake', 'think',
       '''For each failure say what is wrong and the safe fix: (a) `curl: (60) SSL certificate problem: unable to get local issuer certificate`, against a server that works in your browser; (b) `curl: (35) ... alert protocol version` when a very old appliance is called with a modern client; (c) `curl: (60) SSL: no alternative certificate subject name matches target host name 'api.example.com'` and the certificate lists `*.example.com` and `example.com` only for a request to `api.v2.example.com`; (d) a security scan reports your server accepts `TLS_RSA_WITH_AES_128_CBC_SHA`.''',
       '''(a) the server did not send the intermediate certificate (the browser fetches it through AIA, curl does not), or curl does not trust a private CA. Fix the server's chain (send leaf + intermediates) or give curl the CA with --cacert. Never use -k
(b) the appliance speaks only TLS 1.0 or 1.1 and the client refuses them. The real fix is to update or replace the appliance. If you must, isolate it, and never lower the client's minimum for the internet
(c) a wildcard covers exactly one label, so *.example.com does not cover api.v2.example.com. Issue a certificate that lists the real name (or *.v2.example.com)
(d) static RSA key exchange (no forward secrecy) with CBC (no AEAD). Remove it, and keep only ECDHE with GCM or ChaCha20-Poly1305, as in the nginx baseline above''',
       hints=['Read the error as a sentence: which step of validation (chain, version, name, suite) failed?'],
       why='''Each message corresponds to one step of the validation or negotiation described in this and the PKI chapters. Learning the four or five common error texts and their causes is most of TLS troubleshooting, and the fix is almost never "turn the check off".'''),

    CHECK('tls-ch-tls-checkpoint', 'TLS checkpoint',
          Q('In TLS 1.3, what lets a client know the server really holds the private key for its certificate?', [('The certificate is sent', False), ('The CertificateVerify signature over the handshake transcript', True), ('The ServerHello', False), ('The SNI extension', False)],
            'Anyone can send a copy of a public certificate. Only the key holder can sign this handshake\'s transcript.'),
          Q('What does forward secrecy protect against?', [('A weak password', False), ('Recorded traffic being decrypted later if the server\'s long-term key is stolen', True), ('Packet loss', False), ('Phishing', False)],
            'With ephemeral (EC)DH the session keys are derived from keys that are deleted afterwards, so the certificate key is used only to sign.'),
          Q('Which cipher suite is the best of these for a TLS 1.2 server?', [('TLS_RSA_WITH_AES_256_CBC_SHA', False), ('TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384', True), ('TLS_DHE_RSA_WITH_3DES_EDE_CBC_SHA', False), ('TLS_RSA_WITH_RC4_128_SHA', False)],
            'ECDHE gives forward secrecy and GCM is an AEAD. The others use static RSA, CBC, 3DES or RC4.'),
          Q('Why can 0-RTT early data be dangerous?', [('It is not encrypted', False), ('It can be replayed by an attacker, so the server must accept it only for requests that are safe to repeat', True), ('It uses a weak cipher', False), ('It skips certificates', False)],
            'The early data is sent before the handshake proves freshness, so a recorded copy can be sent again.'),
          Q('What can a network observer still see in a TLS 1.3 connection?', [('The page contents', False), ('The IP addresses, the server name in the ClientHello (unless ECH), and the sizes and timing of records', True), ('The certificate\'s private key', False), ('Nothing at all', False)],
            'TLS hides the content and the certificate, not the destination or the traffic shape.'),
          Q('Heartbleed (2014) was a bug in OpenSSL, not in TLS itself. What was the right response for an affected server?', [('Patch only', False), ('Patch, then revoke and replace certificates and rotate keys, because private keys may have leaked from memory', True), ('Turn off TLS', False), ('Lower the key length', False)],
            'A memory-disclosure bug can expose the private key, so patching alone does not undo what attackers may already have read.')),

    H2("See it for real: a live TLS session", "real"),
    P("Look at the version, the cipher and the handshake of a real connection."),
    H3("Version and cipher"),
    SH("openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | grep -E \"Protocol|Cipher\""),
    SH("curl -sv --tlsv1.3 https://example.com -o /dev/null 2>&1 | grep -E \"SSL|TLS\""),
    P("The server picked one protocol version and one cipher suite from your client's offer. Try `--tls-max 1.2` with `curl` to force the older handshake and compare the lines."),
    H3("Seeing inside your own traffic"),
    P("With a key log (`SSLKEYLOGFILE`), Wireshark can decrypt a capture of your own traffic. [Case 5 in Wireshark](#wireshark/tls) shows how to make the file and where to set it. Only do this with your own traffic, and delete the key file afterwards: it can decrypt every session it records."),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now say what TLS provides and what it does not; follow a TLS 1.3 handshake and say what an observer can see at each step; decode a cipher suite and tell a good one from a weak one; explain forward secrecy, session tickets, 0-RTT, SNI, ECH, HSTS and mutual TLS; and inspect a server with openssl and Nmap and diagnose the common handshake errors."),
    P("Next: [IPsec in Depth](#ipsec) protects traffic at the IP layer for every application at once instead of one connection at a time: the ESP packet, security associations, the IKEv2 key exchange and a strongSwan tunnel you configure and check. The [VPNs and Tunnels](#vpn) chapter compares IPsec with WireGuard and OpenVPN."),
]

terms = [
    ('TLS', 'Transport Layer Security: the protocol that gives a TCP connection confidentiality, integrity and server authentication'),
    ('cipher suite', 'a named bundle of algorithms for a TLS connection: key exchange, authentication, bulk cipher and hash'),
    ('handshake (TLS)', 'the exchange at the start of a TLS connection that agrees keys and authenticates the server'),
    ('session ticket', 'an encrypted blob a TLS server gives a client so it can resume a session without a full handshake'),
    ('SNI', 'Server Name Indication: the host name a TLS client asks for, so that the server can pick its certificate; it is sent in clear in the ClientHello, where observers can read it'),
    ('Encrypted Client Hello (ECH)', 'a TLS feature that encrypts the server name (SNI) and other ClientHello fields; a site advertises it in an HTTPS DNS record'),
    ('ALPN', 'Application-Layer Protocol Negotiation: choosing h2, http/1.1 or h3 inside the TLS handshake'),
    ('HSTS', 'HTTP Strict Transport Security: a header telling browsers to use only HTTPS for a site'),
    ('certificate pinning', 'accepting only specific certificates or keys for a service, to defeat a rogue CA'),
    ('downgrade attack', 'forcing a connection to use an older, weaker protocol version or cipher'),
    ('Heartbleed', 'a 2014 OpenSSL bug that leaked server memory, including private keys'),
]

CHAPTER = chapter('tls', 'TLS: Encryption in Transit',
                  'The TLS 1.3 handshake message by message, how to read a cipher suite, forward secrecy, resumption and 0-RTT, the attacks that shaped the protocol, and how to inspect and configure TLS from your Mac',
                  'crypto-pki', 90,
                  ['Describe what TLS provides and what it does not, and trace the versions from SSL 2.0 to TLS 1.3',
                   'Follow a TLS 1.3 handshake step by step, and say what an observer can see at each step',
                   'Decode a cipher suite, and tell a good one (ECDHE, AEAD) from a weak one',
                   'Explain forward secrecy, session tickets and 0-RTT, and how SNI, ECH, HSTS and mutual TLS fit in',
                   'Inspect a server with openssl and Nmap, configure a sound baseline, and diagnose the common handshake errors'],
                  blocks, terms, part='sec', file='42.02-tls.gm',
                  needs=['crypto-pki', 'crypto-symmetric', 'crypto-asymmetric'],
                  summary=[
                      'TLS gives a connection confidentiality, integrity and authentication of the certificate. It does not hide who you are talking to: IP addresses stay visible, and so does the server name unless ECH is used.',
                      'TLS 1.3 takes one round trip, encrypts most of the handshake, and uses only AEAD ciphers. Renegotiation, a second handshake on an open connection, is gone.',
                      'Forward secrecy comes from a fresh Diffie-Hellman pair for every session. A stolen long-term key does not open recorded TLS 1.3 sessions.',
                      'A TLS 1.3 cipher suite names the cipher and the hash. ECDHE and AEAD are the ones to keep; export-grade suites had deliberately small keys.',
                      'SNI, ECH, HSTS and mutual TLS decide which name is asked for, whether that name is hidden, and whether the client also shows a certificate.',
                  ])
