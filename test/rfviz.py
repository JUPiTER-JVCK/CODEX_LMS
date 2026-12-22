"""RF and wireless instrument labs: Python parity, interactions, and how the part appears in the reader."""
import cmath
import importlib.util
import json
import math
import os

from v3viz import PAGE, output, run

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('rf_fixtures', os.path.join(ROOT, 'tools', 'rf_fixtures.py'))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)


def parity(page):
    call = lambda name, *args: page.evaluate('([n, a]) => window.__rf[n](...a)', [name, list(args)])
    frames = [f['frame'] for f in json.load(open(os.path.join(ROOT, 'labs/rf/adsb_frames.json'), encoding='utf-8'))['frames']]
    for frame in frames:
        assert call('crc24', frame[:22]) == F.crc24(bytes.fromhex(frame[:22]))
    assert call('flip', frames[0], 45) == frames[3]
    for f, fs in ((20, 28.8), (8.8, 28.8), (14.4, 28.8), (28.5, 28.8)):
        assert abs(call('fold', f, fs) - min(f % fs, fs - f % fs)) < 1e-9, f
    assert call('wrap', 600, 1024) == -424 and call('wrap', -600, 1024) == 424 and call('wrap', 100, 1024) == 100
    size, offset, rate = 64, 100, 1024
    levels = call('spectrum', offset, rate, size)
    dft = [abs(sum(cmath.exp(2j * cmath.pi * n * (offset / rate - k / size)) for n in range(size))) for k in range(-32, 32)]
    assert levels.index(max(levels)) == dft.index(max(dft))
    assert [call('bleFreq', c) for c in (0, 10, 11, 36, 37, 38, 39)] == [2404, 2424, 2428, 2478, 2402, 2426, 2480]
    assert sorted(call('bleFreq', c) for c in range(40)) == list(range(2402, 2481, 2))
    assert [call('wpanFreq', c) for c in (11, 26)] == [2405, 2480]
    for metres, mhz in ((1, 2437), (10, 5180), (200, 433.92)):
        assert abs(call('fspl', metres, mhz) - (20 * math.log10(metres) + 20 * math.log10(mhz) - 27.55)) < 1e-9
    assert round(call('noiseFloor', 20e6, 6)) == -95
    fast = call('link', 'fast', 10, 1)
    assert -2 < fast['margin'] < 0 < call('link', 'fast', 10, 0)['margin'], fast
    assert call('lineCode', 'manchester', '10') == '00111100' and call('lineCode', 'pwm', '10') == '10001110'
    assert call('lineCode', 'ppm', '10') == '100010' and call('longestRun', call('lineCode', 'nrz', '0000')) == 16
    for name, size, total in (('ble', 7, 28), ('zigbee', 0, 54), ('thread', 96, 133), ('zigbee', 79, 133), ('plain', 57, 133)):
        assert call('overhead', name, size)['total'] == total, name       # 133 = 6 bytes of PHY and a full 127-byte frame
    # the reader: navigation, search and the Atlas
    ids = ['rf-physics', 'rfdev-alfa', 'rfdev-stack', 'rfdev-wifimon', 'sdr-basics', 'sdr-signals', 'sdr-decode', 'rfdev-nrf', 'rfdev-layers', 'rf-capstone']
    for cid in ids:
        assert page.locator(f'#side a[href="#{cid}"]').count(), cid
    for query, route in (('rtl_433', '#sdr-decode/cmd-rtl-433'), ('nrfutil', '#rfdev-nrf/cmd-'), ('modinfo', '#rfdev-stack/cmd-modinfo'), ('Link Budgets', '#rf-physics'), ('RF Capstone', '#rf-capstone'), ('bias tee', '#sdr-basics')):
        page.locator('#q').fill(query)
        page.locator(f'#results a[href^="{route}"]').first.wait_for(timeout=5000)
    page.locator('#q').fill('')
    page.goto(PAGE + 'atlas')
    page.locator('#aq').fill('rtl')
    names = page.locator('.atl-nm').all_inner_texts()
    assert {'rtl_test', 'rtl_sdr', 'rtl_433', 'rtl_power', 'rtl_fm', 'rtl_biast'} <= set(names), names
    page.goto(PAGE + 'practice')
    page.locator('#page a[href^="#rf-capstone"]').first.wait_for()
    print('PASS parity, navigation, search, Atlas, Practice Hub')


def adapter(lab, _):
    lab.get_by_label('Kernel report').select_option('2')
    lab.get_by_label('Claim').select_option('monitor')
    output(lab, 'Supported', 'declared mode')
    for claim in ('capture', 'inject', 'model'):
        lab.get_by_label('Claim').select_option(claim)
        output(lab, 'Not shown')
    lab.get_by_label('Claim').select_option('six')
    output(lab, 'Contradicted', 'disabled')


