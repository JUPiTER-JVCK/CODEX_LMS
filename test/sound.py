"""The labs, the sound output and the project of the chapter `sound`.

Labs: every control changes the picture or the numbers, the numbers are the ones this file works out for itself, one choice is right,
and every wrong one gets its own reply. Sound: no AudioContext before a click, never more than 0.1 of full scale, 10 ms fades, at most
1.5 seconds, and a Stop button that works. This is measured on the samples that really reach the output. Project: done from start to
finish with nothing but the files the page offers for download.

usage: python3 test/sound.py        (needs dist/ served, see test/served.py)
       python3 test/sound.py --shots DIR     also stores pictures of the opening and of every lab
"""
import cmath, functools, math, os, re, struct, subprocess, sys, tempfile, wave
from playwright.sync_api import sync_playwright
from served import BASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, 'labs/sound')
SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else ''
CAP, LONGEST, FADE = 0.1, 1.5, 0.01
LABS = {'sound-wave': 'soundwave', 'sound-sampling': 'soundsample', 'sound-bits': 'soundbits', 'sound-buffer': 'soundbuffer', 'sound-codec': 'soundcodec'}
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


# Counts the audio contexts and copies every sample on its way to the loudspeaker. The recorder itself makes no sound.
RECORDER = '''(() => {
  const Real = window.AudioContext, join = AudioNode.prototype.connect, log = window.__heard = { made: 0, rate: 0, blocks: [] };
  window.AudioContext = class extends Real { constructor(...a) { super(...a); log.made++; log.rate = this.sampleRate; } };
  AudioNode.prototype.connect = function (to, ...rest) {
    if (to instanceof AudioDestinationNode) {
      const tap = this.context.createScriptProcessor(2048, 1, 1);
      tap.onaudioprocess = e => { const d = e.inputBuffer.getChannelData(0); if (d.some(v => v !== 0)) log.blocks.push([Math.round(e.playbackTime * log.rate), Array.from(d)]); };
      join.call(this, tap); join.call(tap, to); (log.keep = log.keep || []).push(tap);
    }
    return join.call(this, to, ...rest);
  };
})()'''


def lab(page, ident):
    return page.locator('#lab-' + ident)


def evidence(box):
    return box.locator('.v3-results').inner_text()


def state(box):
    """What a reader sees: the numbers and the pixels of the pictures."""
    return evidence(box), box.locator('canvas').evaluate_all('l => l.map(c => c.toDataURL()).join()')


def slide(box, label, value):
    box.get_by_label(label, exact=True).evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); }", str(value))


def pick(box, label, value):
    box.get_by_label(label, exact=True).select_option(str(value))


def tick(box, label, on):
    box.get_by_label(label, exact=True).set_checked(on)


def says(box, *wanted):
    text = re.sub(r'\s+', ' ', evidence(box))
    missing = [w for w in wanted if w not in text]
    check(not missing, '%s shows %s%s' % (box.get_attribute('id'), ', '.join(wanted), ' (missing %s in: %s)' % (missing, text[:400]) if missing else ''))


def changes(page, box, what, action):
    before = state(box)
    action()
    page.wait_for_timeout(60)
    after = state(box)
    check(before != after, '%s: %s changes the evidence' % (box.get_attribute('id'), what))


def ask(box, right, wrong):
    """One right choice, and a reply of its own for every wrong one."""
    group, said = box.get_by_role('group'), box.locator('.sound-said')
    button = group.get_by_role('button', name='Check')
    button.click()
    check('Choose' in said.inner_text(), '%s: nothing chosen is not an answer' % box.get_attribute('id'))
    labels = [t.strip() for t in group.locator('label').all_inner_texts()]
    check(sorted(labels) == sorted([right[0], *wrong]), '%s offers %s' % (box.get_attribute('id'), labels))
    check(labels[0] != right[0], '%s: the right choice is not simply the first' % box.get_attribute('id'))
    for label, reply in [*wrong.items(), right]:
        group.get_by_label(label, exact=True).check()
        button.click()
        text = said.inner_text()
        check(reply in text and text.startswith('Right.') == (label == right[0]), '%s: "%s" is answered with: %s' % (box.get_attribute('id'), label, text))
    check(not re.search(r'(?<![\d.,])%s(?![\d.,])' % re.escape(right[0]), evidence(box)), '%s: the evidence does not print the answer' % box.get_attribute('id'))


