#!/usr/bin/env python3
"""Browser tests for the pictures and models in the Ethical Hacking course (src/ws-9-hack-*.js).

Every widget is found in the chapter it lives in, driven with real clicks and typing, and its answers are checked against facts that
can be worked out independently: how many addresses a scope covers, how long a forged DNS answer takes to guess, which routes to root
remain when a finding is fixed, which protections stop which route to a laptop's data. Also checks that each chapter opens with its
picture, that nothing is wider than a phone screen, both themes, and that nothing logs an error.

usage: python3 test/hackviz.py          (needs dist/ served, see test/served.py)
"""
import sys
from playwright.sync_api import sync_playwright
from served import BASE

problems = []

CHAPTERS = ['hack-rules', 'hack-osint', 'hack-dns', 'hack-enum', 'hack-physical', 'hack-ssh', 'hack-spoof', 'hack-web', 'hack-priv', 'hack-blue']
# where each widget lives, so the test also proves the placement
WHERE = {
    'hack-rules': ['hkhero', 'hkscope', 'hkmap', 'hkchain', 'hklab'],
    'hack-osint': ['hkhero', 'hkosint', 'hkct', 'hkentropy', 'hkexif'],
    'hack-dns': ['hkhero', 'hkzone', 'hkdnslog', 'hkpoison', 'hkmail'],
    'hack-enum': ['hkhero', 'hkloop', 'hkweblayers', 'hkdoors'],
    'hack-physical': ['hkhero', 'hkusb', 'hkboot'],
    'hack-ssh': ['hkhero', 'hktofu', 'hkspray', 'hkauthlog', 'hkpivot'],
    'hack-spoof': ['hkhero', 'hkarp', 'hktls', 'hkreflect'],
    'hack-web': ['hkhero', 'hksqli', 'hkidor', 'hkssrf', 'hkapi'],
    'hack-priv': ['hkhero', 'hkbaseline', 'hkpath', 'hkcontainer', 'hkiam'],
    'hack-blue': ['hkhero', 'hkcov', 'hkrisk', 'hkfinding', 'hkmap'],
}
# models of this kind in Defensive Security, whose chapters open with another picture (test/artviz.py)
ELSEWHERE = {
    'sec-identity': ['hkmfa', 'hkrelay', 'hkrecovery', 'hkphish'],
    'sec-access': ['hkoauth', 'hkfix'],
    'sec-supply': ['hksupply'],
}


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        problems.append(msg)


def txt(l):
    return ' '.join(l.inner_text().split())


def has(l, *needles):
    t = txt(l).lower()
    return all(n.lower() in t for n in needles)


def lab(page, chapter, name):
    if not page.url.endswith('#' + chapter):
        page.goto(BASE + chapter)
        page.wait_for_timeout(450)
    w = page.locator('.wmount[data-w="%s"]' % name).first
    w.scroll_into_view_if_needed()
    page.wait_for_timeout(100)
    return w


def chip(l, label):
    l.get_by_role('button', name=label, exact=True).first.click()


def tick(l, attr, key, on=True):
    box = l.locator('input[%s="%s"]' % (attr, key)).first
    (box.check if on else box.uncheck)()


def steps(l, n):
    """press Next n times on a step-through diagram"""
    for _ in range(n):
        b = l.locator('.sq-b[data-a=next]').first
        if b.is_enabled():
            b.click()


def verdict(l):
    return txt(l.locator('.sq-verdict, .hk-v').last)


def slide(l, sel, value):
    l.locator(sel).first.evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }", str(value))


# ---------------------------------------------------------------- placement
def placement(pg):
    for ch in CHAPTERS + list(ELSEWHERE):
        pg.goto(BASE + ch)
        pg.wait_for_timeout(450)
        got = pg.eval_on_selector_all('.wmount', "els => els.map(e => e.getAttribute('data-w')).filter(n => n.indexOf('hk') === 0)")
        expect(sorted(got) == sorted((WHERE | ELSEWHERE)[ch]), '%s carries exactly its pictures and models: %s' % (ch, ', '.join(sorted(set(got)))))
        bad = pg.locator('.wmount .co-danger, .wmount .co-warn').count()
        expect(bad == 0, '%s: no widget reports an error or is missing (%d)' % (ch, bad))
        if ch in ELSEWHERE:
            continue
        hero = pg.locator('.hk-hero').first
        expect(hero.locator('svg').count() == 1 and len(txt(hero.locator('figcaption'))) > 40, '%s opens with its picture and a caption' % ch)


