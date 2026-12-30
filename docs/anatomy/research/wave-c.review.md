PASS

Independent review of Wave C research on branch `anatomy/research-c` (`docs/anatomy/research/`). Zero blocking findings; one non-blocking British spelling finding (`openssh.md` and `openssh-check.py`).

## Checkers and outside tools

All eight checkers ran under `python3.12 -s`, exited `0`, and emitted valid `{"samples": [{"id", "file", "size", "hex", "model"}]}` JSON. Independent validation confirmed zero holes, zero overlaps, valid field kinds, valid group ranges, field-aligned tour spans, and valid non-overlapping bitfields. Every `KEY.md` generated table and tour matches its checker output byte for byte (verified by `finish_document`).

| Format | Sample | Size | Checker | Tool / library checks |
| --- | --- | ---: | --- | --- |
| ASN.1 DER | `sample.der` | 21 B | `PASS` | `PASS` `openssl asn1parse -inform DER -dump` |
| Protocol Buffers | `sample.pb` | 12 B | `PASS` | `SKIP` `protoc` (command not installed) |
| BSON | `sample.bson` | 31 B | `PASS` | `SKIP` `bson` / `pymongo` (module not installed) |
| MessagePack | `sample.msgpack` | 13 B | `PASS` | `SKIP` `msgpack` (module not installed) |
| Bencode | `sample.bencode` | 30 B | `PASS` | `SKIP` `bencodepy` (module not installed) |
| Binary plist | `sample.bplist` | 81 B | `PASS` | `PASS` `plistlib`; `SKIP` `plutil` (command not installed) |
| Python Pickle | `sample.pkl` | 31 B | `PASS` | `PASS` `pickletools` (static disassembly only; never loaded) |
| OpenSSH private key | `sample_ed25519.bin` | 258 B | `PASS` | `PASS` `cryptography`; `PASS` `ssh-keygen -y` |

## Independent raw-byte verification

- **ASN.1 DER (`sample.der`, 21 B):** Outer `SEQUENCE` (`0x30`, length `19`), `INTEGER` `42` (`02 01 2a`), `BOOLEAN` `TRUE` (`01 01 ff`), `OCTET STRING` `"CODEX"` (`04 05 43 4f 44 45 58`), `UTF8String` `"Hi"` (`0c 02 48 69`), `NULL` (`05 00`). `openssl asn1parse -inform DER -dump` agreed on every element and offset.
- **Protocol Buffers (`sample.pb`, 12 B):** Decoded wire tags and payloads directly: field 1 varint `150` (`08 96 01`), field 2 LEN `"CODEX"` (`12 05 43 4f 44 45 58`), field 3 varint/bool `1` (`18 01`). `protobuf.md` clearly states wire bytes omit field names and includes the matching proto3 schema.
- **BSON (`sample.bson`, 31 B):** Total little-endian `int32` size `31`, `int32` `"a"`: `42`, UTF-8 `string` `"hi"`: length `6` (including NUL) for `b"CODEX\x00"`, `boolean` `"ok"`: `0x01`, document end byte `0x00` at offset `30`.
- **MessagePack (`sample.msgpack`, 13 B):** `0x83` (`fixmap(3)`) with `("fixstr", "a") => ("pos fixint", 42)`, `("fixstr", "ok") => ("true", True)`, `("fixstr", "s") => ("fixstr", "hi")`. `msgpack.md` notes multi-byte integers and floats are big-endian.
- **Bencode (`sample.bencode`, 30 B):** Valid BEP 3 dictionary `d1:ai42e1:lli1ei2ee1:s5:CODEXe`, sorted raw-byte keys `[b"a", b"l", b"s"]`, list `[1, 2]`, string `b"CODEX"`.
- **Binary plist (`sample.bplist`, 81 B):** `bplist00` header, 32-byte trailer (`unused=5 zero bytes`, `sort_ver=0`, `offset_size=1`, `ref_size=1`, `num_objects=7`, `top_object=0`, `offset_table_offset=42`), offset table `[8, 15, 22, 28, 33, 34, 36]` matching markers `0xD3`, `0x56`, `0x55`, `0x54`, `0x09`, `0x10`, `0x55`, and `plistlib.loads()` returned `{'active': True, 'count': 42, 'name': 'CODEX'}`.
- **Python Pickle (`sample.pkl`, 31 B):** Inspected statically via `pickletools.dis()` and `pickletools.genops()` only — `pickle.load`/`pickle.loads` were never called. AST scan of `pickle-check.py` confirmed imports are `['pickletools', 'sys', 'fixed_bytes_c', 'research_model']` (no `pickle` import). Zero callable/import opcodes present (only `PROTO`, `FRAME`, `EMPTY_DICT`, `MEMOIZE`, `MARK`, `SHORT_BINUNICODE`, `BININT1`, `SETITEMS`, `STOP`). `pickle.md` prominently warns that loading a pickle can execute arbitrary code.
- **OpenSSH private key (`sample_ed25519`, 258 B):** Magic `openssh-key-v1\0`, cipher `b"none"`, kdf `b"none"`, empty kdfopts, 1 key, matching `checkint` pair `(0x12345678, 0x12345678)`, `ssh-ed25519` public key matching `Ed25519PrivateKey.from_private_bytes(b"CODEX SAMPLE KEY - DO NOT USE IT").public_key().public_bytes_raw()`, comment `b"codex-sample-do-not-use"`, sequential padding `[1, 2, 3, 4, 5, 6]`, and `ssh-keygen -y` printed `ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIGa7+NxfKoK0l85gIu7VYGoN2Eyq7HoTDOsABOW064Hh codex-sample-do-not-use`. `openssh.md` warns never to use the key.

