#!/usr/bin/env python3
"""Build the wireless lab captures: labs/wireless/*.pcap plus labs/wireless/manifest.json.

Every capture is synthetic and deterministic: made-up addresses, made-up keys that are printed in the book,
and real cryptography (needs the `cryptography` package), so Wireshark can verify and decrypt them.
Each packet carries a field map (offset, length, label, optional Wireshark field name) that the page uses to
colour the hex view; test/wireless.py checks every mapped field against what tshark itself reports.

usage: python3 tools/wireless_caps.py [outdir]      (default: labs/wireless)
"""
import hashlib, hmac, json, os, struct, sys

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESCCM
from cryptography.hazmat.primitives.cmac import CMAC
from cryptography.hazmat.primitives.keywrap import aes_key_wrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T0 = 1780000000          # 2026-05-28, so timestamps are plausible and fixed

# ---------------------------------------------------------------- byte helpers
def u8(v): return bytes([v & 255])
def le16(v): return struct.pack('<H', v)
def le32(v): return struct.pack('<I', v)
def le64(v): return struct.pack('<Q', v)
def be16(v): return struct.pack('>H', v)
def be32(v): return struct.pack('>I', v)
def mac(s): return bytes(int(x, 16) for x in s.split(':'))
def hx(s): return bytes.fromhex(s.replace(' ', '').replace(':', ''))
def rev_(b): return bytes(reversed(b))
def xor(a, b): return bytes(x ^ y for x, y in zip(a, b))