# ---------------------------------------------------------------------------------------------------------------- the same sums, once more
def db(ratio):
    return 20 * math.log10(ratio)


def quantise(samples, bits):
    half = 2 ** (bits - 1)
    return [max(-half, min(half - 1, math.floor(v * half + 0.5))) for v in samples]


def tone(freq, rate, n, height):
    return [height * math.sin(2 * math.pi * freq * k / rate) for k in range(n)]


def alias(freq, rate):
    return abs(freq - rate * round(freq / rate))


def level(samples, freq, rate, full=32768):
    total = sum(v * cmath.exp(-2j * math.pi * freq * k / rate) for k, v in enumerate(samples))
    return db(max(1e-9, 2 * abs(total) / len(samples) / full))


# ---------------------------------------------------------------------------------------------------------------- the labs
def labs(page):
    box = lab(page, 'sound-wave')
    slide(box, 'Frequency', 440)
    slide(box, 'Amplitude', 0.5)
    says(box, '2.27 ms', '78.0 cm', '-6.0 dBFS')
    changes(page, box, 'the frequency', lambda: slide(box, 'Frequency', 1000))
    says(box, '1.00 ms', '34.3 cm')
    changes(page, box, 'the amplitude', lambda: slide(box, 'Amplitude', 0.1))
    says(box, '-20.0 dBFS')
    slide(box, 'Amplitude', 1)
    says(box, ' 0.0 dBFS')
    ask(box, ('0.0625', 'Four halvings'), {'0.125': 'three halvings, -18 dB', '0.25': 'Two halvings, -12 dB', '0.02': 'about -34 dB'})

    box = lab(page, 'sound-sampling')
    tick(box, 'Filter before sampling', False)
    for freq, rate in ((7000, 8000), (9000, 8000), (3000, 8000), (12000, 16000), (12000, 48000), (11900, 8000)):
        pick(box, 'Sample rate', rate)
        slide(box, 'Tone', freq)
        says(box, f'{freq:,} Hz', f'{rate / 2:,.0f} Hz', f'The samples describe {alias(freq, rate):,} Hz')
    pick(box, 'Sample rate', 8000)
    slide(box, 'Tone', 4000)
    says(box, 'every sample is 0')
    changes(page, box, 'the tone', lambda: slide(box, 'Tone', 7000))
    changes(page, box, 'the filter', lambda: tick(box, 'Filter before sampling', True))
    says(box, 'The samples describe silence')
    changes(page, box, 'the sample rate', lambda: pick(box, 'Sample rate', 16000))
    says(box, 'The samples describe 7,000 Hz')
    changes(page, box, 'the filter, for a tone it lets through,', lambda: tick(box, 'Filter before sampling', False))
    check('11,025' not in box.get_by_label('Sample rate', exact=True).inner_text(), 'sound-sampling: the rate of the question cannot be set')
    ask(box, ('1,025 Hz', '10,000 - 11,025'), {'5,512.5 Hz': 'the limit, half the rate', '4,487.5 Hz': 'You subtracted half the rate', '10,000 Hz': 'stays above 5,512.5 Hz'})

    box = lab(page, 'sound-bits')
    tick(box, 'Dither', False)
    for bits, dbfs in ((8, 0), (16, -6), (16, -24), (12, -12), (4, -6), (2, 0)):
        pick(box, 'Level', dbfs)
        slide(box, 'Bits', bits)
        half, wave_ = 2 ** (bits - 1), tone(997, 48000, 48000, 10 ** (dbfs / 20))
        out = quantise(wave_, bits)
        span = max(out) - min(out) + 1
        ratio = 10 * math.log10(sum(v * v for v in wave_) / sum((q / half - v) ** 2 for q, v in zip(out, wave_)))
        says(box, f'{2 ** bits:,}', f'{span:,} steps, which {math.log2(span):.1f} bits can count', f'{ratio:.1f} dB')
    pick(box, 'Level', -24)
    slide(box, 'Bits', 3)
    says(box, 'every number is 0', 'gone')
    changes(page, box, 'dither', lambda: tick(box, 'Dither', True))
    check('gone' not in evidence(box) and re.search(r'-2[345]\.\d dBFS', evidence(box)), 'lab-sound-bits: dither brings the lost tone back at its level (%s)' % evidence(box).replace('\n', ' ')[-300:])
    changes(page, box, 'the number of bits', lambda: slide(box, 'Bits', 6))
    changes(page, box, 'the level', lambda: pick(box, 'Level', -6))
    check('-36' not in box.get_by_label('Level', exact=True).inner_text(), 'sound-bits: the level of the question cannot be set')
    ask(box, ('10', 'about 6 dB each'), {'16': 'size of the container', '6': 'number left unused', '4': 'about 6 dB, not 3'})

    box = lab(page, 'sound-buffer')
    for frames, rate, pause in ((512, 48000, 0), (512, 48000, 12), (512, 48000, 10), (64, 44100, 50), (4096, 44100, 50), (4096, 48000, 0)):
        pick(box, 'Block size', frames)
        pick(box, 'Sample rate', rate)
        slide(box, 'Pause', pause)
        block = 1000 * frames / rate
        gap = max(0, pause - block)
        says(box, f'{block:.1f} ms', f'{2 * block:.1f} ms', f'{gap:.1f} ms' if gap else 'none')
    changes(page, box, 'the block size', lambda: pick(box, 'Block size', 128))
    changes(page, box, 'the sample rate', lambda: pick(box, 'Sample rate', 44100))
    changes(page, box, 'the pause', lambda: slide(box, 'Pause', 20))
    check('96' not in box.get_by_label('Sample rate', exact=True).inner_text(), 'sound-buffer: the rate of the question cannot be set')
    ask(box, ('5.3 ms', 'two blocks'), {'2.7 ms': 'one each way', '10.7 ms': 'at 48,000 Hz', '512 ms': 'counts frames'})

    box = lab(page, 'sound-codec')
    tick(box, 'Loud tone', True)
    for loud in (-6, -11, -12, -40):
        slide(box, 'Level of the loud tone', loud)
        rows = {}
        for freq, own in ((1100, -40), (3000, -30)):
            mask = loud - 20 - 60 * abs(math.log2(freq / 1000))
            rows[freq] = f'{freq:,} Hz {own} dBFS {mask:.0f} dBFS ' + ('dropped' if own < mask else 'kept')
        says(box, *rows.values())
    changes(page, box, 'the level of the loud tone', lambda: slide(box, 'Level of the loud tone', -6))
    changes(page, box, 'the loud tone', lambda: tick(box, 'Loud tone', False))
    check('dropped' not in evidence(box).split('\n', 1)[1].replace('Nothing is dropped', ''), 'lab-sound-codec: without the loud tone nothing is dropped')
    check('not the MP3 model' in box.inner_text(), 'lab-sound-codec says that its rule is invented')
    ask(box, ('950 Hz at -35 dBFS', 'about -30 dBFS'), {'900 Hz at -20 dBFS': 'about -35 dBFS', '2,000 Hz at -50 dBFS': '-86 dBFS', '600 Hz at -45 dBFS': 'about -70 dBFS'})


