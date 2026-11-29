"""Browser tests for the Security part's cryptography, PKI, blockchain and network-security labs
(src/ws-9-crypto-a.js, src/ws-9-crypto-b.js, and the cipher lab's tab filter in src/ws-2-crypto.js).

Each lab is found in its chapter, driven with real clicks and typing, and its numbers are checked against facts that
can be computed independently (a Caesar shift, a known RSA key, an ESP packet size, the first match of a firewall rule).
Also checks both themes, that nothing overflows a phone-width screen and that nothing logs an error.

usage: python3 test/cryptoviz.py [lab ...]          (needs dist/ served on http://localhost:8765)
"""
import sys
from playwright.sync_api import sync_playwright

BASE = 'http://localhost:8765/index.html#'
problems = []
CHAPTERS = ('crypto', 'crypto-classical', 'crypto-hashing', 'crypto-symmetric', 'crypto-asymmetric', 'crypto-signatures',
            'crypto-pki', 'blockchain', 'netsec', 'tls', 'ipsec')


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        problems.append(msg)


def txt(l):
    return ' '.join(l.inner_text().split())


def lab(page, chapter, name, nth=0):
    page.goto(BASE + chapter)
    page.wait_for_timeout(500)
    w = page.locator('.wmount[data-w="%s"]' % name).nth(nth)
    w.scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    return w


def chip(l, label):
    l.get_by_role('button', name=label, exact=True).first.click()


def tab(l, label):
    l.get_by_role('tab', name=label, exact=True).click()


def keylen(pg):
    l = lab(pg, 'crypto', 'keylen')
    expect('days' in txt(l.locator('[data-time]')), 'keylen: 56 bits at 10^10 keys/s takes days (%s)' % txt(l.locator('[data-time]')))
    chip(l, 'AES-128')
    expect('age of the universe' in txt(l), 'keylen: AES-128 is beyond brute force, in units of the age of the universe')
    chip(l, 'DES, 56 bits')
    l.locator('#rate').select_option('1e+21')
    expect('under a millisecond' in txt(l.locator('[data-time]')), 'keylen: 56 bits at 10^21 keys/s is under a millisecond')
    l.locator('#bits').fill('57'); l.locator('#bits').dispatch_event('input')
    expect('2^57' in txt(l), 'keylen: the slider changes the key space')


def entropylab(pg):
    l = lab(pg, 'crypto', 'entropylab')
    expect('3.' in txt(l.locator('[data-shannon]')), 'entropylab: Shannon entropy of the default phrase is about 3 bits per character (%s)' % txt(l.locator('[data-shannon]'))[:60])
    chip(l, 'password')
    expect('common-password list' in txt(l.locator('[data-verdict]')), 'entropylab: "password" is in the common list')
    chip(l, 'aaaaaaaaaaaa')
    expect(txt(l.locator('[data-shannon]')).startswith('0.00 bits'), 'entropylab: one repeated character has zero entropy')
    a, b = txt(l.locator('[data-shannon]')), None
    chip(l, 'abcdefghijkl'); x = txt(l.locator('[data-shannon]'))
    chip(l, '9fA3kQ7xLm2Z'); y = txt(l.locator('[data-shannon]'))
    expect(x.split(' ')[0] == y.split(' ')[0], 'entropylab: an ordered string scores the same as a random-looking one (%s vs %s)' % (x.split(' ')[0], y.split(' ')[0]))
    tab(l, 'Predict')
    expect('match' in txt(l.locator('[data-weak]')), 'entropylab: the weak generator is predicted')
    expect('None of the predictions match' in txt(l.locator('[data-strong]')), 'entropylab: the OS generator is not predicted')
    l.locator('#seed').fill('123456'); l.locator('#seed').dispatch_event('input')
    expect('match' in txt(l.locator('[data-weak]')), 'entropylab: another seed is predicted too')