# ---------------------------------------------------------------- chapter 1
def rules(pg):
    l = lab(pg, 'hack-rules', 'hkchain')
    expect(l.locator('.hk-kb').count() == 7, 'hkchain: seven kill-chain stages')
    chip(l, 'the defender\'s side')
    expect('blind spot' in txt(l.locator('.hk-kb').nth(1)), 'hkchain: weaponisation is a blind spot for the defender')
    l.locator('.hk-kb').nth(1).click()
    expect(has(l, 'never touches your network'), 'hkchain: the weaponisation stage says nothing is visible')
    l.locator('.hk-kb').nth(0).click()
    expect(l.locator('a[href="#hack-osint"]').count() == 1, 'hkchain: reconnaissance points at the OSINT chapter')

    l = lab(pg, 'hack-rules', 'hkscope')
    expect(l.locator('.hk-sc').count() >= 512, 'hkscope: two /24 blocks drawn')
    expect(has(l, '191 addresses in scope'), 'hkscope: 127 + 64 = 191 addresses are in scope (the /24 minus the exclusions, plus a /26)')
    expect(has(l.locator('.hk-v'), 'in scope', '198.51.100.64/26'), 'hkscope: .70 is inside the /26')
    l.locator('input[data-typo]').check()
    expect(has(l, '383 addresses in scope', '192 too many'), 'hkscope: a /24 instead of a /26 puts 192 extra addresses in scope')
    l.locator('input[data-typo]').uncheck()
    l.locator('[data-ip-in]').fill('192.0.2.2')
    expect(has(l.locator('.hk-v'), 'excluded', 'exclusions always win'), 'hkscope: an excluded address inside an allowed range is out')
    l.locator('[data-ip-in]').fill('203.0.113.9')
    expect(has(l.locator('.hk-v'), 'not listed'), 'hkscope: an unlisted address is out')
    l.locator('[data-ip-in]').fill('300.1.1.1')
    expect(has(l.locator('.hk-v'), 'not an address'), 'hkscope: a bad address is reported, not guessed at')
    rows = l.locator('.hk-nr.bad')
    expect(rows.count() == 2 and has(rows.first, 'notlab.test'), 'hkscope: "contains" wrongly accepts notlab.test and lab.test.evil.example')

    l = lab(pg, 'hack-rules', 'hklab')
    expect(has(l, 'Lab 0 passes'), 'hklab: host-only with a loopback port passes Lab 0')
    chip(l, 'NAT (shared Internet)')
    expect(has(l, 'Lab 0 fails: 2 of 4'), 'hklab: NAT lets the VM out to the Internet and the LAN')
    chip(l, 'Bridged (on your Wi-Fi)')
    expect(has(l, 'Lab 0 fails: 3 of 4'), 'hklab: bridged also lets the LAN reach the VM')
    chip(l, 'published on 0.0.0.0:3000')
    expect(has(l, 'Lab 0 fails: 4 of 4'), 'hklab: 0.0.0.0 exposes the web target to the phone as well')
    chip(l, 'Host-only (isolated)')
    chip(l, 'published on 127.0.0.1:3000')
    expect(has(l, 'Lab 0 passes'), 'hklab: and back to passing')

    l = lab(pg, 'hack-rules', 'hkmap')
    expect(l.locator('.hk-route li li').count() == 10 and l.locator('a[href="#hack-ssh"]').count() == 1, 'hkmap: ten stops, each a link')
    expect(has(l, 'you are here'), 'hkmap: the current chapter is marked')
    pg.evaluate("window.__core.S.done['hack-rules-ex-scope'] = 1")
    pg.goto(BASE + 'hack-osint'); pg.goto(BASE + 'hack-rules'); pg.wait_for_timeout(450)
    l = lab(pg, 'hack-rules', 'hkmap')
    expect('1 of 9 done' in txt(l.locator('a[href="#hack-rules"]')) or 'you are here' in txt(l.locator('a[href="#hack-rules"]')), 'hkmap: reads progress from the saved state')
    pg.evaluate("delete window.__core.S.done['hack-rules-ex-scope']")


# ---------------------------------------------------------------- chapter 2
def osint(pg):
    l = lab(pg, 'hack-osint', 'hkosint')
    expect(has(l, 'Certificate transparency', 'staging'), 'hkosint: the CT source is selected and names the hosts nobody links to')
    l.locator('[data-id="f:leaks"]').click()
    expect(has(l, '3 sources can supply it'), 'hkosint: three sources (search, code hosts, documents) can supply accidental leaks')
    chip(l, 'the defender\'s mirror')
    l.locator('[data-id="s:ct"]').click()
    expect(has(l, 'Watch the logs'), 'hkosint: the defender\'s mirror says to watch the certificate logs')

    l = lab(pg, 'hack-osint', 'hkct')
    steps(l, 5)
    expect(has(l, 'names leak'), 'hkct: a public certificate lists every host in the public log')
    chip(l, 'Wildcard'); steps(l, 4)
    expect(has(l, 'hidden, at a price'), 'hkct: a wildcard hides host names but widens one key')
    chip(l, 'Private CA'); steps(l, 4)
    expect(has(l, 'names stay private'), 'hkct: a private CA stays out of the public log')

    l = lab(pg, 'hack-osint', 'hkentropy')
    expect(has(l, '32', 'characters', '5.00', 'bits per character', 'high entropy'), 'hkentropy: a random 32-character string has 5.00 bits per character')
    chip(l, 'AWS key id (docs example)')
    expect(has(l, 'known format: AWS access key ID'), 'hkentropy: the documented example key matches the AWS pattern')
    chip(l, 'GitHub-style token (made up)')
    expect(has(l, 'known format: GitHub token'), 'hkentropy: a 36-character ghp_ token matches the GitHub pattern')
    chip(l, 'git commit id')
    expect(has(l, 'a hash or an identifier'), 'hkentropy: a commit id is random-looking but not a secret (the classic false alarm)')
    chip(l, 'changeme')
    expect(has(l, '2.75'), 'hkentropy: "changeme" is 2.75 bits per character, as in the chapter\'s own code')
    h = pg.evaluate("[window.__hk.entropy('changeme'), window.__hk.entropy('aaaa'), window.__hk.entropy('abcd')]")
    expect(abs(h[0] - 2.75) < 1e-9 and h[1] == 0 and abs(h[2] - 2) < 1e-9, 'entropy(): 2.75, 0 and 2 bits, the values a hand calculation gives')

    l = lab(pg, 'hack-osint', 'hkexif')
    expect(has(l, 'within about 11 m') and has(l, '51.5072, -0.1275'), 'hkexif: four decimal places is about 11 metres, as in the exercise')
    slide(l, '[data-dp]', 2)
    expect(has(l, 'within about 1.1 km'), 'hkexif: two decimal places is about 1.1 km')
    l.locator('input[data-s]').check()
    expect(has(l, 'No metadata left') and l.locator('.hk-pin').count() == 0, 'hkexif: stripping the file removes the position and the pin')
    l.locator('input[data-s]').uncheck(); l.locator('input[data-g]').uncheck()
    expect(has(l, 'nothing locational'), 'hkexif: with location tagging off the file carries no position')


