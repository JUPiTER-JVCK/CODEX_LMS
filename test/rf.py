"""Wireless and Radio: placement, cards and lab files. Needs a built dist/, but no browser and no radio.

usage: python3 test/rf.py
"""
import importlib.util, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0


def check(ok, what):
    global bad
    print('ok  ' if ok else 'FAIL', what)
    bad += not ok


def read(*path):
    with open(os.path.join(ROOT, *path), encoding='utf-8') as f:
        return f.read()


# Placement. 117 of the 119 chapters that existed before the part was added: none may disappear, because readers have bookmarks and
# saved progress under these ids. The other two were absorbed in Phase 3 and have redirects. (Many of them stand in another part since the book was reordered in December 2026.)
EXISTING = """
welcome setup computers formats networks addressing thinking github zsh-basics files pipes text scripting system
code-hello code-vars code-decide code-loops code-funcs code-lists code-dicts code-debug code-objects code-capstone
net-local net-reach dns http ports capture ssh vpn troubleshoot wifi ble lowpower lora wltest py-start py-basics
py-flow py-data py-files py-errors py-modules py-oop py-net csv sql datascience datamining opencv ml web-intro html
css js-basics js-deeper devtools dom cookies xml node apis typescript react servers cloud terraform ai-foundations
ai-apis ai-agents ai-systems crypto crypto-classical crypto-hashing crypto-collisions crypto-symmetric
crypto-asymmetric crypto-signatures crypto-pki blockchain netsec tls ipsec hack-rules hack-osint hack-dns hack-enum
hack-physical hack-ssh hack-spoof hack-web hack-priv hack-blue wireshark nmap httpclient
defend itp-intro itp-magic itp-cert itp-pcap itp-binary itp-decode itp-inventory itp-tunnels itp-api itp-extract
itp-triage capstone web-capstone next cheats cisco wireshark-ref fixes
""".split()
# the nine chapters that came with the instruments and are still chapters
NEW = ['rf-physics', 'rfdev-alfa', 'rfdev-stack', 'rfdev-wifimon', 'sdr-basics', 'sdr-signals', 'sdr-decode', 'rfdev-nrf', 'rf-capstone']
# the part Wireless and Radio, in the order of docs/restructure/BLUEPRINT.md
PART = ['rf-physics', 'sdr-basics', 'sdr-signals', 'sdr-decode', 'wifi', 'rfdev-alfa', 'rfdev-stack', 'rfdev-wifimon', 'ble', 'lowpower', 'lora',
        'rfdev-nrf', 'wltest', 'rf-capstone']
toc = json.loads(read('dist', 'toc.json'))
chapters = toc['chapters']
check(len(EXISTING) == 117 and not set(EXISTING) - {c['id'] for c in chapters}, 'the 117 older chapters keep their ids')
first = next(c['num'] for c in chapters if c['part'] == 'rf')
check([(c['num'], c['id']) for c in chapters if c['part'] == 'rf'] == list(enumerate(PART, first)), 'the part is %03d to %03d, in order' % (first, first + len(PART) - 1))
parts = [p['id'] for p in toc['parts']]
check(parts[parts.index('rf') - 1:parts.index('rf') + 2] == ['sec', 'rf', 'hack'], 'the part sits between Defensive Security and Ethical Hacking')
check(len({c['id'] for c in chapters}) == len(chapters), 'chapter ids are unique')
ids = [card['id'] for c in chapters for card in c['cards']]
new = [card['id'] for c in chapters if c['id'] in NEW for card in c['cards']]
check(len(new) == 25 and all(ids.count(i) == 1 for i in new), 'the 25 command cards of the nine instrument chapters have ids of their own')

# The book itself.
book = json.loads(re.search(r'<script id="book-data"[^>]*>(.*?)</script>', read('dist', 'index.html'), re.S)[1])
mine = {c['id']: c for c in book['chapters'] if c['id'] in NEW}
known = {c['id'] for c in chapters} | {s['id'] for s in toc['special']}
anchors = {c['id']: {b.get('id') for b in c['blocks']} for c in book['chapters']}
warn = re.compile(r'\bown\b|receive only|authoris|offline|read-only|only writes a file|sends power|transmits nothing', re.I)
for cid, c in mine.items():
    raw = json.dumps(c, ensure_ascii=False)
    links = re.findall(r'\]\(#([\w-]+)(?:/([\w-]+))?\)', raw)
    check(all(i in known and (not a or a in anchors[i]) for i, a in links), cid + ': internal links resolve')
    kinds = [b['t'] for b in c['blocks']]
    check('exercise' in kinds and 'checkpoint' in kinds and 'widget' in kinds, cid + ': has a lab, exercises and a checkpoint')
    check(any(b['t'] == 'callout' and b['kind'] == 'danger' and 'written permission' in json.dumps(b) for b in c['blocks']), cid + ': authorisation note')
    for b in c['blocks']:
        if b['t'] == 'cmd':
            check('**Platform.**' in json.dumps(b['how']) and warn.search(' '.join(b['notes'])), '%s: %s has platform and safety notes' % (cid, b['name']))
    check(not re.search(r'aireplay|mdk[34]\b|--deauth', raw), cid + ': no deauthentication or injection commands')

