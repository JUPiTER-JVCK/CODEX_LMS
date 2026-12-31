"""Build and verify an unencrypted OpenSSH Ed25519 private key (throwaway sample only)."""

import base64
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_c import OPENSSH_KEY
from research_model import Sample, require

SEED = b"CODEX SAMPLE KEY - DO NOT USE IT"


def make_sample():
    b = OPENSSH_KEY
    s = Sample("sample_ed25519.bin", "openssh")

    s.group("OpenSSH header")
    s.add("sig", "AUTH_MAGIC", "openssh-key-v1\\0", "15-byte magic identifying OpenSSH private key v1.", b[0:15])
    s.add("len", "Cipher name length", "4 bytes", "Big-endian uint32 string length.", b[15:19])
    s.add("str", "Cipher name", "none", "Unencrypted key; do not use for real secrets.", b[19:23])
    s.add("len", "KDF name length", "4 bytes", "Big-endian uint32 string length.", b[23:27])
    s.add("str", "KDF name", "none", "No passphrase key derivation function.", b[27:31])
    s.add("len", "KDF options length", "0 bytes", "Empty options string when kdfname is none.", b[31:35])
    s.add("len", "Number of keys", "1 key", "Big-endian uint32 key count.", b[35:39])

    s.group("Public key blob")
    s.add("len", "Public blob length", "51 bytes", "Length of the ssh-ed25519 public key record.", b[39:43])
    s.add("len", "Type length", "11 bytes", "Length of 'ssh-ed25519'.", b[43:47])
    s.add("str", "Key type", "ssh-ed25519", "Public key algorithm identifier.", b[47:58])
    s.add("len", "Public key length", "32 bytes", "Ed25519 public key length.", b[58:62])
    s.add("dat", "Public key", "32-byte Ed25519 point", "Derived from the throwaway ASCII seed.", b[62:94])

    s.group("Private key section")
    s.add("len", "Private section length", "160 bytes", "Multiple of the 8-byte block size for cipher 'none'.", b[94:98])
    s.add("chk", "checkint 1", "0x12345678", "Random/sample check integer repeated to confirm decryption.", b[98:102])
    s.add("chk", "checkint 2", "0x12345678", "Must equal checkint 1 after decryption.", b[102:106])
    s.add("len", "Type length", "11 bytes", "Length of 'ssh-ed25519'.", b[106:110])
    s.add("str", "Key type", "ssh-ed25519", "Algorithm identifier repeated in private record.", b[110:121])
    s.add("len", "Public key length", "32 bytes", "Length of the embedded public key copy.", b[121:125])
    s.add("dat", "Public key copy", "32-byte Ed25519 point", "Matches the public key blob above.", b[125:157])
    s.add("len", "Private key length", "64 bytes", "Ed25519 private key stores 32-byte seed plus 32-byte public key.", b[157:161])
    s.add("str", "Throwaway seed", "CODEX SAMPLE KEY - DO NOT USE IT",
          "Deterministic 32-byte text seed showing this is not a real secret.", b[161:193])
    s.add("dat", "Public key suffix", "32-byte Ed25519 point", "Second half of the 64-byte OpenSSH Ed25519 private field.", b[193:225])
    s.add("len", "Comment length", "23 bytes", "Length of the key comment.", b[225:229])
    s.add("str", "Comment", "codex-sample-do-not-use", "Human-readable key comment.", b[229:252])
    s.add("gap", "Padding", "01 02 03 04 05 06", "Sequential 1..N bytes padding to an 8-byte boundary.", b[252:258])

    s.step("OpenSSH header", "AUTH_MAGIC opens the binary payload inside the armoured PEM block; cipher and KDF are both 'none'.")
    s.step("Public key blob", "The unencrypted header repeats the ssh-ed25519 public key so readers can extract it without a passphrase.")
    s.step("Private key section", "The two matching checkint values verify decryption, followed by the 64-byte Ed25519 private key (throwaway seed + public key), comment and 1..6 padding.")
    return s


def verify(s):
    b = bytes(s.data)
    require(b[:15] == b"openssh-key-v1\x00", "Bad AUTH_MAGIC")
    require(b[161:193] == SEED, "Seed mismatch")
    require(b[62:94] == b[125:157] == b[193:225], "Public key copies differ")
    require(b[98:102] == b[102:106], "checkint pair does not match")
    require(b[252:258] == bytes(range(1, 7)), "Bad sequential padding")
    b64 = base64.b64encode(b).decode("ascii")
    pem = "-----BEGIN OPENSSH PRIVATE KEY-----\n" + "\n".join(b64[i:i + 70] for i in range(0, len(b64), 70)) + "\n-----END OPENSSH PRIVATE KEY-----\n"
    try:
        from cryptography.hazmat.primitives import serialization
        key = serialization.load_ssh_private_key(pem.encode("ascii"), password=None)
        pub = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        require(pub == b[62:94], "cryptography derived different public key")
        print("PASS cryptography", file=sys.stderr)
    except ImportError:
        print("SKIP cryptography: module not installed", file=sys.stderr)
    if shutil.which("ssh-keygen"):
        with tempfile.TemporaryDirectory() as td:
            kp = Path(td) / "sample_ed25519"
            kp.write_text(pem, encoding="ascii")
            os.chmod(kp, 0o600)
            res = subprocess.run(["ssh-keygen", "-y", "-f", str(kp)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("codex-sample-do-not-use" in res.stdout and res.stdout.startswith("ssh-ed25519 "), "ssh-keygen output unexpected")
            print("PASS ssh-keygen -y", file=sys.stderr)
    else:
        print("SKIP ssh-keygen: command not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