# ---------------------------------------------------------------------------------------------------------------- the sound
def heard(page):
    """The samples since the last call, as one list, and how long the sound in them lasts."""
    blocks = page.evaluate('() => window.__heard.blocks.splice(0)')
    rate = page.evaluate('() => window.__heard.rate')
    if not blocks:
        return [], rate
    first, out = blocks[0][0], []
    for at, values in blocks:
        missing = at - first - len(out)
        out += [0.0] * missing if missing >= 1024 else []       # playbackTime wobbles by a few hundred samples; only a silent block is a gap
        out += values
    loud = [i for i, v in enumerate(out) if v]
    return out[loud[0]:loud[-1] + 1], rate


def sound(page):
    made = lambda: page.evaluate('() => window.__heard.made')
    check(made() == 0, 'opening the chapter creates no AudioContext')
    page.mouse.wheel(0, 4000)
    for ident in LABS:
        box = lab(page, ident)
        for control in box.locator('.v3-controls input, .v3-controls select').all():
            control.focus()
        check(box.get_by_role('button', name='Stop').count() == 1 and 'Start with your volume low.' in box.inner_text(), ident + ' has a Stop button and asks for a low volume')
    slide(lab(page, 'sound-wave'), 'Frequency', 500)
    lab(page, 'sound-wave').get_by_role('button', name='Check').click()
    lab(page, 'sound-wave').get_by_role('button', name='Stop').click()
    check(made() == 0, 'scrolling, moving a control, answering and Stop create none either')

    # every lab as loud as its controls allow
    slide(lab(page, 'sound-wave'), 'Amplitude', 1)
    slide(lab(page, 'sound-sampling'), 'Tone', 3000)
    pick(lab(page, 'sound-bits'), 'Level', 0)
    slide(lab(page, 'sound-bits'), 'Bits', 2)
    tick(lab(page, 'sound-bits'), 'Dither', True)
    pick(lab(page, 'sound-buffer'), 'Block size', 64)
    slide(lab(page, 'sound-buffer'), 'Pause', 50)
    tick(lab(page, 'sound-codec'), 'Loud tone', True)
    slide(lab(page, 'sound-codec'), 'Level of the loud tone', -6)
    loudest = 0
    for ident in LABS:
        for button in lab(page, ident).get_by_role('button', name=re.compile('^Play')).all():
            button.click()
            page.wait_for_timeout(1900)
            got, rate = heard(page)
            name = '%s, "%s"' % (ident, button.inner_text())
            top, long = max(map(abs, got), default=0), len(got) / rate
            loudest = max(loudest, top)
            check(0 < top <= CAP + 1e-6, '%s: the loudest sample is %.4f of full scale' % (name, top))
            check(1.3 < long <= LONGEST + 0.001, '%s: %.3f s long' % (name, long))
            ends = max(max(map(abs, got[:int(rate * FADE / 5)])), max(map(abs, got[-int(rate * FADE / 5):])))
            check(ends <= CAP * 0.21, '%s: it fades in and out (%.4f in the first and last 2 ms)' % (name, ends))
    check(loudest > 0.09, 'the recorder heard a full-scale tone at the cap (%.4f)' % loudest)
    check(made() == 1, 'all labs share one AudioContext (%d)' % made())

    box = lab(page, 'sound-wave')
    slide(box, 'Frequency', 1000)
    for _ in range(4):
        box.get_by_role('button', name='Play').click()
        page.wait_for_timeout(120)
    box.get_by_role('button', name='Stop').click()
    page.wait_for_timeout(700)
    got, rate = heard(page)
    check(max(map(abs, got)) <= CAP + 1e-6, 'pressing Play four times does not add the tones up (%.4f)' % max(map(abs, got)))
    check(len(got) / rate < 1.2, 'Stop ends the sound at once (%.2f s)' % (len(got) / rate))
    check(max(map(abs, got[-int(rate * FADE / 5):])) <= CAP * 0.25, 'and it fades out')

    box = lab(page, 'sound-sampling')
    tick(box, 'Filter before sampling', False)
    pick(box, 'Sample rate', 8000)
    for freq, name, why in ((12000, 'Play the tone itself', '8,000 Hz'), (8000, 'Play the samples', 'silence')):
        slide(box, 'Tone', freq)
        box.get_by_role('button', name=name).click()
        page.wait_for_timeout(300)
        check(not heard(page)[0] and why in box.locator('.sound-now').inner_text(), 'a tone of %d Hz: "%s" plays nothing and says why (%s)' % (freq, name, box.locator('.sound-now').inner_text()))
    # an alias is played as the low tone it became
    slide(box, 'Tone', 7000)
    box.get_by_role('button', name='Play the samples').click()
    page.wait_for_timeout(1900)
    got, rate = heard(page)
    # the best of several pieces of 20 ms, because a busy computer may lose a block of the recording
    piece = rate // 50
    low, high = max((level(got[k:k + piece], 1000, rate, 1), -level(got[k:k + piece], 7000, rate, 1)) for k in range(piece * 5, len(got) - piece * 5, piece * 4))
    high = -high
    check(abs(low - db(CAP * 0.85)) < 0.3 and high < -50, '7,000 Hz at 8,000 samples a second is heard as 1,000 Hz (%.1f dBFS there, %.1f at 7,000 Hz)' % (low, high))

    lab(page, 'sound-wave').get_by_role('button', name='Play').click()
    page.wait_for_timeout(200)
    page.evaluate("() => { location.hash = '#codes'; }")
    page.wait_for_timeout(500)
    heard(page)
    page.wait_for_timeout(500)
    check(not heard(page)[0], 'leaving the chapter ends the sound')
    page.goto(BASE + 'sound')
    page.wait_for_selector('#lab-sound-wave canvas')