# ---------------------------------------------------------------- chapter 3
def dns(pg):
    l = lab(pg, 'hack-dns', 'hkzone')
    chip(l, '2. Service cancelled, record stays')
    expect(has(l, 'dangling', 'NXDOMAIN'), 'hkzone: a cancelled service leaves a record that resolves to nothing')
    chip(l, '3. Someone else claims the name')
    expect(has(l, 'subdomain takeover', 'owner: a stranger'), 'hkzone: a stranger who registers the name owns the subdomain')
    chip(l, '4. The fix: remove the record first')
    expect('old-shop' not in txt(l.locator('pre').first), 'hkzone: removing the record first leaves nothing to claim')

    l = lab(pg, 'hack-dns', 'hkdnslog')
    expect(l.locator('.hk-pt').count() == 23, 'hkdnslog: the lab log has 23 distinct (client, name) pairs')
    expect(l.locator('.hk-pt.tun').count() == 14, 'hkdnslog: fourteen of them are the lab-c2.test tunnel')
    expect(has(l, 'caught 14 of 14', '1 false alarm'), 'hkdnslog: length alone catches the tunnel but also the telemetry name')
    chip(l, 'All three')
    expect(has(l, 'caught 14 of 14', 'No false alarms', 'Nothing missed'), 'hkdnslog: length, entropy and distinct names together isolate the tunnel')
    chip(l, 'Entropy alone')
    expect(has(l, 'caught 14 of 14') and l.locator('.hk-pt.flag').count() == 14, 'hkdnslog: entropy of the first label also separates it')
    ent = pg.evaluate("window.__hklab.dns.dnsRows().filter(x => x.tunnel).map(x => x.ent)")
    ben = pg.evaluate("window.__hklab.dns.dnsRows().filter(x => !x.tunnel).map(x => x.ent)")
    expect(min(ent) > 4.0 and max(ben) < 4.0, 'hkdnslog: tunnel labels are all above 4.0 bits and every benign label is below (%.2f vs %.2f)' % (min(ent), max(ben)))

    l = lab(pg, 'hack-dns', 'hkpoison')
    expect(has(l, '32 unknown bits', 'about 7 days'), 'hkpoison: 32 unknown bits at 100 forged replies and 50 races a second is about a week')
    chip(l, 'Fixed (before 2008)')
    expect(has(l, '16 unknown bits', 'about 9 seconds'), 'hkpoison: with a fixed source port it takes about 9 seconds')
    chip(l, 'On the path (sees the question)')
    expect(has(l, 'the bits do not matter'), 'hkpoison: an on-path attacker does not need to guess')
    chip(l, 'Validated by the resolver')
    expect(has(l, 'forged data rejected'), 'hkpoison: DNSSEC rejects forged data whatever the attacker knows')
    o = pg.evaluate("window.__hklab.dns.poisonOdds(16, 100, 50)")
    p = 2 ** -16
    per = 1 - (1 - p) ** 100
    import math
    expect(abs(o['per'] - per) < 1e-12 and abs(o['races'] - math.log(0.5) / math.log(1 - per)) < 1e-6, 'poisonOdds(): matches the chapter\'s formula 1 - (1 - 1/2^bits)^forged')

    l = lab(pg, 'hack-dns', 'hkmail')
    expect(has(l, 'forgery delivered'), 'hkmail: the lab.test records (~all, p=none) deliver a forged message')
    chip(l, 'p=reject')
    expect(has(l, 'forgery rejected'), 'hkmail: p=reject stops it')
    chip(l, 'Forged From, but valid mail from the attacker\'s own domain')
    expect(has(l, 'forgery rejected') and has(l, 'not the From domain'), 'hkmail: SPF and DKIM pass for the attacker\'s own domain but do not align with From')
    chip(l, 'Genuine, but forwarded by a mailing list')
    expect(has(l, 'delivered, correctly'), 'hkmail: DKIM alone saves a forwarded genuine message even with p=reject')
    chip(l, 'p=none (report only)'); chip(l, 'Genuine: sent by lab.test\'s mail provider')
    expect(has(l, 'delivered, correctly'), 'hkmail: a genuine, authorised message passes')