def cryptobench(pg):
    l = lab(pg, 'crypto', 'cryptobench')
    l.get_by_role('button', name='Run the benchmark').click()
    l.locator('[data-bench]').wait_for(timeout=60000)
    t = txt(l.locator('[data-bench]'))
    expect('SHA-256' in t and 'AES-256-GCM' in t and 'RSA-2048 sign' in t and 'PBKDF2' in t, 'cryptobench: every operation is measured')
    expect('MB/s' in t, 'cryptobench: hashing and AES report a throughput')


def cipherlab_caesar(pg):
    l = lab(pg, 'crypto-classical', 'cipherlab')
    expect(not l.locator('.cl-tabs').is_visible(), 'cipherlab (classical): with one tab the tab bar is hidden')
    l.get_by_role('button', name='Crack it with letter counts').click()
    expect('Never send passwords' in l.locator('#pt').inner_text(), 'cipherlab: the Caesar text is cracked with letter counts')


def cipherlab_aes(pg):
    l = lab(pg, 'crypto-symmetric', 'cipherlab')
    expect(not l.locator('.cl-tabs').is_visible(), 'cipherlab (symmetric): with one tab the tab bar is hidden')
    l.get_by_role('button', name='Encrypt', exact=True).click(); pg.wait_for_timeout(600)
    expect(l.locator('#blob').input_value().count('.') == 2, 'cipherlab: the packet is salt.nonce.ciphertext')
    l.get_by_role('button', name='Tamper: flip one bit').click()
    l.get_by_role('button', name='Decrypt', exact=True).click(); pg.wait_for_timeout(600)
    expect('refused' in txt(l.locator('#ao')), 'cipherlab: a flipped bit makes AES-GCM refuse to decrypt')


def classic(pg):
    l = lab(pg, 'crypto-classical', 'classic', 0)
    l.get_by_role('button', name='Guess by frequency').click()
    expect(l.locator('#pt').inner_text().strip().upper().startswith('THE'), 'classic: matching letters by frequency rank already gives THE (%s)' % l.locator('#pt').inner_text()[:12])
    l.get_by_role('button', name='Reveal the key').click()
    expect('THESECURITYOFACIPHER' in l.locator('#pt').inner_text().replace('\n', ''), 'classic: the revealed key decodes the message')
    l.get_by_role('button', name='Clear').click()
    expect('THE' not in l.locator('#pt').inner_text().upper(), 'classic: Clear removes the guesses')
    v = lab(pg, 'crypto-classical', 'classic', 1)
    expect(v.locator('.cx-ib.hit').get_attribute('data-l') == '6', 'classic (Vigenère): the index of coincidence peaks at the key length 6')
    v.get_by_role('button', name='Recover the key from the ciphertext alone').click()
    expect(txt(v.locator('[data-key]')) == 'CIPHER', 'classic (Vigenère): the key CIPHER is recovered from the ciphertext alone')
    v.locator('#vk').fill('LEMON'); v.locator('#vk').dispatch_event('input')
    expect(v.locator('.cx-ib.hit').get_attribute('data-l') == '5', 'classic (Vigenère): a new key of length 5 is detected')
    t = lab(pg, 'crypto-classical', 'classic', 2)
    expect(txt(t.locator('#ro')) == 'WECRLTEERDSOEEFEAOCAIVDEN', 'classic (rail fence): 3 rails give the textbook ciphertext (%s)' % txt(t.locator('#ro')))
    t.locator('#rt').fill('WECRLTEERDSOEEFEAOCAIVDEN'); t.locator('#rt').dispatch_event('input'); t.locator('#rdec').check()
    expect(txt(t.locator('#ro')) == 'WEAREDISCOVEREDFLEEATONCE', 'classic (rail fence): decrypting returns the plaintext')


