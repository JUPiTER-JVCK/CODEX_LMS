#!/usr/bin/env python3
"""Build the RF instrument lab fixtures: labs/rf/*.{json,jsonl,csv} plus labs/rf/manifest.json.

Everything is synthetic, deterministic and standard-library only: made-up aircraft addresses, a made-up sensor and
adapter reports written in the shape of the real tools' output. The Wi-Fi beacon capture the same chapters use is
labs/wireless/wifi-beacons.pcap, built by tools/wireless_caps.py. The raw IQ tone is generated here on request and is
not committed (the chapters generate a short version in the browser).

usage: python3 tools/rf_fixtures.py [outdir]             (default: labs/rf)
       python3 tools/rf_fixtures.py --check              (exit 1 if a committed fixture is out of date)
       python3 tools/rf_fixtures.py --iq tone_1024k.cu8  (write 65,536 IQ samples, 128 KB)
"""
import hashlib, json, math, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'labs', 'rf')
dumps = lambda v: json.dumps(v, indent=1, ensure_ascii=False) + '\n'


# ---------------------------------------------------------------- Mode S extended squitter
GENERATOR = 0x1FFF409          # 25 bits: the Mode S CRC-24 polynomial with its leading 1
CHARSET = '#ABCDEFGHIJKLMNOPQRSTUVWXYZ#####_###############0123456789######'


def crc24(data):
    """Remainder of data (bytes) divided by the Mode S generator; append it to 11 bytes to make a valid DF17 frame."""
    reg = 0
    for byte in data:
        reg ^= byte << 16
        for _ in range(8):
            reg <<= 1
            if reg & 0x1000000: reg ^= GENERATOR
    return reg


def df17_ident(icao, callsign, type_code=4, category=3):
    """A DF17 aircraft identification frame as upper-case hex."""
    me = type_code << 3 | category
    for ch in callsign.ljust(8, '_'): me = me << 6 | CHARSET.index(ch)
    body = bytes([17 << 3 | 5]) + icao.to_bytes(3, 'big') + me.to_bytes(7, 'big')
    return (body + crc24(body).to_bytes(3, 'big')).hex().upper()