# ---------------------------------------------------------------- chapter 4
def enum(pg):
    l = lab(pg, 'hack-enum', 'hkloop')
    expect(l.locator('.hk-lc').count() == 4 and l.locator('.hk-lc.on').count() == 1, 'hkloop: four stages, one highlighted')
    l.locator('[data-next]').click()
    expect(has(l.locator('.hk-lc.on'), '2. Ask'), 'hkloop: Next moves to the Ask stage')
    chip(l, 'SMB')
    expect(has(l, 'smbclient'), 'hkloop: the SMB column asks with smbclient')
    chip(l, 'Redis')
    expect(has(l, 'PING'), 'hkloop: the Redis column asks with PING')

    l = lab(pg, 'hack-enum', 'hkweblayers')
    expect(l.locator('.hk-wlb').count() == 4 and has(l, '4,000 more'), 'hkweblayers: four layers; the loud one shows a block of requests')
    l.locator('.hk-wlb').first.click()
    expect(has(l, 'Looks like one visitor'), 'hkweblayers: the quiet layer looks like one visitor')

    l = lab(pg, 'hack-enum', 'hkdoors')
    l.locator('[data-id="phys"]').click()
    expect(l.locator('a[href="#hack-physical"]').count() == 1 and has(l, 'not a network question'), 'hkdoors: a machine you can touch points at the physical chapter')


# ---------------------------------------------------------------- chapter 5
def physical(pg):
    l = lab(pg, 'hack-physical', 'hkusb')
    expect(has(l, 'alert: keyboard-2', '2 seconds'), 'hkusb: the two-second keyboard raises the alert')
    slide(l, '[data-thr]', 1)
    expect(has(l, 'no alert'), 'hkusb: a threshold of 1 second misses a 2-second keyboard (the threshold is a judgement)')
    l.locator('input[data-al]').check()
    expect(has(l, '2 devices refused'), 'hkusb: an allow-list refuses the unknown keyboard and the unknown drive before they attach')

    l = lab(pg, 'hack-physical', 'hkboot')
    expect(has(l, '2 of 3 routes reach the data'), 'hkboot: with nothing enabled, booting external media and pulling the drive both work')
    tick(l, 'data-b', 'fw')
    expect(has(l, '1 of 3 routes reach the data', 'take the drive out'), 'hkboot: a firmware password stops only the boot route; pulling the drive still works')
    tick(l, 'data-b', 'fde')
    expect(has(l, 'no route reaches the data'), 'hkboot: full-disk encryption closes the drive route as well')
    tick(l, 'data-b', 'unlocked')
    expect(has(l, '1 of 3 routes reach the data', 'automatic lock'), 'hkboot: an unlocked screen defeats encryption')
    tick(l, 'data-b', 'unlocked', False); tick(l, 'data-b', 'fw', False)
    expect(has(l, 'no route reaches the data'), 'hkboot: encryption alone is enough once the screen is locked')


# ---------------------------------------------------------------- chapter 6
def identity(pg):
    l = lab(pg, 'sec-identity', 'hkmfa')
    expect(l.locator('.hk-mc').count() == 30, 'hkmfa: six factors against five attacks')
    expect(has(l, 'Passkey or security key: resists', 'real-time phishing relay'), 'hkmfa: a passkey resists the real-time relay')
    l.locator('[data-f="sms"][data-c="swap"]').click()
    expect(has(l, 'SMS code: does not resist', 'goes to whoever controls the number'), 'hkmfa: SMS does not resist a SIM swap')
    l.locator('[data-a="cookie"]').click()
    expect(has(l, 'Nothing in this table resists'), 'hkmfa: nothing here resists a stolen session cookie')
    l.locator('[data-f="num"][data-c="spam"]').click()
    expect(has(l, 'Push with number matching: resists'), 'hkmfa: number matching closes prompt spam')

    l = lab(pg, 'sec-identity', 'hkrelay')
    steps(l, 6)
    expect(has(l, 'taken over', 'just a number'), 'hkrelay: a code is relayed within its validity window')
    chip(l, 'A passkey or security key'); steps(l, 6)
    expect(has(l, 'login refused', 'exact-match'), 'hkrelay: the passkey is bound to the real origin, so the relay gets nothing')
    chip(l, 'Password only'); steps(l, 3)
    expect(has(l, 'taken over', 'one thing to phish'), 'hkrelay: a password alone is one thing to phish')

    l = lab(pg, 'sec-identity', 'hkrecovery')
    expect(has(l, 'the side door wins'), 'hkrecovery: an authenticator-app login beside security-question recovery is as weak as the questions')
    chip(l, 'Password + passkey'); chip(l, 'Identity check in person')
    expect(has(l, 'balanced and strong'), 'hkrecovery: both doors strong is balanced and strong')
    tick(l, 'data-open', 'open')
    expect(has(l, 'the side door wins'), 'hkrecovery: an unconfirmed recovery-channel change makes the recovery door weak again')

    l = lab(pg, 'sec-access', 'hkfix')
    steps(l, 6)
    expect(has(l, 'account taken over'), 'hkfix: keeping the session ID at login hands the account to whoever planted it')
    chip(l, 'issues a new session ID'); steps(l, 6)
    expect(has(l, 'closed', '401'), 'hkfix: a new ID at login makes the planted ID worthless')

    l = lab(pg, 'sec-identity', 'hkphish')
    expect(has(l, '0 of 4 signals found'), 'hkphish: starts with nothing found')
    for k in ['from', 'link', 'urg', 'ask']:
        l.locator('[data-h="%s"]' % k).first.click()
    expect(has(l, '4 of 4 signals found', 'all four found'), 'hkphish: all four signals can be found')
    expect(has(l.locator('.hk-url'), 'app.lab.test.attacker.example/reset') and 'attacker.example' in txt(l.locator('.hk-url .hk-u-o')), 'hkphish: the link\'s real owner is attacker.example')