def xorlab(pg):
    l = lab(pg, 'crypto-classical', 'xorlab')
    l.locator('#p').fill('A'); l.locator('#p').dispatch_event('input'); l.locator('#k').fill('K'); l.locator('#k').dispatch_event('input')
    expect(txt(l.locator('.cx-byte.c small').first) == '0a', "xorlab: 'A' (0x41) XOR 'K' (0x4b) is 0x0a")
    tab(l, 'Reuse')
    expect(txt(l.locator('[data-rec]')) == 'pay mallory 9 dollars', 'xorlab: a correct guess about message 1 reveals message 2 (%s)' % txt(l.locator('[data-rec]')))
    l.locator('#g').fill('xxxxxxxxxxxxxxxxxxxxx'); l.locator('#g').dispatch_event('input')
    expect(txt(l.locator('[data-rec]')) != 'pay mallory 9 dollars', 'xorlab: a wrong guess reveals nothing useful')


def ecblab(pg):
    l = lab(pg, 'crypto-symmetric', 'ecblab')
    l.locator('[data-ecb-dups]').wait_for(timeout=20000)
    ecb, cbc = int(txt(l.locator('[data-ecb-dups]'))), int(txt(l.locator('[data-cbc-dups]')))
    expect(ecb > 100 and cbc == 0, 'ecblab: ECB repeats many ciphertext blocks (%d), CBC repeats none (%d)' % (ecb, cbc))
    expect(l.locator('canvas').count() == 4, 'ecblab: four pictures (plaintext, ECB, CBC, CTR)')


def rsalab(pg):
    l = lab(pg, 'crypto-asymmetric', 'rsalab')
    expect(txt(l.locator('[data-d]')) == '2753' and txt(l.locator('[data-c]')) == '2790' and txt(l.locator('[data-back]')) == '65', 'rsalab: the textbook key (p=61, q=53, e=17) gives d=2753, 65 -> 2790 -> 65')
    l.get_by_role('button', name='Attack: factor n').click()
    expect('p = 53' in txt(l.locator('[data-attack]')) and 'd = 2753' in txt(l.locator('[data-attack]')), 'rsalab: the attacker factors 3233 and recovers d')
    l.locator('#pq').select_option('67108859,67108837')
    l.get_by_role('button', name='Attack: factor n').click(); l.locator('[data-attack]').wait_for(timeout=20000)
    expect('67108837' in txt(l.locator('[data-attack]')) and '✓' in txt(l.locator('[data-attack]')), 'rsalab: 26-bit primes are still factored, after millions of divisions')
    l.locator('#e').select_option('3')
    expect('no private exponent' in txt(l.locator('#o')), 'rsalab: an exponent that shares a factor with phi gives an error message')


def sigflow(pg):
    l = lab(pg, 'crypto-signatures', 'sigflow')
    l.get_by_role('button', name='Generate a key pair and sign').click()
    l.locator('[data-verify]').wait_for(timeout=20000)
    expect(l.locator('[data-verify]').get_attribute('data-verify') == 'true' and txt(l.locator('[data-sig]')) == '64' and txt(l.locator('[data-pub]')) == '32', 'sigflow: Ed25519 gives a 32-byte key and a 64-byte signature that verifies')
    l.locator('#tam').check(); pg.wait_for_timeout(300)
    expect(l.locator('[data-verify]').get_attribute('data-verify') == 'false', 'sigflow: changing the message after signing fails verification')
    l.locator('#tam').uncheck(); l.locator('#wrong').check(); pg.wait_for_timeout(300)
    expect(l.locator('[data-verify]').get_attribute('data-verify') == 'false', 'sigflow: verifying with a different key fails')
    l.locator('#wrong').uncheck()
    l.locator('#alg').select_option('ec'); l.get_by_role('button', name='Generate a key pair and sign').click(); l.locator('[data-sig]').wait_for(timeout=20000)
    expect(txt(l.locator('[data-sig]')) == '64' and txt(l.locator('[data-pub]')) == '65', 'sigflow: ECDSA P-256 gives a 65-byte public key and a 64-byte signature')
    l.locator('#alg').select_option('rsa'); l.get_by_role('button', name='Generate a key pair and sign').click(); l.locator('[data-sig]').wait_for(timeout=60000)
    expect(txt(l.locator('[data-sig]')) == '256', 'sigflow: RSA-2048 signatures are 256 bytes')