# ---------------------------------------------------------------------------------------------------------------- keyboard, sizes, colours
def keyboard(page):
    check(lab(page, 'sound-codec').get_by_label('Level of the loud tone', exact=True).is_disabled(), 'sound-codec: without the loud tone its level cannot be set')
    tick(lab(page, 'sound-codec'), 'Loud tone', True)
    for ident in LABS:
        box = lab(page, ident)
        for control in box.locator('.v3-controls input[type=range]').all():
            control.focus()
            before = state(box)
            page.keyboard.press('ArrowLeft')
            page.wait_for_timeout(60)
            check(state(box) != before, '%s: an arrow key moves "%s"' % (ident, control.get_attribute('aria-label')))
            check(re.search(r'\d', control.get_attribute('aria-valuetext') or ''), '%s: a screen reader hears "%s"' % (ident, control.get_attribute('aria-valuetext')))
        first = box.locator('.sound-ask input').first
        first.focus()
        page.keyboard.press('ArrowDown')
        check(box.locator('.sound-ask input').nth(1).is_checked(), ident + ': arrow keys move through the answers')
        page.keyboard.press('Tab')
        page.keyboard.press('Enter')
        check(len(box.locator('.sound-said').inner_text()) > 20, ident + ': Tab and Enter check the answer')
        names = box.locator('canvas').evaluate_all("l => l.map(c => c.getAttribute('role') + ' ' + c.getAttribute('aria-label'))")
        check(names and all(n.startswith('img ') and len(n) > 60 for n in names), ident + ': every picture is described in words')


