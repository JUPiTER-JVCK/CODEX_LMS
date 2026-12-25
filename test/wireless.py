#!/usr/bin/env python3
"""Check the wireless lab captures against a real tshark.

1. tools/wireless_caps.py is deterministic: running it twice, and running it now, gives the files in labs/wireless/.
2. Every field in a packet's field map that names a Wireshark field (`ws`) is found by tshark at the same offset and length
   (so the page's colours in the hex view are what Wireshark would show).
3. Each capture decrypts with its lab key in tshark, and the plaintext is the text the chapter says.

usage: python3 test/wireless.py        (needs tshark; skips if it is missing)
tshark's Lua is switched off for root, and so are some UAT keys files, so commands run as nobody when root.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, xml.etree.ElementTree as ET

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LAB = os.path.join(ROOT, 'labs', 'wireless')
if not shutil.which('tshark'):
    print('skip: tshark not installed'); sys.exit(0)
bad = 0
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wireless_caps as W


def fail(msg):
    global bad
    bad += 1; print('FAIL:', msg)


# 1. deterministic and in sync with the committed files
tmp = tempfile.mkdtemp(prefix='wl-'); os.chmod(tmp, 0o755)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'wireless_caps.py'), tmp], check=True, capture_output=True)
for n in sorted(os.listdir(tmp)):
    a = open(os.path.join(tmp, n), 'rb').read(); b = open(os.path.join(LAB, n), 'rb').read() if os.path.exists(os.path.join(LAB, n)) else None
    if a != b: fail('labs/wireless/%s is out of date: run python3 tools/wireless_caps.py' % n)
man = json.load(open(os.path.join(LAB, 'manifest.json')))

# the keys each capture needs for decryption, as tshark -o options (taken from the book's printed lab keys)
OPTS = {
    'wifi-wpa2': ['-o', 'wlan.enable_decryption:TRUE', '-o', 'uat:80211_keys:"wpa-pwd","Lab-Only-Passphrase-1:LabNet"'],
    'zigbee-join': ['-o', 'uat:zigbee_pc_keys:"%s","Normal","lab"' % hashlib.sha256(b'lab zigbee network key').digest()[:16].hex()],
    'thread-mle': ['-o', 'uat:ieee802154_keys:"%s","1","Thread hash"' % hashlib.sha256(b'lab thread master key').digest()[:16].hex()],
    'matter-pase': ['-d', 'udp.port==5540,matter'],
    'lorawan-join': ['-o', 'uat:root_keys_lorawan:"%s","%s"' % (W.LW_DEVEUI.hex(), W.LW_APPKEY.hex()),
                     '-o', 'uat:session_keys_lorawan:"260b1234","%s","%s"' % (W.LW_NWKSKEY.hex(), W.LW_APPSKEY.hex())],
}
PREFIX = ['setpriv', '--reuid=65534', '--regid=65534', '--clear-groups'] if os.geteuid() == 0 else []


def tshark(args, pcap):
    r = subprocess.run(PREFIX + ['env', 'HOME=' + tmp, 'tshark', '-r', pcap] + args, capture_output=True, text=True)
    return r.stdout


def pdml_fields(pcap, opts):
    root = ET.fromstring(tshark(opts + ['-T', 'pdml'], pcap))
    pk = []
    for p in root.iter('packet'):
        fields = []
        for e in p.iter('field'):
            if e.get('name') and e.get('pos') is not None:
                fields.append((e.get('name'), int(e.get('pos')), int(e.get('size') or 0)))
        pk.append(fields)
    return pk


n_checked = 0
for c in man:
    path = os.path.join(LAB, c['id'] + '.pcap')
    pk = pdml_fields(path, OPTS.get(c['id'], []))
    if len(pk) != len(c['packets']):
        fail('%s: tshark sees %d packets, the manifest has %d' % (c['id'], len(pk), len(c['packets']))); continue
    for i, (p, fl) in enumerate(zip(c['packets'], pk), 1):
        for L in p['layers']:
            for f in L['fields']:
                ws = f.get('ws')
                if not ws: continue
                n_checked += 1
                hit = [x for x in fl if (x[0] == ws or x[0].startswith(ws + '.')) and x[1] == f['off'] and (x[2] == f['len'] or ws.endswith(('.tag', '.fc')))]
                if not hit:
                    near = [x for x in fl if x[0] == ws or x[0].startswith(ws)][:3]
                    fail('%s packet %d: %s at %d+%d not found by tshark (it has %s)' % (c['id'], i, ws, f['off'], f['len'], near))
print('%d mapped fields checked against tshark' % n_checked)

# 3. decryption
def fields(cap, extra, *flds):
    a = []
    for f in flds: a += ['-e', f]
    return [l.split('\t') for l in tshark(OPTS.get(cap, []) + extra + ['-T', 'fields'] + a, os.path.join(LAB, cap + '.pcap')).strip().split('\n') if l]

rows = fields('wifi-wpa2', ['-Y', 'udp'], 'frame.number', 'udp.payload')
want = {'10': b'temp=21.5C sensor=lab-7', '11': b'ack seq=1'}
got = {r[0]: bytes.fromhex(r[1]) for r in rows if len(r) > 1}
if got != want: fail('wifi-wpa2 decrypted payloads %s != %s' % (got, want))

rows = fields('zigbee-join', ['-Y', 'frame.number >= 5'], 'frame.number', '_ws.col.Info')
if [r[1] for r in rows] != ['ZCL OnOff: Toggle, Seq: 1', 'ZCL OnOff: Toggle, Seq: 2', 'ZCL OnOff: Toggle, Seq: 1']: fail('zigbee-join does not decrypt to three Toggle commands: %s' % rows)

rows = fields('thread-mle', [], 'frame.number', 'mle.cmd', 'mle.tlv.type')
if rows != [['1', '0', '0,3,18'], ['2', '1', '4,5,8,0,18'], ['3', '0', '0,3,18']]: fail('thread-mle does not decrypt to Link Request, Link Accept, Link Request: %s' % rows)

rows = fields('lorawan-join', [], 'frame.number', 'lorawan.mic.status', 'lorawan.frmpayload_decrypted')
want_mic = ['1', '1', '1', '1', '1', '1', '1', '0']       # Wireshark's status values: 1 good, 0 bad
if [r[1] for r in rows] != want_mic: fail('lorawan MIC statuses %s' % [r[1] for r in rows])
dec = {r[0]: bytes.fromhex(r[2]) for r in rows if len(r) > 2 and r[2]}
if dec.get('3') != b'temp=21.5C' or dec.get('4') != b'temp=21.7C' or dec.get('5') != b'door=open': fail('lorawan decrypted payloads %s' % dec)

# 4. no capture may contain a packet Wireshark calls malformed
for c in man:
    n = [l for l in tshark(OPTS.get(c['id'], []) + ['-Y', '_ws.malformed', '-T', 'fields', '-e', 'frame.number'], os.path.join(LAB, c['id'] + '.pcap')).split('\n') if l.strip()]
    if n: fail('%s: malformed packets %s' % (c['id'], n))

# 5. known answers from the specifications (so the crypto is right even where tshark cannot check it)
hx = W.hx
# Bluetooth Core 5.x, Vol 3 Part H, Appendix D.2: c1 sample
r = hx('5783D52156AD6F0E6388274EC6702EE0')
if W.c1(b'\0' * 16, r, hx('07071000000101'), hx('05000800000302'), 1, 0, hx('A1A2A3A4A5A6'), hx('B1B2B3B4B5B6')).hex() != '1e1e3fef878988ead2a74dc5bef13b86':
    fail('BLE c1 does not reproduce the specification sample')
# Bluetooth Core 5.x, Vol 6 Part C: session key sample
if W.aes_ecb(hx('4C68384139F574D836BCF34E9DFB01BF'), hx('0213243546576879ACBDCEDFE0F10213')).hex() != '99ad1b5226a37e3e058e3b8e27c2c666':
    fail('BLE session key does not reproduce the specification sample')
# RFC 4493 AES-CMAC test vectors
k = hx('2b7e151628aed2a6abf7158809cf4f3c')
for msg, want in [('', 'bb1d6929e95937287fa37d129b756746'), ('6bc1bee22e409f96e93d7e117393172a', '070a16b46b4d4144f79bdd9dd04a287c')]:
    if W.cmac(k, hx(msg) if msg else b'').hex() != want: fail('AES-CMAC vector ' + msg[:8])
# the CRC against scapy's independent implementation, when scapy is installed. scapy reads its init argument in the
# byte order of CONNECT_IND, so swap it; the specification (and Ubertooth) reverse all 24 bits, as ble_crc does.
try:
    from scapy.layers.bluetooth4LE import BTLE
    for init in (0x555555, 0x7a3c19):
        for d in (b'\x40\x16abcdefgh', bytes(range(40))):
            if BTLE.compute_crc(d, int.from_bytes(init.to_bytes(3, 'big'), 'little')) != W.ble_crc(d, init): fail('BLE CRC differs from scapy')
except ImportError:
    print('note: scapy not installed, CRC cross-check skipped')

# 6. the chapters themselves: every display filter in the testing chapter, the Lua module, every Python exercise, and every `$ command` transcript
import contextlib, importlib.util, io
sys.path.insert(0, os.path.join(ROOT, 'chapters'))
CH = ['ch_wl_01_wifi', 'ch_wl_02_ble', 'ch_wl_03_lowpower', 'ch_wl_04_lora', 'ch_wl_05_test',
      'ch_rf_00_physics', 'ch_rf_01_alfa', 'ch_rf_01b_stack', 'ch_rf_02_wifimon', 'ch_rf_03_sdr', 'ch_rf_03b_signals',
      'ch_rf_04_decode', 'ch_rf_05_nrf', 'ch_rf_06_capstone']
mods = {}
for n in CH:
    spec = importlib.util.spec_from_file_location(n, os.path.join(ROOT, 'chapters', n + '.py'))
    mods[n] = importlib.util.module_from_spec(spec); spec.loader.exec_module(mods[n])

def tshark_filter(cap, flt, extra):
    r = subprocess.run(PREFIX + ['env', 'HOME=' + tmp, 'tshark', '-r', os.path.join(LAB, cap + '.pcap')] + OPTS.get(cap, []) + extra + ['-Y', flt, '-T', 'fields', '-e', 'frame.number'],
                       capture_output=True, text=True)
    return r.returncode, [int(x) for x in r.stdout.split()]

THREAD_FILTERS = ('wpan.aux_sec.frame_counter == 5000', 'mle.aux_sec.frame_counter == 5000')
seen_thread = False
for cap, flt, want, extra in mods['ch_wl_05_test'].FILTERS:
    if cap == 'thread-mle' and flt in THREAD_FILTERS:
        if seen_thread: continue
        seen_thread = True
        matched = []
        for candidate in THREAD_FILTERS:
            code, got = tshark_filter(cap, candidate, extra)
            if code == 0 and got == want:
                matched.append(candidate)
            elif code == 0 and got:
                fail('display filter %r on %s matches %s, the chapter says %s' % (candidate, cap, got, want))
        if not matched:
            fail('neither Thread counter filter matches %s on %s' % (want, cap))
        continue
    got = [int(x) for x in tshark(OPTS.get(cap, []) + extra + ['-Y', flt, '-T', 'fields', '-e', 'frame.number'], os.path.join(LAB, cap + '.pcap')).split()]
    if got != want: fail('display filter %r on %s matches %s, the chapter says %s' % (flt, cap, got, want))

# the Lua replay detector flags exactly the replayed packets
lua = os.path.join(LAB, 'replay_lab.lua')
for cap, want in [('zigbee-join', [7]), ('thread-mle', [3]), ('lorawan-join', [7]), ('matter-pase', []), ('wifi-wpa2', []), ('ble-pairing', [])]:
    got = [int(x) for x in tshark(['-X', 'lua_script:' + lua, '-Y', 'replaylab.replay == 1', '-T', 'fields', '-e', 'frame.number'], os.path.join(LAB, cap + '.pcap')).split()]
    if got != want: fail('replay_lab.lua flags %s on %s, expected %s' % (got, cap, want))

# every Python exercise: the printed solution must pass its check, and the starter must not
for n, m in mods.items():
    for b in m.blocks:
        if b.get('t') != 'exercise' or b['type'] != 'py': continue
        def attempt(code):
            buf = io.StringIO(); g = {}
            try:
                with contextlib.redirect_stdout(buf): exec(code, g)
                g['out'] = buf.getvalue(); exec(b['check'], g); return True
            except Exception as e: return str(e)[:120]
        r = attempt(b['solution'])
        if r is not True: fail('%s: the solution of %s does not pass its check: %s' % (n, b['id'], r))
        if b['starter'] and attempt(b['starter']) is True: fail('%s: the starter of %s already passes' % (n, b['id']))

# every FILE block is written to one scratch folder, with the lab captures; each `$ command` of every transcript is run there and its output compared
work = tempfile.mkdtemp(prefix='wlch-'); os.chmod(work, 0o777)
for f in os.listdir(LAB):
    if f.endswith(('.pcap', '.py', '.lua')): shutil.copy(os.path.join(LAB, f), work)
for n, m in mods.items():
    for b in m.blocks:
        if b.get('t') == 'code' and b['lang'] == 'file' and b['attrs']['name'] not in os.listdir(work):
            open(os.path.join(work, b['attrs']['name']), 'w').write(b['code'] + '\n')
        elif b.get('t') == 'code' and b['lang'] == 'file':
            if open(os.path.join(work, b['attrs']['name'])).read().strip() != b['code'].strip(): fail('%s: FILE %s differs from the copy in labs/wireless' % (n, b['attrs']['name']))
for f in os.listdir(work): os.chmod(os.path.join(work, f), 0o666)
n_cmds = 0
for n, m in mods.items():
    for b in m.blocks:
        if b.get('t') != 'code' or b['lang'] != 'term' or '$ ' not in b['code']: continue
        cmds, cur = [], None
        for line in b['code'].split('\n'):
            if line.startswith('$ '): cur = [line[2:], []]; cmds.append(cur)
            elif cur and cur[0].endswith('\\'): cur[0] = cur[0][:-1] + ' ' + line.strip()
            elif cur: cur[1].append(line.rstrip())
        for cmd, want in cmds:
            while want and not want[-1]: want.pop()
            r = subprocess.run(PREFIX + ['env', 'HOME=' + work, 'bash', '-c', cmd], cwd=work, capture_output=True, text=True)
            got = [l.rstrip() for l in (r.stdout + (r.stderr if '2>&1' in cmd else '')).split('\n')]
            while got and not got[-1]: got.pop()
            n_cmds += 1
            if got != want: fail('%s: transcript of `%s` differs:\n  chapter: %s\n  actual : %s' % (n, cmd[:90], want, got))
print('%d chapter commands run and compared' % n_cmds)
shutil.rmtree(work, ignore_errors=True)

shutil.rmtree(tmp, ignore_errors=True)
print('wireless: %d failed' % bad)
sys.exit(1 if bad else 0)