def pkichain(pg):
    l = lab(pg, 'crypto-pki', 'pkichain')
    expect(l.locator('[data-result="ok"]').count() == 1, 'pkichain: the good chain validates')
    cases = [('Missing intermediate', '1', 'unable to get local issuer certificate'), ('Expired leaf', '3', 'certificate has expired'), ('Wrong host name', '5', 'no alternative certificate subject name'),
             ('Self-signed', '1', 'self-signed certificate'), ('Untrusted root', '1', 'not in the trust store'), ('Revoked leaf', '6', 'certificate revoked'), ('Intermediate is not a CA', '4', 'invalid CA certificate')]
    for label, step, text in cases:
        chip(l, label)
        failing = [s.get_attribute('data-step') for s in l.locator('[data-ok="false"]').all()]
        expect(failing and failing[0] == step and text in txt(l), 'pkichain: "%s" fails at step %s (%s)' % (label, step, text))
    chip(l, 'A good chain')
    l.locator('#host').fill('x.apps.lab.example'); l.locator('#host').dispatch_event('input')
    expect(l.locator('[data-result="ok"]').count() == 1, 'pkichain: *.apps.lab.example covers x.apps.lab.example')
    l.locator('#host').fill('a.b.apps.lab.example'); l.locator('#host').dispatch_event('input')
    expect(l.locator('[data-result="fail"]').count() == 1, 'pkichain: a wildcard covers one label only')
    l.locator('#host').fill('app.lab.example'); l.locator('#host').dispatch_event('input')
    l.locator('#today').fill('2027-03-01'); l.locator('#today').dispatch_event('input')
    expect(l.locator('[data-result="fail"]').count() == 1 and 'expired' in txt(l), 'pkichain: moving the date past not-after expires the chain')


def chainlab(pg):
    l = lab(pg, 'blockchain', 'chainlab', 0)
    expect(l.locator('#sum').get_attribute('data-first-bad') == '-1', 'chainlab: the starting chain is valid (nonces 496, 5179, 858)')
    expect('000385eb' in txt(l.locator('[data-i="0"] [data-hash]')), 'chainlab: block 0 hash 000385eb… matches the chapter')
    l.locator('[data-d="1"]').fill('bob pays carol 200'); l.locator('[data-d="1"]').dispatch_event('input')
    expect(l.locator('#sum').get_attribute('data-first-bad') == '1', 'chainlab: editing block 1 makes block 1 the first invalid block')
    expect(l.locator('[data-i="3"]').get_attribute('data-valid') == 'false', 'chainlab: and every later block is invalid too')
    l.get_by_role('button', name='Mine every invalid block').click()
    expect(l.locator('#sum').get_attribute('data-first-bad') == '-1', 'chainlab: re-mining repairs the chain')
    m = lab(pg, 'blockchain', 'chainlab', 1)
    tab(m, 'Mine')
    m.locator('#diff').fill('2'); m.locator('#diff').dispatch_event('input')
    m.get_by_role('button', name='Mine', exact=True).click(); m.locator('[data-mined]').wait_for(timeout=20000)
    expect(txt(m.locator('[data-mined]')).count('00') >= 1 and 'Hashes tried' in txt(m.locator('[data-mined]')), 'chainlab (mine): a nonce is found for 2 zeros')


def merkle(pg):
    l = lab(pg, 'blockchain', 'merkle')
    expect(txt(l.locator('[data-proof-len]')) == '3' and 'matches the root' in txt(l.locator('[data-match]')), 'merkle: 8 leaves need a 3-hash proof, and it matches the root')
    root = txt(l.locator('[data-root]'))
    l.locator('[data-l="0"]').fill('alice>bob:6'); l.locator('[data-l="0"]').dispatch_event('input')
    expect(txt(l.locator('[data-root]')) != root, 'merkle: editing one transaction changes the root')
    l.locator('[data-leaf="5"]').click()
    expect('leaf <b>5' not in txt(l) and 'Proof for leaf 5' in txt(l), 'merkle: clicking a leaf shows its proof')