def fits(page, name):
    """No sideways scrolling, and pictures that are drawn at the size they are shown."""
    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), name + ': the page does not scroll sideways')
    for ident in LABS:
        box = lab(page, ident)
        wide = box.evaluate("b => [...b.querySelectorAll('*')].filter(e => e.getBoundingClientRect().right > b.getBoundingClientRect().right + 1).map(e => e.tagName + '.' + e.className)")
        check(not wide, '%s: %s stays inside its frame %s' % (name, ident, wide[:3]))
        flat = box.locator('canvas').evaluate_all("l => l.filter(c => new Set(c.getContext('2d').getImageData(0, 0, c.width, c.height).data).size < 6).length")
        check(flat == 0, '%s: the pictures of %s are drawn' % (name, ident))
        moving = box.evaluate('b => b.getAnimations({ subtree: true }).length')
        check(moving == 0, '%s: nothing in %s moves by itself' % (name, ident))


# ---------------------------------------------------------------------------------------------------------------- the project
SOLUTION = {
    'peak': '    largest = max(abs(v) for v in samples)\n    return 20 * math.log10(largest / 32768) if largest else None\n',
    'at_limit': '    return sum(v in (32767, -32768) for v in samples)\n',
    'step': '    found = 0\n    for v in samples:\n        found = math.gcd(found, v)\n    return found\n',
}