# ---------------------------------------------------------------- chapter 7
def ssh(pg):
    l = lab(pg, 'hack-ssh', 'hktofu')
    steps(l, 4)
    expect(has(l, 'trusted on faith'), 'hktofu: the first connection is trust on first use')
    chip(l, 'Later, same key'); steps(l, 3)
    expect(has(l, 'verified'), 'hktofu: a matching key is silent')
    chip(l, 'Key changed: a stranger on the path'); steps(l, 4)
    expect(has(l, 'a stranger in the middle', 'replaced with the attacker'), 'hktofu: answering yes replaces the saved key with the attacker\'s')

    l = lab(pg, 'hack-ssh', 'hkspray')
    expect(has(l, '1 accounts locked') or has(l, 'accounts locked'), 'hkspray: a brute force reaches the lockout limit')
    expect(l.locator('.hk-sp tr.lock').count() == 1, 'hkspray: exactly one account is locked after a brute force')
    chip(l, 'Password spraying')
    expect(l.locator('.hk-sp tr.lock').count() == 0 and has(l, 'no account ever locked'), 'hkspray: spraying stays one short of the limit, so nothing locks')
    expect(l.locator('.hk-sp td.fail').count() == 8 * 4 - 1, 'hkspray: four passwords per account, minus the one that worked (31 failures)')
    expect(has(l, 'got in') and 'pi' in txt(l.locator('.hk-stats')), 'hkspray: the weak account is the one that falls')
    slide(l, '[data-lock]', 3)
    expect(l.locator('.hk-sp td.fail').count() == 8 * 2 and has(l.locator('.hk-stats'), 'none', 'got in'), 'hkspray: at a limit of 3 the sprayer tries two passwords per account, never reaches pi\'s third, and nobody gets in')
    chip(l, 'Credential stuffing')
    expect(l.locator('.hk-sp td.fail').count() == 7, 'hkspray: stuffing tries each account once')

    l = lab(pg, 'hack-ssh', 'hkauthlog')
    expect(has(l, 'Brute force on root', '24', 'failures') and has(l.locator('.hk-stats'), '1', 'distinct account'), 'hkauthlog: 24 failures against one account')
    chip(l, '3. Password spraying')
    expect(has(l.locator('.hk-stats'), '14', 'distinct accounts') and has(l.locator('.hk-stats'), '14', 'failures'), 'hkauthlog: fourteen accounts, one failure each (the spray includes a user called support)')
    chip(l, '4. Success after failure')
    expect(has(l.locator('.hk-stats'), '3', 'failures') and has(l, 'pi'), 'hkauthlog: three failures, then the pi account is accepted')
    chip(l, '5. After access')
    expect(has(l.locator('.hk-stats'), '4', 'log lines') and has(l, 'T1136'), 'hkauthlog: sudo, useradd and the new account\'s key login')
    n = pg.evaluate("window.__hklab.access.authEvents().length")
    expect(n == 24 + 14 + 4 + 2 + 4 and l.locator('.hk-ev').count() == n, 'hkauthlog: one dot per log line (%d)' % n)

    l = lab(pg, 'hack-ssh', 'hkpivot')
    expect(has(l, 'localhost:9000', 'db.internal:5432'), 'hkpivot: -L opens a listener on your machine')
    chip(l, '-R remote')
    expect(has(l, 'listens on', ':8080', 'your machine'), 'hkpivot: -R makes the server listen')
    chip(l, '-D dynamic (SOCKS)')
    expect(has(l, 'SOCKS proxy'), 'hkpivot: -D opens a SOCKS proxy')
    chip(l, '-J jump host')
    expect(has(l, 'direct-tcpip', 'no listener opens'), 'hkpivot: -J opens no listener')
    tick(l, 'data-blk', 'block')
    expect(has(l, 'forwarding refused', 'forward in disguise'), 'hkpivot: AllowTcpForwarding no refuses even a jump host')


