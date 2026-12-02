"""Check the lab LoRaWAN capture: the join, the session keys, every MIC, the payloads and the frame-counter rule. Needs: pip3 install cryptography
usage: lora_check.py lorawan-join.pcap APPKEY_HEX"""
import struct, sys
from cryptography.hazmat.primitives import cmac
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def aes(key, block):                                              # one AES-128 block, encrypt direction
    enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor(); return enc.update(block) + enc.finalize()


def mic(key, msg):                                                # AES-CMAC, first 4 bytes
    c = cmac.CMAC(algorithms.AES(key)); c.update(msg); return c.finalize()[:4]


def frames(path):                                                 # LoRaWAN PHY payloads: the LoRaTap header (its length is in bytes 2-3) comes off the front
    data = open(path, "rb").read(); off = 24
    while off + 16 <= len(data):
        n = struct.unpack_from("<I", data, off + 8)[0]; f = data[off + 16: off + 16 + n]
        yield f[struct.unpack_from(">H", f, 2)[0]:]; off += 16 + n


def keystream_xor(key, direction, devaddr, fcnt, payload):        # LoRaWAN encrypts the payload with AES in a counter-like mode
    out = b""
    for i in range((len(payload) + 15) // 16):
        out += aes(key, b"\x01" + bytes(4) + bytes([direction]) + devaddr + struct.pack("<I", fcnt) + b"\x00" + bytes([i + 1]))
    return bytes(a ^ b for a, b in zip(payload, out))


appkey = bytes.fromhex(sys.argv[2]); nwk = app = None; devnonce = None; last = {0: -1, 1: -1}
for n, p in enumerate(frames(sys.argv[1]), 1):
    kind = p[0] & 0xe0
    if kind == 0x00:                                              # Join Request: MHDR, JoinEUI, DevEUI, DevNonce, MIC; the MIC is keyed with the AppKey
        devnonce = p[17:19]
        print("packet %d: Join Request, DevNonce 0x%04x, MIC %s" % (n, int.from_bytes(devnonce, "little"), "ok" if mic(appkey, p[:-4]) == p[-4:] else "FAILED"))
    elif kind == 0x20:                                            # Join Accept: the server "decrypts", so the device (and this script) "encrypts" to read it
        plain = b"".join(aes(appkey, p[1 + i: 17 + i]) for i in range(0, len(p) - 1, 16))
        joinnonce, netid, devaddr = plain[0:3], plain[3:6], plain[6:10]
        ok = mic(appkey, p[:1] + plain[:-4]) == plain[-4:]
        nwk = aes(appkey, b"\x01" + joinnonce + netid + devnonce + bytes(7)); app = aes(appkey, b"\x02" + joinnonce + netid + devnonce + bytes(7))
        print("packet %d: Join Accept, MIC %s, DevAddr 0x%08x" % (n, "ok" if ok else "FAILED", int.from_bytes(devaddr, "little")))
        print("    NwkSKey %s\n    AppSKey %s" % (nwk.hex(), app.hex()))
    elif kind in (0x40, 0x60, 0x80, 0xa0):                        # data frames: MHDR, DevAddr, FCtrl, FCnt (low 16 bits), FOpts, FPort, payload, MIC
        d = (p[0] >> 5) & 1                                        # 0 = uplink, 1 = downlink
        devaddr, fcnt, fopts = p[1:5], int.from_bytes(p[6:8], "little"), p[5] & 0x0f
        b0 = b"\x49" + bytes(4) + bytes([d]) + devaddr + struct.pack("<I", fcnt) + b"\x00" + bytes([len(p) - 4])
        who = "downlink" if d else "uplink"
        if mic(nwk, b0 + p[:-4]) != p[-4:]:
            print("packet %d: %s FCnt %d: MIC FAILED, frame rejected" % (n, who, fcnt)); continue
        verdict = "fresh" if fcnt > last[d] else "REPLAY: counter %d is not above %d, frame rejected" % (fcnt, last[d])
        if fcnt > last[d]: last[d] = fcnt
        body = p[9 + fopts:-4]; port = p[8 + fopts] if len(p) > 12 + fopts else None
        text = keystream_xor(app if port else nwk, d, devaddr, fcnt, body) if body else b""
        print("packet %d: %s FCnt %d: MIC ok, %s, port %s, payload %r" % (n, who, fcnt, verdict, port, text))