def iq(lab, _):
    output(lab, 'one bin is 16.0 kHz', 'appears at 100 kHz')
    lab.get_by_label('Signal offset').fill('600')
    output(lab, 'appears at -424 kHz', 'alias')
    lab.locator('select').select_option('2048')
    output(lab, 'appears at 600 kHz', 'inside the band')


def fold(lab, _):
    output(lab, '20.0 MHz and 8.8 MHz')
    lab.get_by_label('Signal at the antenna').fill('8.8')
    output(lab, '8.8 MHz and 20.0 MHz', 'stays put')


def adsb(lab, _):
    output(lab, 'LAB101', 'CRC good')
    bit = lab.get_by_label('Bit to flip')
    bit.fill('45')
    output(lab, 'CRC failed')
    bit.fill('100')
    output(lab, 'LAB101', 'CRC failed')
    bit.fill('112')
    output(lab, 'whole number from 0 to 111')
    bit.fill('')
    lab.get_by_label('Frame').select_option('3')
    output(lab, 'CRC failed')


def sweep(lab, _):
    output(lab, '433.920000', '434 Hz', '8.0 kHz')
    lab.locator('select').select_option('4')
    output(lab, '433.928000')
    lab.get_by_label('Receiver error').fill('50')
    output(lab, '8.0 kHz of movement remains')
    lab.get_by_label('Receiver error').fill('500')
    output(lab, 'from -100 to 100')


def pins(lab, _):
    output(lab, '1 of 4 indicators', 'nothing fitted')
    lab.get_by_label('Firmware built for').select_option('MDBT50Q-CX-40')
    output(lab, '1 of 1 indicators', 'Firmware and board match')


def channel(lab, _):
    output(lab, '2425 MHz', '2450 MHz', 'proves nothing')
    lab.get_by_label('Sniffer channel').select_option('20')
    output(lab, 'Same channel')
    lab.get_by_label('Protocol').select_option('ble')
    output(lab, '2402 MHz', '2426 MHz')


def report(lab, _):
    check = lab.get_by_role('button', name='Check the report')
    check.click()
    output(lab, '0 of 7')
    for i, choice in enumerate(['keep', 'drop', 'keep', 'drop', 'drop', 'keep', 'drop']):
        lab.locator('select').nth(i).select_option(choice)
    check.click()
    output(lab, '7 of 7', 'not on the asset list')


def budget(lab, _):
    output(lab, 'Works, with a margin of 48 dB')
    lab.get_by_label('Radio link').select_option('fast')
    output(lab, 'Does not decode. Short by 1 dB')
    lab.get_by_label('Walls').fill('0')
    output(lab, 'Works on a good day')


def stack(lab, _):
    output(lab, 'first missing', 'Install the firmware package')
    lab.get_by_label('Fault').select_option('password')
    output(lab, 'Connected, with an address', 'The radio is fine')
    lab.get_by_label('Fault').select_option('none')
    output(lab, 'Every step left its trace')


def codes(lab, _):
    output(lab, 'Message takes 8 bit times', 'Every sample falls on the right side')
    lab.get_by_label('Bits').fill('00000000')
    lab.get_by_label('Line code').select_option('nrz')
    output(lab, 'without a change: 8 bit times')
    lab.get_by_label('Line code').select_option('manchester')
    output(lab, 'without a change: 0.5 bit times')
    lab.get_by_label('Noise').fill('100')
    output(lab, 'wrong side')
    lab.get_by_label('Bits').fill('012')
    output(lab, 'Enter 1 to 12 bits')


def layers(lab, _):
    output(lab, '28 bytes on the air, 224 µs', '25 per cent')
    lab.get_by_label('System').select_option('plain')
    lab.get_by_label('Message').fill('80')
    output(lab, 'must be split')
    lab.get_by_label('System').select_option('thread')
    output(lab, '117 bytes on the air')


if __name__ == '__main__':
    run([('rf-physics', 'rflink', budget), ('rfdev-stack', 'rfstack', stack), ('sdr-signals', 'rflinecode', codes), ('rfdev-layers', 'rflayers', layers),
         ('rfdev-alfa', 'rfadapter', adapter), ('sdr-basics', 'rfiq', iq), ('sdr-basics', 'rffold', fold),
         ('sdr-decode', 'rfadsb', adsb), ('sdr-decode', 'rfsweep', sweep), ('rfdev-nrf', 'rfpins', pins),
         ('rfdev-nrf', 'rfchannel', channel), ('rf-capstone', 'rfreport', report)], parity)
