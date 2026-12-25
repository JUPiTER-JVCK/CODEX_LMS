from lib import *

# Security part, section "Network Security", chapter 3 of 3. IPsec in depth. The VPNs and Tunnels chapter (Networking part) introduces IPsec
# next to WireGuard and OpenVPN; this chapter is the detailed reference: packet formats, SAs, IKEv2, replay protection, algorithm choice, and the configurations of strongSwan and Cisco.

blocks = [
    P('''[TLS](#tls) protected one connection at a time. **IPsec** protects traffic at the IP layer itself, so every application above it is covered without knowing it. A web server, a database client and a backup job all send ordinary packets; IPsec wraps them. That is why it became the common language of site-to-site links between routers and firewalls from every vendor, and of the built-in VPN clients in macOS, iOS, Windows and Android.
    It is also a *suite* of cooperating pieces rather than one protocol, which is why it has a reputation for being hard. This chapter takes the pieces one at a time: where IPsec sits, **transport and tunnel mode**, the **ESP** packet and its overhead, **security associations** and the databases behind them, the **IKEv2** exchange that sets up keys, anti-replay, authentication choices, NAT traversal and MTU, a working **strongSwan** configuration, an older one from a Cisco router, troubleshooting, and the algorithm choices that matter. [The VPNs and Tunnels chapter](#vpn) already compared IPsec with WireGuard and OpenVPN; this chapter is the long version of the packets, the databases and the key exchange.'''),

    H2('Where IPsec sits and what it is made of', 'where'),
    P('''IPsec provides, for each IP packet: **confidentiality** (encryption), **integrity** and **data-origin authentication** (a MAC or AEAD tag), and **anti-replay** protection (sequence numbers). It does this with two protocols for the *data* and one for the *keys*:'''),
    TABLE(['Piece', 'Job', 'Protocol and port', 'Notes'], [
        ['**ESP** (Encapsulating Security Payload)', 'encrypts and authenticates the packet', 'IP protocol **50**', 'what almost every deployment uses'],
        ['**AH** (Authentication Header)', 'authenticates only, including parts of the outer IP header; no encryption', 'IP protocol **51**', 'rarely used: ESP with null encryption does the same; AH breaks through NAT'],
        ['**IKE** (Internet Key Exchange, v2)', 'authenticates the peers, agrees on algorithms, and derives and renews the keys', 'UDP **500** (and UDP **4500** when a NAT is detected)', 'IKEv1 is obsolete; use IKEv2 (RFC 7296)'],
    ], 'The IPsec suite'),
    P('''Two databases tie them together on each end. The **security policy database (SPD)** says *which traffic to protect*: for each packet, **protect**, **bypass** or **discard**. The **security association database (SAD)** holds the live **security associations**: the keys and algorithms for each protected stream. The flow for an outgoing packet is a lookup in each:'''),
    ASCII('''
      app sends a packet
           │
      ⟪b:SPD⟫  does a policy match? ── no ─▶ ⟪d:send it normally (bypass)⟫
           │ yes: PROTECT
      ⟪b:SAD⟫  is there a security association for it? ── no ─▶ ⟪y:IKE negotiates one first⟫
           │ yes
      ⟪g:ESP encapsulate⟫: encrypt and authenticate with the SA's keys, add SPI and sequence number
           │
      packet leaves ⟪d:(protocol 50, or inside UDP 4500 behind a NAT)⟫
    '''),

    H2('Transport mode and tunnel mode', 'modes'),
    P('''IPsec can wrap a packet in two ways. In **transport mode** the original IP header stays and only the payload (the TCP or UDP segment) is protected: it protects traffic *between the two hosts that are the endpoints*, host to host. In **tunnel mode** the **whole original IP packet** is protected and a **new outer IP header** is added: it protects traffic between two **gateways** that carry other machines' packets, which is the site-to-site VPN.'''),
    ASCII('''
      original packet            ⟪w:[ IP header ][ TCP / UDP + data ]⟫

      ⟪b:transport mode⟫  (host to host)
                                 [ IP header ][ ESP hdr ][ ⟪g:TCP / UDP + data + ESP trailer⟫ ][ ESP ICV ]
                                                          └──── encrypted ────┘
                                              └────────── authenticated ─────────┘

      ⟪b:tunnel mode⟫  (gateway to gateway)
                [ ⟪y:new IP header⟫ ][ ESP hdr ][ ⟪g:original IP header + TCP / UDP + data + ESP trailer⟫ ][ ESP ICV ]
                                               └──────────── encrypted ────────────┘
                                   └──────────────── authenticated ────────────────┘
    '''),
    UL('**Tunnel mode** hides the real source and destination addresses (they are inside), which is what lets a gateway carry a private network (10.1.0.0/24 ⇄ 10.2.0.0/24) over the internet, and it is the default for site-to-site and remote-access VPNs.',
       '**Transport mode** adds less overhead and is used between two servers that both run IPsec, or paired with another tunnel (L2TP/IPsec used it). Many "VPN" setups on a router are really **route-based**: an IPsec tunnel carries a virtual tunnel interface (VTI), and ordinary routing decides what goes in.'),

    H2('ESP, byte by byte', 'esp'),
    P('''An ESP packet is a short header, the protected payload, a trailer and an integrity tag. The SPI and sequence number are in the clear, and the IV is sent in the clear as well; the payload and trailer are encrypted. The first two fields let the receiver find the right keys and check the packet is new:'''),
    TABLE(['Field', 'Size', 'Purpose'], [
        ['**SPI** (security parameters index)', '4 bytes', 'a number the receiver chose that names the SA: which keys and algorithms to use. Together with the destination address and protocol it identifies the SA'],
        ['**Sequence number**', '4 bytes (or 8 with ESN)', 'a counter that increases for every packet, for anti-replay; the receiver tracks a sliding window'],
        ['**IV / nonce**', '8 bytes (AES-GCM and ChaCha20-Poly1305); 16 bytes (AES-CBC)', 'the explicit per-packet initialisation value'],
        ['**Payload data**', 'the original packet (tunnel) or segment (transport)', 'encrypted'],
        ['**Padding**', '0 to 255 bytes', 'brings the payload to the cipher\'s alignment (4 bytes for GCM, 16 for CBC) and can hide the real length'],
        ['**Pad length, next header**', '1 + 1 bytes', 'how much padding to remove, and what protocol is inside (IP-in-IP for tunnel, TCP for transport)'],
        ['**ICV** (integrity check value)', '16 bytes for AES-GCM and ChaCha20-Poly1305; 12 for HMAC-SHA1-96; 16 for HMAC-SHA-256-128', 'the authentication tag over the header, payload and trailer'],
    ], 'The fields of an ESP packet'),
    P('''All of that adds bytes to every packet, which matters for the **MTU**: a 1500-byte Ethernet frame cannot carry a 1500-byte inner packet *and* the encapsulation. Tunnel-mode ESP with AES-GCM over IPv4 costs 20 (new IP header) + 8 (ESP header) + 8 (IV) + padding + 2 (trailer) + 16 (ICV), about **54 to 57 bytes**; behind a NAT, another 8 for the UDP header. The function below does the sums, including the padding rule; try
    different ciphers and payload sizes in the lab, and see where a packet no longer fits:'''),
    WIDGET('espbox'),
    RUN('''
    # cipher: (explicit IV bytes, alignment, ICV bytes)
    CIPHERS = {
        "aes-gcm-128":          (8, 4, 16),
        "chacha20-poly1305":    (8, 4, 16),
        "aes-cbc + hmac-sha256": (16, 16, 16),
        "aes-cbc + hmac-sha1":   (16, 16, 12),
    }

    def esp_size(payload, cipher, tunnel=True, nat_t=False):
        iv, align, icv = CIPHERS[cipher]
        pad = (-(payload + 2)) % align                    # payload + padding + the 2 trailer bytes must fill whole blocks
        esp = 8 + iv + payload + pad + 2 + icv            # SPI+sequence, IV, data, padding, pad-length+next-header, ICV
        total = esp + (20 if tunnel else 0) + (8 if nat_t else 0)
        return pad, total

    print(f"{'cipher':24} {'inner':>5}  {'pad':>3}  {'on the wire':>11}  overhead")
    for cipher in CIPHERS:
        pad, total = esp_size(1400, cipher)
        print(f"{cipher:24} {1400:>5}  {pad:>3}  {total:>11}  {total - 1400}")
    print()
    print("transport mode, AES-GCM, 1400 bytes:", esp_size(1400, "aes-gcm-128", tunnel=False)[1])
    print("tunnel mode behind a NAT (UDP 4500):", esp_size(1400, "aes-gcm-128", nat_t=True)[1])
    print("a tiny 1-byte packet with CBC:      ", esp_size(1, "aes-cbc + hmac-sha1")[1], "bytes: padding and headers dominate small packets")
    '''),
    P('''A note on **AH**. It was designed to authenticate the whole packet, including the immutable fields of the outer IP header, but that same property makes it fail whenever a NAT rewrites an address, and ESP with an AEAD gives encryption *and* integrity of everything inside. In practice, "IPsec" means ESP.'''),

    H2('Security associations: one-way agreements', 'sa'),
    P('''A **security association (SA)** is a one-way agreement: *"packets from here to there, identified by this SPI, use this cipher and this key, until this lifetime runs out, and carry sequence numbers from this counter."* Because it is one-way, a working tunnel needs **two** SAs, one per direction, each with its own SPI and its own keys. They come in two layers:'''),
    TABLE(['SA', 'Created by', 'Protects', 'Lifetime'], [
        ['**IKE SA** (the "control" channel; IKEv1 "phase 1")', 'the IKE_SA_INIT and IKE_AUTH exchanges', 'IKE\'s own messages (rekeying, deleting, liveness checks)', 'hours (often 4 to 24)'],
        ['**Child SA** (the "data" channel; IKEv1 "phase 2" / IPsec SA)', 'IKE_AUTH for the first, CREATE_CHILD_SA for more', 'the actual ESP traffic for a pair of **traffic selectors**', 'minutes to an hour, or a volume of bytes'],
    ], 'Two kinds of SA'),
    P('''**Traffic selectors** (the "crypto ACL" in Cisco IKEv1 configurations) say which addresses, protocols and ports a Child SA carries: `10.1.0.0/24 ⇄ 10.2.0.0/24`. If the two ends disagree about them, the tunnel comes up and carries nothing, or fails with `TS_UNACCEPTABLE`. On a Linux gateway the kernel holds both databases, and you can read them. (The keys appear in this output: treat it as a secret.)'''),
    TERM('''
    $ sudo ip xfrm state
    src 192.0.2.1 dst 198.51.100.1
        proto esp spi 0x0b3e9d52 reqid 1 mode tunnel
        replay-window 32 flag af-unspec
        aead rfc4106(gcm(aes)) 0x7a1f…(truncated) 128
        anti-replay context: seq 0x0, oseq 0x2a1, bitmap 0x00000000
    src 198.51.100.1 dst 192.0.2.1
        proto esp spi 0xc4f7a8e1 reqid 1 mode tunnel
        replay-window 32 flag af-unspec
        aead rfc4106(gcm(aes)) 0x41c8…(truncated) 128
        anti-replay context: seq 0x2a0, oseq 0x0, bitmap 0xffffffff
    $ sudo ip xfrm policy
    src 10.1.0.0/24 dst 10.2.0.0/24
        dir out priority 375423 ptype main
        tmpl src 192.0.2.1 dst 198.51.100.1
            proto esp spi 0x00000000 reqid 1 mode tunnel
    src 10.2.0.0/24 dst 10.1.0.0/24
        dir in priority 375423 ptype main
        tmpl src 198.51.100.1 dst 192.0.2.1
            proto esp spi 0x00000000 reqid 1 mode tunnel
    '''),
    UL('The two **`state`** entries are the two SAs (one per direction), each with its own **SPI**; `oseq 0x2a1` is the outgoing packet counter, `seq 0x2a0` the highest sequence seen in.',
       'The **`policy`** entries are the SPD: traffic from `10.1.0.0/24` to `10.2.0.0/24` must go out through an ESP tunnel to `198.51.100.1`; the `dir in` rule demands that traffic coming back be protected too.',
       'The `aead rfc4106(gcm(aes))` line is AES-GCM with a 128-bit tag; `128` is the ICV length in bits.'),

    H2('IKEv2: how the keys get there', 'ike'),
    P('''IPsec does not use a fixed key. **IKEv2** (RFC 7296) negotiates algorithms, authenticates both peers, runs a **Diffie-Hellman** exchange and derives the keys for the IKE SA and the first Child SA, in four messages (two *request/response* pairs). Compare IKEv1, which needed nine messages in main mode and quick mode.'''),
    ASCII('''
      initiator                                                                 responder

      ⟪b:IKE_SA_INIT⟫      ──▶  HDR, SAi1 (proposals), KEi (DH public value), Ni (nonce)
                       ◀──  HDR, SAr1 (the chosen proposal), KEr, Nr, [CERTREQ]
                            ⟪d:both sides now run Diffie-Hellman and derive keys. Everything after this is ENCRYPTED.⟫

      ⟪g:IKE_AUTH⟫         ──▶  IDi, [CERT], AUTH, SAi2, TSi, TSr    ⟪d:prove who I am; propose the Child SA and traffic selectors⟫
                       ◀──  IDr, [CERT], AUTH, SAr2, TSi, TSr    ⟪d:prove who I am; accept; the tunnel is up⟫

      ⟪y:CREATE_CHILD_SA⟫  ──▶  …   ⟪d:later: a rekey, or another Child SA, optionally with a fresh DH (PFS)⟫
      ⟪y:INFORMATIONAL⟫    ──▶  …   ⟪d:liveness checks (DPD), deleting an SA, error notifications⟫
    '''),
    P('''The same exchange step by step, with what each message carries and what an observer learns:'''),
    WIDGET('cryptoseq', name='ikev2'),
    UL('**Proposals** are lists of algorithms the initiator will accept, each with an encryption cipher, an integrity algorithm (none for AEAD), a pseudo-random function (PRF) and a Diffie-Hellman group, in order of preference. The responder picks one it also supports, or answers **`NO_PROPOSAL_CHOSEN`**. The lab shows this negotiation.',
       '**Diffie-Hellman groups** are numbered: group 14 (2048-bit MODP: a classic group modulo a prime), 19 (P-256), 20 (P-384), 21 (P-521), **31 (Curve25519)**. Groups 1, 2 and 5 (768, 1024 and 1536 bits) are broken or marginal (Logjam) and must be off. Prefer 19, 20 or 31, or 14 at the least.',
       '**Post-quantum keys** come as an *additional* key exchange (RFC 9370). A first one with a classic group is followed by a second with ML-KEM (transform numbers 35 to 37), and the keys depend on both, so the tunnel falls only if both are broken. In strongSwan 6 that is one more word in the proposal: `aes256gcm16-prfsha384-x25519-ke1_mlkem768`. For traffic that must stay secret for decades, this is worth doing now: a recorded tunnel can wait for a quantum computer.',
       '**PFS** (perfect forward secrecy) for Child SAs means running a *new* DH exchange when the data keys are renewed, so compromising one key does not expose the others.',
       '**Authentication** is by pre-shared key (PSK), digital signature (certificates: RSA, ECDSA), or EAP (a user logs in with a password or certificate, common for remote-access VPNs).',
       '**Cookies** (a stateless challenge) protect the responder from half-open floods, and **NAT detection** payloads in IKE_SA_INIT tell each side whether a NAT sits between them.'),
    P('''From the DH shared secret and the two nonces, both sides derive one long key stream and cut it into separate keys: `SKEYSEED = prf(Ni ‖ Nr, g^ir)`, then `{SK_d | SK_ai | SK_ar | SK_ei | SK_er | SK_pi | SK_pr} = prf+(SKEYSEED, Ni ‖ Nr ‖ SPIi ‖ SPIr)`. `SK_d` seeds the Child SA keys; `SK_a` authenticate and `SK_e` encrypt the IKE messages in each direction; `SK_p` are used in AUTH. This is the same pattern as HKDF in [the symmetric chapter](#crypto-symmetric), with the distinct keys per direction and purpose. Here it is with a toy DH group and HMAC-SHA-256 (a teaching version: real IKE uses the negotiated PRF and a 2048-bit or elliptic-curve group):'''),
    RUN('''
    import hmac, hashlib

    prf = lambda key, data: hmac.new(key, data, hashlib.sha256).digest()

    def prf_plus(key, seed, n):                                      # RFC 7296, section 2.13: T1 = prf(K, S|0x01), T2 = prf(K, T1|S|0x02), ...
        out, t, i = b"", b"", 1
        while len(out) < n:
            t = prf(key, t + seed + bytes([i]))
            out += t
            i += 1
        return out[:n]

    p, g = 2**127 - 1, 3                                              # a toy DH group (real IKE: group 14, or curve 19/20/31)
    a, b = 111111, 222222                                             # the two private values
    shared = pow(pow(g, b, p), a, p).to_bytes(16, "big")             # g^ir: both sides compute the same value

    Ni, Nr = b"initiator-nonce" * 2, b"responder-nonce" * 2
    SPIi, SPIr = bytes([1]) * 8, bytes([2]) * 8
    skeyseed = prf(Ni + Nr, shared)
    stream = prf_plus(skeyseed, Ni + Nr + SPIi + SPIr, 7 * 32)

    names = ["SK_d", "SK_ai", "SK_ar", "SK_ei", "SK_er", "SK_pi", "SK_pr"]
    keys = {n_: stream[i * 32:(i + 1) * 32] for i, n_ in enumerate(names)}
    for name, key in keys.items():
        print(f"{name:6} {key.hex()[:24]}…")
    print("seven keys, all different:", len(set(keys.values())) == 7)
    print("a different nonce gives completely different keys:", prf_plus(prf(Ni + b"x" * 30, shared), Ni + Nr + SPIi + SPIr, 32) != keys["SK_d"])
    '''),
    P('''Try the negotiation yourself. Choose what each side will accept and see which proposal wins, or why none does. The lab also flags algorithms you should not be offering:'''),
    WIDGET('ikeneg'),

    H2('Anti-replay: sequence numbers and the sliding window', 'replay'),
    P('''Encryption and a MAC stop forgery, but not **replay**: an attacker can capture a valid packet and send it again. ESP defends with its sequence number. The sender increments it for every packet; the receiver keeps a **sliding window** of the highest numbers seen (commonly 32 or 64 packets wide, larger on fast links) and **drops** a packet that is *older than the window*, or *already seen* inside it. Packets reordered by the network still arrive within the window. When the 32-bit counter would wrap, a new SA must be negotiated, or **extended sequence numbers (ESN)** make the counter 64 bits wide.'''),

    H2('Authentication choices and their traps', 'auth'),
    TABLE(['Method', 'How it works', 'Strengths', 'Traps'], [
        ['**Pre-shared key (PSK)**', 'both sides know one secret, used inside AUTH', 'simple', 'only as strong as the passphrase; one key per site pair; and in **IKEv1 aggressive mode** the hash of the PSK is sent for anyone to capture and crack offline (tools such as `ike-scan` and `psk-crack` do exactly that). Use a long random key from a CSPRNG, or avoid PSKs'],
        ['**Certificates**', 'each gateway signs AUTH with its private key; the peer validates the certificate chain (PKI chapter)', 'scales to many sites; a stolen key can be revoked; no shared secret', 'needs a CA, validity and revocation handling, and correct identities (SAN) in the certificate'],
        ['**EAP**', 'a remote user authenticates with a password, a token or a client certificate (EAP-TLS) to a RADIUS server (a service that checks a user\'s login), after the server proves itself with a certificate', 'per-user control; works for mobile users', 'the client must validate the server certificate (a client that does not is open to a rogue gateway)'],
    ], 'IKE authentication'),
    P('''Mutual authentication matters for the same reason it did for Diffie-Hellman: an unauthenticated key exchange can be man-in-the-middled. IKE's AUTH payload signs the whole exchange with the peer's credential, which binds the keys to the identity.'''),

    H2('NAT traversal, MTU and keepalives', 'nat'),
    UL('**NAT-T.** ESP has no ports, so a NAT cannot track it. IKE detects a NAT in the first exchange and, if present, moves to **UDP 4500** and wraps ESP in UDP (a 4-byte marker lets IKE and ESP share the port). Remember to open UDP 500 *and* 4500, and ESP (protocol 50) for the non-NAT case, on any firewall in front of a gateway.',
       '**Keepalives.** A NAT drops idle UDP mappings, so peers send tiny keepalive packets (about every 20 seconds). **Dead peer detection (DPD)** uses IKE `INFORMATIONAL` exchanges to notice that the other side vanished and clean up the SA.',
       '**MTU and MSS.** The encapsulation overhead (above) makes full-size packets too big. Set the tunnel interface MTU lower (about 1400 is a safe habit) and **clamp the TCP MSS** so connections never create segments that need fragmenting; [the VPN chapter](#vpn/mtu) has a lab for the arithmetic.'),

    H2('Configuring and checking a tunnel', 'config'),
    P('''Here is a site-to-site IKEv2 tunnel in **strongSwan**, the common open-source IPsec stack on Linux gateways (macOS, iOS and Cisco use different syntax for the same ideas; a Cisco example follows below). It uses certificates, a modern AEAD with an elliptic-curve group, and shows each decision from this chapter as a line of configuration:'''),
    FILE('/etc/swanctl/conf.d/site-b.conf', '''
    connections {
      site-b {
        version = 2                                     # IKEv2 only
        local_addrs  = 192.0.2.1
        remote_addrs = 198.51.100.1
        proposals = aes256gcm16-prfsha384-ecp384        # IKE SA: AES-256-GCM, SHA-384 PRF, DH group 20 (P-384)
        local  { auth = pubkey; certs = gw-a.pem; id = "C=XX, CN=gw-a.example" }
        remote { auth = pubkey; id = "C=XX, CN=gw-b.example" }
        children {
          net {
            local_ts  = 10.1.0.0/24                     # traffic selectors: which traffic is protected
            remote_ts = 10.2.0.0/24
            esp_proposals = aes256gcm16-ecp384          # Child SA: AES-256-GCM with a fresh DH for PFS
            mode = tunnel
            rekey_time = 1h
            start_action = start                        # bring it up at boot
            dpd_action = restart
          }
        }
      }
    }
    '''),
    TERM('''
    $ sudo swanctl --load-all
    loaded connection 'site-b'
    $ sudo swanctl --list-sas
    site-b: #1, ESTABLISHED, IKEv2, 3b5f1c…_i* 8d2e47…_r
      local  'C=XX, CN=gw-a.example' @ 192.0.2.1[500]
      remote 'C=XX, CN=gw-b.example' @ 198.51.100.1[500]
      AES_GCM_16-256/PRF_HMAC_SHA2_384/ECP_384
      established 412s ago, rekeying in 3112s
      net: #1, reqid 1, INSTALLED, TUNNEL, ESP:AES_GCM_16-256/ECP_384
        installed 412s ago, rekeying in 3041s, expires in 3600s
        in  c4f7a8e1,  95880 bytes,   712 packets
        out 0b3e9d52, 184320 bytes,  1201 packets
        local  10.1.0.0/24
        remote 10.2.0.0/24
    $ sudo tcpdump -ni eth0 'esp or udp port 500 or udp port 4500'
    14:02:07.114 IP 192.0.2.1 > 198.51.100.1: ESP(spi=0x0b3e9d52,seq=0x4b1), length 152
    '''),
    UL('**`ESTABLISHED`** is the IKE SA; **`INSTALLED, TUNNEL`** is the Child SA, with its traffic selectors; the SPIs match `ip xfrm state`. Counters that climb in only one direction mean one-way traffic: look at routes and firewall rules on the other end.',
       'On the wire you see **ESP** (or UDP 4500) with an SPI and a sequence number, and nothing else: no inner addresses, no ports, no protocol. In Wireshark use the filters `isakmp` and `esp` (and `udpencap` for NAT-T); the capture shows the IKE exchange, then only ciphertext.',
       'On a Mac, the built-in IKEv2 client (System Settings, VPN, or a configuration profile) and `scutil --nc list` drive the same protocol from the other side.'),
    H3('An older tunnel on a Cisco router', 'config-cisco'),
    P('''Below is a classic site-to-site configuration for a Cisco router, in the older IKEv1 crypto-map style that you will meet most often in existing networks. Read it as a checklist of the questions every IPsec tunnel must answer: how do we authenticate, which algorithms, which traffic, and which peer?'''),
    CODE('ios', '''
        ! 1. How the two routers agree on keys (IKE phase 1)
        crypto isakmp policy 10
         encryption aes 256
         hash sha256
         authentication pre-share
         group 14
         lifetime 86400
        crypto isakmp key USE-A-LONG-RANDOM-SECRET address 203.0.113.2
        !
        ! 2. How the data is protected (IPsec phase 2)
        crypto ipsec transform-set TS esp-aes 256 esp-sha256-hmac
         mode tunnel
        !
        ! 3. Which traffic goes in the tunnel: HQ LAN to branch LAN
        access-list 110 permit ip 10.1.0.0 0.0.255.255 10.2.0.0 0.0.255.255
        !
        ! 4. Tie it together and apply it to the outside interface
        crypto map VPNMAP 10 ipsec-isakmp
         set peer 203.0.113.2
         set transform-set TS
         match address 110
        interface GigabitEthernet0/0
         crypto map VPNMAP
    '''),
    P('''The same logic, which the [Cisco IOS Cheat Sheet](#cisco) lists in its VPN prompts, is mirrored on the other router with the two networks reversed. Use `show crypto isakmp sa` to see whether
    phase 1 is up (state `QM_IDLE`), `show crypto ipsec sa` to see packets being encrypted and decrypted, and note that **the tunnel is only built when interesting traffic first matches the ACL**.
    New designs should prefer IKEv2 with a virtual tunnel interface, which is simpler and routes normally.'''),
    TABLE(['Idea', 'What it is', 'Cisco IOS', 'strongSwan (Linux)'], [
        ['IKE SA (IKEv1 "phase 1")', 'the authenticated, encrypted control channel', '`show crypto isakmp sa` or `show crypto ikev2 sa`', '`swanctl --list-sas` (the IKE_SA)'],
        ['Child SA (IKEv1 "phase 2")', 'the ESP tunnel for one pair of traffic selectors', '`show crypto ipsec sa`', '`swanctl --list-sas` (CHILD_SA lines)'],
        ['What goes in the tunnel', 'source and destination ranges, as traffic selectors', 'an access list named by `match address`', '`local_ts` and `remote_ts`'],
        ['Who the peer is', 'its address and how it proves itself', '`set peer`, `crypto isakmp key` or a trustpoint', '`remote_addrs`, `auth`'],
        ['Which algorithms', 'the proposals both ends will accept', '`crypto isakmp policy`, the transform set', '`proposals` and `esp_proposals`'],
        ['Reset it', 'clear a stuck tunnel', '`clear crypto sa`', '`swanctl --terminate --ike NAME`'],
    ], 'IPsec vocabulary on two platforms'),

    H2('When a tunnel will not come up', 'trouble'),
    TABLE(['Symptom', 'Likely cause', 'Check'], [
        ['no response at all', 'UDP 500 or 4500 blocked, wrong peer address, NAT in the way without forwarding', '`tcpdump` for `udp port 500 or 4500`; firewall rules on both sides'],
        ['`NO_PROPOSAL_CHOSEN`', 'the two sides share no cipher, integrity, PRF or DH group (often one side has dropped 3DES or SHA-1 and the other has not)', 'compare the proposal lines; the **lab** above'],
        ['`AUTHENTICATION_FAILED`', 'wrong PSK, expired or untrusted certificate, wrong identity', 'the clocks (certificate dates), the certificate chain, the ID the peer expects'],
        ['`TS_UNACCEPTABLE`', 'the two sides disagree about the traffic selectors', 'compare `local_ts` and `remote_ts` (mirror images)'],
        ['tunnel up, no traffic', 'missing routes, a firewall or NAT rule that also rewrites tunnel traffic, a wrong inner MTU', '`ip xfrm policy`, routing, NAT exemption, `ping -M do -s 1372` to find the MTU'],
        ['works, then drops every hour', 'a rekey mismatch or lifetime disagreement, a NAT mapping that expires', 'compare lifetimes; enable keepalives and DPD'],
        ['one-way traffic', 'asymmetric routing, a one-sided SA, a firewall that drops ESP in one direction', 'packet counters on both `in` and `out` of the SA'],
    ], 'Troubleshooting IPsec'),

    H2('Choosing safe settings', 'safe'),
    P('''IPsec's flexibility is also its danger: for decades vendors shipped long menus of ancient options, and plenty of tunnels still negotiate them. A short rule:'''),
    TABLE(['Choose', 'Avoid'], [
        ['**IKEv2**', 'IKEv1, and above all IKEv1 aggressive mode with a PSK'],
        ['**AES-GCM** (128 or 256) or **ChaCha20-Poly1305**: one AEAD gives encryption and integrity', 'DES, 3DES, RC4, null encryption, and AES-CBC with a weak MAC'],
        ['**SHA-256 or better** for the PRF and any integrity algorithm', 'MD5 and SHA-1'],
        ['DH group **19, 20, 21 or 31**, or 14 at the minimum; **PFS on** for Child SAs', 'groups 1, 2 and 5 (768, 1024, 1536-bit): Logjam showed that 1024-bit groups are within reach of a state'],
        ['**ML-KEM-768** as an additional key exchange, where both ends offer it', 'long-lived secrets behind a classic exchange alone'],
        ['**certificates** or EAP-TLS; long random PSKs only if you must', 'short, human-chosen PSKs'],
        ['short SA lifetimes, rekeying with new keys; DPD on', 'SAs that live for days'],
    ], 'Safe IPsec settings'),
    P('''The VPN clients of Apple enforce a part of this table. Since macOS 26 and iOS 26 the IKEv2 client [no longer accepts](https://support.apple.com/en-us/124963) DES, 3DES, SHA-1 or Diffie-Hellman groups below 14, so a tunnel to an old gateway can stop working after an update; the remedy is to change the proposals on the gateway.'''),
    P('''For when to prefer WireGuard or an OpenVPN/TLS-based VPN over IPsec, and what each costs to configure, see the comparison in [the VPNs and Tunnels chapter](#vpn). IPsec's strength is interoperability: when the other end is a vendor router, firewall or cloud VPN gateway, it is usually the common language, and now you can read both its configuration and its packets.'''),

    ]

