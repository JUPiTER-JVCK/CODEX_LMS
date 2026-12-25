# Sceptic, group H

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** http, networks/web, tls, crypto-pki, crypto-collisions, crypto-hashing, crypto-symmetric, crypto-asymmetric, crypto-modern, ipsec, vpn, wireshark/tls

**Tested:**

- H1 C7 in the changed form (primer in `networks/web`, both `openssl` cards stay in `http`, nothing moves into part 12). Which title: "HTTP" or "HTTP and HTTPS"? H2 C9 with the Cisco part behind strongSwan. H3 C14 with the condition of U18. H4 Lab "Envelope encryption (KMS)" to `crypto-symmetric/keys`.
- H5 Secret sharing: home `crypto-modern/sharing`. H6 TLS key log: home `wireshark/tls`, `tls/real` shrinks. H7 `crypto-pki/real` shrinks. H8 The two trims inside `crypto-hashing`. H9 AES-CMAC: a new sentence in `crypto-symmetric` (allowed in a restructure?).

**Result:**

**H1** CHANGE. The primer replaces only `networks/web/tls-in-one-page`: key pair, signature, leaf/intermediate/root, four checks. `http/tls` keeps handshake, both cards, exits 60/35 and locked box, and names the checks in one sentence. Nothing enters part 12. No retitle: "HTTP and TLS" stays true, so D11's reason falls (Gate). If renamed: "HTTP and HTTPS".
Not listed:
- Move to `http/tls`: "stealing the server's key later does not decrypt it (**forward secrecy**)"; "An observer on the path still sees…".
- `networks/life` step 6 needs one handshake sentence in `networks`.
- `networks` takes 176 minutes: C4 first.

**H2** KEEP. Home `ipsec/config`: strongSwan, then the Cisco example under its own subheading, then the platform table; macOS 26 refusal to `ipsec/safe`. `vpn/ipsec` keeps one paragraph (IKEv2, ESP, NAT-T, why routers speak it) and the `scutil --nc` card. Deciding text: `safe` lists "IKEv1" under "Avoid". `ipsec` takes 105 minutes, so there is room.
Not listed:
- The paragraph after the configuration moves too: "the tunnel is only built when interesting traffic first matches the ACL", `QM_IDLE`.
- The sentence that macOS and iOS include IKEv2 clients stays in `vpn`; it introduces the card.
- The tip in `vpn/ipsec` lists `ipsec`'s contents: add Cisco.

**H3** KEEP, with U18's condition. Home `crypto-modern`: standards table to `lattice`, IR 8547 dates to `harvest`. `crypto-asymmetric/pqc` keeps heading, ID and two sentences naming post-quantum, ML-KEM, `X25519MLKEM768`. Deciding text: `crypto-pki/calab`, "The group is the hybrid from [Asymmetric Cryptography](#crypto-asymmetric)". `crypto-modern` takes 100 minutes.
Not listed:
- The checkpoint explanation in `crypto-asymmetric` says "(ML-KEM, ML-DSA)"; ML-DSA then first appears there. Name it in the two sentences.
- "crypto-agile" is already in `crypto-modern/advice`: `merged`.
- "tens of times larger… a direct cost in TLS handshakes, certificates and DNSSEC" must survive beside the table.

**H4** KEEP. Lab `envelope` from `crypto-asymmetric/hybrid` to the end of `crypto-symmetric/keys`, after the key-hierarchy diagram. `hybrid` keeps diagram, `cryptoseq` and program. Deciding text: `keys` says "re-wrap three small keys, not terabytes of data"; the lab says "re-wrap only the tiny DEK — the ciphertext (your terabytes) is never touched". Its source contains no key pair. `hybrid` never mentions the lab. `crypto-symmetric` goes from 143 to 148 minutes.
Not listed: nothing. `test/labs.py` does not name this lab.

**H5** KEEP. Home `crypto-modern/sharing`. Moves in: the polynomial sentence and `split`, as a short program before the exercise. `crypto-pki/lifecycle-keys` keeps escrow, one sentence on *k* of *n*, a link, and the CA ceremony. Deciding text: the printed `combine` is the solution of `crymod-ex-shamir`, apart from names. Nothing in between needs it.
Not listed:
- The `split` program needs new stored output, so ledger `changed`, not only `merged`.
- Its demonstration "only 2 shares recover it: False" is lost; the exercise's check still asserts it.

**H6** KEEP. Home `wireshark/tls`. `tls/real/seeing-inside-your-own-traffic` keeps its heading, two sentences, the warning and a link to `wireshark/tls`. Deciding text: same variable, same settings path; the home adds transcript and locked box. The dropped `curl` command is E204.
Not listed:
- `tls/lab` already says "With a key log (`SSLKEYLOGFILE`) it can decrypt your own browser's session": a third mention, link it there too.
- The walk-through fails as sent back to: `fetch.py` requests `https://localhost:8443/site/`, but `calab` creates only `index.html` at `/`, and neither chapter creates `site`. New line for `errata.md` (read, not run).

**H7** CHANGE, smaller. In `crypto-pki/real` only the browser menu paths go (Chrome, Safari, Firefox), replaced by a link to `http/real`; add the link to both cards. Keychain Access, `crt.sh`, `-showcerts`, table and locked box stay. The "ISRG Root X1" command stays too. Deciding text: `real` runs it with `openssl`, which works; `components` runs it with `ossl`, an alias set up only later in `calab`. Removing the first leaves the student only the one that ends in "command not found".
Not listed: nothing.

**H8** CHANGE. Trim 1 as U18 says: first paragraph of `hashes` to one sentence, one status table, placed in `broken`, keeping digest sizes and "Use for". Trim 2: one password table, but in the **first** place, before the PBKDF2 program, not in `salt`. Deciding text: "The browser has PBKDF2 built in" and `N, R, P = 2**17, 8, 1` follow the first table; without it, PBKDF2 and scrypt appear unexplained.
Not listed:
- "These functions do **key stretching**" in `salt` loses its table: name the functions.
- Two tables go: two ledger lines (`merged`).

**H9** CHANGE. Allowed, but not as a merge row: a Phase 4 `[edit]` under Task 4.2, "A technical term is explained where it first appears". One sentence below the table in `crypto-symmetric/modes`, covering CBC-MAC and CMAC. `ble/sc`, `lora/protect` link to it. Deciding text: U22 says `crypto-symmetric` "teaches CBC-MAC"; it does not. The word stands only in a table cell, "CTR plus CBC-MAC".
Not listed:
- `wifi` (CCMP, "Counter mode with CBC-MAC Protocol") and the `lowpower` glossary (AES-CCM*) gain from the same sentence.
- `ble/sc` comes first of the CMAC users and needs its own half-sentence.