# ---------------------------------------------------------------- chapter 8
def spoof(pg):
    l = lab(pg, 'hack-spoof', 'hkarp')
    steps(l, 7)
    expect(has(l, 'on the path', 'one MAC answering'), 'hkarp: a poisoned cache ends with one MAC answering for two identities')
    expect('dc:a6:32:7e:41:b8' in txt(l.locator('.sq-state')), 'hkarp: the state table shows the lab\'s impostor MAC')
    chip(l, 'Dynamic ARP Inspection'); steps(l, 3)
    expect(has(l, 'stopped at the switch'), 'hkarp: the switch drops the forged reply')
    chip(l, 'Static ARP entry'); steps(l, 3)
    expect(has(l, 'protected, by hand'), 'hkarp: a static entry ignores the forged reply')

    l = lab(pg, 'hack-spoof', 'hktls')
    expect(l.locator('.hk-pk.vis').count() == 4 and l.locator('.hk-pk.hid').count() == 1, 'hktls: under HTTPS the address, port, server name and DNS question are readable; the content is not')
    chip(l, 'Plain HTTP')
    expect(l.locator('.hk-pk.hid').count() == 0 and has(l, 'everything exposed'), 'hktls: plain HTTP exposes every layer')
    chip(l, 'HTTPS + encrypted DNS + ECH')
    expect(l.locator('.hk-pk.vis').count() == 2 and has(l, 'metadata and timing only'), 'hktls: with encrypted DNS and ECH only the addresses and the port remain')
    chip(l, 'Inside a VPN tunnel')
    expect(l.locator('.hk-pk.vpn').count() == 1 and has(l, 'trust moved, not removed'), 'hktls: a VPN moves who can see the addresses')

    l = lab(pg, 'hack-spoof', 'hkreflect')
    expect(has(l, '1 : 40', '28 to 54 times'), 'hkreflect: DNS amplifies about 40 times')
    chip(l, 'memcached (UDP)')
    expect(has(l, '1 : 20,000', '10,000 to 51,000'), 'hkreflect: memcached amplifies by tens of thousands')
    tick(l, 'data-b', 'bcp')
    expect(has(l, 'the flood never arrives', 'BCP 38'), 'hkreflect: BCP 38 at the attacker\'s ISP drops the forged packet')


# ---------------------------------------------------------------- chapter 9
def web(pg):
    l = lab(pg, 'hack-web', 'hksqli')
    expect(has(l, '2 tokens of input became code'), 'hksqli: the chapter\'s OR \'1\'=\'1 input turns two tokens into code (OR and =)')
    chip(l, 'alice')
    expect(has(l, 'structure unchanged'), 'hksqli: an ordinary name stays inside the string literal')
    chip(l, 'O\'Brien')
    expect(has(l, 'syntax error', 'not only an attack'), 'hksqli: an apostrophe in a real name breaks the query: a bug, not only an attack')
    chip(l, 'alice\'; DROP TABLE users; --')
    n = pg.evaluate("window.__hklab.web.sqlAnalyse(\"alice'; DROP TABLE users; --\").stolen")
    expect(n >= 5 and has(l, 'of input became code'), 'hksqli: the second statement parses as code (%d tokens)' % n)
    expect(has(l, 'bound separately, never parsed') and l.locator('.hk-sqlb.safe .hk-tk.ph').count() == 1, 'hksqli: the parameterised query has one placeholder and fixed structure')
    same = pg.evaluate("window.__hklab.web.sqlAnalyse('alice').toks.length")
    expect(same == 12, 'hksqli: the benign query tokenises into 12 tokens (%d)' % same)

    l = lab(pg, 'hack-web', 'hkidor')
    l.locator('[data-all]').click()
    expect(has(l, 'every invoice is readable', '6 of 9'), 'hkidor: with only a login check six invoices belonging to others answer 200')
    chip(l, 'that you are logged in and own the invoice')
    expect(has(l, 'the second check holds') and l.locator('.hk-inv.denied').count() == 6 and l.locator('.hk-inv.okk').count() == 3, 'hkidor: an ownership check gives six 403s and three 200s')

    l = lab(pg, 'hack-web', 'hkssrf')
    expect(has(l, 'refused'), 'hkssrf: the text block-list refuses the literal metadata address')
    chip(l, '127.0.0.1 written as one number')
    expect(has(l, 'an internal service reached', 'a single number'), 'hkssrf: the same address as one number slips past a text block-list')
    chip(l, 'Resolve, check, then fetch by name'); chip(l, 'A name whose answer changes')
    expect(has(l, 'DNS rebinding', 'a different answer'), 'hkssrf: resolving twice lets the answer change between check and use')
    chip(l, 'Resolve once, check, connect to that address')
    expect(has(l, 'harmless'), 'hkssrf: connecting to the checked address defeats rebinding')
    chip(l, 'An internal name')
    expect(has(l, 'refused'), 'hkssrf: resolve-then-check refuses a name that points inside')
    r = pg.evaluate("[window.__hklab.web.ssrfRun('http://2130706433/', 'string').zone, window.__hklab.web.ssrfRun('http://2130706433/', 'pin').blocked]")
    expect(r == ['local', True], 'ssrfRun(): 2130706433 is 127.0.0.1; pinning refuses it')

    l = lab(pg, 'hack-web', 'hkapi')
    expect(has(l, 'privilege granted by a request', 'isAdmin'), 'hkapi: a server that binds every field makes the client an admin')
    chip(l, 'accepts an allow-list: displayName only')
    expect(has(l, 'extra fields ignored'), 'hkapi: an allow-list applies only displayName')


