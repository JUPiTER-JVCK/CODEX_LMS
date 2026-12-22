"""RF & Wireless Instruments: placement, cards and lab files. Needs a built dist/, but no browser and no radio.

usage: python3 test/rf.py
"""
import hashlib, importlib.util, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0


def check(ok, what):
    global bad
    print('ok  ' if ok else 'FAIL', what)
    bad += not ok


def read(*path):
    with open(os.path.join(ROOT, *path), encoding='utf-8') as f:
        return f.read()


# Placement. The digest covers the ids and order of the 119 chapters that existed before the part was added.
EXISTING = '6b2619ad85d7549500f7b396e32d3f0b129819578d5e997333e9060f0392d36d'
NEW = ['rfdev-alfa', 'rfdev-wifimon', 'sdr-basics', 'sdr-decode', 'rfdev-nrf', 'rf-capstone']
toc = json.loads(read('dist', 'toc.json'))
chapters = toc['chapters']
old = [c['id'] for c in chapters if c['part'] != 'rf']
check(hashlib.sha256('\n'.join(old).encode()).hexdigest() == EXISTING, 'the other 119 chapters keep their ids and order')
check([(c['num'], c['id']) for c in chapters if c['part'] == 'rf'] == list(enumerate(NEW, 85)), 'the RF part is 085 to 090, in order')
parts = [p['id'] for p in toc['parts']]
check(parts[parts.index('rf') - 1:parts.index('rf') + 2] == ['sec', 'rf', 'hack'], 'the RF part sits between Security and Ethical Hacking')
check(len({c['id'] for c in chapters}) == len(chapters), 'chapter ids are unique')
ids = [card['id'] for c in chapters for card in c['cards']]
new = [card['id'] for c in chapters if c['part'] == 'rf' for card in c['cards']]
check(len(ids) == 907 and len(new) == 18 and all(ids.count(i) == 1 for i in new), '907 command cards; the 18 new ids are unique')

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

# Lab files.
check(subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'rf_fixtures.py'), '--check'], capture_output=True).returncode == 0, 'lab files match their generator')
spec = importlib.util.spec_from_file_location('rf_fixtures', os.path.join(ROOT, 'tools', 'rf_fixtures.py'))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
check(F.crc24(bytes.fromhex('8D4840D6202CC371C32CE0')) == 0x576098, 'CRC-24 matches a published Mode S frame')
frames = json.loads(read('labs', 'rf', 'adsb_frames.json'))['frames']
check([F.crc24(bytes.fromhex(f['frame'][:22])) == int(f['frame'][22:], 16) for f in frames] == [f['crc_ok'] for f in frames], 'frame verdicts are right')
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
