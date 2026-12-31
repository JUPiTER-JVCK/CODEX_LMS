# OpenSSH private key

**Summary.** [SOURCE 1] OpenSSH’s `openssh-key-v1` format wraps a header, an unencrypted list of public keys and a (usually encrypted) padded private key section. **The sample key is a deterministic throwaway made only for this book — never use it.**

**Extension and MIME type.** No fixed extension (commonly `id_ed25519`), `application/x-pem-file` or `application/octet-stream`.

**Specification.** [SOURCE 1] OpenSSH `PROTOCOL.key` (`v1.4`, 30 March 2024).

**Posters.** [TESTED] none.

## Structure

[TESTED] A real OpenSSH private key file is text beginning with `-----BEGIN OPENSSH PRIVATE KEY-----` and usually has no extension. The downloadable sample `sample_ed25519.bin` (258 bytes) is the binary content after base64 decoding; it stores an unencrypted Ed25519 key derived deterministically from the 32-byte ASCII seed `CODEX SAMPLE KEY - DO NOT USE IT`. Never use this key for authentication or encryption. During verification, `ssh-keygen -y` read the base64-encoded text version (with `-----BEGIN OPENSSH PRIVATE KEY-----` / `-----END OPENSSH PRIVATE KEY-----` lines), not the raw `.bin` file.

Run `python3 docs/anatomy/research/openssh-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 15 | sig | AUTH_MAGIC | [TESTED] openssh-key-v1\0. 15-byte magic identifying OpenSSH private key v1. |
| 15 | 4 | len | Cipher name length | [TESTED] 4 bytes. Big-endian uint32 string length. |
| 19 | 4 | str | Cipher name | [TESTED] none. Unencrypted key; do not use for real secrets. |
| 23 | 4 | len | KDF name length | [TESTED] 4 bytes. Big-endian uint32 string length. |
| 27 | 4 | str | KDF name | [TESTED] none. No passphrase key derivation function. |
| 31 | 4 | len | KDF options length | [TESTED] 0 bytes. Empty options string when kdfname is none. |
| 35 | 4 | len | Number of keys | [TESTED] 1 key. Big-endian uint32 key count. |
| 39 | 4 | len | Public blob length | [TESTED] 51 bytes. Length of the ssh-ed25519 public key record. |
| 43 | 4 | len | Type length | [TESTED] 11 bytes. Length of 'ssh-ed25519'. |
| 47 | 11 | str | Key type | [TESTED] ssh-ed25519. Public key algorithm identifier. |
| 58 | 4 | len | Public key length | [TESTED] 32 bytes. Ed25519 public key length. |
| 62 | 32 | dat | Public key | [TESTED] 32-byte Ed25519 point. Derived from the throwaway ASCII seed. |
| 94 | 4 | len | Private section length | [TESTED] 160 bytes. Multiple of the 8-byte block size for cipher 'none'. |
| 98 | 4 | chk | checkint 1 | [TESTED] 0x12345678. Random/sample check integer repeated to confirm decryption. |
| 102 | 4 | chk | checkint 2 | [TESTED] 0x12345678. Must equal checkint 1 after decryption. |
| 106 | 4 | len | Type length | [TESTED] 11 bytes. Length of 'ssh-ed25519'. |
| 110 | 11 | str | Key type | [TESTED] ssh-ed25519. Algorithm identifier repeated in private record. |
| 121 | 4 | len | Public key length | [TESTED] 32 bytes. Length of the embedded public key copy. |
| 125 | 32 | dat | Public key copy | [TESTED] 32-byte Ed25519 point. Matches the public key blob above. |
| 157 | 4 | len | Private key length | [TESTED] 64 bytes. Ed25519 private key stores 32-byte seed plus 32-byte public key. |
| 161 | 32 | str | Throwaway seed | [TESTED] CODEX SAMPLE KEY - DO NOT USE IT. Deterministic 32-byte text seed showing this is not a real secret. |
| 193 | 32 | dat | Public key suffix | [TESTED] 32-byte Ed25519 point. Second half of the 64-byte OpenSSH Ed25519 private field. |
| 225 | 4 | len | Comment length | [TESTED] 23 bytes. Length of the key comment. |
| 229 | 23 | str | Comment | [TESTED] codex-sample-do-not-use. Human-readable key comment. |
| 252 | 6 | gap | Padding | [TESTED] 01 02 03 04 05 06. Sequential 1..N bytes padding to an 8-byte boundary. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] AUTH_MAGIC opens the binary payload inside the armoured PEM block; cipher and KDF are both 'none'.
2. [TESTED] The unencrypted header repeats the ssh-ed25519 public key so readers can extract it without a passphrase.
3. [TESTED] The two matching checkint values verify decryption, followed by the 64-byte Ed25519 private key (throwaway seed + public key), comment and 1..6 padding.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Encrypted keys use `ciphername` (such as `aes256-ctr` or `aes256-gcm@openssh.com`), `kdfname` (`bcrypt`) and salt/rounds options. This sample uses `none` for both so every field is readable.
- [SOURCE 1] A real OpenSSH private key file is text beginning with `-----BEGIN OPENSSH PRIVATE KEY-----` and usually has no extension; `sample_ed25519.bin` is the content after base64 decoding.
- [TESTED] `ssh-keygen` read the text version wrapped in `-----BEGIN OPENSSH PRIVATE KEY-----` / `-----END OPENSSH PRIVATE KEY-----`, not the raw `.bin` file.
- [TESTED] The private seed is the plain text `CODEX SAMPLE KEY - DO NOT USE IT` so anyone can confirm it is not a secret. Never use this key.

## Questions and answers

**Why are there two `checkint` values?** [SOURCE 1] Both 32-bit integers are set to the same value before encryption so OpenSSH can quickly confirm that decryption succeeded with the right passphrase.

**Why is the public key stored twice?** [SOURCE 1] Once in the unencrypted header (so tools can read the public key without a passphrase) and again inside the private section.

**Why is the Ed25519 private key field 64 bytes long?** [SOURCE 1] OpenSSH stores the 32-byte secret seed immediately followed by the 32-byte public key.

**What are the trailing bytes `01 02 03 04 05 06`?** [SOURCE 1] Sequential padding bytes starting at `1` that fill the private section to a multiple of the cipher block size (`8` bytes for `none`).

**Is this key safe to use?** [SOURCE 1] No. It is unencrypted and derived from a public text string solely to show the file layout. Never use it.

## Web references

- [SOURCE 1] [OpenSSH `PROTOCOL.key` specification](https://raw.githubusercontent.com/openssh/openssh-portable/master/PROTOCOL.key)