blocks += [
    H2('Practice', 'practice'),
    EX('ipsec-ex-esp-size', 'How big is the encrypted packet?', 'py',
       '''Write `esp_size(payload, iv_len, align, icv_len, tunnel=True, nat_t=False)` that returns the total bytes on the wire for an IPv4 packet. The ESP packet is: 8 bytes (SPI and sequence number) + `iv_len` + `payload` + padding + 2 (pad length and next header) + `icv_len`. The padding is the smallest number of bytes, from 0 up, that makes `payload + padding + 2` a multiple of `align`. In tunnel mode add a 20-byte outer IP header; if `nat_t` is true add 8 bytes for the UDP header. Print the size for a 1400-byte payload with AES-GCM (`iv_len=8, align=4, icv_len=16`).''',
       '''
       def esp_size(payload, iv_len, align, icv_len, tunnel=True, nat_t=False):
           pad = (-(payload + 2)) % align
           esp = 8 + iv_len + payload + pad + 2 + icv_len
           return esp + (20 if tunnel else 0) + (8 if nat_t else 0)

       print(esp_size(1400, 8, 4, 16))
       ''',
       hints=['The padding is `(-(payload + 2)) % align`, which is 0 when `payload + 2` already fills whole blocks.', 'Add the outer 20-byte IP header only in tunnel mode, and the 8-byte UDP header only when NAT traversal is on.'],
       why='''A 1400-byte inner packet becomes 1456 bytes on the wire: the 56 bytes are why a VPN's inner MTU is lower than the link's, why full-size packets get fragmented, and why the VPN chapter's advice to **clamp TCP MSS** matters. For a 1-byte payload the packet is 72 bytes: encryption makes small packets proportionally expensive.''',
       starter='''
       def esp_size(payload, iv_len, align, icv_len, tunnel=True, nat_t=False):
           return 0
       ''',
       check='''
       assert esp_size(1400, 8, 4, 16) == 1456, "AES-GCM tunnel, 1400 bytes: 1456. Got " + str(esp_size(1400, 8, 4, 16))
       assert esp_size(1400, 8, 4, 16, tunnel=False) == 1436, "Transport mode has no outer IP header"
       assert esp_size(1400, 8, 4, 16, nat_t=True) == 1464, "NAT traversal adds the 8-byte UDP header"
       assert esp_size(1, 16, 16, 12) == 72, "1 byte with AES-CBC and HMAC-SHA1-96: 13 bytes of padding. Got " + str(esp_size(1, 16, 16, 12))
       assert esp_size(1398, 8, 4, 16) == 1452 and esp_size(1399, 8, 4, 16) == 1456 and esp_size(1400, 8, 4, 16) == 1456, "Padding fills to the alignment: 1398 needs 0, 1399 needs 3, 1400 needs 2, so 1399 and 1400 land on the same size"
       assert "1456" in out, "Print the size"
       '''),

    EX('ipsec-ex-negotiate', 'Pick the proposal', 'py',
       '''A proposal is a tuple `(encryption, integrity_or_prf, dh_group)`. Write `negotiate(initiator, responder, weak)` that returns the **first proposal in the initiator's list** (the initiator's order is its preference) that appears in the responder's list **and contains no algorithm from the `weak` set**, or `None` if there is no such proposal (IKE answers `NO_PROPOSAL_CHOSEN`).''',
       '''
       WEAK = {"des", "3des", "md5", "sha1", "modp768", "modp1024", "modp1536"}

       def negotiate(initiator, responder, weak=WEAK):
           for proposal in initiator:
               if proposal in responder and not (set(proposal) & weak):
                   return proposal
           return None

       I = [("aes256gcm16", "prfsha384", "ecp384"), ("aes128gcm16", "prfsha256", "curve25519"), ("3des", "sha1", "modp1024")]
       R = [("aes128gcm16", "prfsha256", "curve25519"), ("3des", "sha1", "modp1024")]
       print(negotiate(I, R))
       ''',
       hints=['Walk the initiator\'s list in order; the first proposal that passes both tests wins.', '`set(proposal) & weak` is non-empty when the proposal uses a weak algorithm.'],
       why='''The result depends on order and on the intersection, which is why a mismatch is one of the commonest reasons a tunnel will not come up. The weak-set check is what a hardened gateway does, so that a downgraded offer fails instead of quietly agreeing to 3DES and a 1024-bit group.''',
       starter='''
       WEAK = {"des", "3des", "md5", "sha1", "modp768", "modp1024", "modp1536"}

       def negotiate(initiator, responder, weak=WEAK):
           return None
       ''',
       check='''
       I = [("aes256gcm16", "prfsha384", "ecp384"), ("aes128gcm16", "prfsha256", "curve25519"), ("3des", "sha1", "modp1024")]
       R = [("aes128gcm16", "prfsha256", "curve25519"), ("3des", "sha1", "modp1024")]
       assert negotiate(I, R) == ("aes128gcm16", "prfsha256", "curve25519"), "The first mutual, non-weak proposal wins. Got " + repr(negotiate(I, R))
       assert negotiate([("3des", "sha1", "modp1024")], R) is None, "A mutual proposal made of weak algorithms must be refused"
       assert negotiate(I, [("aes192", "sha256", "modp2048")]) is None, "No overlap: NO_PROPOSAL_CHOSEN"
       assert negotiate(list(reversed(I[:2])), R) == ("aes128gcm16", "prfsha256", "curve25519"), "Initiator order is its preference"
       assert negotiate([("des", "sha256", "ecp256")], [("des", "sha256", "ecp256")]) is None, "One weak algorithm in a proposal is enough to refuse it"
       assert "aes128gcm16" in out, "Print the chosen proposal"
       '''),

    EX('ipsec-ex-replay-window', 'Implement the replay window', 'py',
       '''Write a class `ReplayWindow(size)` with a method `check(seq)` that returns `True` if the packet should be **accepted** and records it, and `False` if it should be **dropped**. Rules: sequence number 0 is never valid; a number higher than any seen is accepted and slides the window up; a number within `size` of the highest seen is accepted once (a repeat is dropped); a number `size` or more below the highest is too old and dropped.''',
       '''
       class ReplayWindow:
           def __init__(self, size=64):
               self.size, self.top, self.seen = size, 0, set()

           def check(self, seq):
               if seq == 0:
                   return False
               if seq > self.top:
                   self.top = seq
                   self.seen = {s for s in self.seen if s > seq - self.size}
                   self.seen.add(seq)
                   return True
               if seq <= self.top - self.size or seq in self.seen:
                   return False
               self.seen.add(seq)
               return True

       w = ReplayWindow(8)
       print([(s, w.check(s)) for s in [1, 2, 3, 3, 5, 4, 12, 4, 10, 9, 1, 13]])
       ''',
       hints=['Keep the highest number seen, and a set of the numbers already accepted inside the window.', 'When a new highest arrives, forget set members that have fallen out of the window (`s <= seq - size`).'],
       why='''With a window of 8, after 12 arrives the window is 5 to 12: a late `10` or `9` is still fine, but `4` and `1` are too old. A real implementation uses a bitmap, but the logic is this. Notice what it cannot do: it only works because the sequence number is *authenticated*; an attacker cannot forge a fresh number without the key.''',
       starter='''
       class ReplayWindow:
           def __init__(self, size=64):
               self.size = size

           def check(self, seq):
               return False
       ''',
       check='''
       w = ReplayWindow(8)
       got = [w.check(s) for s in [1, 2, 3, 3, 5, 4, 12, 4, 10, 9, 1, 13]]
       assert got == [True, True, True, False, True, True, True, False, True, True, False, True], "Unexpected decisions: " + repr(got)
       assert not ReplayWindow(8).check(0), "Sequence number 0 is never valid"
       w2 = ReplayWindow(4)
       assert [w2.check(s) for s in [10, 7, 6, 10]] == [True, True, False, False], "7 is inside a window of 4 below 10, 6 is too old, and 10 is a repeat"
       assert "True" in out, "Print the decisions"
       '''),

    EX('ipsec-ex-symptoms', 'Read the symptom', 'think',
       '''Say what each situation means and the first thing to check: (a) `swanctl --list-sas` shows the IKE SA `ESTABLISHED` and the Child SA `INSTALLED`, but the `in` packet counter is 0 and `out` climbs; (b) the log says `no matching proposal found`; (c) the tunnel works from the office but not from a hotel, and a capture shows only UDP port 500 packets going out; (d) a security review finds an old site-to-site tunnel using `3des-sha1-modp1024` and a PSK of eight lowercase letters.''',
       '''(a) traffic is leaving but nothing is arriving: the far end is not sending replies back through the tunnel (a missing route or firewall rule there, or the replies are being NATed or sent outside the tunnel). Check routes and firewall on the remote gateway, and capture for ESP in both directions
(b) a proposal mismatch (NO_PROPOSAL_CHOSEN): the two sides share no cipher, PRF, integrity or DH group. Compare both configurations and move both to a modern common set rather than re-enabling an old one
(c) the hotel network has a NAT or blocks UDP 4500 and ESP, so the client never moves to NAT-T. Allow UDP 4500 on the gateway and test; some clients can fall back to TCP or TLS-based tunnelling
(d) three problems at once: 3DES (64-bit blocks), SHA-1, and a 1024-bit group are all weak, and an eight-letter PSK can be cracked offline if an attacker records the handshake. Move to IKEv2, AES-GCM, a 2048-bit or elliptic-curve group and certificates (or a long random PSK) with PFS on''',
       hints=['Name the step of the flow that failed: connectivity, proposal, authentication, traffic selectors, or routing and firewalling.'],
       why='''Almost every IPsec problem is one of five: reachability, algorithm mismatch, authentication, traffic selectors, or routing and firewall rules. The counters and the SAs tell you which one without guessing.'''),

    CHECK('ipsec-ch-ipsec-checkpoint', 'IPsec checkpoint',
          Q('What is the difference between IPsec transport mode and tunnel mode?', [('Transport mode is not encrypted', False), ('Transport mode protects the payload between two hosts; tunnel mode wraps the entire original IP packet in a new one, between gateways', True), ('Tunnel mode uses AH only', False), ('Transport mode is for IPv6 only', False)],
            'In tunnel mode the original header is encrypted inside and a new outer header carries the packet between the gateways, which hides the inner addresses.'),
          Q('What does an ESP packet contain that lets the receiver find the right keys and check freshness?', [('The inner IP header', False), ('The SPI and the sequence number, in clear in the header', True), ('The pre-shared key', False), ('The DH group number', False)],
            'The SPI names the SA, and the sequence number feeds the anti-replay window. Both are authenticated but not encrypted.'),
          Q('Why do you need two security associations for a working tunnel?', [('One for IPv4 and one for IPv6', False), ('An SA is one-way, so each direction has its own SPI and keys', True), ('One is a backup', False), ('One for ESP and one for AH', False)],
            'Each SA protects one direction. IKE creates the pair together.'),
          Q('What does IKEv2 do?', [('Encrypts the data packets', False), ('Authenticates the peers, negotiates algorithms and derives the keys for the IKE SA and Child SAs, with a Diffie-Hellman exchange', True), ('Replaces ESP', False), ('Only checks that the peer is alive', False)],
            'IKE is the control protocol: ESP carries the data, but IKE sets up the keys and renews them.'),
          Q('An attacker records an ESP packet and sends it again 30 seconds later. What stops it?', [('Nothing', False), ('The sequence number: the receiver\'s sliding window has already seen it (or it is too old) and drops it', True), ('The SPI changes', False), ('The IP TTL', False)],
            'ESP authenticates the sequence number, so an attacker cannot make a replayed packet look new.'),
          Q('Why is IKEv1 aggressive mode with a pre-shared key a known weakness?', [('It uses UDP', False), ('The peer identity and a hash of the PSK are exposed, so an attacker can capture them and crack a weak PSK offline', True), ('It cannot use NAT', False), ('It does not use Diffie-Hellman', False)],
            'Offline guessing against a captured hash costs nothing against the gateway. Use IKEv2 with certificates or a long random PSK.')),

    H2("See it for real: IKE and ESP on the wire", "real"),
    P("If you have an IPsec or IKEv2 VPN, you can watch the two halves of this chapter: the negotiation, then the encrypted payload."),
    SH("scutil --nc list"),
    SH("sudo tcpdump -i en0 -n \"udp port 500 or udp port 4500 or esp\""),
    P("Connect the VPN while the capture runs. The first packets are IKE on UDP 500 (or 4500 if NAT was detected) and what follows is ESP: the SPI, the sequence number and the IV are readable, and the payload is not."),
    P("Read the file in Wireshark with the display filter:"),
    SH("isakmp || esp"),
    P("Open the capture, put that in the filter bar and select an ESP packet: the payload is encrypted. The SPI, the sequence number and the IV are readable, and the size and timing stay visible."),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P("You can now say what ESP, AH and IKE each do; draw transport-mode and tunnel-mode packets and calculate ESP overhead and the inner MTU; walk through the IKEv2 exchange; explain the anti-replay window, NAT traversal and why a tunnel can be up and still carry nothing; and configure, read and troubleshoot a strongSwan tunnel with safe algorithms."),
    P("You now have the tools of protection in transit, from ciphers and certificates to TLS and IPsec. They hide what is said. Somebody on the path still sees who talks to whom, and when. Next: [Private Messages and Hidden Paths](#sec-privacy) hides that as well. Later, Defensive Security turns to the systems at the two ends, and [Threat Modelling](#sec-threat) asks what is worth protecting before you build. The Ethical Hacking part then turns around and asks how protections like these are attacked, with permission and in a lab of your own. Several of its chapters point back here: [OSINT](#hack-osint) reads Certificate Transparency logs, and [Spoofing and Man-in-the-Middle](#hack-spoof) checks what TLS does and does not hide from someone on the path."),
]