def measured(folder, *names):
    r = subprocess.run([sys.executable, '-I', 'measure.py', *names], cwd=folder, capture_output=True, text=True)
    check(r.returncode == 0, 'measure.py runs %s' % r.stderr[-300:])
    out = {}
    for part in re.split(r'\n(?=\S)', r.stdout.strip()):
        name = part.split(':')[0]
        out[name] = {'text': part, 'seconds': float(re.search(r'([\d.]+) s\n', part)[1]), 'levels': {float(f): float(v) for f, v in re.findall(r'([\d.]+) Hz +(-?[\d.]+) dBFS', part)}}
        out[name]['limit'], out[name]['step'] = re.search(r'at the limit (\w+) \| step (\w+)', part).groups()
    return out


def near(value, wanted, by=0.06):
    return abs(value - wanted) <= by


def project(page):
    names = ['original.wav', *('copy-%s.wav' % c for c in 'abcde'), 'measure.py', 'make.py']
    with tempfile.TemporaryDirectory() as folder:
        for step in page.locator('#sound-project details.step').all():
            step.evaluate('d => { d.open = true; }')
        for name in names:
            with page.expect_download() as got:
                page.get_by_role('button', name='Download ' + name).click()
            got.value.save_as(os.path.join(folder, name))
            with open(os.path.join(FILES, name), 'rb') as a, open(os.path.join(folder, name), 'rb') as b:
                check(got.value.suggested_filename == name and a.read() == b.read(), 'the page gives out ' + name)
        order = page.locator('#sound-project').inner_text()
        check(order.index('Download measure.py') < order.index('Download make.py'), 'the recipe comes after the measuring')

        # step 1 without a Mac: the headers through Python
        head = {}
        for name in names[:6]:
            with wave.open(os.path.join(folder, name)) as w:
                head[name] = (w.getframerate(), 8 * w.getsampwidth(), w.getnchannels(), round(w.getnframes() / w.getframerate(), 3))
        check(head == {'original.wav': (48000, 16, 1, 0.5), 'copy-a.wav': (48000, 16, 1, 0.5), 'copy-b.wav': (48000, 16, 1, 0.5),
                       'copy-c.wav': (8000, 16, 1, 0.5), 'copy-d.wav': (8000, 16, 1, 0.5), 'copy-e.wav': (44100, 16, 1, 0.544)}, 'the headers say what step 1 expects %s' % head)

        # step 2: the starter runs, but does not know the answers; then the reader writes three functions
        raw = measured(folder, *names[:6])
        shown = page.locator('#sound-project .cb.term').first.inner_text()
        check(raw['original.wav']['text'].split() == shown[shown.index('original.wav: '):].split(), 'the chapter prints what the starter prints')
        check(all(r['limit'] == r['step'] == 'None' and 'peak TODO' in r['text'] for r in raw.values()), 'the starter leaves the three functions to the reader')
        path = os.path.join(folder, 'measure.py')
        with open(path, encoding='utf-8') as f:
            code = f.read()
        for name, body in SOLUTION.items():
            code, n = re.subn(r'(def %s\(samples\):\n)    """TODO: (.*?)"""\n' % name, lambda m: m[1] + '    """%s"""\n' % m[2] + body, code)
            check(n == 1, 'there is one place to write ' + name)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(code)

        # step 3: every fault shows in the numbers the chapter prints
        m = measured(folder, *names[:6])
        o, a, b, c, d, e = (m[n] for n in names[:6])
        check(near(o['levels'][1000], -6) and near(o['levels'][10000], -12) and o['levels'][3000] < -60, 'original: 1,000 and 10,000 Hz and nothing else')
        check(a['limit'] == '11000' and all(r['limit'] == '0' for r in (o, b, c, d, e)), 'A: 11,000 samples at the limit, and none elsewhere')
        check(all(near(a['levels'][f], v) for f, v in ((3000, -19.4), (8000, -15.9), (12000, -14.3), (1000, 0.4))), 'A: new tones, and 1,000 Hz at +0.4 dBFS')
        check(b['step'] == '1024' and all(r['step'] == '1' for r in (o, a, c, d, e)), 'B: its numbers move in steps of 1,024, elsewhere 1')
        check(near(c['levels'][2000], -12) and 10000 not in c['levels'], 'C: a tone at 2,000 Hz that nobody recorded')
        check(d['levels'][2000] < -60 and near(d['levels'][1000], -6), 'D: honest')
        check(near(e['seconds'], 0.544, 0.0005) and near(e['levels'][1000], -53, 0.5), 'E: too long, and nothing at 1,000 Hz')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(code.replace('TONES = (1000,', 'TONES = (918.75, 1000,'))
        check(near(measured(folder, 'copy-e.wav')['copy-e.wav']['levels'][918.75], -6), 'E: with 918.75 added to TONES the tone is found')
        read = lambda n: struct.unpack('<24000h', wave.open(os.path.join(folder, n)).readframes(24000))
        x, y = read('original.wav'), read('copy-b.wav')
        check(near(10 * math.log10(sum(v * v for v in x) / sum((p - q) ** 2 for p, q in zip(x, y))), 33.1), 'B: 33.1 dB between signal and noise')
        check(near(db(math.hypot(*read('copy-a.wav')) / math.hypot(*x)), 6.3) and near(100 * 11000 / 24000, 46, 0.5), 'A: 6.3 dB stronger, 46% of the samples at the limit')
        check(functools.reduce(math.gcd, y) == 1024, 'B: 1,024 divides every sample')

        # the last step: the recipe makes the same six files, and correcting the header of E repairs it
        again = os.path.join(folder, 'again')
        os.mkdir(again)
        r = subprocess.run([sys.executable, '-I', os.path.join(folder, 'make.py'), again], capture_output=True, text=True)
        same = [n for n in names[:6] if open(os.path.join(again, n), 'rb').read() == open(os.path.join(folder, n), 'rb').read()] if r.returncode == 0 else r.stderr
        check(same == names[:6], 'make.py makes the same six files (%s)' % same)
        with open(os.path.join(folder, 'copy-e.wav'), 'rb') as f:
            fixed = bytearray(f.read())
        fixed[24:32] = struct.pack('<II', 48000, 96000)
        check(bytes(fixed) == open(os.path.join(folder, 'original.wav'), 'rb').read(), 'E with the right rate in its header is the original')