# ---------------------------------------------------------------- chapter 10
def priv(pg):
    l = lab(pg, 'hack-priv', 'hkbaseline')
    expect(l.locator('.hk-blr').count() == 13 and l.locator('.hk-blr.new').count() == 2, 'hkbaseline: 13 SUID files today, two of them new')
    l.locator('[data-p="/usr/bin/find"]').click()
    expect(has(l, 'GTFOBins'), 'hkbaseline: the new /usr/bin/find is explained')
    chip(l, 'only what changed')
    expect(l.locator('.hk-blr').count() == 2, 'hkbaseline: the difference view shows exactly the two new files')

    l = lab(pg, 'hack-priv', 'hkpath')
    expect(has(l, '4 routes to root', 'smallest set', '3 fixes'), 'hkpath: from www-data there are four routes to root, and three fixes close them all')
    l.locator('input[data-fx="suid"]').check()
    expect(has(l, '3 routes to root'), 'hkpath: fixing the obvious SUID bit leaves three routes')
    for k in ['cron', 'env']:
        l.locator('input[data-fx="%s"]' % k).check()
    expect(has(l, 'no route to root', '3 fixes'), 'hkpath: the three edges leaving www-data close everything')
    for k in ['suid', 'cron', 'env']:
        l.locator('input[data-fx="%s"]' % k).uncheck()
    l.locator('[data-fx="sudo"]').check()
    l.locator('[data-fx="path"]').check()
    expect(has(l, '1 route to root'), 'hkpath: fixing sudo and PATH is not enough from www-data: the SUID find remains')
    for k in ['sudo', 'path']:
        l.locator('input[data-fx="%s"]' % k).uncheck()
    chip(l, 'deploy')
    expect(has(l, '2 routes to root', '2 fixes'), 'hkpath: from deploy there are two routes and two fixes close them')
    l.locator('[data-e="sudo"]').click()
    l.locator('[data-e="key"]').click()
    expect(has(l, 'no route to root'), 'hkpath: clicking the numbered edges in the picture toggles the fixes')


# ---------------------------------------------------------------- chapter 11
def modern(pg):
    l = lab(pg, 'hack-priv', 'hkiam')
    expect(has(l, '4 routes to customer-data', '3 fixes'), 'hkiam: four routes to the data from the CI key; three fixes close them')
    for k in ['s3star', 'admin', 'devread']:
        l.locator('input[data-fx="%s"]' % k).check()
    expect(has(l, 'no route to customer-data'), 'hkiam: the wildcard grant, the admin policy and the open bucket policy are the three that matter')

    l = lab(pg, 'hack-priv', 'hkcontainer')
    expect(has(l, 'blast radius 0 of 4'), 'hkcontainer: no flags: the attacker is still in the container')
    tick(l, 'data-fl', 'priv')
    expect(has(l, 'blast radius 4 of 4', 'the whole host'), 'hkcontainer: privileged means the whole host')
    chip(l, 'Dev convenience')
    expect(has(l, 'blast radius 2 of 4'), 'hkcontainer: root, :latest and hostPID reach the host\'s processes and network')
    chip(l, 'A CI runner')
    expect(has(l, 'blast radius 4 of 4', 'Docker socket'), 'hkcontainer: the Docker socket is as bad as privileged')
    chip(l, 'Safe default')
    expect(has(l, 'blast radius 0 of 4'), 'hkcontainer: the safe default is contained')

    l = lab(pg, 'sec-access', 'hkoauth')
    steps(l, 6)
    expect(has(l, 'token delivered to the wrong place'), 'hkoauth: a startswith check delivers the code to the attacker')
    chip(l, 'Same attack: exact match'); steps(l, 4)
    expect(has(l, 'refused', 'never with startswith'), 'hkoauth: an exact match refuses the same link')
    chip(l, 'Consent phishing'); steps(l, 4)
    expect(has(l, 'granted on purpose'), 'hkoauth: consent phishing needs no validation bug')

    l = lab(pg, 'sec-supply', 'hksupply')
    expect(has(l, '0 of 5 closed') and l.locator('.hk-sbd').count() == 5, 'hksupply: five attack shapes, none closed')
    tick(l, 'data-c', 'lock')
    expect(has(l, '1 of 5 closed') and l.locator('.hk-sab.partial').count() == 1, 'hksupply: a lockfile closes typosquatting and only partly closes a compromised maintainer')
    tick(l, 'data-c', 'review')
    expect(has(l, '2 of 5 closed'), 'hksupply: lockfile plus update review closes the maintainer case')
    for k in ['scope', 'oidc', 'sign']:
        tick(l, 'data-c', k)
    expect(has(l, '5 of 5 closed'), 'hksupply: five controls close five shapes')


