"""Memory and Disk Forensics labs, downloads and project files.

usage: python3 test/forensics.py
Opens the built page from file:// so downloads work as a single offline file.
"""
import gzip
import hashlib
import os
import sys
from playwright.sync_api import sync_playwright
from outside_labs import hidden_outside_labs
from check_visible import result_on_screen

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DATA = os.path.join(ROOT, 'data', 'forensics')
DIST = os.path.join(ROOT, 'dist')
PAGE = 'file://' + os.path.abspath(os.path.join(DIST, 'index.html')) + '#forensics'
RAW_HASH = 'c33d526c165156d745a7ee87e76822c4fa26c8869e6909ceb8ee64681b58a9b0'
GZ_HASH = '43d5647f79476203f42a3a71a8946fe7034029f3cb8cea2dd7a90492a1b5a271'
bad = []


def check(cond, msg):
    print('ok  ' if cond else 'FAIL', msg)
    if not cond:
        bad.append(msg)


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def lab(page, ident):
    return page.locator('#' + ident)


def result(box):
    return box.locator('.foren-result').inner_text()


def capture_text(box):
    caps = box.locator('[data-capture]')
    if caps.count() == 0:
        return ''
    return caps.first.inner_text()


def files_on_disk():
    names = sorted(n for n in os.listdir(DATA) if not n.startswith('.'))
    check('book.raw' not in names, 'the repository keeps the gzip image and not the unpacked disk image')
    check('book.raw.gz' in names, 'the gzip image is among the project files')
    check('MEMORY.txt' in names, 'MEMORY.txt states that the memory image is not included')
    check(not any(n.endswith(('.lime', '.mem', '.dmp', '.vmem')) or n in ('memory.raw', 'linux.raw') for n in names),
          'no memory image is published with the project files')
    check('linux.pslist.txt' in names and 'linux.pstree.txt' in names,
          'the captured Linux process list and process tree are shipped')
    check(not any(n.endswith('.err') or n in ('serial.txt', 'banners.err') for n in names),
          'Volatility progress files and serial.txt are not published')
    pslist = open(os.path.join(DATA, 'linux.pslist.txt'), encoding='utf-8').read()
    check('\tbtsybox\t' not in pslist and '\tbusybox\t' in pslist and '\t83\t83\t1\tbusybox\t' in pslist,
          'linux.pslist.txt is the captured process list, including busybox PID 83 PPID 1')
    check('\t87\t87\t83\tbusybox\t' in pslist and '\t84\t84\t1\tbusybox\t' in pslist,
          'linux.pslist.txt includes busybox PID 87 PPID 83 and PID 84 PPID 1')
    check('\t1\t1\t0\tinit\t' in pslist, 'linux.pslist.txt includes init PID 1 PPID 0')
    pstree = open(os.path.join(DATA, 'linux.pstree.txt'), encoding='utf-8').read()
    check('* 0x' in pstree and 'busybox' in pstree and '\t83\t83\t1\tbusybox' in pstree,
          'linux.pstree.txt is the captured process tree')
    sums = {}
    with open(os.path.join(DATA, 'SHA256SUMS'), encoding='utf-8') as f:
        for line in f:
            digest, name = line.split()
            sums[name] = digest
    for name, digest in sums.items():
        if name == 'book.raw':
            check(digest == RAW_HASH, 'SHA256SUMS records the unpacked book.raw hash')
            continue
        path = os.path.join(DATA, name)
        check(os.path.isfile(path) and sha256(path) == digest, 'SHA256SUMS matches %s' % name)
    check(sha256(os.path.join(DATA, 'book.raw.gz')) == GZ_HASH, 'book.raw.gz matches the recorded hash')
    unpacked = gzip.decompress(open(os.path.join(DATA, 'book.raw.gz'), 'rb').read())
    check(hashlib.sha256(unpacked).hexdigest() == RAW_HASH, 'gzip -dc of book.raw.gz hashes to the raw hash')
    check(len(unpacked) == 67108864, 'the unpacked image is 67108864 bytes')
    note = open(os.path.join(DATA, 'case-note.txt'), encoding='utf-8').read()
    check('UTC' in note and RAW_HASH in note, 'the case note names the zone and the image hash')
    check('deletion clock' in note and 'change journal' in note, 'the case note takes deletion times from the journal')
    check('The memory image is not included' in note, 'the case note says the memory image is not included')
    check('linux.pslist' in note and 'linux.pstree' in note, 'the case note names the captured Linux process text')
    check('NOT RUN' in note, 'the case note marks Windows plugins NOT RUN')
    check('fls -o 128 -r -m /' in note, 'the case note says body.txt was written with fls -o 128 -r -m /')
    memory = open(os.path.join(DATA, 'MEMORY.txt'), encoding='utf-8').read()
    check('memory image is not included' in memory, 'MEMORY.txt says the memory image is not included')
    check('linux.pslist' in memory and 'NOT RUN' in memory, 'MEMORY.txt names the Linux process text and Windows NOT RUN')
    fls_d = open(os.path.join(DATA, 'fls-deleted.txt'), encoding='utf-8').read()
    check('recover.txt' in fls_d and 'partial.txt' not in fls_d, 'fls -d lists recover.txt and does not list partial.txt')
    journal = open(os.path.join(DATA, 'usnjls.txt'), encoding='utf-8').read()
    check('FILE_DELETE' in journal and 'partial.txt' in journal and 'recover.txt' in journal,
          'the journal listing holds the deletes of partial.txt and recover.txt')
    image = gzip.decompress(open(os.path.join(DATA, 'book.raw.gz'), 'rb').read())
    check(b'recoverable deleted file' in image, 'the recoverable deleted text is still in the image')
    check(b'partial deleted file AAA' in image, 'leftover partial deleted text is still in the image')
    check(b'replacement overwrote some clusters BBB' in image, 'the replacement text is in the image')
    return sums