def shots(browser):
    for scheme, width in (('light', 1100), ('dark', 1100), ('light', 390)):
        ctx = browser.new_context(viewport={'width': width, 'height': 1100}, color_scheme=scheme, device_scale_factor=2, reduced_motion='reduce')
        page = ctx.new_page()
        page.goto(BASE + 'sound')
        page.wait_for_selector('#lab-sound-codec canvas')
        page.wait_for_timeout(500)
        name = 'phone' if width < 600 else scheme
        page.screenshot(path=os.path.join(SHOTS, 'opening-%s.png' % name))
        page.set_viewport_size({'width': width, 'height': 2600})      # a whole lab at once, so that the bar at the top covers nothing
        page.wait_for_timeout(300)
        page.locator('main .art').screenshot(path=os.path.join(SHOTS, 'picture-%s.png' % name)) if page.locator('main .art').count() else None
        for ident in LABS:
            lab(page, ident).screenshot(path=os.path.join(SHOTS, '%s-%s.png' % (ident, name)))
        ctx.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': 1100, 'height': 900}, color_scheme='light', accept_downloads=True)
        page, errors = ctx.new_page(), []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.add_init_script(RECORDER)
        page.goto(BASE + 'sound')
        page.wait_for_timeout(900)
        for ident, widget in LABS.items():
            check(page.locator('#lab-%s[data-w=%s] canvas' % (ident, widget)).count() >= 1, 'lab-%s is on the page' % ident)
        if not bad:
            sound(page)
            labs(page)
            keyboard(page)
            fits(page, 'desktop, light')
            project(page)
            for scheme, width in (('dark', 1100), ('light', 390), ('dark', 390)):
                small = browser.new_context(viewport={'width': width, 'height': 844}, color_scheme=scheme, reduced_motion='reduce').new_page()
                small.on('pageerror', lambda e: errors.append(str(e)))
                small.goto(BASE + 'sound')
                small.wait_for_selector('#lab-sound-codec canvas')
                small.wait_for_timeout(400)
                fits(small, '%d px, %s' % (width, scheme))
            check(not errors, 'no page errors %s' % errors[:3])
        if SHOTS:
            shots(browser)
        browser.close()
    print('\n%d problem(s)' % len(bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
