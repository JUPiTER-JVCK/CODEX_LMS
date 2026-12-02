"""Check the lab BLE capture: pairing confirm values, then link-layer decryption with a key you supply. Needs: pip3 install cryptography
usage: ble_check.py capture.pcap SHORT_TERM_KEY_HEX"""
import struct, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESCCM

def e(key, block):                          # the spec's security function e(): AES-128, key and data most significant byte first
    enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor(); return enc.update(block) + enc.finalize()

def c1(k, r, preq, pres, iat, rat, ia, ra):    # legacy pairing confirm value (Core spec Vol 3 Part H 2.2.3)
    p1 = pres + preq + bytes([rat, iat]); p2 = bytes(4) + ia + ra
    return e(k, bytes(a ^ b for a, b in zip(e(k, bytes(a ^ b for a, b in zip(r, p1))), p2)))

rev = lambda b: bytes(reversed(b))          # on the air everything is least significant byte first; the spec's numbers are the other way round

def frames(path):
    data = open(path, "rb").read(); off = 24
    while off + 16 <= len(data):
        n = struct.unpack_from("<I", data, off + 8)[0]
        yield data[off + 16: off + 16 + n]; off += 16 + n

pk = list(frames(sys.argv[1])); stk = bytes.fromhex(sys.argv[2])
ia, ra = pk[3][16:22], pk[3][22:28]                          # CONNECT_IND (frame 4): after the 10-byte phdr, 4-byte access address and 2-byte header
iat, rat = (pk[3][14] >> 6) & 1, (pk[3][14] >> 7) & 1       # TxAdd and RxAdd: 1 = random address

def smp(frame):                                              # (direction, opcode, payload after the opcode) of an unencrypted SMP PDU, or None
    flags = struct.unpack_from("<H", frame, 8)[0]; body = frame[14:-3]
    if body[0] & 3 == 2 and body[4:6] == b"\x06\x00":        # LLID 2 (L2CAP start) and channel 6 (Security Manager)
        return (flags >> 7) & 7, body[6], body[7:]

pdus = [x for x in (smp(f) for f in pk[4:]) if x]
get = lambda direction, op: next(p for d, o, p in pdus if d == direction and o == op)
preq = b"\x01" + get(2, 1); pres = b"\x02" + get(3, 2)
tk = bytes(16)                                               # Just Works: the temporary key is zero, so nothing in the confirm value is secret
for who, d in (("initiator", 2), ("responder", 3)):
    value, rand = rev(get(d, 3)), rev(get(d, 4))
    ok = c1(tk, rand, rev(preq), rev(pres), iat, rat, rev(ia), rev(ra)) == value
    print("%s confirm value matches c1(TK, random, ...): %s" % (who, ok))

# link-layer encryption: find LL_ENC_REQ / LL_ENC_RSP (control PDUs, opcode 3 and 4), then decrypt what follows
ctl = [(f, (struct.unpack_from("<H", f, 8)[0] >> 7) & 7, f[14:-3]) for f in pk[4:]]
enc_req = next(b for f, d, b in ctl if b[0] & 3 == 3 and b[2] == 3); enc_rsp = next(b for f, d, b in ctl if b[0] & 3 == 3 and b[2] == 4)
skdm, ivm = enc_req[13:21], enc_req[21:25]; skds, ivs = enc_rsp[3:11], enc_rsp[11:15]
sk = e(stk, rev(skdm + skds)); iv = ivm + ivs
counter = {2: 0, 3: 0}; started = False
for number, (f, d, b) in enumerate(ctl, start=5):
    if b[0] & 3 == 3 and b[2] == 5: started = True; continue          # LL_START_ENC_REQ is the last unencrypted PDU
    if not started: continue
    hdr, body = b[0], b[2:]
    nonce = (counter[d] | (1 << 39 if d == 2 else 0)).to_bytes(5, "little") + iv
    counter[d] += 1
    try:
        plain = AESCCM(sk, 4).decrypt(nonce, bytes(body), bytes([hdr & 0xE3]))
        print("packet %d (%s): MIC ok, plaintext %s" % (number, "phone to lock" if d == 2 else "lock to phone", plain.hex()))
        if plain[2:4] == b"\x04\x00" and plain[4] == 0x12: print("    ATT Write Request, handle 0x%04x, value %r" % (plain[5] | plain[6] << 8, plain[7:]))
    except Exception:
        print("packet %d (%s): MIC FAILED" % (number, "phone to lock" if d == 2 else "lock to phone"))
