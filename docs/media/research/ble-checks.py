#!/usr/bin/env python3
"""Checks for ble.md (Bluetooth Classic). Run from anywhere with python3.12. It is a check before building.

ffmpeg and tshark are used where they are installed; a missing one is reported as SKIPPED.
"""
import collections
import io
import itertools
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import textwrap
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BRIEF = open(os.path.join(HERE, 'ble.md'), encoding='utf-8').read()
CHAPTER = open(os.path.join(ROOT, 'chapters', 'ch_wl_02_ble.py'), encoding='utf-8').read()
done, skipped = [], []


def check(ok, what):
    if not ok:
        sys.exit('FAIL: ' + what)
    done.append(what)


# ---- pictures and code that go into the chapter ----------------------------------------------------------------------
STACK = '''
  serial port, call commands      music (A2DP)
           RFCOMM                    AVDTP           SDP
  ──────────────── L2CAP, one channel per PSM ────────────────
  ─────────────────────────── HCI ────────────────────────────
  controller: link manager (pairing), slots, hopping, radio
'''.strip('\n')

FORMULA = '''
  frame = header + scale factors + flags and samples

  mono, dual:     4 + 4 x bands x channels / 8
                    + round_up(blocks x channels x bitpool / 8)

  stereo, joint:  4 + 4 x bands x 2 / 8
                    + round_up((J x bands + blocks x bitpool) / 8)
                  J = 1 for joint stereo, 0 for stereo

  bit rate = 8 x frame x sample rate / (bands x blocks)
'''.strip('\n')

RUN = '''
def sbc(rate_khz, bitpool, channels, joint, blocks=16, bands=8):   # mono, stereo and joint only
    bits = joint * bands + blocks * bitpool if channels == 2 else blocks * bitpool
    frame = 4 + 4 * bands * channels // 8 + (bits + 7) // 8      # stereo shares the bitpool
    return frame, 8 * frame * rate_khz / (bands * blocks)

for rate, pool, channels, joint in ((44.1, 35, 2, 1), (44.1, 53, 2, 1), (48, 51, 2, 1), (44.1, 31, 1, 0)):
    frame, kbps = sbc(rate, pool, channels, joint)
    print(f"{rate} kHz  bitpool {pool}  {'joint' if joint else 'mono '}  {frame:3} bytes  {kbps:5.1f} kbit/s")
'''.strip('\n')


# ---- SBC: formula from A2DP 1.4.1, appendix B.9 ---------------------------------------------------------------------
def frame_length(mode, blocks, bands, bitpool):
    """mode: 0 mono, 1 dual, 2 stereo, 3 joint. The square brackets of B.9 are 'round up'."""
    channels = 1 if mode == 0 else 2
    head = 4 + 4 * bands * channels // 8
    if mode < 2:
        return head + math.ceil(blocks * channels * bitpool / 8)
    return head + math.ceil(((mode == 3) * bands + blocks * bitpool) / 8)


def kbit(rate_khz, frame, bands, blocks):
    return 8 * frame * rate_khz / bands / blocks


# Table 4.7 of A2DP 1.4.1: (rate, mode, bitpool, frame bytes, kbit/s); 16 blocks, 8 bands
TABLE = [(44.1, 0, 19, 46, 127), (48, 0, 18, 44, 132), (44.1, 3, 35, 83, 229), (48, 3, 33, 79, 237),
         (44.1, 0, 31, 70, 193), (48, 0, 29, 66, 198), (44.1, 3, 53, 119, 328), (48, 3, 51, 115, 345)]
LIMIT = {1: 320, 2: 512}                                   # A2DP 1.4.1, 4.3.2.6: kbit/s for mono, for two channels
for rate, mode, pool, length, rate_out in TABLE:
    check(rate_out <= LIMIT[1 if mode == 0 else 2], f'within the A2DP limit: bitpool {pool} at {rate} kHz')
    check(frame_length(mode, 16, 8, pool) == length and round(kbit(rate, length, 8, 16)) == rate_out,
          f'A2DP table: bitpool {pool} at {rate} kHz')
check(328 / 1411.2 < 0.25, '328 kbit/s is under a quarter of CD sound')

out = io.StringIO()
with redirect_stdout(out):
    exec(RUN, {})
check('119 bytes  328.0 kbit/s' in out.getvalue() and ' 70 bytes  192.9' in out.getvalue(), 'run block output')
print(out.getvalue(), end='')
for line in out.getvalue().splitlines():
    check(float(line.split()[-2]) <= LIMIT[1 if ' mono ' in line else 2], 'run block line within the A2DP limit')