def aes_ecb(key, block): e = Cipher(algorithms.AES(key), modes.ECB()).encryptor(); return e.update(block) + e.finalize()
def aes_ecb_dec(key, block): e = Cipher(algorithms.AES(key), modes.ECB()).decryptor(); return e.update(block) + e.finalize()
def ccm(key, nonce, aad, plain, tag): return AESCCM(key, tag).encrypt(nonce, plain, aad)   # ciphertext || tag
def cmac(key, msg): c = CMAC(algorithms.AES(key)); c.update(msg); return c.finalize()
def csum16(b):
    if len(b) % 2: b += b'\0'
    s = sum(struct.unpack('>%dH' % (len(b) // 2), b))
    while s >> 16: s = (s & 0xffff) + (s >> 16)
    return (~s) & 0xffff


class Frame:
    """Bytes plus a field map. layer() starts a protocol layer; put() appends bytes and names them."""
    def __init__(self, label='', summary=''):
        self.b = bytearray(); self.layers = []; self.label = label; self.summary = summary; self.t = 0.0

    def layer(self, name, title):
        self.layers.append({'name': name, 'title': title, 'off': len(self.b), 'len': 0, 'fields': []}); return self

    def put(self, data, label, ws=None, enc=False):
        data = bytes(data)
        if not data: return self
        self.layers[-1]['fields'].append({'off': len(self.b), 'len': len(data), 'label': label, **({'ws': ws} if ws else {}), **({'enc': 1} if enc else {})})
        self.b += data; return self

    def raw(self, data, label=None):
        return self.put(data, label or 'data')

    def done(self):
        for i, l in enumerate(self.layers):
            end = self.layers[i + 1]['off'] if i + 1 < len(self.layers) else len(self.b)
            l['len'] = end - l['off']
        return self


def llc(f, ethertype, name):
    f.put(u8(0xaa), 'LLC DSAP 0xaa (SNAP)', 'llc.dsap').put(u8(0xaa), 'LLC SSAP 0xaa (SNAP)', 'llc.ssap').put(u8(3), 'LLC control 0x03 (unnumbered information)', 'llc.control')
    f.put(b'\0\0\0', 'SNAP organisation code 00:00:00 (an EtherType follows)', 'llc.oui').put(be16(ethertype), 'EtherType 0x%04x = %s' % (ethertype, name), 'llc.type')


def ipv4_udp(src, dst, sp, dp, payload, ident=1):
    s = bytes(int(x) for x in src.split('.')); d = bytes(int(x) for x in dst.split('.'))
    udp_len = 8 + len(payload)
    hdr = b'\x45\x00' + be16(20 + udp_len) + be16(ident) + b'\x40\x00' + b'\x40\x11' + b'\0\0' + s + d
    hdr = hdr[:10] + be16(csum16(hdr)) + hdr[12:]
    pseudo = s + d + b'\0\x11' + be16(udp_len)
    u = be16(sp) + be16(dp) + be16(udp_len) + b'\0\0' + payload
    return hdr, u[:6] + be16(csum16(pseudo + u) or 0xffff) + u[8:]


class Capture:
    def __init__(self, id, title, linktype, desc=''):
        self.id = id; self.title = title; self.linktype = linktype; self.desc = desc; self.frames = []; self.t = T0 + 0.0

    def add(self, f, dt=0.05):
        self.t += dt; f.t = round(self.t, 6); self.frames.append(f.done()); return f

    def pcap(self):
        out = struct.pack('<IHHiIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, self.linktype)
        for f in self.frames:
            sec = int(f.t); us = int(round((f.t - sec) * 1e6))
            out += struct.pack('<IIII', sec, us, len(f.b), len(f.b)) + bytes(f.b)
        return out

    def meta(self):
        return {'id': self.id, 'title': self.title, 'linktype': self.linktype, 'desc': self.desc,
                'packets': [{'t': f.t, 'label': f.label, 'summary': f.summary, 'len': len(f.b), 'layers': f.layers} for f in self.frames]}


# ================================================================= Wi-Fi (802.11)
SSID = b'LabNet'
PASSPHRASE = 'Lab-Only-Passphrase-1'
AP = mac('02:00:5e:10:00:01')        # locally administered addresses (bit 1 of the first byte): made up
STA = mac('02:00:5e:10:00:02')
STA2 = mac('02:00:5e:10:00:03')
ANONCE = hashlib.sha256(b'lab anonce').digest()
SNONCE = hashlib.sha256(b'lab snonce').digest()


def pmk_of(pw=PASSPHRASE, ssid=SSID): return hashlib.pbkdf2_hmac('sha1', pw.encode(), ssid, 4096, 32)


def prf(key, label, data, nbytes):
    out = b''; i = 0
    while len(out) < nbytes:
        out += hmac.new(key, label + b'\0' + data + bytes([i]), hashlib.sha1).digest(); i += 1
    return out[:nbytes]


def ptk_of(pmk, aa, spa, anonce, snonce):
    data = min(aa, spa) + max(aa, spa) + min(anonce, snonce) + max(anonce, snonce)
    return prf(pmk, b'Pairwise key expansion', data, 48)       # KCK 16 | KEK 16 | TK 16


PMK = pmk_of(); PTK = ptk_of(PMK, AP, STA, ANONCE, SNONCE); KCK, KEK, TK = PTK[:16], PTK[16:32], PTK[32:]
GTK = hashlib.sha256(b'lab gtk').digest()[:16]


def ie(i, body): return bytes([i, len(body)]) + body


RSN_IE = ie(48, le16(1) + hx('000fac04') + le16(1) + hx('000fac04') + le16(1) + hx('000fac02') + le16(0x0080))   # CCMP, PSK, MFP capable


def radiotap(f):
    return f.layer('radiotap', 'Radiotap header (capture metadata, not sent over the air)').put(hx('00 00 08 00 00 00 00 00'), 'Radiotap header: version 0, length 8, no optional fields')


def dot11(f, fc0, fc1, a1, a2, a3, seq, dur=0, title='IEEE 802.11'):
    f.layer('wlan', title)
    f.put(u8(fc0) + u8(fc1), 'Frame Control (type, subtype, flags)', 'wlan.fc')
    f.put(le16(dur), 'Duration', 'wlan.duration')
    f.put(a1, 'Address 1 (receiver)'); f.put(a2, 'Address 2 (transmitter)'); f.put(a3, 'Address 3')
    f.put(le16(seq << 4), 'Sequence control (sequence number %d, fragment 0)' % seq, 'wlan.seq')


def beacon(seq, ts):
    f = Frame('Beacon', 'Beacon LabNet, WPA2-PSK (CCMP), MFP capable'); radiotap(f)
    dot11(f, 0x80, 0x00, b'\xff' * 6, AP, AP, seq, title='IEEE 802.11 Beacon frame')
    f.layer('wlan.mgt', 'IEEE 802.11 wireless management: Beacon')
    f.put(le64(ts), 'Timestamp (microseconds, the AP clock)', 'wlan.fixed.timestamp')
    f.put(le16(100), 'Beacon interval: 100 TU (102.4 ms)', 'wlan.fixed.beacon')
    f.put(le16(0x0411), 'Capability information: ESS, Privacy (encryption required), short slot', 'wlan.fixed.capabilities')
    f.put(ie(0, SSID), 'Tag: SSID = "LabNet"', 'wlan.tag')
    f.put(ie(1, hx('8c129824b048606c')), 'Tag: supported rates', 'wlan.tag')
    f.put(ie(3, b'\x06'), 'Tag: DS parameter set, channel 6', 'wlan.tag')
    f.put(RSN_IE, 'Tag: RSN (WPA2): group CCMP, pairwise CCMP, AKM PSK, capabilities 0x0080 = MFP capable', 'wlan.tag')
    return f


def eapol_key(info, replay, nonce, mic, keydata=b'', rsc=b'\0' * 8):
    body = (u8(2) + be16(info) + be16(16) + replay.to_bytes(8, 'big') + nonce + b'\0' * 16 + rsc + b'\0' * 8 + mic + be16(len(keydata)) + keydata)
    return u8(2) + u8(3) + be16(len(body)) + body


def eapol_fields(f, info, replay, nonce, mic, keydata, enc_keydata=False):
    f.put(u8(2), 'EAPOL version 2 (802.1X-2004)', 'eapol.version'); f.put(u8(3), 'EAPOL type 3 = Key', 'eapol.type')
    f.put(be16(1 + 2 + 2 + 8 + 32 + 16 + 8 + 8 + 16 + 2 + len(keydata)), 'EAPOL body length', 'eapol.len')
    f.put(u8(2), 'Key descriptor type 2 = IEEE 802.11 (RSN)', 'eapol.keydes.type')
    f.put(be16(info), 'Key information (version, pairwise, install, ack, MIC, secure, encrypted key data)', 'wlan_rsna_eapol.keydes.key_info')
    f.put(be16(16), 'Key length 16 (CCMP temporal key)', 'eapol.keydes.key_len')
    f.put(replay.to_bytes(8, 'big'), 'Replay counter %d' % replay, 'eapol.keydes.replay_counter')
    f.put(nonce, 'Key nonce (the ANonce from the AP, or the SNonce from the client)', 'wlan_rsna_eapol.keydes.nonce')
    f.put(b'\0' * 16, 'Key IV (unused in RSN)', 'eapol.keydes.key_iv')
    f.put(b'\0' * 8, 'Receive sequence counter', 'wlan_rsna_eapol.keydes.rsc')
    f.put(b'\0' * 8, 'Key ID (reserved)', 'wlan_rsna_eapol.keydes.id')
    f.put(mic, 'Key MIC: HMAC-SHA1 under the KCK, first 16 bytes' if any(mic) else 'Key MIC (all zero: the AP has no KCK to prove yet)', 'wlan_rsna_eapol.keydes.mic')
    f.put(be16(len(keydata)), 'Key data length', 'wlan_rsna_eapol.keydes.data_len')
    if keydata:
        f.put(keydata, 'Key data' + (' (encrypted with the KEK by AES key wrap: holds the group key)' if enc_keydata else ''), 'wlan_rsna_eapol.keydes.data', enc=enc_keydata)


def eapol_frame(n, seq):
    """Message n (1 to 4) of the WPA2 four-way handshake as one 802.11 data frame."""
    info = {1: 0x008a, 2: 0x010a, 3: 0x13ca, 4: 0x030a}[n]
    replay = {1: 1, 2: 1, 3: 2, 4: 2}[n]
    nonce = {1: ANONCE, 2: SNONCE, 3: ANONCE, 4: b'\0' * 32}[n]
    if n == 2: kd = RSN_IE
    elif n == 3:
        gtk_kde = hx('dd16000fac01') + u8(1) + u8(0) + GTK
        plain = RSN_IE + gtk_kde
        plain += b'\xdd' + b'\0' * ((8 - len(plain) % 8) % 8 - 1) if len(plain) % 8 else b''
        kd = aes_key_wrap(KEK, plain)
    else: kd = b''
    mic = b''
    body = eapol_key(info, replay, nonce, b'\0' * 16, kd)
    if n != 1: mic = hmac.new(KCK, body, hashlib.sha1).digest()[:16]
    else: mic = b'\0' * 16
    f = Frame('EAPOL 4-way msg %d' % n, {1: 'AP to client: here is my ANonce', 2: 'client to AP: my SNonce, proved with a MIC', 3: 'AP to client: install the key; here is the group key', 4: 'client to AP: installed, acknowledged'}[n])
    radiotap(f)
    if n in (1, 3): dot11(f, 0x08, 0x02, STA, AP, AP, seq, title='IEEE 802.11 Data (from the AP)')
    else: dot11(f, 0x08, 0x01, AP, STA, AP, seq, title='IEEE 802.11 Data (to the AP)')
    f.layer('llc', 'Logical-Link Control'); llc(f, 0x888e, '802.1X authentication')
    f.layer('eapol', '802.1X Authentication: EAPOL-Key (message %d of 4)' % n)
    eapol_fields(f, info, replay, nonce, mic, kd, enc_keydata=(n == 3))
    return f


def ccmp(tk, pn, a1, a2, a3, seq, fc0, fc1, qos, plain, mgmt=False):
    """Return (ccmp header, ciphertext||MIC) for one frame, as 802.11 CCMP does it."""
    fcm0 = fc0; fcm1 = (fc1 & ~0x38) | 0x40               # clear retry/power-mgmt/more-data, set protected
    aad = u8(fcm0) + u8(fcm1) + a1 + a2 + a3 + le16(seq << 4 & 0x000f)
    if qos is not None: aad += le16(qos & 0x000f)
    prio = 0 if qos is None else qos & 0x0f
    pnb = pn.to_bytes(6, 'big')
    nonce = u8(prio) + a2 + pnb
    hdr = bytes([pnb[5], pnb[4], 0, 0x20, pnb[3], pnb[2], pnb[1], pnb[0]])
    return hdr, ccm(tk, nonce, aad, plain, 8)


def data_frame(seq, pn, plain_ip, to_ap=True, qos_tid=0):
    sa, da = (STA, AP) if to_ap else (AP, STA)
    f = Frame('Data (CCMP)', ('client to AP' if to_ap else 'AP to client') + ', encrypted under the pairwise key'); radiotap(f)
    fc0, fc1 = 0x88, 0x41 if to_ap else 0x42
    a1, a2, a3 = (AP, STA, AP) if to_ap else (STA, AP, AP)
    plain = hx('aaaa03000000') + be16(0x0800) + plain_ip
    hdr, ct = ccmp(TK, pn, a1, a2, a3, seq, fc0, fc1, qos_tid, plain)
    dot11(f, fc0, fc1, a1, a2, a3, seq, title='IEEE 802.11 QoS Data (protected)')
    f.put(le16(qos_tid), 'QoS control (TID %d)' % qos_tid, 'wlan.qos')
    f.layer('ccmp', 'CCMP parameters (the unencrypted header of the encrypted payload)')
    f.put(hdr, 'CCMP header: packet number %d, ExtIV set, key id 0' % pn, 'wlan.ccmp.extiv')
    f.layer('payload', 'Encrypted payload: LLC, IP, UDP and the 8-byte MIC')
    f.put(ct[:-8], 'Encrypted data (decrypts with the TK in Wireshark)', enc=True); f.put(ct[-8:], 'MIC: CCM authentication tag, 8 bytes')
    return f


def deauth(seq, src, dst, reason=7, protected=False, pn=0):
    f = Frame('Deauthentication' + (' (protected)' if protected else ''), ('protected: only the real AP can make this' if protected else 'unprotected: anyone can forge it') + ', reason %d' % reason); radiotap(f)
    if not protected:
        dot11(f, 0xc0, 0x00, dst, src, AP, seq, title='IEEE 802.11 Deauthentication')
        f.layer('wlan.mgt', 'IEEE 802.11 wireless management: Deauthentication'); f.put(le16(reason), 'Reason code %d (Class 3 frame received from non-associated station)' % reason, 'wlan.fixed.reason_code')
    else:
        hdr, ct = ccmp(TK, pn, dst, src, AP, seq, 0xc0, 0x00, None, le16(reason))
        dot11(f, 0xc0, 0x40, dst, src, AP, seq, title='IEEE 802.11 Deauthentication (protected)')
        f.layer('ccmp', 'CCMP parameters'); f.put(hdr, 'CCMP header: packet number %d' % pn, 'wlan.ccmp.extiv')
        f.layer('payload', 'Encrypted reason code and MIC'); f.put(ct[:-8], 'Encrypted reason code', enc=True); f.put(ct[-8:], 'MIC')
    return f


def auth_frame(seq, sta_to_ap, algo_seq):
    f = Frame('Authentication %d' % algo_seq, 'Open System authentication, step %d (not a password check)' % algo_seq); radiotap(f)
    a1, a2 = (AP, STA) if sta_to_ap else (STA, AP)
    dot11(f, 0xb0, 0x00, a1, a2, AP, seq, title='IEEE 802.11 Authentication')
    f.layer('wlan.mgt', 'IEEE 802.11 wireless management: Authentication')
    f.put(le16(0), 'Authentication algorithm 0 = Open System', 'wlan.fixed.auth.alg'); f.put(le16(algo_seq), 'Authentication SEQ %d' % algo_seq, 'wlan.fixed.auth_seq'); f.put(le16(0), 'Status code 0 = successful', 'wlan.fixed.status_code')
    return f


def assoc_req(seq):
    f = Frame('Association Request', 'client asks to join LabNet and states its RSN choices'); radiotap(f)
    dot11(f, 0x00, 0x00, AP, STA, AP, seq, title='IEEE 802.11 Association Request')
    f.layer('wlan.mgt', 'IEEE 802.11 wireless management: Association Request')
    f.put(le16(0x0411), 'Capability information', 'wlan.fixed.capabilities'); f.put(le16(10), 'Listen interval', 'wlan.fixed.listen_ival')
    f.put(ie(0, SSID), 'Tag: SSID = "LabNet"', 'wlan.tag'); f.put(ie(1, hx('8c129824b048606c')), 'Tag: supported rates', 'wlan.tag')
    f.put(RSN_IE, 'Tag: RSN: the client picks CCMP and PSK from what the beacon offered', 'wlan.tag')
    return f


def assoc_resp(seq):
    f = Frame('Association Response', 'AP accepts: association ID 1'); radiotap(f)
    dot11(f, 0x10, 0x00, STA, AP, AP, seq, title='IEEE 802.11 Association Response')
    f.layer('wlan.mgt', 'IEEE 802.11 wireless management: Association Response')
    f.put(le16(0x0411), 'Capability information', 'wlan.fixed.capabilities'); f.put(le16(0), 'Status code 0 = successful', 'wlan.fixed.status_code')
    f.put(le16(0xc001), 'Association ID 1', 'wlan.fixed.aid'); f.put(ie(1, hx('8c129824b048606c')), 'Tag: supported rates', 'wlan.tag')
    return f


def build_wifi():
    c = Capture('wifi-wpa2', 'Joining a WPA2 network, and a forged deauthentication', 127,
                'A beacon, open-system authentication, association, the four-way handshake, two encrypted data frames and an unprotected deauthentication. '
                'Network LabNet, passphrase Lab-Only-Passphrase-1. In Wireshark: Edit, Preferences, Protocols, IEEE 802.11, enable decryption, add a wpa-pwd key "Lab-Only-Passphrase-1:LabNet".')
    c.add(beacon(100, 5_000_000), 0.10)
    c.add(auth_frame(1, True, 1)); c.add(auth_frame(101, False, 2)); c.add(assoc_req(2)); c.add(assoc_resp(102))
    for n, sn in ((1, 103), (2, 3), (3, 104), (4, 4)): c.add(eapol_frame(n, sn), 0.01)      # the AP counts 100, 101, ...; the client counts 1, 2, ...
    ip, udp = ipv4_udp('192.168.50.20', '192.168.50.1', 40001, 5000, b'temp=21.5C sensor=lab-7', 7)
    c.add(data_frame(5, 1, ip + udp, True), 0.20)
    ip, udp = ipv4_udp('192.168.50.1', '192.168.50.20', 5000, 40001, b'ack seq=1', 8)
    c.add(data_frame(105, 1, ip + udp, False), 0.01)
    c.add(beacon(106, 5_102_400), 0.09)
    c.add(deauth(2305, AP, STA), 0.30)
    return c


# ================================================================= Bluetooth LE
BLE_ADV_AA = 0x8e89bed6
LOCK = rev_(mac('c2:5e:10:00:00:01'))        # random static address of the peripheral ("LabLock")
PHONE = rev_(mac('d2:5e:10:00:00:02'))       # random address of the central (a phone)
CONN_AA = 0x50655d1a
CONN_CRCINIT = 0x7a3c19
BLE_TK = b'\0' * 16                    # Just Works: the temporary key is all zero
M_RAND = hashlib.sha256(b'lab mrand').digest()[:16]
S_RAND = hashlib.sha256(b'lab srand').digest()[:16]
SKD_M = hashlib.sha256(b'lab skdm').digest()[:8]; SKD_S = hashlib.sha256(b'lab skds').digest()[:8]
IV_M = hashlib.sha256(b'lab ivm').digest()[:4]; IV_S = hashlib.sha256(b'lab ivs').digest()[:4]


def rev(b): return bytes(reversed(b))


def ble_crc(data, init):
    """BLE CRC-24 (same bit order as Wireshark and scapy). init is the 24-bit value from the spec (0x555555 on advertising channels)."""
    def swap8(a): return int('{:08b}'.format(a)[::-1], 2)
    state = swap8(init & 0xff) | (swap8(init >> 8 & 0xff) << 8) | (swap8(init >> 16 & 0xff) << 16)
    for byte in data:
        for _ in range(8):
            nb = (state ^ byte) & 1; byte >>= 1; state >>= 1
            if nb: state = (state | 1 << 23) ^ 0x5a6000
    return struct.pack('<I', state)[:3]


def c1(k, r, preq, pres, iat, rat, ia, ra):
    """Legacy pairing confirm value. All arguments are the spec's numbers (most significant byte first)."""
    p1 = pres + preq + bytes([rat]) + bytes([iat]); p2 = b'\0' * 4 + ia + ra
    return aes_ecb(k, xor(aes_ecb(k, xor(r, p1)), p2))


def s1(k, r1, r2): return aes_ecb(k, r1[8:] + r2[8:])


PREQ = hx('01 03 00 01 10 01 01')       # Pairing Request: opcode, IO cap NoInputNoOutput, no OOB, AuthReq bonding only, key size 16, key distribution
PRES = hx('02 03 00 01 10 01 01')
IA, RA = PHONE, LOCK                    # initiator and responder addresses as sent over the air (least significant byte first)
MCONFIRM = c1(BLE_TK, M_RAND, rev(PREQ), rev(PRES), 1, 1, rev(IA), rev(RA))
SCONFIRM = c1(BLE_TK, S_RAND, rev(PREQ), rev(PRES), 1, 1, rev(IA), rev(RA))
STK = s1(BLE_TK, S_RAND, M_RAND)
SESSION_KEY = aes_ecb(STK, rev(SKD_M + SKD_S))
BLE_IV = IV_M + IV_S


class BLE:
    """One connection: tracks SN/NESN and the two encryption packet counters."""
    def __init__(self): self.sn = {'m': 0, 's': 0}; self.nesn = {'m': 0, 's': 0}; self.cnt = {'m': 0, 's': 0}; self.enc = False


def ble_phdr(f, channel, aa, data_dir=0):
    f.layer('btle_rf', 'Bluetooth Low Energy RF info (capture metadata)')
    flags = 0x0001 | 0x0002 | 0x0010 | 0x0400 | 0x0800 | (data_dir << 7)      # dewhitened, signal valid, reference AA valid, CRC checked and valid
    f.put(u8(channel), 'RF channel index %d (%d MHz)' % (channel, 2402 + 2 * channel), 'btle_rf.channel')
    f.put(u8(0xc8), 'Signal power: -56 dBm', 'btle_rf.signal_dbm').put(u8(0x80), 'Noise power (not reported)').put(u8(0), 'Access address offenses: 0')
    f.put(le32(aa), 'Reference access address', 'btle_rf.reference_access_address').put(le16(flags), 'Flags: dewhitened, CRC checked and valid', 'btle_rf.flags')


def ble_adv(label, summary, pdu_type, txadd, rxadd, payload, aa=BLE_ADV_AA):
    f = Frame(label, summary); ble_phdr(f, 0, aa)
    hdr = bytes([pdu_type | txadd << 6 | rxadd << 7, len(payload)])
    f.layer('btle', 'Bluetooth Low Energy Link Layer: advertising channel PDU')
    f.put(le32(aa), 'Access address 0x8e89bed6 (fixed for every advertising packet)', 'btle.access_address')
    f.put(hdr, 'PDU header: type %d (%s), TxAdd %d, RxAdd %d, length %d' % (pdu_type, label, txadd, rxadd, len(payload)), 'btle.advertising_header')
    return f, hdr


def ble_finish(f, hdr, payload, crc_init, aa_payload_fields):
    for lab, data, ws in aa_payload_fields: f.put(data, lab, ws)
    f.put(ble_crc(hdr + payload, crc_init), 'CRC-24 over the PDU (checked by the radio, not by Wireshark here)', 'btle.crc')
    return f


def build_ble():
    c = Capture('ble-pairing', 'A BLE lock: advertise, connect, pair (Just Works) and send an encrypted command', 256,
                'A peripheral "LabLock" advertises, a phone connects, they run LE legacy pairing with Just Works (temporary key all zero), '
                'start link-layer encryption with the resulting short-term key, and the phone writes one encrypted ATT command. '
                'The lab short-term key is %s. Wireshark 4.2 does not decrypt BLE link-layer packets (they show as opaque), so the chapter decrypts them with a script; newer Wireshark versions may do it themselves.' % STK.hex())
    adv = hx('02 01 06') + hx('08 09') + b'LabLock' + hx('03 03 0f 18')                # flags, complete name, 16-bit service UUID 0x180f
    f, h = ble_adv('ADV_IND', 'LabLock advertises: connectable, name and a service', 0, 1, 0, LOCK + adv)
    ble_finish(f, h, LOCK + adv, 0x555555, [('Advertiser address c2:5e:10:00:00:01 (random)', LOCK, 'btle.advertising_address'), ('Advertising data: flags, complete local name "LabLock", service UUID 0x180f', adv, 'btcommon.eir_ad.advertising_data')]); c.add(f, 0.1)
    f, h = ble_adv('SCAN_REQ', 'the phone asks for more', 3, 1, 1, PHONE + LOCK)
    ble_finish(f, h, PHONE + LOCK, 0x555555, [('Scanner address', PHONE, 'btle.scanning_address'), ('Advertiser address', LOCK, 'btle.advertising_address')]); c.add(f, 0.0003)
    sr = hx('02 0a 04')
    f, h = ble_adv('SCAN_RSP', 'LabLock answers with its transmit power', 4, 1, 0, LOCK + sr)
    ble_finish(f, h, LOCK + sr, 0x555555, [('Advertiser address', LOCK, 'btle.advertising_address'), ('Scan response data: TX power +4 dBm', sr, 'btcommon.eir_ad.advertising_data')]); c.add(f, 0.0002)
    ll = (le32(CONN_AA) + le32(CONN_CRCINIT)[:3] + u8(3) + le16(5) + le16(24) + le16(0) + le16(72) + hx('ff ff ff ff 1f') + u8(0x07 << 0 | 5))   # hop 5, sca 0 (placeholder byte below)
    ll = le32(CONN_AA) + le32(CONN_CRCINIT)[:3] + u8(3) + le16(5) + le16(24) + le16(0) + le16(72) + hx('ff ff ff ff 1f') + u8(5)
    pay = PHONE + LOCK + ll
    f, h = ble_adv('CONNECT_IND', 'the phone connects: here is everything both need to follow the link', 5, 1, 1, pay)
    ble_finish(f, h, pay, 0x555555, [('Initiator address d2:5e:10:00:00:02', PHONE, 'btle.initiator_address'), ('Advertiser address c2:5e:10:00:00:01', LOCK, 'btle.advertising_address'),
        ('Connection access address 0x%08x (every packet of this link)' % CONN_AA, le32(CONN_AA), 'btle.link_layer_data.access_address'),
        ('CRC initial value 0x%06x' % CONN_CRCINIT, le32(CONN_CRCINIT)[:3], 'btle.link_layer_data.crc_init'),
        ('Transmit window size 3 (3.75 ms)', u8(3), 'btle.link_layer_data.window_size'), ('Transmit window offset 5', le16(5), 'btle.link_layer_data.window_offset'),
        ('Connection interval 24 (30 ms)', le16(24), 'btle.link_layer_data.interval'), ('Peripheral latency 0', le16(0), 'btle.link_layer_data.latency'), ('Supervision timeout 72 (720 ms)', le16(72), 'btle.link_layer_data.timeout'),
        ('Channel map: all 37 data channels', hx('ff ff ff ff 1f'), 'btle.link_layer_data.channel_map'), ('Hop increment 5, sleep clock accuracy 0', u8(5), 'btle.link_layer_data.hop')]); c.add(f, 0.0004)

    st = BLE()
    ch_idx = [3]

    def data(label, summary, who, llid, payload, titles, encrypt=False):
        """who: 'm' (phone to lock) or 's' (lock to phone). payload is the plaintext L2CAP/control bytes."""
        o = 's' if who == 'm' else 'm'
        h0 = llid | st.nesn[who] << 2 | st.sn[who] << 3
        st.sn[who] ^= 1; st.nesn[o] ^= 1
        f = Frame(label + (' (encrypted)' if encrypt else ''), summary)
        dc = (ch_idx[0] * 5) % 37; ch_idx[0] += 1; ch = dc + 1 if dc <= 10 else dc + 2      # RF channel index of data channel dc
        ble_phdr(f, ch, CONN_AA, 2 if who == 'm' else 3)
        if encrypt:
            nonce = (st.cnt[who] | (1 if who == 'm' else 0) << 39).to_bytes(5, 'little') + BLE_IV
            st.cnt[who] += 1
            body = ccm(SESSION_KEY, nonce, bytes([h0 & 0xe3]), payload, 4)
        else: body = payload
        hdr = bytes([h0, len(body)])
        f.layer('btle', 'Bluetooth Low Energy Link Layer: data channel PDU')
        f.put(le32(CONN_AA), 'Access address 0x%08x (this connection)' % CONN_AA, 'btle.access_address')
        f.put(hdr, 'Data header: LLID %d (%s), NESN %d, SN %d, MD 0, length %d' % (llid, {1: 'continuation', 2: 'L2CAP start', 3: 'control'}[llid], h0 >> 2 & 1, h0 >> 3 & 1, len(body)), 'btle.data_header')
        if encrypt:
            f.put(body[:-4], 'Encrypted payload (L2CAP and ATT inside)', enc=True); f.put(body[-4:], 'MIC: AES-CCM tag, 4 bytes')
        else:
            for t_ in titles: f.put(t_[1], t_[0], t_[2] if len(t_) > 2 else None)
        f.put(ble_crc(hdr + body, CONN_CRCINIT), 'CRC-24', 'btle.crc')
        c.add(f, 0.03)

    def l2(cid, payload): return le16(len(payload)) + le16(cid) + payload
    def smp(label, summary, who, code, body, notes):
        pdu = l2(6, u8(code) + body)
        data(label, summary, who, 2, pdu, [('L2CAP length %d' % (len(body) + 1), pdu[:2], 'btl2cap.length'), ('L2CAP channel 0x0006 = Security Manager', pdu[2:4], 'btl2cap.cid'), ('SMP opcode 0x%02x' % code, pdu[4:5], 'btsmp.opcode')] + notes(pdu))

    smp('SMP Pairing Request', 'phone: I have no display and no keyboard, bonding only, no MITM protection', 'm', 1, PREQ[1:], lambda p: [('IO capability 3 = NoInputNoOutput (forces Just Works)', p[5:6], 'btsmp.io_capability'), ('OOB data flag 0: none', p[6:7], 'btsmp.oob_data_flags'), ('AuthReq 0x01: bonding, no MITM, no Secure Connections', p[7:8], 'btsmp.authreq'), ('Maximum encryption key size 16', p[8:9], 'btsmp.max_enc_key_size'), ('Initiator key distribution: EncKey', p[9:10], 'btsmp.key_dist_enc'), ('Responder key distribution: EncKey', p[10:11], 'btsmp.key_dist_enc')])
    smp('SMP Pairing Response', 'lock: agreed', 's', 2, PRES[1:], lambda p: [('IO capability 3 = NoInputNoOutput', p[5:6], 'btsmp.io_capability'), ('OOB data flag 0: none', p[6:7], 'btsmp.oob_data_flags'), ('AuthReq 0x01: bonding', p[7:8], 'btsmp.authreq'), ('Maximum encryption key size 16', p[8:9], 'btsmp.max_enc_key_size'), ('Initiator key distribution: EncKey', p[9:10], 'btsmp.key_dist_enc'), ('Responder key distribution: EncKey', p[10:11], 'btsmp.key_dist_enc')])
    smp('SMP Pairing Confirm', 'phone commits to its random value: c1(TK, Mrand, ...)', 'm', 3, rev(MCONFIRM), lambda p: [('Confirm value (16 bytes)', p[5:21], 'btsmp.cfm_value')])
    smp('SMP Pairing Confirm', 'lock commits to its random value', 's', 3, rev(SCONFIRM), lambda p: [('Confirm value (16 bytes)', p[5:21], 'btsmp.cfm_value')])
    smp('SMP Pairing Random', 'phone reveals Mrand: the lock can now check the commitment', 'm', 4, rev(M_RAND), lambda p: [('Random value Mrand (16 bytes)', p[5:21], 'btsmp.random_value')])
    smp('SMP Pairing Random', 'lock reveals Srand; both now compute STK = s1(BLE_TK, Srand, Mrand)', 's', 4, rev(S_RAND), lambda p: [('Random value Srand (16 bytes)', p[5:21], 'btsmp.random_value')])
    data('LL_ENC_REQ', 'phone: start encryption (Rand and EDIV are zero because this is the STK)', 'm', 3, u8(3) + b'\0' * 8 + b'\0\0' + SKD_M + IV_M,
         [('Control opcode 0x03 = LL_ENC_REQ', u8(3), 'btle.control_opcode'), ('Rand (zero for an STK)', b'\0' * 8, 'btle.control.random_number'), ('EDIV (zero for an STK)', b'\0\0', 'btle.control.encrypted_diversifier'), ('SKDm: half of the session key diversifier', SKD_M), ('IVm: half of the nonce IV', IV_M)])
    data('LL_ENC_RSP', 'lock: here are my halves, SKDs and IVs', 's', 3, u8(4) + SKD_S + IV_S,
         [('Control opcode 0x04 = LL_ENC_RSP', u8(4), 'btle.control_opcode'), ('SKDs', SKD_S), ('IVs', IV_S)])
    data('LL_START_ENC_REQ', 'lock: I am ready (still unencrypted)', 's', 3, u8(5), [('Control opcode 0x05 = LL_START_ENC_REQ', u8(5), 'btle.control_opcode')])
    data('LL_START_ENC_RSP', 'phone: first encrypted packet of the link', 'm', 3, u8(6), [], encrypt=True)
    data('LL_START_ENC_RSP', 'lock: encrypted too; the link is now protected', 's', 3, u8(6), [], encrypt=True)
    att = l2(4, hx('12 12 00') + b'\x01UNLOCK')       # ATT Write Request, handle 0x0012, value 01 "UNLOCK"
    data('ATT Write Request', 'phone writes the command "UNLOCK" to handle 0x0012', 'm', 2, att, [], encrypt=True)
    data('ATT Write Response', 'lock confirms', 's', 2, l2(4, u8(0x13)), [], encrypt=True)
    return c


# ================================================================= IEEE 802.15.4 and Zigbee
ZB_PAN = 0x1a2b
ZB_COORD16, ZB_NODE16 = 0x0000, 0x3c4d
ZB_COORD64 = mac('00:12:4b:00:00:00:00:01'); ZB_NODE64 = mac('00:12:4b:00:00:00:00:02')       # displayed MSB first
ZB_NWK_KEY = hashlib.sha256(b'lab zigbee network key').digest()[:16]


def crc16_kermit(data):
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8): crc = (crc >> 1) ^ 0x8408 if crc & 1 else crc >> 1
    return struct.pack('<H', crc)


def wpan(label, summary, fcf, seq, addr_fields, body_fields, title):
    """One 802.15.4 frame with FCS. addr_fields and body_fields are (label, bytes, ws) lists."""
    f = Frame(label, summary)
    f.layer('wpan', title)
    f.put(le16(fcf), 'Frame control 0x%04x (type, security, ack request, PAN compression, addressing modes)' % fcf, 'wpan.frame_type')
    f.put(u8(seq), 'Sequence number %d' % seq, 'wpan.seq_no')
    for lab, data, ws in addr_fields: f.put(data, lab, ws)
    return f


def wpan_finish(f, extra_layers_start=None):
    f.put(crc16_kermit(bytes(f.b)), 'Frame check sequence: CRC-16 over the whole MAC frame', 'wpan.fcs')
    return f


def zb_beacon_req(seq):
    f = Frame('Beacon Request', 'a new device asks: which Zigbee networks are here?')
    f.layer('wpan', 'IEEE 802.15.4 MAC command')
    f.put(le16(0x0803), 'Frame control: command frame, destination short address, no source', 'wpan.frame_type').put(u8(seq), 'Sequence number', 'wpan.seq_no')
    f.put(le16(0xffff), 'Destination PAN ffff (any)', 'wpan.dst_pan').put(le16(0xffff), 'Destination 0xffff (broadcast)', 'wpan.dst16').put(u8(7), 'MAC command 0x07 = Beacon Request', 'wpan.cmd')
    return wpan_finish(f)


def zb_beacon(seq):
    f = Frame('Beacon', 'coordinator answers: Zigbee PRO network, extended PAN ID, joining allowed')
    f.layer('wpan', 'IEEE 802.15.4 beacon')
    f.put(le16(0x8000), 'Frame control: beacon, short source address', 'wpan.frame_type').put(u8(seq), 'Sequence number', 'wpan.seq_no')
    f.put(le16(ZB_PAN), 'Source PAN 0x1a2b', 'wpan.src_pan').put(le16(ZB_COORD16), 'Source address 0x0000 (the coordinator)', 'wpan.src16')
    f.put(le16(0xcfff), 'Superframe: beacon order 15, PAN coordinator, association permit', 'wpan.superframe_order').put(u8(0), 'GTS: none').put(u8(0), 'Pending addresses: none')
    f.layer('zbee_beacon', 'ZigBee beacon payload')
    f.put(u8(0), 'Protocol ID 0 = Zigbee', 'zbee_beacon.protocol').put(u8(0x22) + u8(0xc7), 'Stack profile 2 (Zigbee PRO) and protocol version 2; router capacity yes, depth 0, end-device capacity yes', 'zbee_beacon.profile')
    f.put(rev_(mac('de:ad:be:ef:00:00:00:01')), 'Extended PAN ID', 'zbee_beacon.ext_panid').put(b'\xff\xff\xff', 'TX offset (unused)', 'zbee_beacon.tx_offset').put(u8(0), 'Network update ID 0', 'zbee_beacon.update_id')
    return wpan_finish(f)


def zb_assoc_req(seq):
    f = Frame('Association Request', 'the device asks to join PAN 0x1a2b')
    f.layer('wpan', 'IEEE 802.15.4 MAC command')
    f.put(le16(0xc823), 'Frame control: command, ack request, short destination, long source', 'wpan.frame_type').put(u8(seq), 'Sequence number', 'wpan.seq_no')
    f.put(le16(ZB_PAN), 'Destination PAN', 'wpan.dst_pan').put(le16(ZB_COORD16), 'Destination 0x0000', 'wpan.dst16').put(le16(0xffff), 'Source PAN ffff (not on a network yet)', 'wpan.src_pan').put(rev_(ZB_NODE64), 'Source: the device\'s 64-bit address', 'wpan.src64')
    f.put(u8(1), 'MAC command 0x01 = Association Request', 'wpan.cmd').put(u8(0x8e), 'Capability information: router-capable, mains powered, security capable, allocate address', 'wpan.cinfo')
    return wpan_finish(f)


def zb_assoc_resp(seq):
    f = Frame('Association Response', 'coordinator assigns the short address 0x3c4d')
    f.layer('wpan', 'IEEE 802.15.4 MAC command')
    f.put(le16(0xcc63), 'Frame control: command, ack request, PAN compression, long destination, long source', 'wpan.frame_type').put(u8(seq), 'Sequence number', 'wpan.seq_no')
    f.put(le16(ZB_PAN), 'Destination PAN', 'wpan.dst_pan').put(rev_(ZB_NODE64), 'Destination: the device', 'wpan.dst64').put(rev_(ZB_COORD64), 'Source: the coordinator', 'wpan.src64')
    f.put(u8(2), 'MAC command 0x02 = Association Response', 'wpan.cmd').put(le16(ZB_NODE16), 'Assigned short address 0x3c4d').put(u8(0), 'Status 0 = success')
    return wpan_finish(f)


def zb_data(label, summary, seq, nwk_seq, counter, zcl_seq, aps_ctr, replay=False):
    """A Zigbee NWK data frame, secured with the network key (AES-CCM*, level 5: encrypted with a 4-byte MIC)."""
    f = Frame(label, summary)
    f.layer('wpan', 'IEEE 802.15.4 data frame')
    f.put(le16(0x8861), 'Frame control: data, ack request, PAN compression, short addresses', 'wpan.frame_type').put(u8(seq), 'Sequence number', 'wpan.seq_no')
    f.put(le16(ZB_PAN), 'Destination PAN', 'wpan.dst_pan').put(le16(ZB_COORD16), 'Destination 0x0000', 'wpan.dst16').put(le16(ZB_NODE16), 'Source 0x3c4d', 'wpan.src16')
    nwk = le16(0x0248) + le16(ZB_COORD16) + le16(ZB_NODE16) + u8(30) + u8(nwk_seq)       # data, version 2, discover route, security on
    aux_air = u8(0x28) + le32(counter) + rev_(ZB_NODE64) + u8(0)                         # level field is 0 on the air, 5 in the nonce and AAD
    aux_calc = u8(0x2d) + aux_air[1:]
    plain = (u8(0x00) + u8(1) + le16(0x0006) + le16(0x0104) + u8(1) + u8(aps_ctr)          # APS data frame: endpoint 1, On/Off cluster, Home Automation profile
             + u8(0x01) + u8(zcl_seq) + u8(0x02))                                          # ZCL: cluster-specific command 0x02 = Toggle
    nonce = rev_(ZB_NODE64) + le32(counter) + u8(0x2d)
    body = ccm(ZB_NWK_KEY, nonce, nwk + aux_calc, plain, 4)
    f.layer('zbee_nwk', 'ZigBee network layer (secured)')
    f.put(le16(0x0248), 'NWK frame control: data, protocol version 2, discover route, security enabled', 'zbee_nwk.frame_type').put(le16(ZB_COORD16), 'Destination 0x0000', 'zbee_nwk.dst').put(le16(ZB_NODE16), 'Source 0x3c4d', 'zbee_nwk.src')
    f.put(u8(30), 'Radius 30', 'zbee_nwk.radius').put(u8(nwk_seq), 'NWK sequence number %d' % nwk_seq, 'zbee_nwk.seqno')
    f.layer('zbee_sec', 'ZigBee security header (auxiliary)')
    f.put(u8(0x28), 'Security control 0x28: level on air 0 (the stack uses 5), key = network key, extended nonce', 'zbee_nwk.aux.sc' if False else None)
    f.put(le32(counter), 'Frame counter %d: the receiver drops anything not above the last one it saw' % counter, 'zbee.sec.counter')
    f.put(rev_(ZB_NODE64), 'Source address (64-bit, used in the nonce)', 'zbee.sec.src64').put(u8(0), 'Key sequence number 0', 'zbee.sec.key_seqno')
    f.layer('payload', 'Encrypted APS and ZCL, then the 4-byte MIC')
    f.put(body[:-4], 'Encrypted: APS header, ZCL header, command', enc=True).put(body[-4:], 'MIC (AES-CCM* tag)')
    return wpan_finish(f)


def build_zigbee():
    c = Capture('zigbee-join', 'A Zigbee device joins and sends a secured command, which an attacker then replays', 195,
                'Beacon request and beacon, association, then two network-encrypted On/Off Toggle commands (frame counters 1000 and 1001) and a replay of the first. '
                'Lab network key %s: in Wireshark, Preferences, Protocols, ZigBee, add it under pre-configured keys.' % ZB_NWK_KEY.hex())
    c.add(zb_beacon_req(1), 0.1); c.add(zb_beacon(7), 0.01); c.add(zb_assoc_req(2), 0.2); c.add(zb_assoc_resp(8), 0.05)
    c.add(zb_data('NWK data (secured)', 'Toggle, frame counter 1000', 3, 41, 1000, 1, 1), 1.0)
    c.add(zb_data('NWK data (secured)', 'Toggle, frame counter 1001', 4, 42, 1001, 2, 2), 2.0)
    c.add(zb_data('NWK data (secured)', 'A copy of the first command, heard again 20 seconds later: same counter 1000', 3, 41, 1000, 1, 1), 20.0)
    return c


# ================================================================= Thread (MLE over 6LoWPAN over 802.15.4)
TH_PAN = 0xface
TH_A64 = mac('00:12:4b:00:00:00:10:01'); TH_B64 = mac('00:12:4b:00:00:00:10:02')
TH_MASTER = hashlib.sha256(b'lab thread master key').digest()[:16]
TH_SEQ = 0


def thread_keys(master, seq):
    d = hmac.new(master, be32(seq) + b'Thread', hashlib.sha256).digest()
    return d[:16], d[16:]          # MLE key, MAC key


TH_MLE_KEY, TH_MAC_KEY = thread_keys(TH_MASTER, TH_SEQ)


def ll_addr(eui):
    return b'\xfe\x80' + b'\0' * 6 + bytes([eui[0] ^ 2]) + eui[1:]


def ipv6_udp(src, dst, sp, dp, payload):
    ulen = 8 + len(payload)
    udp = be16(sp) + be16(dp) + be16(ulen) + b'\0\0' + payload
    pseudo = src + dst + be32(ulen) + b'\0\0\0\x11'
    udp = udp[:6] + be16(csum16(pseudo + udp) or 0xffff) + udp[8:]
    return b'\x60\0\0\0' + be16(ulen) + b'\x11\xff' + src + dst, udp


def mle_tlv(t, v): return u8(t) + u8(len(v)) + v


def thread_mle(label, summary, seq, src64, dst64, counter, command, tlvs, mle_counter):
    src, dst = ll_addr(src64), (ll_addr(dst64) if dst64 else b'\xff\x02' + b'\0' * 13 + b'\x02')
    aux = u8(0x15) + le32(mle_counter) + be32(TH_SEQ) + u8((TH_SEQ & 0x7f) + 1)
    plain = u8(command) + b''.join(tlvs)
    nonce = src64 + be32(mle_counter) + u8(5)
    body = ccm(TH_MLE_KEY, nonce, src + dst + aux, plain, 4)
    mle = u8(0) + aux + body
    ip6, udp = ipv6_udp(src, dst, 19788, 19788, mle)
    f = Frame(label, summary)
    f.layer('wpan', 'IEEE 802.15.4 data frame (MAC security left off in this lab, see the chapter)')
    fcf = 0x0001 | 0x40 | 0x1000 | (0x0c00 if dst64 else 0x0800) | 0xc000
    f.put(le16(fcf), 'Frame control: data, PAN compression, 2006 frame version, long source address', 'wpan.frame_type').put(u8(seq), 'Sequence number', 'wpan.seq_no')
    f.put(le16(TH_PAN), 'PAN ID 0xface', 'wpan.dst_pan')
    f.put(rev_(dst64) if dst64 else le16(0xffff), 'Destination %s' % ('(the neighbour, 64-bit)' if dst64 else '0xffff: broadcast'), 'wpan.dst64' if dst64 else 'wpan.dst16')
    f.put(rev_(src64), 'Source (64-bit extended address)', 'wpan.src64')
    f.layer('6lowpan', '6LoWPAN: IPv6 header carried uncompressed')
    f.put(u8(0x41), 'Dispatch 0x41 = uncompressed IPv6 follows', '6lowpan.pattern')
    f.layer('ipv6', 'Internet Protocol Version 6')
    f.put(ip6[:4], 'Version 6, traffic class 0, flow label 0').put(ip6[4:6], 'Payload length %d' % len(udp), 'ipv6.plen').put(ip6[6:7], 'Next header 17 = UDP', 'ipv6.nxt').put(ip6[7:8], 'Hop limit 255', 'ipv6.hlim')
    f.put(src, 'Source %s: link-local, built from the 64-bit address' % ('fe80::' ), 'ipv6.src').put(dst, 'Destination %s' % ('the neighbour' if dst64 else 'ff02::2: all link-local routers'), 'ipv6.dst')
    f.layer('udp', 'User Datagram Protocol, port 19788 (MLE)')
    f.put(udp[0:2], 'Source port 19788', 'udp.srcport').put(udp[2:4], 'Destination port 19788', 'udp.dstport').put(udp[4:6], 'Length', 'udp.length').put(udp[6:8], 'Checksum (mandatory over IPv6)', 'udp.checksum')
    f.layer('mle', 'Mesh Link Establishment')
    f.put(u8(0), 'Security suite 0: IEEE 802.15.4 link-layer security applies', 'mle.sec_suite')
    f.put(u8(0x15), 'Security control 0x15: level 5 (encrypt, 4-byte MIC), key identifier mode 2', 'mle.sec_suite' if False else None)
    f.put(le32(mle_counter), 'MLE frame counter %d (never reused with the same key)' % mle_counter)
    f.put(be32(TH_SEQ), 'Key source: the key sequence number').put(u8((TH_SEQ & 0x7f) + 1), 'Key index %d' % ((TH_SEQ & 0x7f) + 1))
    f.put(body[:-4], 'Encrypted: MLE command and its TLVs', enc=True).put(body[-4:], 'MIC (AES-CCM tag)')
    f.layer('fcs', 'Frame check sequence')
    f.put(crc16_kermit(bytes(f.b)), 'FCS: CRC-16', 'wpan.fcs')
    return f


def build_thread():
    c = Capture('thread-mle', 'Thread neighbours form a link with MLE, then a message is replayed', 195,
                'Two Thread devices exchange MLE Link Request and Link Accept, then the first message is heard again. MLE messages are encrypted with a key '
                'derived from the Thread network master key %s (sequence counter 0). MAC-layer security is left off here so the MLE layer can be studied alone; a real Thread network also encrypts the MAC frame.' % TH_MASTER.hex())
    ch = os_chal = hx('1122334455667788')
    c.add(thread_mle('MLE Link Request', 'A asks its neighbours to link: carries a random challenge', 21, TH_A64, None, 0, 0,
                     [mle_tlv(0, be16(0x0400)), mle_tlv(3, ch), mle_tlv(18, be16(4))], 5000), 0.2)
    c.add(thread_mle('MLE Link Accept', 'B answers: repeats the challenge as a response and sends its own frame counters', 9, TH_B64, TH_A64, 0, 1,
                     [mle_tlv(4, ch), mle_tlv(5, be32(7000)), mle_tlv(8, be32(7000)), mle_tlv(0, be16(0x0800)), mle_tlv(18, be16(4))], 7000), 0.01)
    c.add(thread_mle('MLE Link Request', 'the first message again, heard 12 seconds later: same MLE frame counter 5000', 21, TH_A64, None, 0, 0,
                     [mle_tlv(0, be16(0x0400)), mle_tlv(3, ch), mle_tlv(18, be16(4))], 5000), 12.0)
    return c


# ================================================================= Matter (commissioning over UDP 5540)
MT_PHONE_MAC, MT_DEV_MAC = mac('02:00:5e:20:00:01'), mac('02:00:5e:20:00:02')
MT_PHONE_IP = b'\xfe\x80' + b'\0' * 6 + hx('0000 5eff fe20 0001'); MT_DEV_IP = b'\xfe\x80' + b'\0' * 6 + hx('0000 5eff fe20 0002')
MT_I2R_KEY = hashlib.sha256(b'lab matter i2r key').digest()[:16]
MT_R2I_KEY = hashlib.sha256(b'lab matter r2i key').digest()[:16]


def tlv_struct(*items): return u8(0x15) + b''.join(items) + u8(0x18)
def tlv_bytes(tag, v): return u8(0x30) + u8(tag) + u8(len(v)) + v            # context tag, byte string with a 1-byte length
def tlv_u16(tag, v): return u8(0x25) + u8(tag) + le16(v)
def tlv_u32(tag, v): return u8(0x26) + u8(tag) + le32(v)
def tlv_bool(tag, v): return u8(0x29 if v else 0x28) + u8(tag)


def matter_msg(label, summary, mac_src, mac_dst, ip_src, ip_dst, session, counter, opcode, exch, proto, app, initiator, ack=None, key=None, reliable=True):
    """One Matter message in an Ethernet / IPv6 / UDP 5540 frame. key=None sends it unsecured (session 0); otherwise AES-CCM with a 16-byte tag."""
    msg_flags, sec_flags = 0x00, 0x00
    hdr = u8(msg_flags) + le16(session) + u8(sec_flags) + le32(counter)
    xflags = (1 if initiator else 0) | (2 if ack is not None else 0) | (4 if reliable else 0)
    proto_hdr = u8(xflags) + u8(opcode) + le16(exch) + le16(proto) + (le32(ack) if ack is not None else b'')
    plain = proto_hdr + app
    if key:
        nonce = u8(sec_flags) + le32(counter) + le64(0)
        body = ccm(key, nonce, hdr, plain, 16)
    else: body = plain
    ip6, udp = ipv6_udp(ip_src, ip_dst, 5540, 5540, hdr + body)
    f = Frame(label + (' (encrypted)' if key else ''), summary)
    f.layer('eth', 'Ethernet II'); f.put(mac_dst, 'Destination MAC', 'eth.dst').put(mac_src, 'Source MAC', 'eth.src').put(be16(0x86dd), 'EtherType 0x86dd = IPv6', 'eth.type')
    f.layer('ipv6', 'Internet Protocol Version 6'); f.put(ip6[:4], 'Version 6, traffic class 0, flow label 0').put(ip6[4:6], 'Payload length', 'ipv6.plen').put(ip6[6:7], 'Next header 17 = UDP', 'ipv6.nxt').put(ip6[7:8], 'Hop limit 255', 'ipv6.hlim')
    f.put(ip_src, 'Source (link-local)', 'ipv6.src').put(ip_dst, 'Destination (link-local)', 'ipv6.dst')
    f.layer('udp', 'User Datagram Protocol, port 5540 (Matter)'); f.put(udp[0:2], 'Source port 5540', 'udp.srcport').put(udp[2:4], 'Destination port 5540', 'udp.dstport').put(udp[4:6], 'Length', 'udp.length').put(udp[6:8], 'Checksum', 'udp.checksum')
    f.layer('matter', 'Matter message header (never encrypted, and it is the AAD)')
    f.put(u8(msg_flags), 'Message flags 0x00: version 0, no source node ID, no destination node ID', 'matter.message.flags').put(le16(session), 'Session ID %d%s' % (session, ' (0 = unsecured session)' if session == 0 else ''), 'matter.message.session_id')
    f.put(u8(sec_flags), 'Security flags 0x00: unicast session, no privacy', 'matter.message.security_flags').put(le32(counter), 'Message counter %d (the nonce and replay check use it)' % counter, 'matter.message.counter')
    f.layer('matter.exch', 'Matter exchange (protocol) header' + (' (encrypted)' if key else ''))
    off = len(f.b)
    if key:
        f.put(body[:-16], 'Encrypted: exchange header and application payload', enc=True).put(body[-16:], 'MIC: AES-CCM tag, 16 bytes')
    else:
        f.put(u8(xflags), 'Exchange flags 0x%02x: %s%s%s' % (xflags, 'initiator ' if initiator else 'responder ', 'acks a message ' if ack is not None else '', 'reliable delivery' if reliable else ''), 'matter.payload.exchange_flags')
        f.put(u8(opcode), 'Protocol opcode 0x%02x' % opcode, 'matter.payload.protocol_opcode').put(le16(exch), 'Exchange ID 0x%04x' % exch, 'matter.payload.exchange_id').put(le16(proto), 'Protocol ID 0x%04x%s' % (proto, ' = Secure Channel' if proto == 0 else ' = Interaction Model'), 'matter.payload.protocol_id')
        if ack is not None: f.put(le32(ack), 'Acknowledged message counter %d' % ack, 'matter.payload.ack_counter')
        f.put(app, 'Application payload: TLV-encoded', 'matter.payload.application') if app else None
    return f


def build_matter():
    c = Capture('matter-pase', 'Matter commissioning: PASE setup, then one encrypted command', 1,
                'A phone commissions a device over UDP port 5540. Messages 1 to 6 are the unsecured PASE exchange (PBKDF parameters, then the SPAKE2+ messages and a status report). '
                'WARNING: the SPAKE2+ values in messages 3 to 5 are random placeholders, not a valid key exchange, so no session key can be derived from them. '
                'Messages 7 and 8 are encrypted with made-up session keys printed in the chapter. Wireshark parses the headers; it cannot decrypt Matter.')
    ph = (MT_PHONE_MAC, MT_DEV_MAC, MT_PHONE_IP, MT_DEV_IP); dv = (MT_DEV_MAC, MT_PHONE_MAC, MT_DEV_IP, MT_PHONE_IP)
    rnd = lambda tag, n: hashlib.sha256(tag + b'matter lab').digest()[:n] if n <= 32 else (hashlib.sha256(tag).digest() + hashlib.sha256(tag + b'2').digest() + hashlib.sha256(tag + b'3').digest())[:n]
    c.add(matter_msg('PBKDFParamRequest', 'phone: let us set up a PASE session (opcode 0x20)', *ph, 0, 0x1f2e3d40, 0x20, 0x4b71, 0, tlv_struct(tlv_bytes(1, rnd(b'irand', 32)), tlv_u16(2, 0x7a31), tlv_u16(3, 0), tlv_bool(4, False)), True, reliable=True), 0.3)
    c.add(matter_msg('PBKDFParamResponse', 'device: here are my random and the PBKDF2 parameters (iterations, salt)', *dv, 0, 0x0c55aa10, 0x21, 0x4b71, 0, tlv_struct(tlv_bytes(1, rnd(b'irand', 32)), tlv_bytes(2, rnd(b'rrand', 32)), tlv_u16(3, 0x51c2), u8(0x35) + u8(4) + tlv_u32(1, 1000) + tlv_bytes(2, rnd(b'salt', 32)) + u8(0x18)), False, ack=0x1f2e3d40), 0.02)
    c.add(matter_msg('Pake1', 'phone sends pA (a 65-byte curve point; a placeholder here)', *ph, 0, 0x1f2e3d41, 0x22, 0x4b71, 0, tlv_struct(tlv_bytes(1, b'\x04' + rnd(b'pA', 64))), True, ack=0x0c55aa10), 0.05)
    c.add(matter_msg('Pake2', 'device sends pB and the confirmation cB (placeholders)', *dv, 0, 0x0c55aa11, 0x23, 0x4b71, 0, tlv_struct(tlv_bytes(1, b'\x04' + rnd(b'pB', 64)), tlv_bytes(2, rnd(b'cB', 32))), False, ack=0x1f2e3d41), 0.03)
    c.add(matter_msg('Pake3', 'phone sends its confirmation cA (a placeholder)', *ph, 0, 0x1f2e3d42, 0x24, 0x4b71, 0, tlv_struct(tlv_bytes(1, rnd(b'cA', 32))), True, ack=0x0c55aa11), 0.03)
    c.add(matter_msg('StatusReport', 'device: success, the PASE session is established (general code 0, protocol code 0)', *dv, 0, 0x0c55aa12, 0x40, 0x4b71, 0, hx('0000 00000000 0000'), False, ack=0x1f2e3d42), 0.02)
    invoke = tlv_struct(tlv_bool(0, False), tlv_bool(1, False), u8(0x36) + u8(2) + u8(0x15) + u8(0x37) + u8(0) + tlv_u16(0, 1)[:0] + u8(0x24) + u8(0) + u8(1) + u8(0x24) + u8(1) + u8(6) + u8(0x24) + u8(2) + u8(2) + u8(0x18) + u8(0x18) + u8(0x18), u8(0x24) + u8(0xff) + u8(12))
    c.add(matter_msg('InvokeRequest', 'phone invokes OnOff Toggle (endpoint 1, cluster 6, command 2) inside the new session', *ph, 0x51c2, 0x1f2e3d43, 0x08, 0x9a10, 1, invoke, True, key=MT_I2R_KEY), 0.5)
    c.add(matter_msg('InvokeResponse', 'device answers inside the session', *dv, 0x7a31, 0x0c55aa13, 0x09, 0x9a10, 1, tlv_struct(tlv_bool(0, False), u8(0x24) + u8(0xff) + u8(12)), False, ack=0x1f2e3d43, key=MT_R2I_KEY), 0.02)
    return c


# ================================================================= LoRaWAN 1.0.x (LoRaTap framing)
LW_APPKEY = hashlib.sha256(b'lab lorawan appkey').digest()[:16]
LW_JOINEUI = mac('02:00:5e:ff:fe:aa:00:01'); LW_DEVEUI = mac('02:00:5e:ff:fe:aa:00:02')      # displayed MSB first; sent LSB first
LW_DEVADDR = 0x260b1234; LW_NETID = 0x000013; LW_DEVNONCE = 0x4a21; LW_JOINNONCE = 0x00c0de
LW_NWKSKEY = aes_ecb(LW_APPKEY, u8(1) + le32(LW_JOINNONCE)[:3] + le32(LW_NETID)[:3] + le16(LW_DEVNONCE) + b'\0' * 7)
LW_APPSKEY = aes_ecb(LW_APPKEY, u8(2) + le32(LW_JOINNONCE)[:3] + le32(LW_NETID)[:3] + le16(LW_DEVNONCE) + b'\0' * 7)


def lw_crypt(key, dir_, devaddr, fcnt, payload):
    out = b''
    for i in range((len(payload) + 15) // 16):
        a = u8(1) + b'\0' * 4 + u8(dir_) + le32(devaddr) + le32(fcnt) + u8(0) + u8(i + 1)
        out += aes_ecb(key, a)
    return xor(payload, out)


def lw_mic(key, dir_, devaddr, fcnt, msg):
    b0 = u8(0x49) + b'\0' * 4 + u8(dir_) + le32(devaddr) + le32(fcnt) + u8(0) + u8(len(msg))
    return cmac(key, b0 + msg)[:4]


def lw_loratap(f, freq, sf, rssi, snr):
    f.layer('loratap', 'LoRaTap: radio parameters of the reception (capture metadata, not sent over the air)')
    f.put(u8(0), 'LoRaTap version 0', 'loratap.version').put(u8(0), 'Padding', 'loratap.padding').put(be16(15), 'Header length 15', 'loratap.header_length')
    f.put(be32(freq), 'Frequency %.1f MHz' % (freq / 1e6), 'loratap.channel.frequency').put(u8(1), 'Bandwidth 125 kHz (1 x 125 kHz)', 'loratap.channel.bandwidth').put(u8(sf), 'Spreading factor SF%d' % sf, 'loratap.channel.sf')
    f.put(u8(rssi & 255), 'Packet RSSI byte (dBm = value - 139)', 'loratap.rssi.packet').put(u8(rssi & 255), 'Maximum RSSI byte', 'loratap.rssi.max').put(u8(rssi & 255), 'Current RSSI byte', 'loratap.rssi.current').put(u8(snr & 255), 'SNR byte (dB = value / 4)', 'loratap.rssi.snr').put(u8(0x34), 'Sync word 0x34 (public LoRaWAN)', 'loratap.syncword')


def lw_frame(label, summary, freq, sf, mhdr, mac_fields, mic, rssi=90, snr=28):
    f = Frame(label, summary); lw_loratap(f, freq, sf, rssi, snr)
    f.layer('lorawan', 'LoRaWAN PHY payload')
    f.put(u8(mhdr), 'MHDR 0x%02x: message type %s, LoRaWAN major version R1' % (mhdr, {0x00: 'Join Request', 0x20: 'Join Accept', 0x40: 'Unconfirmed Data Up', 0x60: 'Unconfirmed Data Down', 0x80: 'Confirmed Data Up', 0xa0: 'Confirmed Data Down'}[mhdr & 0xe0]), 'lorawan.mhdr')
    for t in mac_fields: f.put(t[1], t[0], t[2] if len(t) > 2 else None, enc=bool(len(t) > 3 and t[3]))
    f.put(mic, 'MIC: first 4 bytes of AES-CMAC under the network session key' if mhdr & 0xe0 not in (0x00, 0x20) else 'MIC: AES-CMAC (4 bytes)', 'lorawan.mic' if mhdr & 0xe0 != 0x20 else None)
    return f


def lw_join_request():
    body = u8(0) + rev_(LW_JOINEUI) + rev_(LW_DEVEUI) + le16(LW_DEVNONCE)
    mic = cmac(LW_APPKEY, body)[:4]
    return lw_frame('Join Request', 'the device asks to join: identifies itself, sends a fresh DevNonce', 868100000, 7, 0x00,
                    [('JoinEUI (8 bytes): which application server', rev_(LW_JOINEUI), 'lorawan.join_request.joineui'), ('DevEUI (8 bytes): this device', rev_(LW_DEVEUI), 'lorawan.join_request.deveui'), ('DevNonce 0x4a21: must never repeat', le16(LW_DEVNONCE), 'lorawan.join_request.devnonce')], mic)


def lw_join_accept():
    plain = le32(LW_JOINNONCE)[:3] + le32(LW_NETID)[:3] + le32(LW_DEVADDR) + u8(0x00) + u8(0x01)
    mic = cmac(LW_APPKEY, u8(0x20) + plain)[:4]
    enc = aes_ecb_dec(LW_APPKEY, plain + mic)
    f = Frame('Join Accept', 'the server grants an address and the material to derive session keys; the whole body is encrypted'); lw_loratap(f, 868100000, 7, 92, 26)
    f.layer('lorawan', 'LoRaWAN PHY payload')
    f.put(u8(0x20), 'MHDR 0x20: Join Accept', 'lorawan.mhdr')
    f.put(enc, 'Encrypted: JoinNonce, NetID, DevAddr, DLSettings, RxDelay and the MIC (AES under the AppKey)', enc=True)
    return f


def lw_data(label, summary, mhdr, fcnt, fport, payload, ack=False, down=False, tamper=False, replay_note=False):
    d = 1 if down else 0
    key = LW_APPSKEY if fport else LW_NWKSKEY
    ct = lw_crypt(key, d, LW_DEVADDR, fcnt, payload)
    fctrl = (0x20 if ack else 0) | (0x80 if not down else 0)
    msg = u8(mhdr) + le32(LW_DEVADDR) + u8(fctrl) + le16(fcnt) + u8(fport) + ct
    mic = lw_mic(LW_NWKSKEY, d, LW_DEVADDR, fcnt, msg)
    if tamper: ct = bytes([ct[0] ^ 0x01]) + ct[1:]
    return lw_frame(label, summary, 868300000 if not down else 869525000, 7 if not down else 9, mhdr,
                    [('DevAddr 0x%08x (assigned by the join)' % LW_DEVADDR, le32(LW_DEVADDR), 'lorawan.fhdr.devaddr'), ('FCtrl 0x%02x: ADR %s, ACK %s' % (fctrl, 'on' if fctrl & 0x80 else 'off', 'set' if ack else 'clear'), u8(fctrl), 'lorawan.fhdr.fctrl'),
                     ('FCnt %d: the frame counter (only the low 16 bits are sent)' % fcnt, le16(fcnt), 'lorawan.fhdr.fcnt'), ('FPort %d (0 = MAC commands, 1 to 223 = application, encrypted with the AppSKey)' % fport, u8(fport), 'lorawan.fport'),
                     ('Encrypted payload (AES-128 counter-mode keystream XOR plaintext)', ct, 'lorawan.frmpayload', True)], mic)


def build_lora():
    c = Capture('lorawan-join', 'LoRaWAN: over-the-air join, encrypted uplinks, a replay and a tampered frame', 270,
                'A sensor joins (Join Request, encrypted Join Accept), then sends three uplinks, gets a downlink acknowledgement, and two bad frames follow: '
                'a replay of an old uplink (the frame counter does not increase) and a copy with one flipped bit (the MIC no longer matches). '
                'AppKey %s; NwkSKey %s; AppSKey %s.' % (LW_APPKEY.hex(), LW_NWKSKEY.hex(), LW_APPSKEY.hex()))
    c.add(lw_join_request(), 1.0); c.add(lw_join_accept(), 5.0)
    c.add(lw_data('Unconfirmed Data Up', 'uplink with frame counter 0', 0x40, 0, 1, b'temp=21.5C'), 30.0)
    c.add(lw_data('Unconfirmed Data Up', 'uplink with frame counter 1', 0x40, 1, 1, b'temp=21.7C'), 60.0)
    c.add(lw_data('Confirmed Data Up', 'uplink with frame counter 2: the device wants an acknowledgement', 0x80, 2, 1, b'door=open'), 60.0)
    c.add(lw_data('Unconfirmed Data Down', 'server acknowledges (ACK bit set), downlink counter 0', 0x60, 0, 0, b'', ack=True, down=True), 1.0)
    c.add(lw_data('Unconfirmed Data Up', 'the uplink with frame counter 1 again: replay (an old counter)', 0x40, 1, 1, b'temp=21.7C'), 40.0)
    c.add(lw_data('Unconfirmed Data Up', 'frame counter 3 with one payload bit flipped: the MIC no longer matches', 0x40, 3, 1, b'temp=21.9C', tamper=True), 20.0)
    return c


# ================================================================= Wi-Fi beacons with capture metadata (the RF instrument chapters)
def radiotap_rf(f, freq, dbm):
    flags = 0x00a0 if freq < 3000 else 0x0140 if freq < 5925 else 0x0040      # 2.4 GHz CCK, 5 GHz OFDM, 6 GHz OFDM (no 6 GHz bit exists here)
    f.layer('radiotap', 'Radiotap header (capture metadata, not sent over the air)')
    f.put(hx('00 00'), 'Version 0 and padding').put(le16(15), 'Header length: 15 bytes', 'radiotap.length')
    f.put(le32(0x2e), 'Present flags: Flags, Rate, Channel, dBm antenna signal', 'radiotap.present')
    f.put(u8(0), 'Flags: no FCS at the end of the frame', 'radiotap.flags').put(u8(2 if freq < 3000 else 12), 'Rate: %d Mb/s' % (1 if freq < 3000 else 6), 'radiotap.datarate')
    f.put(le16(freq), 'Channel frequency: %d MHz' % freq, 'radiotap.channel.freq').put(le16(flags), 'Channel flags', 'radiotap.channel.flags')
    f.put(struct.pack('b', dbm), 'Antenna signal: %d dBm' % dbm, 'radiotap.dbm_antsignal')


def survey_beacon(ssid, bssid, freq, dbm, seq, akms, rsn_caps, words):
    f = Frame('Beacon', '%s, %d MHz, %s' % (ssid, freq, words)); radiotap_rf(f, freq, dbm)
    dot11(f, 0x80, 0x00, b'\xff' * 6, bssid, bssid, seq, title='IEEE 802.11 Beacon frame')
    f.layer('wlan.mgt', 'IEEE 802.11 wireless management: Beacon')
    f.put(le64(1000000 + seq * 102400), 'Timestamp (microseconds, the AP clock)', 'wlan.fixed.timestamp').put(le16(100), 'Beacon interval: 100 TU (102.4 ms)', 'wlan.fixed.beacon')
    f.put(le16(0x0011), 'Capability information: ESS, Privacy (encryption required)', 'wlan.fixed.capabilities')
    f.put(ie(0, ssid.encode()), 'Tag: SSID = "%s"' % ssid, 'wlan.tag')
    rsn = le16(1) + hx('000fac04') + le16(1) + hx('000fac04') + le16(len(akms)) + b''.join(hx('000fac') + u8(a) for a in akms) + le16(rsn_caps)
    f.put(ie(48, rsn), 'Tag: RSN, %s, capabilities 0x%04x' % (words, rsn_caps), 'wlan.tag')
    return f


def build_beacons():
    c = Capture('wifi-beacons', 'A passive look at three lab access points, and one that is not in scope', 127,
                'Six beacons with Radiotap frequency and signal fields. Three BSSIDs belong to the lab; NextDoor does not and must be left out of the report. '
                'Synthetic and simplified: real 6 GHz beacons also carry Wi-Fi 6E elements that are not reproduced here.')
    ap = lambda n: mac('02:1a:11:00:00:%02x' % n)
    two, five, six = (([2], 0x0080, 'WPA2-PSK, PMF capable'), ([2, 8], 0x0080, 'WPA2-PSK and SAE, PMF capable'), ([8], 0x00c0, 'WPA3 SAE, PMF required'))
    c.add(survey_beacon('LabNet', ap(1), 2437, -41, 10, *two), 0.1)
    c.add(survey_beacon('LabNet-5', ap(2), 5180, -52, 20, *five), 0.1)
    c.add(survey_beacon('LabNet-6', ap(3), 5955, -63, 30, *six), 0.1)
    c.add(survey_beacon('NextDoor', mac('02:99:99:00:00:09'), 2437, -78, 40, *two), 0.1)
    c.add(survey_beacon('LabNet', ap(1), 2437, -44, 11, *two), 0.1)
    c.add(survey_beacon('LabNet-6', ap(3), 5955, -66, 31, *six), 0.1)
    return c


BUILDERS = [build_wifi, build_ble, build_zigbee, build_thread, build_matter, build_lora, build_beacons]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'labs', 'wireless')
    os.makedirs(out, exist_ok=True)
    man = []
    for b in BUILDERS:
        c = b()
        with open(os.path.join(out, c.id + '.pcap'), 'wb') as fh: fh.write(c.pcap())
        man.append(c.meta()); print(c.id, len(c.frames), 'packets')
    with open(os.path.join(out, 'manifest.json'), 'w') as fh: json.dump(man, fh, indent=1)


if __name__ == '__main__':
    main()