terms = [
    ('IPsec', 'a suite of protocols (IKE and ESP) that authenticates and encrypts IP traffic at the network layer'),
    ('ESP', 'Encapsulating Security Payload: IP protocol 50, which encrypts and authenticates IPsec packets'),
    ('AH', 'Authentication Header: IP protocol 51, which authenticates a packet but does not encrypt it; rarely used'),
    ('IKE / IKEv2', 'Internet Key Exchange: the IPsec protocol that authenticates the peers and agrees on and renews keys (UDP 500 and 4500)'),
    ('transport mode', 'IPsec protecting only the payload of a packet, between two hosts'),
    ('tunnel mode', 'IPsec wrapping the whole original packet in a new IP packet, between gateways'),
    ('SA', 'security association: a one-way agreement (SPI, algorithms, keys, lifetime) for protecting a stream of packets'),
    ('SPI', 'security parameters index: the 32-bit number in an ESP header that identifies the receiving SA'),
    ('SPD / SAD', 'security policy database (which traffic to protect) and security association database (the live SAs)'),
    ('traffic selector', 'the addresses, protocol and ports that a Child SA carries (the "crypto ACL")'),
    ('PFS', 'perfect forward secrecy: a fresh Diffie-Hellman exchange when keys are renewed, so one key does not expose others'),
    ('NAT traversal', 'wrapping ESP in UDP port 4500 so IPsec can pass through a NAT (NAT-T)'),
    ('anti-replay window', 'the receiver\'s record of recent sequence numbers, used to drop duplicate or too-old packets'),
    ('ESN', 'extended sequence numbers: a 64-bit counter that avoids renegotiating when the 32-bit one wraps'),
    ('DPD', 'dead peer detection: periodic IKE checks that the other end is still there'),
    ('EAP', 'Extensible Authentication Protocol: lets a user authenticate to an IKEv2 gateway with a password or certificate via RADIUS'),
]