def flip_bit(frame, bit):
    """Flip one bit, counted from 0 at the first bit on the air."""
    raw = bytearray.fromhex(frame); raw[bit // 8] ^= 0x80 >> bit % 8
    return raw.hex().upper()


def adsb():
    truth = [(0xF0CAFE, 'LAB101', 4), (0xF0BEEF, 'TEST7', 4), (0xF0D00D, 'CODEX42', 3)]
    frames = [{'frame': df17_ident(i, c, t), 'crc_ok': True, 'df': 17, 'icao': '%06X' % i, 'type_code': t, 'callsign': c} for i, c, t in truth]
    frames.append({'frame': flip_bit(frames[0]['frame'], 45), 'crc_ok': False, 'note': 'frame 1 with bit 45 flipped: do not trust any field'})
    return {'note': 'SYNTHETIC frames. The addresses and callsigns are made up.', 'frames': frames}


def df17(icao, me):
    """A DF17 frame around a 56-bit message, as upper-case hex."""
    body = bytes([17 << 3 | 5]) + icao.to_bytes(3, 'big') + me.to_bytes(7, 'big')
    return (body + crc24(body).to_bytes(3, 'big')).hex().upper()


def cpr_zones(lat):
    """Number of longitude zones at a latitude (NL in the ADS-B documents)."""
    if abs(lat) >= 87: return 1 if abs(lat) > 87 else 2
    a = 1 - math.cos(math.pi / 30)
    return math.floor(2 * math.pi / math.acos(1 - a / math.cos(math.radians(lat)) ** 2))


def cpr_encode(lat, lon, odd):
    """Airborne position in compact form: 17 bits of latitude and 17 bits of longitude."""
    dlat = 360 / (60 - odd)
    yz = math.floor(2 ** 17 * (lat % dlat) / dlat + .5)
    rlat = dlat * (yz / 2 ** 17 + math.floor(lat / dlat))
    dlon = 360 / max(cpr_zones(rlat) - odd, 1)
    xz = math.floor(2 ** 17 * (lon % dlon) / dlon + .5)
    return yz % 2 ** 17, xz % 2 ** 17


def position():
    icao, lat, lon, feet = 0xF0CAFE, 45.5, -29.25, 36000         # open Atlantic, and no such aircraft
    n = (feet + 1000) // 25
    alt = (n >> 4) << 5 | 1 << 4 | n & 15                        # 12 bits with the Q bit in the middle
    frames = []
    for odd in (0, 1):
        y, x = cpr_encode(lat, lon, odd)
        frames.append(df17(icao, 11 << 51 | alt << 36 | odd << 34 | y << 17 | x))
    return {'note': 'SYNTHETIC. An aircraft that does not exist, over the open Atlantic.', 'icao': '%06X' % icao, 'altitude_ft': feet,
            'lat': lat, 'lon': lon, 'even': frames[0], 'odd': frames[1]}


# ---------------------------------------------------------------- a simple on-off sensor, as pulse and gap lengths
def crc8(data, poly=0x31):
    reg = 0
    for byte in data:
        reg ^= byte
        for _ in range(8): reg = (reg << 1 ^ poly if reg & 0x80 else reg << 1) & 0xff
    return reg


def sensor_frame(ident, tenths, humidity, battery=1, channel=1):
    """Five bytes: id, battery and channel with the top of the temperature, the rest of it, humidity, CRC-8."""
    t = tenths & 0xfff
    body = bytes([ident, battery << 7 | channel << 4 | t >> 8, t & 0xff, humidity])
    return body + bytes([crc8(body)])


def pulses():
    """Pulse-width coding: 1 is 250 us on and 750 us off, 0 is the reverse. Three repeats, 4 ms apart, with timing jitter."""
    rnd = random.Random(250)
    out = []
    for tenths, humidity in ((214, 48), (219, 48), (-35, 61)):
        frame = sensor_frame(42, tenths, humidity); row = []
        for _ in range(3):
            bits = ''.join('{:08b}'.format(b) for b in frame)
            for k, bit in enumerate(bits):
                on, off = (250, 750) if bit == '1' else (750, 250)
                row += [on + rnd.randint(-35, 35), (4000 if k == 39 else off) + rnd.randint(-35, 35)]
        out.append({'display': '%.1f C, %d %%' % (tenths / 10, humidity), 'us': row})
    return {'note': 'SYNTHETIC. Lengths in microseconds: on, off, on, off. What the display of the sensor showed is noted beside each recording.', 'recordings': out}


# ---------------------------------------------------------------- rtl_433 and rtl_power
def sensors():
    rnd = random.Random(433)
    rows = []
    for n in range(12):
        stamp = '2026-12-01 %02d:%02d:00' % (10 + n // 6, n % 6 * 10)
        own = {'time': stamp, 'model': 'Lab-Thermo', 'id': 42, 'battery_ok': 1, 'temperature_C': round(20 + n * 0.2 + rnd.uniform(-.05, .05), 1), 'mic': 'CRC'}
        if n == 7: own['temperature_C'] = 85.0         # a value the room cannot have
        rows.append(own)
        if n in (2, 5): rows.append(dict(own))         # the same transmission decoded twice
        if n in (3, 8): rows.append({'time': stamp, 'model': 'Other-Sensor', 'id': 7, 'battery_ok': 1, 'temperature_C': 4.0, 'mic': 'CHECKSUM'})
    return ''.join(json.dumps(r) + '\n' for r in rows)


def sweep():
    """Five rtl_power rows, 433.900 to 433.960 MHz in 1 kHz bins; the carrier moves from 433.920 to 433.928 MHz."""
    rnd = random.Random(1090)
    low, step, count = 433_900_000, 1000, 60
    out = []
    for n, peak in enumerate([433_920_000, 433_922_000, 433_924_000, 433_926_000, 433_928_000]):
        db = []
        for i in range(count):
            level = -52 + rnd.uniform(-1.5, 1.5)
            away = abs(low + i * step - peak) // step
            if away <= 2: level = [-18, -27, -40][away]
            db.append('%.2f' % level)
        out.append('2026-12-01, 12:%02d:00, %d, %d, %.2f, 32, %s' % (n * 10, low, low + step * count, step, ', '.join(db)))
    return '\n'.join(out) + '\n'


# ---------------------------------------------------------------- adapter reports and board tables
def adapters():
    usb = 'Bus 002 Device 003: ID 0e8d:7961 MediaTek Inc. Wireless_Device'
    fw = ['mt7921u 2-1:1.3: HW/SW Version: 0x8a108a10, Build Time: 20260224110909a',
          'mt7921u 2-1:1.3: WM Firmware Version: ____010000, Build Time: 20260224110949']
    old = {'kernel': '5.15.0', 'lsusb': usb, 'dmesg': ['usb 2-1: New USB device found, idVendor=0e8d, idProduct=7961'], 'modes': [], 'regdomain': None, 'six_ghz': 'no wireless interface'}
    return {'note': 'SYNTHETIC. Written in the shape of lsusb, dmesg, iw list and iw reg get output; not recorded from a real machine.',
            'reports': [old,
                        {'kernel': '5.18.0', 'lsusb': usb, 'dmesg': fw, 'modes': ['managed', 'monitor'], 'regdomain': '00', 'six_ghz': 'disabled'},
                        {'kernel': '6.12.28', 'lsusb': usb, 'dmesg': fw, 'modes': ['managed', 'AP', 'monitor'], 'regdomain': 'DE', 'six_ghz': 'disabled'},
                        {'kernel': '6.18.0', 'lsusb': usb, 'dmesg': fw, 'modes': ['managed', 'AP', 'monitor'], 'regdomain': 'US', 'six_ghz': 'enabled, no-IR'}]}


def boards():
    return {'note': 'Pin tables from the Zephyr board pages. The enumeration text is SYNTHETIC.',
            'boards': {'MDBT50Q-CX-40': {'soc': 'nRF52840', 'button': 'P1.06', 'leds': {'P0.08': 'blue'}, 'zephyr': 'raytac_mdbt50q_cx_40_dongle/nrf52840'},
                       'PCA10059': {'soc': 'nRF52840', 'button': 'P1.06', 'leds': {'P0.06': 'green', 'P0.08': 'red', 'P1.09': 'green (RGB)', 'P0.12': 'blue'}, 'zephyr': 'nrf52840dongle/nrf52840'}},
            'usb': {'bootloader': 'Open DFU Bootloader', 'sniffer': 'nRF Sniffer for Bluetooth LE'}}


def assets():
    return {'note': 'The authorised asset list for the capstone. Anything not listed is out of scope: do not name it in a finding.',
            'scope': 'LAB-2026-12, home lab, passive reception only',
            'assets': [{'name': 'lab-ap-2g', 'type': 'wifi', 'id': '02:1a:11:00:00:01'}, {'name': 'lab-ap-5g', 'type': 'wifi', 'id': '02:1a:11:00:00:02'},
                       {'name': 'lab-ap-6g', 'type': 'wifi', 'id': '02:1a:11:00:00:03'}, {'name': 'lab-thermo', 'type': 'ism', 'id': 'Lab-Thermo/42'},
                       {'name': 'lab-lock', 'type': 'ble', 'id': 'c2:5e:10:00:00:01'}, {'name': 'lab-zigbee', 'type': '802.15.4', 'id': '0x1a2b'}]}


FILES = [('adapter_reports.json', lambda: dumps(adapters()), 'One adapter, four kernels: what each report supports'),
         ('adsb_frames.json', lambda: dumps(adsb()), 'Three valid DF17 identification frames and one damaged copy'),
         ('adsb_position.json', lambda: dumps(position()), 'An even and an odd position frame of an invented aircraft'),
         ('sensor_pulses.json', lambda: json.dumps(pulses(), indent=None, separators=(', ', ': ')) + '\n', 'Pulse and gap lengths of an unknown on-off sensor, three recordings'),
         ('rtl433_lab.jsonl', sensors, 'rtl_433 JSON lines: the lab sensor, repeats, one implausible value and a foreign sensor'),
         ('rtl_power_433.csv', sweep, 'Five rtl_power sweeps with a carrier that moves 8 kHz'),
         ('nrf_boards.json', lambda: dumps(boards()), 'Pins of the MDBT50Q-CX-40 and the PCA10059'),
         ('assets.json', lambda: dumps(assets()), 'The authorised asset list for the capstone')]


def build():
    out = {name: make() for name, make, _ in FILES}
    out['manifest.json'] = dumps([{'name': n, 'what': what, 'bytes': len(out[n].encode()), 'sha256': hashlib.sha256(out[n].encode()).hexdigest()} for n, _, what in FILES])
    return out


def iq_tone(fs=1_024_000, tone=100_000, count=65536, seed=8232):
    """Interleaved unsigned 8-bit I,Q: a complex tone at +100 kHz with noise, the layout rtl_sdr writes."""
    rnd = random.Random(seed); out = bytearray()
    for n in range(count):
        a = 2 * math.pi * tone * n / fs
        for v in (math.cos(a), math.sin(a)): out.append(max(0, min(255, round(127.5 + 80 * v + rnd.gauss(0, 6)))))
    return bytes(out)


def main():
    args = sys.argv[1:]
    if args[:1] == ['--iq']:
        with open(args[1], 'wb') as fh: fh.write(iq_tone())
        return 0
    files = build()
    if '--check' in args:
        stale = []
        for name, text in files.items():
            path = os.path.join(OUT, name)
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != text: stale.append(name)
        print('rf_fixtures:', 'out of date: ' + ', '.join(stale) if stale else 'up to date')
        return int(bool(stale))
    out = args[0] if args else OUT
    os.makedirs(out, exist_ok=True)
    for name, text in files.items():
        with open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n') as fh: fh.write(text)
    print('wrote', len(files), 'files to', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