def fwlab(pg):
    l = lab(pg, 'netsec', 'fwlab')
    l.get_by_role('button', name='Send the packet').click()
    expect(l.locator('[data-decision]').get_attribute('data-decision') == 'allow' and 'rule 1' in txt(l.locator('[data-decision]')), 'fwlab: the web request matches rule 1')
    l.locator('#pk').select_option('ssh'); l.get_by_role('button', name='Send the packet').click()
    expect(l.locator('[data-decision]').get_attribute('data-decision') == 'deny' and 'rule 3' in txt(l.locator('[data-decision]')), 'fwlab: ssh from the internet is denied by rule 3')
    l.locator('#pk').select_option('rep'); l.get_by_role('button', name='Send the packet').click()
    expect('reply was dropped' in txt(l.locator('[data-decision]')), 'fwlab: a stateless firewall drops the reply')
    l.locator('#sf').check()
    l.locator('#pk').select_option('out'); l.get_by_role('button', name='Send the packet').click()
    l.locator('#pk').select_option('rep'); l.get_by_role('button', name='Send the packet').click()
    expect(l.locator('[data-decision]').get_attribute('data-decision') == 'allow' and 'state table' in txt(l.locator('[data-decision]')), 'fwlab: a stateful firewall lets the reply in')
    l.get_by_role('button', name='Reset').click()
    l.locator('#pk').select_option('adm'); l.get_by_role('button', name='Send the packet').click()
    expect(l.locator('[data-decision]').get_attribute('data-decision') == 'allow', 'fwlab: ssh from the admin subnet is allowed before reordering')
    l.get_by_role('button', name='move rule 3 up').click()
    l.get_by_role('button', name='Send the packet').click()
    expect(l.locator('[data-decision]').get_attribute('data-decision') == 'deny', 'fwlab: moving the broad deny above the ssh rule shadows it (first match wins)')


def tlssuite(pg):
    l = lab(pg, 'tls', 'tlssuite')
    expect(txt(l.locator('[data-verdict]')) .startswith('GOOD'), 'tlssuite: ECDHE-ECDSA-AES256-GCM-SHA384 is good')
    l.locator('#s').fill('TLS_RSA_WITH_AES_256_CBC_SHA'); l.locator('#s').dispatch_event('input')
    expect(txt(l.locator('[data-verdict]')).startswith('AVOID') and txt(l.locator('[data-fs]')) == 'no' and txt(l.locator('[data-aead]')) == 'no', 'tlssuite: static RSA with CBC is avoided (no forward secrecy, no AEAD)')
    chip(l, 'AES_256_GCM_SHA384')
    expect(txt(l.locator('[data-verdict]')).startswith('GOOD') and 'TLS 1.3' in txt(l), 'tlssuite: a TLS 1.3 suite is recognised and good')
    l.locator('#s').fill('TLS_DHE_RSA_WITH_3DES_EDE_CBC_SHA'); l.locator('#s').dispatch_event('input')
    expect(txt(l.locator('[data-verdict]')).startswith('AVOID') and txt(l.locator('[data-fs]')) == 'yes', 'tlssuite: 3DES is avoided even with forward secrecy')


