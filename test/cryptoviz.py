"""Browser tests for the Security part's cryptography, PKI, blockchain and network-security labs
(src/ws-9-crypto-a.js, src/ws-9-crypto-b.js, src/ws-9-crypto-c.js, and the cipher lab's tab filter in src/ws-2-crypto.js).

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


def aesstate(pg):
    l = lab(pg, 'crypto-symmetric', 'aesstate')
    # the official FIPS 197 Appendix B states for round 1 (plaintext 3243f6a8..., key 2b7e1516...)
    want = ['193de3bea0f4e22b9ac68d2ae9f84808', 'd42711aee0bf98f1b8b45de51e415230', 'd4bf5d30e0b452aeb84111f11e2798e5',
            '046681e5e0cb199a48f8d37a2806264c', 'a49c7ff2689f352b6b5bea43026a5049']
    for i, name in enumerate(['Start of round', 'SubBytes', 'ShiftRows', 'MixColumns', 'AddRoundKey']):
        l.locator('[data-s="%d"]' % i).click()
        expect(txt(l.locator('[data-hex]')) == want[i], 'aesstate: round 1, %s matches FIPS 197 (%s)' % (name, want[i][:12]))
    expect(l.locator('#grid .cx-cell8').count() == 16 and l.locator('#grid .cx-cell8.chg').count() > 0, 'aesstate: a 4x4 grid of 16 bytes, with changed bytes marked')
    l.locator('#round').fill('10'); l.locator('#round').dispatch_event('input')
    l.locator('[data-s="4"]').click()
    expect(txt(l.locator('[data-hex]')) == '3925841d02dc09fbdc118597196a0b32', 'aesstate: after round 10 the state is the published ciphertext')
    l.locator('[data-s="3"]').click()
    expect('skipped' in txt(l.locator('#nt')), 'aesstate: round 10 says MixColumns is skipped')


def modeviz(pg):
    l = lab(pg, 'crypto-symmetric', 'modeviz')
    st = lambda s: l.locator('[data-st="%s"]' % s).count()
    expect(st('chg') == 3 and st('edit') == 1, 'modeviz: CBC, change P2 -> ciphertext blocks 2, 3 and 4 change (%d)' % st('chg'))
    chip(l, 'ECB')
    expect(st('chg') == 1, 'modeviz: ECB, change P2 -> only C2 changes')
    chip(l, 'CTR')
    expect(st('chg') == 1, 'modeviz: CTR, change P2 -> only C2 changes')
    chip(l, 'GCM')
    expect(st('chg') == 1 and st('tag') == 1 and 'tag' in txt(l.locator('#nt')), 'modeviz: GCM, change P2 -> C2 and the tag change')
    chip(l, 'Damage a ciphertext block')
    expect(st('rej') == 4 and 'does not verify' in txt(l.locator('[data-st="tag"]')), 'modeviz: GCM, damaged ciphertext -> all plaintext rejected, tag fails')
    chip(l, 'CBC')
    expect(st('garb') == 1 and st('flip') == 1, 'modeviz: CBC, damaged C2 -> P2 is garbage and P3 has the bit flipped')
    chip(l, 'CTR')
    expect(st('flip') == 1 and st('garb') == 0, 'modeviz: CTR, damaged C2 -> the same bit flips in P2, nothing else')
    chip(l, 'ECB')
    expect(st('garb') == 1 and st('flip') == 0, 'modeviz: ECB, damaged C2 -> only P2 is garbage')


def eclab(pg):
    l = lab(pg, 'crypto-asymmetric', 'eclab')
    m = l.locator('[data-sum]').first
    t = txt(m)
    import re
    nums = [float(x) for x in re.findall(r'-?\d+\.\d+', t)]
    x, y = nums[0], nums[1]
    expect(abs(y * y - (x ** 3 - 3 * x + 1)) < 0.02, 'eclab: P + Q = (%s, %s) lies on the curve y^2 = x^3 - 3x + 1' % (x, y))
    l.locator('#dbl').check()
    expect('tangent' in txt(l.locator('#nt')) and l.locator('#qc').is_disabled(), 'eclab: Q = P switches to the tangent rule and disables Q')
    l.locator('#dbl').uncheck(); l.locator('#pc').select_option('oval')
    expect('oval' == l.locator('#pc').input_value(), 'eclab: choosing the oval for P keeps the selection')
    tab(l, 'Finite field (mod 17)')
    l.locator('#k').fill('1'); l.locator('#k').dispatch_event('input')
    expect(txt(l.locator('[data-kg]')).startswith('1·G = (5, 1)'), 'eclab: 1·G is the base point (5, 1) (%s)' % txt(l.locator('[data-kg]')))
    l.locator('#k').fill('2'); l.locator('#k').dispatch_event('input')
    expect('(6, 3)' in txt(l.locator('[data-kg]')), 'eclab: 2·G = (6, 3) on y^2 = x^3 + 2x + 2 mod 17')
    l.locator('#k').fill('3'); l.locator('#k').dispatch_event('input')
    expect('(10, 6)' in txt(l.locator('[data-kg]')), 'eclab: 3·G = (10, 6)')
    l.locator('#k').fill('19'); l.locator('#k').dispatch_event('input')
    expect('infinity' in txt(l.locator('[data-kg]')), 'eclab: 19·G is the point at infinity (G has order 19)')
    l.locator('#a').select_option('3'); l.locator('#b').select_option('7')
    expect('(6, 3)' in txt(l.locator('[data-shared]')), 'eclab: ECDH with a=3, b=7 gives (3*7)G = 21G = 2G = (6, 3)')
    expect(l.locator('svg circle.cx-dot').count() == 18, 'eclab: the toy curve has 18 affine points (%d)' % l.locator('svg circle.cx-dot').count())


def segmentlab(pg):
    l = lab(pg, 'netsec', 'segmentlab')
    reach = lambda: int(l.locator('[data-reach]').get_attribute('data-reach'))
    expect(reach() == 9 and l.locator('.cx-bad-box').count() == 1, 'segmentlab: on a flat network the web server reaches all 9 other internal hosts, including the database')
    expect(l.locator('[data-host="att"]').get_attribute('data-state') == 'out', 'segmentlab: the attacker host is shown outside the compromised set')
    l.locator('[data-host="cam"]').click()
    expect(reach() == 9, 'segmentlab: flat network: a compromised camera reaches all 9 other internal hosts (%d)' % reach())
    chip(l, 'Perimeter firewall only')
    expect(reach() == 9 and l.locator('.cx-bad-box').count() == 1, 'segmentlab: a perimeter firewall alone does not contain a compromised IoT device (%d)' % reach())
    chip(l, 'Segmented')
    expect(reach() == 2 and l.locator('[data-host="db"]').get_attribute('data-state') == 'safe', 'segmentlab: segmented: the camera reaches only the TV and printer in its own segment (%d)' % reach())
    chip(l, 'Segmented + microsegmentation')
    expect(reach() == 0, 'segmentlab: microsegmentation: the camera reaches nothing (%d)' % reach())
    l.locator('#from').select_option('web')
    expect(reach() == 1 and l.locator('.cx-ok-box').count() == 1, 'segmentlab: microsegmentation: the web server reaches only the app server, not the database')
    l.locator('#lat').check()
    expect(reach() == 3 and l.locator('.cx-bad-box').count() == 1, 'segmentlab: with lateral movement the chain web -> app -> database and backups is reached (%d)' % reach())
    l.locator('#lat').uncheck()
    chip(l, 'Segmented')
    expect(reach() == 4 and l.locator('[data-host="l1"]').get_attribute('data-state') == 'safe', 'segmentlab: segmented: the web server reaches its DMZ peer and the server zone, but not the user laptops (%d)' % reach())


def forklab(pg):
    import math
    def nakamoto(q, z):
        p = 1 - q; lam = z * q / p
        return 1 - sum(math.exp(-lam) * lam ** k / math.factorial(k) * (1 - (q / p) ** (z - k)) for k in range(z + 1))
    l = lab(pg, 'blockchain', 'forklab')
    want = nakamoto(0.30, 6) * 100
    got = float(txt(l.locator('[data-prob]')).rstrip('%'))
    expect(abs(got - want) < 0.06, 'forklab: 30%% hash power, 6 confirmations -> %.1f%% (Nakamoto whitepaper formula gives %.1f%%)' % (got, want))
    l.locator('#z').fill('0'); l.locator('#z').dispatch_event('input')
    expect(txt(l.locator('[data-prob]')) == '100%', 'forklab: with zero confirmations an attacker always "catches up"')
    l.locator('#z').fill('12'); l.locator('#z').dispatch_event('input'); l.locator('#q').fill('10'); l.locator('#q').dispatch_event('input')
    expect('far below' in txt(l.locator('#nt')), 'forklab: 10%% with 12 confirmations is far below any practical risk (%s)' % txt(l.locator('[data-prob]')))
    l.locator('#q').fill('51'); l.locator('#q').dispatch_event('input')
    expect(txt(l.locator('[data-prob]')) == '100%' and '51% attack' in txt(l.locator('#nt')), 'forklab: a majority wins eventually: the 51% attack')
    expect(l.locator('svg path.cx-ln').count() == 6, 'forklab: five reference curves and the selected one')


SEQS = [('crypto-hashing', 0, 'login', 7), ('crypto-asymmetric', 0, 'dh', 5), ('crypto-asymmetric', 1, 'mitm', 6), ('crypto-asymmetric', 2, 'hybrid', 5),
        ('crypto-pki', 0, 'acme', 6), ('crypto-pki', 1, 'stapling', 5), ('ipsec', 0, 'ikev2', 6)]


def cryptoseq(pg):
    for chapter, nth, name, steps in SEQS:
        l = lab(pg, chapter, 'cryptoseq', nth)
        expect(l.locator('[data-seq="%s"]' % name).count() == 1 or l.get_attribute('data-w') == 'cryptoseq', 'cryptoseq %s: found in %s' % (name, chapter))
        expect(('of %d' % steps) in txt(l.locator('.sq-ct')), 'cryptoseq %s: %d steps (%s)' % (name, steps, txt(l.locator('.sq-ct'))))
        nxt = l.locator('[data-a="next"]')
        for _ in range(steps - 1):
            nxt.click()
        expect(nxt.is_disabled() and l.locator('.sq-verdict').count() == 1, 'cryptoseq %s: the last step shows the verdict' % name)
        t = l.locator('.sq-note').inner_text()
        expect('<b>' not in t and '<code>' not in t and '<i>' not in t and '**' not in t, 'cryptoseq %s: notes show formatting, not markup' % name)
        l.locator('[data-a="reset"]').click()
        expect('Step 1' in txt(l.locator('.sq-ct')), 'cryptoseq %s: Reset returns to step 1' % name)


DIAGRAMS = [('crypto', ['AT REST', 'RSA-2048', '13.3 bits']), ('crypto-classical', ['C  I  P  H  E  R']), ('crypto-hashing', ['ipad']),
            ('crypto-symmetric', ['L(i)', 'CBC: each block', 'master key (KEK)']), ('crypto-signatures', ['Ed25519']), ('blockchain', ['BIP-39']),
            ('netsec', ['Detection']), ('tls', ['split into fragments'])]


def diagrams(pg):
    for chapter, needles in DIAGRAMS:
        pg.goto(BASE + chapter); pg.wait_for_timeout(500)
        text = ' '.join(pg.locator('#page .cb.ascii').all_inner_texts())
        for n in needles:
            expect(n in text, 'diagrams: %s has the figure containing "%s"' % (chapter, n))


CASES = [keylen, entropylab, cryptobench, cipherlab_caesar, classic, xorlab, cipherlab_aes, ecblab, rsalab, sigflow, pkichain, chainlab, merkle, fwlab, tlssuite, espbox, ikeneg,
         aesstate, modeviz, eclab, segmentlab, forklab, cryptoseq, diagrams]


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