CHAPTER = chapter('ipsec', 'IPsec in Depth',
                  'Transport and tunnel mode, the ESP packet and its overhead, security associations and the SPD, the IKEv2 exchange and key derivation, anti-replay, authentication, NAT traversal, configuration on strongSwan and Cisco, and troubleshooting',
                  'tls', 110,
                  ['Say what ESP, AH and IKE each do, and how the policy and association databases decide what is protected',
                   'Draw transport-mode and tunnel-mode packets, and calculate ESP overhead, padding and the inner MTU',
                   'Walk through the four-message IKEv2 exchange, derive keys from a shared secret, and negotiate a proposal',
                   'Explain the anti-replay window, NAT traversal, DPD, and why a tunnel can be up and still carry nothing',
                   'Configure and read a strongSwan site-to-site tunnel, read an older one on a Cisco router, diagnose the usual failures, and choose safe algorithms and authentication'],
                  blocks, terms, level='advanced', part='sec', file='42.03-ipsec.gm',
                  needs=['vpn', 'crypto-symmetric', 'crypto-asymmetric'],
                  summary=[
                      'IPsec protects every packet at the IP layer, so the applications above it need not know it is there.',
                      'Transport mode protects the payload of a packet. Tunnel mode wraps the whole original packet, which is what a site-to-site link needs.',
                      'ESP carries the encrypted packet. Two security associations, one each way, hold the keys, and the policy database decides what is protected.',
                      'IKEv2 sets up those keys in four messages. A Diffie-Hellman group numbered 14 is a classic group modulo a prime. NAT traversal moves ESP onto UDP 4500.',
                      'A tunnel can be up and still carry nothing if routes, traffic selectors or the inner MTU are wrong.',
                  ])