def download_hash(page, box, name):
    with page.expect_download() as pending:
        box.get_by_role('button', name='Download ' + name, exact=True).click()
    download = pending.value
    path = download.path()
    return sha256(path), path, download.suggested_filename


def check_downloads(context, sums):
    names = sorted(n for n in os.listdir(DATA) if not n.startswith('.') and os.path.isfile(os.path.join(DATA, n)))
    if 'book.raw' not in names:
        names.append('book.raw')
        names.sort()

    # Chromium silently drops requests after ten downloads in a one-second
    # burst in the same frame. Give each batch its own page.
    batch_size = 10
    for start in range(0, len(names), batch_size):
        page = context.new_page()
        try:
            page.goto(PAGE)
            case = lab(page, 'lab-foren-case')
            for name in names[start:start + batch_size]:
                digest, path, saved = download_hash(page, case, name)
                check(saved == name, 'file:// download of %s is saved as %s' % (name, saved))
                if name == 'book.raw':
                    check(digest == RAW_HASH, 'file:// download of book.raw unpacks to the raw hash %s' % digest)
                    check(os.path.getsize(path) == 67108864, 'file:// download of book.raw is 67108864 bytes')
                else:
                    want = sums.get(name) or sha256(os.path.join(DATA, name))
                    check(digest == want, 'file:// download of %s matches the recorded SHA-256' % name)
        finally:
            page.close()