def espbox(pg):
    l = lab(pg, 'ipsec', 'espbox')
    expect(txt(l.locator('[data-total]')) == '1456' and txt(l.locator('[data-overhead]')) == '56', 'espbox: tunnel-mode AES-GCM for a 1400-byte packet is 1456 bytes on the wire (+56)')
    l.locator('#nat').check()
    expect(txt(l.locator('[data-total]')) == '1464', 'espbox: NAT traversal adds the 8-byte UDP header')
    l.locator('#nat').uncheck(); l.locator('#mode').select_option('transport')
    expect(txt(l.locator('[data-total]')) == '1436', 'espbox: transport mode has no outer IP header')
    l.locator('#mode').select_option('tunnel'); l.locator('#c').select_option('sha1'); l.locator('#size').fill('1'); l.locator('#size').dispatch_event('input')
    expect(txt(l.locator('[data-total]')) == '72' and txt(l.locator('[data-pad]')) == '13', 'espbox: a 1-byte packet with CBC and HMAC-SHA1 is 72 bytes, 13 of them padding')
    l.locator('#c').select_option('gcm'); l.locator('#size').fill('1480'); l.locator('#size').dispatch_event('input')
    expect(l.locator('[data-fits="false"]').count() == 1, 'espbox: a 1480-byte inner packet does not fit a 1500-byte MTU')
    expect(int(txt(l.locator('[data-max]'))) < 1480, 'espbox: it reports a smaller largest packet that does fit (%s)' % txt(l.locator('[data-max]')))


def ikeneg(pg):
    l = lab(pg, 'ipsec', 'ikeneg')
    expect('aes128gcm16 - prfsha256 - curve25519' in txt(l.locator('[data-chosen]')), 'ikeneg: two modern sides agree on the first mutual proposal (%s)' % txt(l.locator('[data-chosen]')))
    chip(l, 'Responder has only legacy')
    expect(l.locator('[data-result="none"]').count() == 1 and 'weak' in txt(l.locator('[data-result="none"]')), 'ikeneg: a hardened gateway refuses a mutual proposal made of weak algorithms')
    l.locator('#strict').uncheck()
    expect('3des' in txt(l.locator('[data-chosen]')), 'ikeneg: with the check off, the weak proposal is chosen')
    chip(l, 'No overlap')
    expect('NO_PROPOSAL_CHOSEN' in txt(l) and 'nothing in common' in txt(l), 'ikeneg: lists with nothing in common give NO_PROPOSAL_CHOSEN')


CASES = [keylen, entropylab, cryptobench, cipherlab_caesar, classic, xorlab, cipherlab_aes, ecblab, rsalab, sigflow, pkichain, chainlab, merkle, fwlab, tlssuite, espbox, ikeneg]


def main():
    only = set(sys.argv[1:])
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 1100, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in (m.location.get('url') or '') else None)   # a non-headless-shell browser asks for /favicon.ico
        for fn in CASES:
            if only and fn.__name__ not in only:
                continue
            print('--', fn.__name__)
            try:
                fn(pg)
            except Exception as e:  # a timeout or a failed locator is a failed test, not a crash
                expect(False, '%s raised %s' % (fn.__name__, str(e).splitlines()[0][:200]))
        if not only:
            # themes and phones: every lab renders in both, and nothing makes the page scroll sideways
            for theme in ('dark', 'light'):
                for chapter in ('crypto', 'crypto-pki', 'blockchain', 'ipsec'):
                    pg.goto(BASE + chapter); pg.wait_for_timeout(400)
                    pg.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
                    n = pg.locator('.wmount .wg.cx').count()
                    expect(n >= 1, '%s in %s: the new labs render (%d)' % (chapter, theme, n))
                    bg = pg.evaluate("() => getComputedStyle(document.querySelector('.wmount .wg.cx')).backgroundColor")
                    expect(bg not in ('rgba(0, 0, 0, 0)', 'transparent'), '%s in %s: the lab has a background (%s)' % (chapter, theme, bg))
            pg.set_viewport_size({'width': 390, 'height': 800})
            for chapter in CHAPTERS:
                pg.goto(BASE + chapter); pg.wait_for_timeout(500)
                over = pg.evaluate("() => { const w = document.documentElement.clientWidth; return [...document.querySelectorAll('.wmount .wg')].filter(e => e.getBoundingClientRect().right > w + 1).length }")
                expect(over == 0, '%s on a 390 px screen: no lab is wider than the screen (%d wider)' % (chapter, over))
        expect(not errs, 'no page errors or console errors %s' % errs[:3])
        b.close()
    print('problems:', len(problems))
    sys.exit(1 if problems else 0)


main()
