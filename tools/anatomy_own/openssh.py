#!/usr/bin/env python3
"""Generate packages/anatomy/own/openssh.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "openssh",
        name="OpenSSH key",
        category="data",
        exts=["key"],
        mime="application/x-pem-file",
        summary=(
            "OpenSSH’s `openssh-key-v1` format wraps a header, an unencrypted list of public keys "
            "and a (usually encrypted) padded private key section. This sample is a deterministic "
            "throwaway made only for this book — never use it."
        ),
        sample_note=(
            "A real OpenSSH private key file is text beginning with "
            "`-----BEGIN OPENSSH PRIVATE KEY-----` and usually has no extension. This downloadable "
            "sample (`sample_ed25519.bin`, 258 bytes) is the content after base64 decoding, "
            "derived from the plain text seed `CODEX SAMPLE KEY - DO NOT USE IT` — never use this "
            "key. Opening a key file of your own shows its raw bytes; this sheet has no built-in "
            "parser for other OpenSSH keys."
        ),
        sample_label="Unencrypted Ed25519 throwaway payload (258 bytes)",
        spec_intro=[
            "Specification: OpenSSH `PROTOCOL.key` (`v1.4`, 30 March 2024). This sample shows the decoded binary payload stored inside the standard base64 PEM armour. It is a throwaway key derived from plain text — never use it.",
        ],
        spec_mapped=[
            "`openssh-key-v1\\0` magic, cipher `none`, KDF `none`, empty KDF options and key count (`1`).",
            "Unencrypted `ssh-ed25519` public key blob (51 bytes) carrying the 32-byte Ed25519 public key.",
            "Private section with matching `checkint` pair (`0x12345678`), repeated key type and public key, 64-byte private field (32-byte text seed + 32-byte public key), comment `codex-sample-do-not-use` and padding `01 02 03 04 05 06`.",
        ],
        spec_limits=[
            "Encrypted keys use a cipher (such as `aes256-ctr` or `aes256-gcm@openssh.com`), `bcrypt` KDF and salt/rounds options. This sample uses `none` for both so every field is readable.",
            "A real OpenSSH private key file is text beginning with `-----BEGIN OPENSSH PRIVATE KEY-----` and usually has no extension; this sample (`sample_ed25519.bin`) is the content after base64 decoding.",
            "The private seed is the plain text `CODEX SAMPLE KEY - DO NOT USE IT` so anyone can confirm it is not a secret. Never use this key.",
            "This sheet maps its built-in generated sample only. Opening another OpenSSH key shows raw bytes.",
        ],
        spec_links=[
            ("OpenSSH PROTOCOL.key specification", "https://raw.githubusercontent.com/openssh/openssh-portable/master/PROTOCOL.key"),
        ],
        faq=[
            ("Why are there two `checkint` values?",
             "Both 32-bit integers are set to the same value before encryption so OpenSSH can quickly confirm that decryption succeeded with the right passphrase."),
            ("Why is the public key stored twice?",
             "Once in the unencrypted header (so tools can read the public key without a passphrase) and again inside the private section."),
            ("Why is the Ed25519 private key field 64 bytes long?",
             "OpenSSH stores the 32-byte secret seed immediately followed by the 32-byte public key."),
            ("What are the trailing bytes `01 02 03 04 05 06`?",
             "Sequential padding bytes starting at `1` that fill the private section to a multiple of the cipher block size (`8` bytes for `none`)."),
            ("Is this key safe to use?",
             "No. It is unencrypted and derived from a public text string solely to show the file layout. Never use it."),
        ],
        links=[
            ("OpenSSH PROTOCOL.key specification", "https://raw.githubusercontent.com/openssh/openssh-portable/master/PROTOCOL.key"),
        ],
        imhex_topic="Certificates and keys/OPENSSH",
        posters=[],
        home=[],
    )