for line in (STACK + '\n' + FORMULA).splitlines():
    check(len(line) <= 66, 'picture line fits: ' + line.strip()[:30])

# ---- real frames: ffmpeg -f lavfi -i sine=frequency=1000:sample_rate=44100 -ac 2 -c:a sbc -b:a 128k -f sbc ----------
FRAMES = [bytes.fromhex(x) for x in (
    '9cbd111cfeb6643433000000037edabf6d60b6b1231a36c69126546a75b52edac06d7436b81b564da926d53b6b61b5',
    '9cbd118280b000000000000000d984ccab4ee925b157f76e8fe7143acf6126a2a6d06bd03b3b99bcc9eb14b212f9c5',
    '9cbd118280b000000000000000d0d8e3565a8ca4e254b80d688768833c753f2095c75e92b9f5dc848b65b49e6292d9',
    '9cbd118280b000000000000000aac6ed28682a281f12aa8bbde739a393956f3a941651d935101da72d18850b5a53a1',
    '9cbd118280b0000000000000007528e68e72d02e38d28dca2b5698bbb4f9a56aa2634a452e535cbbae6545d1525329')]


def header(f):
    rate = (16000, 32000, 44100, 48000)[f[1] >> 6]
    blocks, mode, bands = (4, 8, 12, 16)[f[1] >> 4 & 3], f[1] >> 2 & 3, (4, 8)[f[1] & 1]
    return rate, blocks, mode, bands, f[2]


def crc8(f):
    """CRC-8 of B.6.1.1: header bytes 1 and 2, join flags, scale factors; polynomial 0x1D, start 0x0F."""
    _, _, mode, bands, _ = header(f)
    used = (bands if mode == 3 else 0) + 4 * bands * (1 if mode == 0 else 2)
    bits = ''.join(f'{b:08b}' for b in f[1:3]) + ''.join(f'{b:08b}' for b in f[4:])[:used]
    reg = 0x0F
    for c in bits:
        top = reg >> 7 ^ int(c)
        reg = reg << 1 & 0xFF
        if top:
            reg ^= 0x1D
    return reg


def verify(f):
    rate, blocks, mode, bands, pool = header(f)
    return f[0] == 0x9C and len(f) == frame_length(mode, blocks, bands, pool) and crc8(f) == f[3]


for f in FRAMES:
    check(verify(f) and header(f) == (44100, 16, 3, 8, 17), 'stored SBC frame: header, length, CRC')
check(f'{kbit(44.1, 47, 8, 16):.1f}' == '129.5' and kbit(44.1, 47, 8, 16) <= LIMIT[2], 'project bit rate, within the limit')
if shutil.which('ffmpeg'):
    for channels, rate in itertools.product((1, 2), ('64k', '128k', '193k', '328k')):
        data = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'lavfi', '-i', 'sine=frequency=1000:sample_rate=44100:duration=0.3',
                               '-ac', str(channels), '-c:a', 'sbc', '-b:a', rate, '-f', 'sbc', '-'], capture_output=True, check=True).stdout
        i = 0
        while i < len(data):
            _, blocks, mode, bands, pool = header(data[i:])
            n = frame_length(mode, blocks, bands, pool)
            if not verify(data[i:i + n]):
                sys.exit(f'FAIL: ffmpeg frame at {i}, {channels} channel(s), {rate}')
            i += n
    done.append('ffmpeg frames: formula and CRC agree')
else:
    skipped.append('ffmpeg')


# ---- lab-ble-sbc ----------------------------------------------------------------------------------------------------
def evidence(rate, mode, blocks, bands, pool):
    channels = 1 if mode == 0 else 2
    parts = (32, bands if mode == 3 else 0, 4 * bands * channels, blocks * pool * (channels if mode < 2 else 1))
    n = frame_length(mode, blocks, bands, pool)
    limit = LIMIT[channels]
    verdict = 'within' if kbit(rate, n, bands, blocks) <= limit else 'over'
    return parts + (n, round(1000 * blocks * bands / (rate * 1000), 3), round(kbit(rate, n, bands, blocks)), limit, verdict)


