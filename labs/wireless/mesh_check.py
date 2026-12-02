"""Check, decrypt and replay-test the lab Zigbee, Thread and Matter captures. Needs: pip3 install cryptography
usage: mesh_check.py zigbee capture.pcap NETWORK_KEY_HEX
       mesh_check.py thread capture.pcap MASTER_KEY_HEX
       mesh_check.py matter capture.pcap KEY_HEX [KEY_HEX ...]      (the keys to try for each secured message)"""
import hashlib, hmac, struct, sys
from cryptography.hazmat.primitives.ciphers.aead import AESCCM


def frames(path):
    data = open(path, "rb").read(); off = 24
    while off + 16 <= len(data):
        n = struct.unpack_from("<I", data, off + 8)[0]
        yield data[off + 16: off + 16 + n]; off += 16 + n


def open_ccm(key, mic_len, nonce, body, aad):
    """AES-CCM decrypt and check the MIC. Returns the plaintext, or None if the MIC does not match."""
    try: return AESCCM(key, mic_len).decrypt(nonce, bytes(body), bytes(aad))
    except Exception: return None


def zigbee(pk, key):
    last = {}                                                    # highest frame counter accepted from each source
    for n, f in enumerate(pk, 1):
        if len(f) < 48 or f[9:11] != b"\x48\x02": continue       # a data frame with a secured network header (frame control 0x0248)
        nwk, aux, body = f[9:17], f[17:31], f[31:-2]             # network header, auxiliary security header, encrypted payload + 4-byte MIC (then the 2-byte FCS)
        counter = int.from_bytes(aux[1:5], "little"); src = nwk[4:6].hex()
        # the security level is 0 on the air and 5 in the nonce and in the authenticated header, so patch the control byte to 0x2d
        plain = open_ccm(key, 4, aux[5:13] + aux[1:5] + b"\x2d", body, nwk + b"\x2d" + aux[1:])
        if plain is None: print("packet %d: MIC FAILED" % n); continue
        verdict = "fresh" if counter > last.get(src, -1) else "REPLAY: counter %d is not above %d" % (counter, last[src])
        last[src] = max(last.get(src, -1), counter)
        print("packet %d: MIC ok, frame counter %d (%s), plaintext %s" % (n, counter, verdict, plain.hex()))


def thread(pk, master):
    seen = {}
    for n, f in enumerate(pk, 1):
        o = 5 + (8 if (f[1] >> 2) & 3 == 3 else 2) + 8           # MAC header length: frame control, sequence, PAN, destination (2 or 8 bytes), 8-byte source
        if f[o + 41: o + 45] != b"\x4d\x4c\x4d\x4c": continue   # 6LoWPAN byte, IPv6 header, then UDP ports 19788 -> 19788 (0x4d4c twice)
        m = o + 49                                               # the MLE message: security suite, auxiliary header, ciphertext + 4-byte MIC, then the 2-byte FCS
        aux, body = f[m + 1: m + 11], f[m + 11: -2]
        seq = struct.unpack(">I", aux[5:9])[0]
        mle_key = hmac.new(master, struct.pack(">I", seq) + b"Thread", hashlib.sha256).digest()[:16]     # first half: MLE key (second half: MAC key)
        src64 = bytes(reversed(f[o - 8: o])); counter = int.from_bytes(aux[1:5], "little")
        plain = open_ccm(mle_key, 4, src64 + struct.pack(">I", counter) + b"\x05", body, f[o + 9: o + 41] + aux)   # AAD: source and destination IPv6 addresses + auxiliary header
        if plain is None: print("packet %d: MIC FAILED" % n); continue
        tlvs, i = [], 1
        while i + 2 <= len(plain): tlvs.append(plain[i]); i += 2 + plain[i + 1]
        verdict = "fresh" if counter > seen.get(src64, -1) else "REPLAY: counter %d already seen" % counter
        seen[src64] = max(seen.get(src64, -1), counter)
        print("packet %d: MIC ok, MLE counter %d (%s), command %d, TLV types %s" % (n, counter, verdict, plain[0], tlvs))


def matter(pk, keys):
    for n, f in enumerate(pk, 1):
        hdr, session = f[62:70], int.from_bytes(f[63:65], "little")
        if session == 0: print("packet %d: unsecured session, exchange opcode 0x%02x, readable by anyone" % (n, f[71])); continue
        nonce = hdr[3:4] + hdr[4:8] + bytes(8)                  # security flags, message counter, source node ID (zero in this lab)
        for i, key in enumerate(keys):
            plain = open_ccm(key, 16, nonce, f[70:], hdr)       # 16-byte MIC; the whole message header is authenticated
            if plain is not None:
                print("packet %d: MIC ok with key %d, session %d, counter %d, protocol 0x%04x opcode 0x%02x, application data %s" % (n, i + 1, session, int.from_bytes(hdr[4:8], "little"), int.from_bytes(plain[4:6], "little"), plain[1], plain[(10 if plain[0] & 2 else 6):].hex())); break
        else: print("packet %d: MIC FAILED with every key given" % n)


if len(sys.argv) < 4 or sys.argv[1] not in ("zigbee", "thread", "matter"): sys.exit(__doc__)
pk = list(frames(sys.argv[2])); keys = [bytes.fromhex(k) for k in sys.argv[3:]]
{"zigbee": zigbee, "thread": thread, "matter": matter}[sys.argv[1]](pk, keys if sys.argv[1] == "matter" else keys[0])