## PCAPNG omission check

Confirmed intentional and correct: `packages/anatomy/vendor/src/formats/kinds.ts:105` defines `kind('pcap', 'PCAP / pcapng', 'databases', pcapMatch)`, and `packages/anatomy/vendor/samples/pcap/presets/blocks.pcapng` (listed in `MANIFEST.json:482` and tested in `packages/anatomy/vendor/test/formats/pcap.test.ts:8`) already covers `pcapng`.

## Findings

### Blocking

None.

### Non-blocking

1. **British spelling (`openssh.md` lines 13, 50, 58 and `openssh-check.py` line 54):** Uses US spelling `armor` / `armored` instead of British `armour` / `armoured`.
   - `openssh.md:13`: ``inside the standard `-----BEGIN OPENSSH PRIVATE KEY-----` armor stores``
   - `openssh.md:50` (generated from `openssh-check.py:54`): `inside the armored PEM block`
   - `openssh.md:58`: `inside the base64 PEM armor.`

No other American-spelling hits were found across the eight `.md` files and emitted model JSON.

## UNVERIFIED items

- `protoc` (command not installed)
- `pymongo` / `bson` Python module (not installed)
- `msgpack` Python module (not installed)
- `bencodepy` Python module (not installed)
- `plutil` (command not installed)

## Wave C corrections review (2026-12-30)

**Verdict: PASS**

Independently reviewed all 3 Wave C corrections on `anatomy/research-d` (working tree) and `expand/anatomy` (via `git show`):

1. **Binary plist specification and link (`bplist.md`, `expand/anatomy:tools/anatomy_own/bplist.py`, `expand/anatomy:packages/anatomy/own/bplist.json`):** `PASS`
   - Independently fetched `https://raw.githubusercontent.com/apple-oss-distributions/CF/main/CFBinaryPList.c` (1,609 lines) and checked the header format comment (lines 239–284) and trailer serialisation (lines 660–710). Every statement in `bplist.md` and `bplist.py` matches (`bplist00` header magic/version, `0x09` bool true, `0x10` `2^0`-byte big-endian int, `0x5x` ASCII / `0x6x` UTF-16BE strings with `0xF` extended length, `0xDx` dict with `keyref* objref*`, big-endian offset table, 32-byte trailer layout).
   - Direct link to `CFBinaryPList.c` is present in `bplist.md:69`, `bplist.py` (`spec_links` and `links`), and `bplist.json` (`spec.links` and `links`).
   - Old "could not be opened / not directly accessible / inaccessible" wording is removed from all three files (`0` grep hits). `CFBinaryPList.c` has been removed from `UNVERIFIED items` above.

2. **Binary plist checksum answer (`bplist.md`, `expand/anatomy:tools/anatomy_own/bplist.py`, `expand/anatomy:packages/anatomy/own/bplist.json`):** `PASS`
   - Verified exact wording in `bplist.md:65`, `bplist.py`, and `bplist.json`: `No. A reader can check that the header and trailer make sense, but a changed value inside goes unnoticed.`

3. **OpenSSH key (`openssh-check.py`, `openssh.md`, `expand/anatomy:tools/anatomy_own/openssh.py`, `expand/anatomy:packages/anatomy/own/openssh.json`):** `PASS`
   - Sample filename is `sample_ed25519.bin` in `openssh-check.py:20` and `openssh.json` (`samples[0].file`). Review table above updated accordingly.
   - `openssh.py` (`sample_note`) and `openssh.json` (`sampleNote`) state that a real OpenSSH private key file is text beginning with `-----BEGIN OPENSSH PRIVATE KEY-----`, usually has no extension, and that `sample_ed25519.bin` (258 bytes) is the content after base64 decoding.
   - `openssh.md:13` and `openssh.md:59` state that `ssh-keygen -y` / `ssh-keygen` read the base64-encoded text version wrapped in `-----BEGIN OPENSSH PRIVATE KEY-----` / `-----END OPENSSH PRIVATE KEY-----`, not the raw `.bin` file.
   - British spelling (`armour` / `armoured`) was already fixed in `openssh.md`, `openssh-check.py`, `openssh.py`, and `openssh.json` (`0` hits for `armor`).

4. **Checker re-runs (`python3.12 -s`):** `PASS`
   - `docs/anatomy/research/bplist-check.py`: exited `0` (`PASS plistlib`, `SKIP plutil: command not installed`); generated table (18 fields, 4 groups) and tour (4 steps) match `docs/anatomy/research/bplist.md`.
   - `docs/anatomy/research/openssh-check.py`: exited `0` (`SKIP cryptography: module not installed`, `PASS ssh-keygen -y`); generated table (25 fields, 3 groups) and tour (3 steps) match `docs/anatomy/research/openssh.md`.