# Code printed in the chapters on Bluetooth LE and on Zigbee, Thread and Matter, run against published sample values.
import contextlib, io
def lesson(chapter, marker):
    code = next(b['code'] for b in next(c for c in book['chapters'] if c['id'] == chapter)['blocks'] if b['t'] == 'code' and b['lang'] == 'run' and marker in b['code'])
    scope = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(code, scope)
    return scope
hop = lesson('ble', 'def rule2')
used = [9, 10, 21, 22, 23, 33, 34, 35, 36]
check([hop['rule2'](e, 0x8E89BED6, list(range(37))) for e in range(4)] == [25, 20, 6, 21], 'channel selection 2, all channels: Bluetooth Core sample data')
check([hop['rule2'](e, 0x8E89BED6, used) for e in (6, 7, 8)] == [23, 9, 34], 'channel selection 2, nine channels: Bluetooth Core sample data')
chips = lesson('lowpower', 'def pattern')
check(chips['TABLE'][1] == '11101101100111000011010100100010' and chips['TABLE'][8] == '10001100100101100000011101111011', 'chip patterns 1 and 8: IEEE 802.15.4 table')

# Lab files.
check(subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'rf_fixtures.py'), '--check'], capture_output=True).returncode == 0, 'lab files match their generator')
spec = importlib.util.spec_from_file_location('rf_fixtures', os.path.join(ROOT, 'tools', 'rf_fixtures.py'))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
check(F.crc24(bytes.fromhex('8D4840D6202CC371C32CE0')) == 0x576098, 'CRC-24 matches a published Mode S frame')
frames = json.loads(read('labs', 'rf', 'adsb_frames.json'))['frames']
check([F.crc24(bytes.fromhex(f['frame'][:22])) == int(f['frame'][22:], 16) for f in frames] == [f['crc_ok'] for f in frames], 'frame verdicts are right')
check(F.cpr_zones(52.2572) == 36 and F.cpr_encode(52.2572, 3.91937, 0)[0] == 93000, 'position coding matches a published message')
pos = json.loads(read('labs', 'rf', 'adsb_position.json'))
check(all(F.crc24(bytes.fromhex(pos[k])) == 0 for k in ('even', 'odd')), 'both position frames have a good CRC')
check(F.crc8(b'123456789') == 0xA2, 'CRC-8 matches the published check value')
rows = [json.loads(x) for x in read('labs', 'rf', 'rtl433_lab.jsonl').splitlines()]
own = {r['time']: r for r in rows if (r['model'], r['id']) == ('Lab-Thermo', 42)}
check(len(own) == 12 and sum(r['temperature_C'] == 85.0 for r in own.values()) == 1, 'twelve own readings, one implausible')
peaks = []
for line in read('labs', 'rf', 'rtl_power_433.csv').splitlines():
    cell = line.split(',')
    level = [float(x) for x in cell[6:]]
    peaks.append(float(cell[2]) + float(cell[4]) * level.index(max(level)))
check(peaks[-1] - peaks[0] == 8000 and len(peaks) == 5, 'the sweep peak moves 8 kHz')
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'tone.cu8')
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'rf_fixtures.py'), '--iq', path], check=True, capture_output=True)
    import cmath
    raw = open(path, 'rb').read()
    n = 256
    iq = [complex(raw[2 * i] - 127.5, raw[2 * i + 1] - 127.5) for i in range(n)]
    best = max(range(-n // 2, n // 2), key=lambda k: abs(sum(s * cmath.exp(-2j * cmath.pi * k * i / n) for i, s in enumerate(iq))))
    check(len(raw) == 131072 and abs(best * 1024000 / n - 100000) <= 4000, 'the generated tone is at 100 kHz')

print('rf: %d failed' % bad)
sys.exit(bool(bad))