def main():
    sums = files_on_disk()
    check(os.path.isfile(os.path.join(DIST, 'index.html')), 'dist/index.html is the built page')
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(accept_downloads=True)
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        page = context.new_page()
        page.goto(PAGE)
        page.wait_for_timeout(2000)
        body = page.locator('body').inner_text()
        check('Memory and Disk Forensics' in body, 'the forensics chapter is in the book')
        hidden = hidden_outside_labs(page)
        check(not hidden, 'forensics hides no text outside a lab except checkpoint answers (%s)' % hidden)
        check('NOT RUN' in body, 'the chapter marks Windows plugins NOT RUN')
        check('memory image is not included' in body.lower() or 'memory image is not included' in body,
              'the chapter says the memory image is not included')
        check(page.locator('#lab-foren-memory').count() == 1, 'Lab 6 is on the chapter')
        check(page.locator('.wmount[data-w="forenmemory"]').count() == 1, 'the memory widget uses the captured Linux process text')

        ids = ['lab-foren-mmls', 'lab-foren-fsstat', 'lab-foren-inode', 'lab-foren-icat',
               'lab-foren-mactime', 'lab-foren-memory', 'lab-foren-reuse', 'lab-foren-case']
        for ident in ids:
            check(lab(page, ident).count() == 1, ident + ' is on the chapter')
        check(page.locator('.foren-model').count() >= 8, 'each built lab shows a simplified-model note')

        mmls = lab(page, 'lab-foren-mmls')
        check('Answer first' in result(mmls), 'mmls keeps the check closed until the reader answers')
        check('0000000128' in capture_text(mmls), 'the captured mmls listing is visible as evidence before the check')
        rows = mmls.locator('.foren-pick').all_inner_texts()
        check(any('128' in row and 'NTFS' in row for row in rows), 'mmls rows include the NTFS start sector from the capture')
        check(any('Unallocated' in row for row in rows), 'mmls rows include unallocated ranges from the capture')
        mmls.get_by_label('File-system start sector').fill('0')
        mmls.locator('[data-row="gap-before"]').click()
        mmls.get_by_role('button', name='Check', exact=True).click()
        check('unallocated' in result(mmls).lower() or 'start of the disk' in result(mmls).lower(),
              'choosing the unallocated range as the file system fails')
        mmls.get_by_label('File-system start sector').fill('128')
        mmls.locator('[data-row="ntfs"]').click()
        mmls.get_by_role('button', name='Check', exact=True).click()
        check(mmls.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'the file system starts at the partition start sector')

        fsstat = lab(page, 'lab-foren-fsstat')
        listing = capture_text(fsstat)
        check('CONTENT INFORMATION' in listing and 'METADATA INFORMATION' in listing, 'fsstat listing has both sections')
        check('Cluster Size: 4096' in listing and 'Root Directory: 5' in listing, 'fsstat listing is the book image capture')
        check('D8CAD45CCAD43888' in listing, 'fsstat listing names the book volume serial')
        fsstat.get_by_label('Cluster size from CONTENT INFORMATION').fill('512')
        fsstat.get_by_label('Root directory from METADATA INFORMATION').fill('5')
        fsstat.get_by_role('button', name='Check', exact=True).click()
        check('sector size' in result(fsstat), '512 is rejected as the cluster size')
        fsstat.get_by_label('Cluster size from CONTENT INFORMATION').fill('4096')
        fsstat.get_by_label('Root directory from METADATA INFORMATION').fill('5')
        fsstat.get_by_role('button', name='Check', exact=True).click()
        check(fsstat.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'cluster size comes from CONTENT and root directory from METADATA')

        inode = lab(page, 'lab-foren-inode')
        check('Answer first' in result(inode), 'inode lab keeps the check closed until the reader answers')
        check('agenda.txt' in capture_text(inode) and 'recover.txt' in capture_text(inode),
              'inode mapping is the book image fls capture')
        steps = inode.locator('.foren-step').all_inner_texts()
        check(len(steps) == 3, 'the name, the inode and the bytes are three steps')
        inode.get_by_role('button', name='Step').click()
        inode.get_by_label('Inode of the chosen name').fill('43')
        inode.get_by_label('Are $BadClus and $BadClus:$Bad one file or two?').fill('one file')
        inode.get_by_role('button', name='Check', exact=True).click()
        check(inode.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'two names with the same inode are one file')

        icat = lab(page, 'lab-foren-icat')
        shown = capture_text(icat)
        check('recover.txt' in shown and 'partial.txt' in shown, 'icat lab listing is the book image capture')
        ordinary = shown.split('Deleted only:')[0]
        check('partial.txt' not in ordinary, 'the ordinary fls listing does not treat partial.txt as a living name')
        icat.get_by_label('Inode for icat').fill('recover.txt')
        icat.get_by_role('button', name='Run icat').click()
        check('inode' in result(icat).lower() and 'name' in result(icat).lower(), 'icat needs the inode, not the name')
        icat.get_by_label('Inode for icat').fill('49')
        icat.get_by_role('button', name='Run icat').click()
        check('recoverable deleted file' in result(icat), 'the deleted file whose clusters were left alone returns its text')
        icat.get_by_label('Inode for icat').fill('50')
        icat.get_by_role('button', name='Run icat').click()
        check(icat.locator('.foren-result').evaluate('el => el.classList.contains("bad")'),
              'the reused inode does not return partial.txt')
        check('replacement' in result(icat).lower(), 'inode 50 now returns replacement.txt')

        timeline = lab(page, 'lab-foren-mactime')
        utc_shown = capture_text(timeline)
        check('07:51:37' in utc_shown and 'minutes.txt' in utc_shown, 'the timeline shows the captured UTC rows before the check')
        timeline.get_by_label('Zone').select_option('')
        timeline.get_by_label('Earlier event name').fill('minutes.txt')
        timeline.get_by_label('Later event name').fill('replacement.txt')
        timeline.get_by_role('button', name='Check', exact=True).click()
        check('unset' in result(timeline).lower(), 'ordering events without setting the case zone fails')
        timeline.get_by_label('Zone').select_option('America/New_York')
        ny = capture_text(timeline)
        check('02:51:37' in ny, 'the New York timeline is the captured listing for that zone')
        timeline.get_by_label('Zone').select_option('UTC')
        utc = capture_text(timeline)
        check('07:51:37' in utc, 'the UTC timeline is the captured listing for that zone')
        timeline.get_by_role('button', name='Step').click()
        stepped = timeline.locator('.foren-step').inner_text()
        check('07:50:' in stepped or '07:51:' in stepped or '07:52:' in stepped or 'Date,' not in stepped,
              'Step shows a captured timeline row')
        timeline.get_by_role('button', name='Check', exact=True).click()
        check(timeline.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'the timeline uses the captured mactime rows in the case zone')
        timeline.get_by_label('Earlier event name').fill('minutes.txt')
        timeline.get_by_label('Later event name').fill('staff-roster.txt')
        timeline.get_by_role('button', name='Check', exact=True).click()
        check(timeline.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'minutes.txt before staff-roster.txt is accepted from the later UTC rows')

        memory_lab = lab(page, 'lab-foren-memory')
        shown = capture_text(memory_lab)
        check('busybox' in shown and 'init' in shown, 'the visible listing is the captured Linux process text')
        check('\t83\t' in shown or '83' in shown, 'the visible listing includes busybox PID 83')
        check(not memory_lab.locator('.foren-dl').evaluate('el => el.hidden'),
              'process-file downloads are visible before the answer')
        check('PPID' in result(memory_lab), 'the parent result is not graded before the reader checks')
        memory_lab.get_by_label('Parent PID of PID 83, or none').fill('77')
        memory_lab.get_by_label('Parent PID of PID 1, or none').fill('none')
        memory_lab.get_by_role('button', name='Check', exact=True).click()
        check('previous row' in result(memory_lab).lower(), 'the previous row is not accepted as the parent')
        shown = capture_text(memory_lab)
        check('busybox' in shown and 'init' in shown, 'the listing after the check is the captured Linux process text')
        memory_lab.get_by_label('Parent PID of PID 83, or none').fill('1')
        memory_lab.get_by_label('Parent PID of PID 1, or none').fill('2')
        memory_lab.get_by_role('button', name='Check', exact=True).click()
        check(memory_lab.locator('.foren-result').evaluate('el => el.classList.contains("bad")'),
              'a missing parent is not given a listed PID')
        memory_lab.get_by_label('Parent PID of PID 83, or none').fill('1')
        memory_lab.get_by_label('Parent PID of PID 1, or none').fill('none')
        memory_lab.get_by_role('button', name='Check', exact=True).click()
        check(memory_lab.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'the parent is the PPID in the captured Linux text, and PID 1 has no listed parent')
        check('NOT RUN' in memory_lab.inner_text(), 'the memory lab marks Windows plugins NOT RUN')

        reuse = lab(page, 'lab-foren-reuse')
        reuse_shown = capture_text(reuse) + reuse.inner_text()
        check('1504' in reuse_shown and '1516' in reuse_shown, 'the reuse lab shows the book-image cluster numbers')
        check('1504' in reuse_shown and '1518' in reuse_shown, 'the reuse lab shows clusters 1504 to 1518')
        reuse.get_by_label('Can icat 49 still return recover.txt? yes or no').fill('yes')
        reuse.get_by_label('Are the partial.txt clusters intact? yes or no').fill('no')
        reuse.get_by_role('button', name='Check', exact=True).click()
        check(reuse.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'recover.txt is recoverable and partial.txt clusters were partly overwritten')
        check('MFT entry' in result(reuse) or 'entry 50' in result(reuse),
              'the reuse lab says replacement reused an MFT entry')
        reuse.get_by_label('Are the partial.txt clusters intact? yes or no').fill('yes')
        reuse.get_by_role('button', name='Check', exact=True).click()
        check('not intact' in result(reuse).lower() or 'partly' in result(reuse).lower() or reuse.locator('.foren-result').evaluate('el => el.classList.contains("bad")'),
              'claiming partial.txt clusters are intact fails')

        case = lab(page, 'lab-foren-case')
        shown = capture_text(case)
        check('07:51:37' in shown and 'FILE_DELETE' in shown and '7:55:12' in shown,
              'the case lab shows the captured timeline and the journal clock times')
        case.get_by_label('Case zone').select_option('')
        case.get_by_label('Last content modify before the deletion').fill('minutes.txt')
        case.get_by_label('Deletion time and its source').fill('journal 07:55:12')
        case.get_by_role('button', name='Check', exact=True).click()
        check('unset' in result(case).lower(), 'an unset zone is refused in the case lab')
        case.get_by_label('Case zone').select_option('UTC')
        case.get_by_label('Last content modify before the deletion').fill('replacement.txt')
        case.get_by_role('button', name='Check', exact=True).click()
        wrong = result(case)
        check('last-content-modify box is wrong' in wrong and 'minutes.txt' not in wrong,
              'a wrong file name says which box is wrong and does not give the answer (%s)' % wrong)
        case.get_by_label('Last content modify before the deletion').fill('minutes.txt')
        case.get_by_label('Deletion time and its source').fill('07:55:12')
        case.get_by_role('button', name='Check', exact=True).click()
        wrong = result(case)
        check('deletion-time box is wrong' in wrong and 'journal record' not in wrong.lower(),
              'a time without its source says which box is wrong (%s)' % wrong)
        for name, source in (
            ('MINUTES.TXT', 'USN 07:55:12'),
            ('/case/docs/minutes.txt', '$UsnJrnl 07:53:52'),
            ('minutes', 'change journal 07:55:12 UTC'),
        ):
            case.get_by_label('Last content modify before the deletion').fill(name)
            case.get_by_label('Deletion time and its source').fill(source)
            case.get_by_role('button', name='Check', exact=True).click()
            check(case.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
                  'the case lab accepts %s with %s' % (name, source))
        check('07:55:12' in result(case) or '07:53:52' in result(case), 'the deletion time is the journal record')
        listing_names = page.locator('.foren-capture').evaluate_all('els => els.map(el => el.getAttribute("aria-label"))')
        check(len(listing_names) == 9 and len(set(listing_names)) == 9 and 'Captured listing' not in listing_names,
              'each of the nine forensics listings has its own accessible name (%s)' % listing_names)

        check_downloads(context, sums)
        for motion in ('no-preference', 'reduce'):
            page.emulate_media(reduced_motion=motion)
            for width, height, label in ((1280, 800, 'desktop'), (390, 844, 'phone')):
                page.set_viewport_size({'width': width, 'height': height})
                page.goto(PAGE)
                page.wait_for_timeout(800)
                for ident, button in (
                    ('lab-foren-mmls', 'Check'),
                    ('lab-foren-fsstat', 'Check'),
                    ('lab-foren-inode', 'Check'),
                    ('lab-foren-icat', 'Run icat'),
                    ('lab-foren-mactime', 'Check'),
                    ('lab-foren-memory', 'Check'),
                    ('lab-foren-reuse', 'Check'),
                    ('lab-foren-case', 'Check'),
                ):
                    box = lab(page, ident)
                    check(result_on_screen(page, box, '.foren-result', button, miss_smooth=motion == 'no-preference'),
                          '%s result is on screen after %s at %s width with %s motion' % (ident, button, label, motion))
        page.emulate_media(reduced_motion='no-preference')
        for width, height, label in ((1280, 800, 'desktop'), (390, 844, 'phone')):
            page.set_viewport_size({'width': width, 'height': height})
            page.goto(PAGE)
            page.wait_for_timeout(800)
            fsstat = lab(page, 'lab-foren-fsstat')
            stacked = fsstat.evaluate('''el => {
              const label = [...el.querySelectorAll('label')].find(l => (l.innerText || '').indexOf('Root directory') >= 0);
              if (!label) return false;
              const span = label.querySelector('span');
              const input = label.querySelector('input');
              if (!span || !input) return false;
              return span.getBoundingClientRect().bottom <= input.getBoundingClientRect().top + 1;
            }''')
            check(stacked, 'forensics puts the root-directory label above its box at %s width' % label)
            capture = fsstat.locator('[data-capture]')
            metrics = capture.evaluate('el => ({h: el.clientHeight, sh: el.scrollHeight, w: el.clientWidth, sw: el.scrollWidth})')
            check(metrics['sh'] > metrics['h'] and metrics['h'] <= height,
                  'the fsstat listing has its own scroll area at %s width' % label)
            check(metrics['w'] <= width, 'the fsstat listing fits the %s width' % label)
            capture.focus()
            before = capture.evaluate('el => el.scrollTop')
            capture.press('ArrowDown')
            capture.press('ArrowDown')
            capture.press('PageDown')
            after = capture.evaluate('el => el.scrollTop')
            check(after > before, 'the fsstat listing scrolls from the keyboard at %s width' % label)

        page.set_viewport_size({'width': 1280, 'height': 800})
        page.goto(PAGE)
        page.wait_for_timeout(800)
        case = lab(page, 'lab-foren-case')
        case.get_by_role('button', name='Copy case-note.txt as base64', exact=True).click()
        copied = ''
        for _ in range(20):
            page.wait_for_timeout(100)
            copied = page.evaluate('navigator.clipboard.readText()')
            if copied:
                break
        import base64
        decoded = b''
        try:
            decoded = base64.b64decode(copied)
        except Exception:
            decoded = b''
        check(hashlib.sha256(decoded).hexdigest() == sums['case-note.txt'],
              'the copy fallback returns the same bytes as the case note')
        browser.close()
    if bad:
        print('%d failure(s)' % len(bad))
        sys.exit(1)
    print('all ok')


if __name__ == '__main__':
    main()