CONTROLS = [(44.1, 48), (0, 1, 2, 3), (8, 16), (4, 8), (19, 35, 53)]
SETTINGS = list(itertools.product(*CONTROLS))
shown = {s: evidence(*s) for s in SETTINGS}
check(len(SETTINGS) == 96, '96 settings')
for i, name in enumerate(('rate', 'mode', 'blocks', 'bands', 'bitpool')):
    check(all(len({shown[s[:i] + (v,) + s[i + 1:]] for v in CONTROLS[i]}) == len(CONTROLS[i]) for s in SETTINGS),
          f'control {name} always changes the evidence')
over = [s for s in SETTINGS if shown[s][-1] == 'over']
check(len(over) == 34, f'{len(over)} settings are marked over the limit')
check(max(e[-3] for e in shown.values()) == 1368 and shown[(44.1, 1, 16, 8, 53)][-3] == 617, 'worst and normal-shape rates')
asked = frame_length(1, 16, 8, 31)
check(round(kbit(44.1, asked, 8, 16)) == 375 <= LIMIT[2], 'the question setting is allowed by A2DP')
check('320 kbit/s for mono, 512 for two channels' in BRIEF and '320 kbit/s for mono and 512 for two channels' in BRIEF,
      'limits in the lab and in the draft')
check(31 not in CONTROLS[4] and all(136 != value for e in shown.values() for value in e), 'the answer 136 is shown nowhere')
answer = frame_length(1, 16, 8, 31)
wrong = {74: frame_length(2, 16, 8, 31), 75: frame_length(3, 16, 8, 31), 124: 16 * 2 * 31 // 8}
check(answer == 136 and all(k == v for k, v in wrong.items()) and len({answer, *wrong}) == 4, 'lab choices: one right, three distinct errors')
for n in (answer, *wrong):
    check(f'{n}' in BRIEF, f'choice {n} is in the brief')


# ---- PHY correction (only if Gotti says yes): old sentences occur once ------------------------------------------------
NRF = open(os.path.join(ROOT, 'chapters', 'ch_rf_05_nrf.py'), encoding='utf-8').read()
for text, old in ((CHAPTER, 'The next section compares the four PHYs.'),
                  (CHAPTER, 'There are four ways to do it, called **PHYs**. They use the same 40 channels and differ in speed and reach:'),
                  (CHAPTER, 'Calculate the airtime of the four BLE PHYs'),
                  (NRF, 'It also loses the connection if the devices change something in a packet that it missed: a new channel map, '
                        'a new interval or a move to the faster 2M PHY, one of the four PHYs of [Bluetooth and Bluetooth Low Energy](#ble/ble-phy).')):
    check(text.count(old) == 1 and old in BRIEF, 'PHY sentence occurs once and is quoted: ' + old[:40])
check(CHAPTER.count('four PHYs') + CHAPTER.count('four BLE PHYs') == 2 and NRF.count('four PHYs') == 1, 'no other PHY count to change')

# ---- project: a made-up HCI capture, link type 201 (H4 with direction) -------------------------------------------------
def capture():
    handle = 0x000B

    def rec(received, kind, body):
        return struct.pack('>I', received) + bytes([kind]) + body

    def acl(received, cid, pdu):
        l2 = struct.pack('<HH', len(pdu), cid) + pdu
        return rec(received, 2, struct.pack('<HH', handle | (2 if received else 0) << 12, len(l2)) + l2)

    def sig(received, code, ident, data):
        return acl(received, 0x0001, struct.pack('<BBH', code, ident, len(data)) + data)

    def channel(psm, ident, cid):
        return [sig(0, 2, ident, struct.pack('<HH', psm, cid)),
                sig(1, 3, ident, struct.pack('<HHHH', cid, cid, 0, 0)),
                sig(0, 4, ident + 1, struct.pack('<HH', cid, 0)),
                sig(1, 5, ident + 1, struct.pack('<HHH', cid, 0, 0)),
                sig(1, 4, ident + 2, struct.pack('<HH', cid, 0)),
                sig(0, 5, ident + 2, struct.pack('<HHH', cid, 0, 0))]

    def av(received, label, kind, signal, data=b''):
        return acl(received, 0x0041, bytes([label << 4 | kind, signal]) + data)

    address = bytes.fromhex('c25e10000003')[::-1]                                   # made up
    event = bytes([0]) + struct.pack('<H', handle) + address + bytes([1, 1])
    out = [rec(1, 4, bytes([0x03, len(event)]) + event)]                             # Connection Complete
    out += channel(0x0001, 1, 0x0040)                                                # SDP
    ask = bytes.fromhex('350319110b' 'ffff' '35050a0000ffff' '00')                   # who is an Audio Sink (0x110B)?
    out.append(acl(0, 0x0040, struct.pack('>BHH', 6, 1, len(ask)) + ask))
    record = bytes.fromhex('090001' '350319110b' '090004' '3510' '3506190100090019' '3506190019090103' '090009' '3508350619110d090104')
    lists = bytes([0x35, len(record) + 2, 0x35, len(record)]) + record
    reply = struct.pack('>H', len(lists)) + lists + b'\x00'
    out.append(acl(1, 0x0040, struct.pack('>BHH', 7, 1, len(reply)) + reply))
    out += channel(0x0019, 10, 0x0041)                                               # AVDTP signalling
    offers = bytes([1, 0, 7, 6, 0, 0, 0x3F, 0xFF, 2, 53])
    chosen = bytes([1, 0, 7, 6, 0, 0, 0x21, 0x15, 2, 53])                            # 44.1 kHz joint, 16 blocks, 8 bands, loudness
    out += [av(0, 1, 0, 1), av(1, 1, 2, 1, bytes([1 << 2, 0x08])),                   # discover
            av(0, 2, 0, 2, bytes([1 << 2])), av(1, 2, 2, 2, offers),                 # get capabilities
            av(0, 3, 0, 3, bytes([1 << 2, 1 << 2]) + chosen), av(1, 3, 2, 3),        # set configuration
            av(0, 4, 0, 6, bytes([1 << 2])), av(1, 4, 2, 6)]                         # open
    out += channel(0x0019, 20, 0x0042)                                               # media
    out += [av(0, 5, 0, 7, bytes([1 << 2])), av(1, 5, 2, 7)]                         # start
    for n in range(4):
        rtp = struct.pack('>BBHII', 0x80, 96, n, n * 5 * 128, 1)
        out.append(acl(0, 0x0042, rtp + bytes([5]) + b''.join(FRAMES)))
    pcap = struct.pack('<IHHiIII', 0xA1B2C3D4, 2, 4, 0, 0, 65535, 201)
    for i, r in enumerate(out):
        pcap += struct.pack('<IIII', 1780000000, i * 5000, len(r), len(r)) + r
    return pcap


def solve(pcap):
    """Reference solution of project step 3."""
    at, found = 24, []
    while at < len(pcap):
        size = struct.unpack_from('<I', pcap, at + 8)[0]
        r, at = pcap[at + 16:at + 16 + size], at + 16 + size
        if r[4] == 2 and struct.unpack_from('<H', r, 11)[0] == 0x0042:               # ACL data on the media channel
            body = r[13:]
            count, data = body[12] & 15, body[13:]
            n = frame_length(3, 16, 8, data[2])                                      # step 2's settings, the frame's bitpool
            found.append((count, n, count * n == len(data) and data[0] == 0x9C))
    return found


PCAP = capture()
check(bytes([0x21, 0x15, 2, 53]) in PCAP and header(FRAMES[0])[4] == 17, 'the configuration gives a range, the frames give 17')
check(solve(PCAP) == [(5, 47, True)] * 4, 'project solution: five frames of 47 bytes in each media packet')
check(2 * len(PCAP) < 8000, 'the capture fits in the page as hex')
if shutil.which('tshark'):
    with tempfile.NamedTemporaryFile(suffix='.pcap') as fh:
        fh.write(PCAP)
        fh.flush()
        seen = subprocess.run(['tshark', '-r', fh.name], capture_output=True, text=True, check=True).stdout
    for want in ('Connection Request (SDP', 'Connection Request (AVDTP', 'Command - Discover', 'GetCapabilities - Audio SBC',
                 'bitpool: 2..53', 'SetConfiguration', 'JointStereo | block: 16', 'Command - Open', 'Command - Start', 'Frames=5'):
        check(want in seen, 'tshark shows ' + want)
    check('Malformed' not in seen, 'tshark finds nothing malformed')
    with tempfile.NamedTemporaryFile(suffix='.pcap') as fh:
        fh.write(PCAP)
        fh.flush()
        tree = subprocess.run(['tshark', '-r', fh.name, '-V'], capture_output=True, text=True, check=True).stdout
    check('.... 0101 = Number of Frames: 5' in tree, 'tshark names the count byte Number of Frames')
else:
    skipped.append('tshark')

# ---- IDs, old sentences, words, time -------------------------------------------------------------------------------
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
import restructure  # noqa: E402

book = restructure.load()
used, terms = set(), set()
for c in book['chapters']:
    stack = list(c['blocks'])
    while stack:
        b = stack.pop()
        stack += b.get('blocks', []) if isinstance(b.get('blocks'), list) else []
        if b['t'] == 'widget':
            used |= {b['name'], restructure.lab_id(b)}
        elif b.get('id'):
            used.add(c['id'] + '#' + b['id'] if b['t'] == 'h' else b['id'])
    terms |= {t['term'].lower() for t in c.get('terms', [])}
for target in set(__import__('re').findall(r'\]\(#([a-z0-9-]+/[a-z0-9-]+)\)', BRIEF)) - {'ble/bredr', 'ble/a2dp', 'sound/pcm', 'sound/smaller', 'video/sync', 'hardware/usb'}:
    check(target.replace('/', '#') in used, 'link target exists: ' + target)
check(not any(f'](#{x}' in BRIEF for x in ('sound', 'video', 'hardware')), 'no link to a part that is not built')
for new in ('ble#bredr', 'ble#a2dp', 'lab-ble-sbc', 'blesbc', 'ble-ex-route', 'ble-classic-checkpoint', 'ble-project-a2dp'):
    check(new not in used, 'ID not in use: ' + new)
for t in ('piconet', 'ACL link and SCO link', 'PSM', 'SDP (Bluetooth)', 'RFCOMM', 'profile (Bluetooth)', 'A2DP', 'AVDTP', 'SBC', 'bitpool'):
    check(t.lower() not in terms, 'term not defined elsewhere: ' + t)

for old in ('using a capture of a made-up smart lock.',
            'The rest of this chapter is about BLE; the Classic security story is similar in shape (pair, derive a link key, encrypt the link) and appears in the weaknesses table at the end.',
            'a captured pairing and encrypted command to open in Wireshark and a hex viewer',
            'BLE advertises on three fixed channels, connects, and encrypts the link with AES-CCM.',
            'and name the classes'):
    check(CHAPTER.count(old) == 1, 'old text occurs once: ' + old[:40])

from lib import ASCII, H2, P, RUN as RUNBLOCK  # noqa: E402

real = next(c for c in book['chapters'] if c['id'] == 'ble')
today = restructure.minutes(real['blocks'])


def section(key):
    body = BRIEF.split(f'### `{key}` ')[1]
    title = body.split(': ', 1)[1].split('\n')[0]
    draft = body.split('**Draft.** ')[1].split('**Analogy.**')[0].strip()
    return [H2(title, key)] + [P(p) for p in draft.split('\n\n')]


new_minutes, total = {}, []
for key, extra in (('bredr', [ASCII(STACK)]), ('a2dp', [ASCII(FORMULA), RUNBLOCK(RUN, out='')])):
    blocks = section(key) + extra
    words = sum(len(restructure.text_of([b]).split()) for b in blocks if b['t'] != 'code')
    lines = sum(len([x for x in b['code'].splitlines() if x.strip()]) for b in blocks if b['t'] == 'code')
    new_minutes[key] = restructure.minutes(blocks)
    total += blocks
    print(f'{key}: {words} words, {lines} code lines, {new_minutes[key]:.1f} minutes')
    check(f'`{key}` {words} words, {lines} code lines, {new_minutes[key]:.1f};' in BRIEF, f'time of {key}')
practice = restructure.EACH['lab'] + restructure.EACH['think'] + 3 * restructure.EACH['question']
after = today + restructure.minutes(total) + practice
print(f'time: {today:.1f} + {after - today:.1f} = {after:.1f}, shown as {restructure.in_fives(after)}')
check(f"today's {today:.1f};" in BRIEF and f'total {after:.1f}.' in BRIEF and restructure.in_fives(after) == 145, 'stated time')
check('125 → 145 minutes' in BRIEF and after - today <= 25 and after <= 200, 'inside 25 extra minutes and the ceiling')
check(len(BRIEF.split()) <= 1800, f'brief has {len(BRIEF.split())} words, at most 900 for each of two sections')
check(BRIEF.count('\n## ') == 10, 'ten headings')

if '--capture' in sys.argv:
    sys.stdout.write(PCAP.hex() + '\n')
print(f'{len(done)} checks passed, {len(BRIEF.split())} words' + (f'; SKIPPED: {", ".join(skipped)}' if skipped else ''))
