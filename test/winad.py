"""Windows and Active Directory labs and project-file downloads.

usage: python3 test/winad.py        (needs dist/ served, see test/served.py)
"""
import hashlib
import os
import sys
from playwright.sync_api import sync_playwright
from served import BASE
from outside_labs import hidden_outside_labs
from check_visible import result_on_screen

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DATA = os.path.join(ROOT, 'data', 'win-ad')
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def result(lab):
    return lab.locator('.winad-result').inner_text()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(accept_downloads=True)
        page = context.new_page()
        page.goto(BASE + 'win-ad')
        page.wait_for_timeout(800)
        hidden = hidden_outside_labs(page)
        check(not hidden, 'win-ad hides no text outside a lab except checkpoint answers (%s)' % hidden)

        notes = page.locator('.winad-model')
        check(notes.count() == 8, 'each of the eight labs shows one simplified-model note (%d)' % notes.count())

        lab = page.locator('#lab-winad-pipeline')
        check(lab.count() == 1, 'lab-winad-pipeline is on the chapter')
        shown = lab.locator('.winad-trace').inner_text()
        check('booklab' in shown and '4624' in shown and '2026-12-26 07:50:55' in shown,
              'pipeline captured rows are shown before check (%s)' % shown)
        check(lab.locator('.winad-trace').is_visible(), 'pipeline rows are visible before check')
        lab.get_by_role('button', name='Filter Id, then keep TimeCreated').click()
        for _ in range(3):
            lab.get_by_role('button', name='Step').click()
        lab.get_by_role('button', name='Check').click()
        text = result(lab)
        check('first and third' in text, 'filter Id keeps the first and third objects (%s)' % text)
        lab.get_by_role('button', name='Keep Id, then filter Id').click()
        for _ in range(3):
            lab.get_by_role('button', name='Step').click()
        lab.get_by_role('button', name='Check').click()
        text = result(lab)
        check('later filter still worked' in text, 'Select-Object Id then a filter on Id still works (%s)' % text)
        lab.get_by_role('button', name='Keep TimeCreated, then filter Id').click()
        lab.get_by_role('button', name='Step').click()
        lab.get_by_role('button', name='Step').click()
        check('2026-12-26 07:50:55' in lab.locator('.winad-trace').inner_text(),
              'pipeline still shows the remaining TimeCreated objects after a stopped stage')
        lab.get_by_role('button', name='Check').click()
        text = lab.locator('.winad-trace').inner_text() + ' ' + result(lab)
        check('Id is gone' in text, 'Select-Object TimeCreated before the filter reports that Id is gone (%s)' % text)

        lab = page.locator('#lab-winad-token')
        check(lab.count() == 1, 'lab-winad-token is on the chapter')
        check('Rename the account to alex.admin' in lab.locator('.winad-result').inner_text(),
              'the token lab asks for the rename before the sign-in (%s)' % lab.locator('.winad-result').inner_text())
        lab.get_by_role('button', name='Rename to alex.admin').click()
        lab.get_by_role('button', name='Step sign-in').click()
        lab.get_by_role('button', name='Open the token').click()
        token = lab.locator('.winad-trace').inner_text()
        check('S-1-5-21-1-2-3-1104' in token and 'filtered token' in token,
              'the opened token shows the SID and the filtered desktop token before check (%s)' % token)
        lab.get_by_role('button', name='Check').click()
        token = lab.locator('.winad-trace').inner_text()
        check('S-1-5-21-1-2-3-1104' in token, 'rename keeps SID S-1-5-21-1-2-3-1104 (%s)' % token)
        check('filtered token' in token, 'an administrator who has not elevated shows the filtered token (%s)' % token)
        check('filtered' in result(lab), 'token check reports the filtered desktop token')

        lab = page.locator('#lab-winad-dacl')
        check(lab.count() == 1, 'lab-winad-dacl is on the chapter')
        lab.get_by_role('button', name='Allow, then deny').click()
        lab.get_by_role('button', name='Step').click()
        check('This entry: allowed' in lab.inner_text(), 'the first allow decides read')
        lab.get_by_role('button', name='Step').click()
        check('This entry: denied' not in lab.inner_text(), 'a later deny is not read after the allow')
        lab.get_by_role('button', name='Check').click()
        check('allow was read first' in result(lab), 'allow then deny grants read (%s)' % result(lab))
        lab.get_by_role('button', name='Deny, then allow').click()
        lab.get_by_role('button', name='Step').click()
        lab.get_by_role('button', name='Check').click()
        check('deny was read first' in result(lab), 'deny then allow denies read (%s)' % result(lab))
        lab.get_by_role('button', name='Explicit allow, then inherited deny').click()
        lab.get_by_role('button', name='Step').click()
        lab.get_by_role('button', name='Check').click()
        check('inherited deny was not reached' in result(lab), 'an explicit allow before an inherited deny allows the read (%s)' % result(lab))
        lab.get_by_role('button', name='Allow, then deny').click()
        lab.get_by_role('button', name='Move deny up').click()
        lab.get_by_role('button', name='Step').click()
        lab.get_by_role('button', name='Check').click()
        check('deny was read first' in result(lab), 'moving the deny above the allow denies read (%s)' % result(lab))

        lab = page.locator('#lab-winad-logon')
        check(lab.count() == 1, 'lab-winad-logon is on the chapter')
        shown = lab.locator('.winad-trace').inner_text()
        check('BOOK-DC' in shown and '4768' in shown and '4769' in shown and '4624' in shown,
              'logon event rows are shown before check (%s)' % shown)
        lab.get_by_role('button', name='Domain logon').click()
        lab.get_by_role('button', name='Kerberos available').click()
        lab.get_by_label('Where is 4768 written').fill('domain controller')
        lab.get_by_role('button', name='Check').click()
        text = lab.locator('.winad-trace').inner_text() + ' ' + result(lab)
        check('4768' in text and '4769' in text and '4624' in text and 'domain controller' in text,
              'a domain Kerberos logon shows 4768 then 4769 on the domain controller and 4624 on the target (%s)' % text)
        lab.get_by_role('button', name='Kerberos not available').click()
        lab.get_by_label('Where is 4768 written').fill('domain controller')
        lab.get_by_role('button', name='Open the event list').click()
        lab.get_by_role('button', name='Check').click()
        text = lab.locator('.winad-trace').inner_text() + ' ' + result(lab)
        check('4776' in text, 'NTLM shows 4776 (%s)' % text)
        lab.get_by_role('button', name='Local logon').click()
        lab.get_by_label('Where is 4768 written').fill('domain controller')
        lab.get_by_role('button', name='Open the event list').click()
        lab.get_by_role('button', name='Check').click()
        text = lab.locator('.winad-trace').inner_text()
        check('4768' not in text, 'a local logon does not show 4768 (%s)' % text)

        lab = page.locator('#lab-winad-filter')
        check(lab.count() == 1, 'lab-winad-filter is on the chapter')
        check('4624' in lab.locator('.winad-trace').inner_text() and lab.locator('.winad-trace').is_visible(),
              'filter rows are shown before check (%s)' % lab.locator('.winad-trace').inner_text())
        lab.get_by_role('button', name='Only 4625').click()
        lab.get_by_role('button', name='Check').click()
        text = lab.locator('.winad-trace').inner_text()
        check('4625' in text, 'a 4625 filter inside the spray window shows the failures (%s)' % text)
        lab.get_by_role('button', name='Hide 4728').click()
        lab.get_by_role('button', name='Check').click()
        text = lab.locator('.winad-trace').inner_text() + ' ' + result(lab)
        check('4728' not in lab.locator('.winad-trace').inner_text() and 'group add' in result(lab),
              'a filter that also hides 4728 removes the group add from view (%s)' % text)

        lab = page.locator('#lab-winad-policy')
        check(lab.count() == 1, 'lab-winad-policy is on the chapter')
        lab.get_by_label('OU value').select_option('ou-value')
        lab.get_by_label('Domain link enforced').uncheck()
        lab.get_by_label('Block inheritance on the OU').uncheck()
        lab.get_by_role('button', name='Apply').click()
        applied = lab.locator('.winad-trace').inner_text()
        check('OU link sets: ou-value' in applied and 'Winning value' not in applied,
              'Apply shows the link settings and hides the winning value (%s)' % applied)
        lab.get_by_role('button', name='Check').click()
        check('ou-value' in result(lab) and 'OU' in result(lab), 'the OU value wins when the OU sets one (%s)' % result(lab))
        lab.get_by_label('Block inheritance on the OU').check()
        lab.get_by_role('button', name='Apply').click()
        lab.get_by_role('button', name='Check').click()
        check('ou-value' in result(lab), 'blocking inheritance changes nothing if the OU already sets the value (%s)' % result(lab))
        lab.get_by_label('OU value').select_option('')
        lab.get_by_label('Block inheritance on the OU').uncheck()
        lab.get_by_label('Domain link enforced').uncheck()
        lab.get_by_role('button', name='Apply').click()
        lab.get_by_role('button', name='Check').click()
        check('domain-value' in result(lab) and 'domain' in result(lab), 'an OU with no value takes the domain value (%s)' % result(lab))
        lab.get_by_label('Block inheritance on the OU').check()
        lab.get_by_role('button', name='Apply').click()
        lab.get_by_role('button', name='Check').click()
        check('none' in result(lab), 'that OU loses the domain value when inheritance is blocked (%s)' % result(lab))
        lab.get_by_label('Domain link enforced').check()
        lab.get_by_role('button', name='Apply').click()
        lab.get_by_role('button', name='Check').click()
        check('domain-value' in result(lab) and 'enforced' in result(lab),
              'an enforced domain link keeps the domain value when the OU blocks inheritance (%s)' % result(lab))

        lab = page.locator('#lab-winad-spray')
        check(lab.count() == 1, 'lab-winad-spray is on the chapter')
        spray_rows = lab.locator('.winad-trace').inner_text()
        check('ann' in spray_rows and 'kim' in spray_rows and '4771' in spray_rows and '4625' in spray_rows,
              'spray failure rows are shown before check (%s)' % spray_rows)
        check(lab.locator('.winad-trace').is_visible(), 'spray failure rows are visible before check')
        check('spray' not in result(lab).lower() or 'then name the pattern' in result(lab).lower(),
              'spray classification stays closed until check (%s)' % result(lab))
        lab.get_by_label('Window in minutes').fill('10')
        lab.get_by_label('Distinct-account threshold').fill('5')
        lab.get_by_label('Pattern').select_option('spray')
        lab.get_by_role('button', name='Check').click()
        check('spray' in result(lab), 'eight accounts with one failure each are a spray at a threshold of five (%s)' % result(lab))
        lab.get_by_label('Window in minutes').fill('1')
        lab.get_by_label('Distinct-account threshold').fill('5')
        lab.get_by_label('Pattern').select_option('burst')
        lab.get_by_role('button', name='Check').click()
        check('burst' in result(lab), 'a one-minute window splits the eight and the kim failures are a burst (%s)' % result(lab))
        check('spray' not in result(lab), 'the one-minute window is not a spray (%s)' % result(lab))

        lab = page.locator('#lab-winad-admin')
        check(lab.count() == 1, 'lab-winad-admin is on the chapter')
        lab.get_by_role('button', name='Path fixture').click()
        # cards start reversed; select each card and move it into time order
        want = ['4720', '4728', '4624', '4672']
        for index, prefix in enumerate(want):
            cards = lab.locator('.winad-card')
            current = None
            for i in range(cards.count()):
                if prefix in cards.nth(i).inner_text():
                    current = i
                    break
            check(current is not None, 'path card %s is present' % prefix)
            cards.nth(current).click()
            while current > index:
                lab.get_by_role('button', name='Move selected up').click()
                current -= 1
        lab.get_by_role('button', name='Check').click()
        check('4720' not in result(lab),
              'ordered path cards stay closed until the reading is named (%s)' % result(lab))
        lab.get_by_label('What the cards show').select_option('path')
        lab.get_by_role('button', name='Check').click()
        check('4720' in result(lab) and 'Domain Admins' in result(lab),
              '4720, then 4728 into Domain Admins, then 4624 and 4672, is the path (%s)' % result(lab))
        lab.get_by_role('button', name='Added, not yet seen').click()
        lab.get_by_role('button', name='Check').click()
        check('Added, not yet seen signing in' not in result(lab),
              'the one-card fixture stays closed until the reading is named (%s)' % result(lab))
        lab.get_by_label('What the cards show').select_option('waiting')
        lab.get_by_role('button', name='Check').click()
        check('Added, not yet seen signing in' in result(lab),
              'a 4728 with no later 4624 is added, not yet seen signing in (%s)' % result(lab))
        lab.get_by_role('button', name='Local Administrators').click()
        lab.get_by_label('What the cards show').select_option('local')
        lab.get_by_role('button', name='Check').click()
        check('not a Domain Admins change' in result(lab),
              'a 4732 into local Administrators is not a Domain Admins change (%s)' % result(lab))
        note = lab.locator('.winad-model').inner_text()
        check('MemberSid' in note and 'MemberName' in note and 'do not name the member' not in note,
              'the admin lab names the captured 4732 member by MemberSid (%s)' % note)

        files = page.locator('#lab-winad-files')
        check(files.count() == 1, 'the project download box is on the chapter')
        names = sorted(os.listdir(DATA))
        names = [n for n in names if n != '.']
        for name in names:
            path = os.path.join(DATA, name)
            if not os.path.isfile(path):
                continue
            expect = hashlib.sha256(open(path, 'rb').read()).hexdigest()
            with page.expect_download() as pending:
                files.get_by_role('button', name='Download ' + name).click()
            download = pending.value
            got = hashlib.sha256(open(download.path(), 'rb').read()).hexdigest()
            check(got == expect, 'download of %s matches SHA-256 %s' % (name, expect))
            check(download.suggested_filename == name, 'download of %s is saved as %s' % (name, download.suggested_filename))
            page.wait_for_timeout(1100)
            check(files.get_by_role('button', name='Copy ' + name + ' as base64').count() == 1,
                  'copy fallback is offered for %s' % name)

        filt = page.locator('#lab-winad-filter')
        beside = filt.evaluate('''el => {
          const lab = el.querySelector('.winad-ids label');
          if (!lab) return false;
          const box = lab.querySelector('input');
          const r = box.getBoundingClientRect();
          const text = [...lab.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
          if (!text) return false;
          const range = document.createRange();
          range.selectNodeContents(text);
          const t = range.getBoundingClientRect();
          return Math.abs((r.top + r.bottom) / 2 - (t.top + t.bottom) / 2) < 8 && t.left >= r.right - 1;
        }''')
        check(beside, 'each filter checkbox sits beside its event number')

        for motion in ('no-preference', 'reduce'):
            page.emulate_media(reduced_motion=motion)
            for width, height, label in ((1280, 800, 'desktop'), (390, 844, 'phone')):
                page.set_viewport_size({'width': width, 'height': height})
                page.goto(BASE + 'win-ad')
                page.wait_for_timeout(800)
                for ident in ('lab-winad-pipeline', 'lab-winad-token', 'lab-winad-dacl', 'lab-winad-logon',
                              'lab-winad-filter', 'lab-winad-policy', 'lab-winad-spray', 'lab-winad-admin'):
                    box = page.locator('#' + ident)
                    check(result_on_screen(page, box, '.winad-result', miss_smooth=motion == 'no-preference'),
                          '%s result is on screen after Check at %s width with %s motion' % (ident, label, motion))

        body = page.locator('#page').inner_text()
        check('constructed for this book, not exported from a real machine' in body,
              'the chapter labels the constructed log')
        check('not captured' in body.lower() or 'Not captured' in body,
              'the chapter marks domain events not captured')

        context.close()
        browser.close()
    if bad:
        print('%d failure(s)' % len(bad))
        sys.exit(1)
    print('all ok')


if __name__ == '__main__':
    main()