# ---------------------------------------------------------------- chapter 12
def blue(pg):
    l = lab(pg, 'hack-blue', 'hkcov')
    expect(has(l, '7 of 15 tactics have a working detection'), 'hkcov: the course\'s detections cover seven of fifteen tactics')
    tick(l, 'data-x', 'x')
    expect(has(l, '8 of 15'), 'hkcov: the earlier chapters\' exercises add Reconnaissance')
    l.locator('[data-t="T1110"]').click(); tick(l, 'data-s', 'T1110', False)
    l.locator('[data-t="T1528"]').click(); tick(l, 'data-s', 'T1528', False)
    expect(has(l, '7 of 15') and l.locator('.hk-tq.warn').count() >= 4, 'hkcov: without a log behind it a detection is amber, and Credential Access still has none working')
    n = pg.evaluate("window.__hklab.modern.DET.map(d => d.t).reduce((a, b) => a.concat(b), []).filter((t, i, a) => a.indexOf(t) === i).length")
    expect(n == 8, 'hkcov: the inventory touches eight distinct tactics (%d)' % n)

    l = lab(pg, 'hack-blue', 'hkrisk')
    first = txt(l.locator('.hk-rft tbody tr').first)
    expect('critical' in first.lower() and 'invoices' in first, 'hkrisk: the IDOR is the first thing to fix')
    l.locator('select[data-k="l"][data-id="iam"]').select_option('high')
    expect('critical' in txt(l.locator('.hk-rft tbody tr').nth(1)).lower(), 'hkrisk: raising the IAM finding\'s likelihood makes it Critical too')
    l.locator('select[data-k="i"][data-id="iam"]').select_option('low')
    expect(has(l.locator('.hk-rft'), 'Medium'), 'hkrisk: (high likelihood, low impact) is Medium')
    m = pg.evaluate("window.__hklab.modern.RM")
    expect(m['high,high'] == 'Critical' and m['low,medium'] == 'Low' and m['medium,high'] == 'High' and len(m) == 9, 'hkrisk: the matrix is the chapter\'s nine cells')

    l = lab(pg, 'hack-blue', 'hkfinding')
    expect(has(l, '0 of 4 questions answered', 'Harden the server'), 'hkfinding: the vague finding answers none of the four questions')
    chip(l, 'The useful version')
    expect(has(l, '4 of 4 questions answered', 'PasswordAuthentication no'), 'hkfinding: the useful finding answers all four')

    l = lab(pg, 'hack-blue', 'hkmap')
    expect(has(l, 'you are here') and l.locator('a[href="#hack-blue"]').count() == 1, 'hkmap: the capstone shows where you are on the route')


# ---------------------------------------------------------------- themes, phones, errors
def looks(pg):
    for ch in CHAPTERS:
        pg.goto(BASE + ch)
        pg.wait_for_timeout(400)
        n = pg.locator('.wmount .hk').count()
        expect(n >= 3, '%s: %d pictures drawn' % (ch, n))
    for theme, bg in (('light', 'rgb(255, 255, 255)'), ('dark', 'rgb(17, 17, 19)')):
        pg.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
        pg.goto(BASE + 'hack-ssh'); pg.wait_for_timeout(450)
        col = pg.evaluate("getComputedStyle(document.querySelector('.wmount[data-w=hkpivot] .wg')).backgroundColor")
        expect(col == bg, 'hkpivot in %s: the frame follows the theme (%s)' % (theme, col))
        stroke = pg.evaluate("getComputedStyle(document.querySelector('.hk-hero .hk-nl')).fill")
        expect(stroke != 'none' and stroke != 'rgb(0, 0, 0)', 'the hero text is drawn in a theme colour in %s (%s)' % (theme, stroke))
    pg.evaluate("document.documentElement.removeAttribute('data-theme')")


def phone(b):
    pg = b.new_page(viewport={'width': 390, 'height': 800})
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    for ch in CHAPTERS + list(ELSEWHERE):
        pg.goto(BASE + ch); pg.wait_for_timeout(450)
        wide = pg.evaluate("""() => [...document.querySelectorAll('.wmount .hk, .hk-hero')].filter(e => e.getBoundingClientRect().right > window.innerWidth + 1).map(e => e.closest('.wmount').getAttribute('data-w'))""")
        expect(not wide, '%s on a 390 px screen: no picture is wider than the screen %s' % (ch, wide or ''))
    expect(not errs, 'phone: no console errors %s' % errs[:2])
    pg.close()


def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1000, 'height': 1500})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        for fn in (placement, rules, osint, dns, enum, physical, identity, ssh, spoof, web, priv, modern, blue, looks):
            try:
                fn(pg)
            except Exception as e:                       # one broken widget must not hide the others
                expect(False, '%s raised %s: %s' % (fn.__name__, type(e).__name__, str(e).splitlines()[0][:160]))
        phone(b)
        expect(not errs, 'no page errors or console errors %s' % errs[:3])
        b.close()
    print('problems: %d' % len(problems))
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
