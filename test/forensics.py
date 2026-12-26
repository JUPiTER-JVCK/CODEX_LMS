"""Memory and Disk Forensics labs, downloads and project files.

usage: python3 test/forensics.py        (needs dist/ served, see test/served.py)
"""
import hashlib
import os
import sys
from playwright.sync_api import sync_playwright
from served import BASE, DIST, ORIGIN

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DATA = os.path.join(ROOT, 'data', 'forensics')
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


def capture_hidden(box):
    caps = box.locator('[data-capture]')
    if caps.count() == 0:
        return True
    return caps.first.evaluate('el => el.hidden')


def files_on_disk():
    names = sorted(n for n in os.listdir(DATA) if not n.startswith('.'))
    check('book.raw' in names, 'the disk image is among the project files')
    check('MEMORY.txt' in names, 'MEMORY.txt states that the memory image is not included')
    check(not any(n.endswith(('.lime', '.mem', '.dmp', '.vmem')) or n in ('memory.raw', 'linux.raw') for n in names),
          'no memory image is published with the project files')
    check('linux.pslist.txt' in names and 'linux.pstree.txt' in names,
          'the captured Linux process list and process tree are shipped')
    check(not any(n.endswith('.err') or n in ('serial.txt', 'banners.err') for n in names),
          'Volatility progress files and serial.txt are not published')
    pslist = open(os.path.join(DATA, 'linux.pslist.txt'), encoding='utf-8').read()
    check('\tbtsybox\t' not in pslist and '\tbusybox\t' in pslist and '\t82\t82\t1\tbusybox\t' in pslist,
          'linux.pslist.txt is the captured process list, including busybox PID 82 PPID 1')
    check('\t1\t1\t0\tinit\t' in pslist, 'linux.pslist.txt includes init PID 1 PPID 0')
    pstree = open(os.path.join(DATA, 'linux.pstree.txt'), encoding='utf-8').read()
    check('* 0x' in pstree and 'busybox' in pstree, 'linux.pstree.txt is the captured process tree')
    sums = {}
    with open(os.path.join(DATA, 'SHA256SUMS'), encoding='utf-8') as f:
        for line in f:
            digest, name = line.split()
            sums[name] = digest
    for name, digest in sums.items():
        path = os.path.join(DATA, name)
        check(os.path.isfile(path) and sha256(path) == digest, 'SHA256SUMS matches %s' % name)
    check(sha256(os.path.join(DATA, 'book.raw')) == '07408fbbd554af036c55a9ad9138868a6c9417c5ec940e5def013e372b67150f',
          'book.raw matches the case-note hash')
    note = open(os.path.join(DATA, 'case-note.txt'), encoding='utf-8').read()
    check('UTC' in note and '07408fbbd554af036c55a9ad9138868a6c9417c5ec940e5def013e372b67150f' in note,
          'the case note names the zone and the image hash')
    check('deletion clock' in note and 'change journal' in note, 'the case note takes deletion times from the journal')
    check('The memory image is not included' in note, 'the case note says the memory image is not included')
    check('linux.pslist' in note and 'linux.pstree' in note, 'the case note names the captured Linux process text')
    check('NOT RUN' in note, 'the case note marks Windows plugins NOT RUN')
    memory = open(os.path.join(DATA, 'MEMORY.txt'), encoding='utf-8').read()
    check('memory image is not included' in memory, 'MEMORY.txt says the memory image is not included')
    check('linux.pslist' in memory and 'NOT RUN' in memory, 'MEMORY.txt names the Linux process text and Windows NOT RUN')
    fls_d = open(os.path.join(DATA, 'fls-deleted.txt'), encoding='utf-8').read()
    check('note.txt' in fls_d and 'gone.txt' not in fls_d, 'fls -d lists note.txt and does not list gone.txt')
    journal = open(os.path.join(DATA, 'usnjls.txt'), encoding='utf-8').read()
    check('FILE_DELETE' in journal and 'gone.txt' in journal and 'note.txt' in journal,
          'the journal listing holds the deletes of gone.txt and note.txt')
    image = open(os.path.join(DATA, 'book.raw'), 'rb').read()
    check(b'deleted and left alone' not in image, 'the reused deleted text is not in the image')
    check(b'edited text' in image, 'the edited note text is still in the image')
    return sums


def main():
    sums = files_on_disk()
    dist_files = os.path.join(DIST, 'forensics')
    check(os.path.isdir(dist_files), 'dist/forensics holds the project files for the local server')
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(accept_downloads=True)
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        page = context.new_page()
        page.goto(BASE + 'forensics')
        page.wait_for_timeout(800)
        body = page.locator('body').inner_text()
        check('Memory and Disk Forensics' in body, 'the forensics chapter is in the book')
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
        rows = mmls.locator('.foren-pick').all_inner_texts()
        check(any('128' in row and 'NTFS' in row for row in rows), 'mmls rows include the NTFS start sector from the capture')
        check(any('Unallocated' in row for row in rows), 'mmls rows include unallocated ranges from the capture')
        mmls.get_by_label('File-system start sector').fill('0')
        mmls.locator('[data-row="gap-before"]').click()
        mmls.get_by_role('button', name='Check').click()
        check('unallocated' in result(mmls).lower() or 'start of the disk' in result(mmls).lower(),
              'choosing the unallocated range as the file system fails')
        mmls.get_by_label('File-system start sector').fill('128')
        mmls.locator('[data-row="ntfs"]').click()
        mmls.get_by_role('button', name='Check').click()
        check(mmls.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'the file system starts at the partition start sector')
        check(not capture_hidden(mmls), 'the captured mmls listing appears after the check')
        check('0000000128' in mmls.locator('[data-capture]').inner_text(), 'the revealed mmls listing is the book image capture')

        fsstat = lab(page, 'lab-foren-fsstat')
        listing = fsstat.locator('[data-capture]').inner_text()
        check('CONTENT INFORMATION' in listing and 'METADATA INFORMATION' in listing, 'fsstat listing has both sections')
        check('Cluster Size: 4096' in listing and 'Root Directory: 5' in listing, 'fsstat listing is the book image capture')
        fsstat.get_by_label('Cluster size from CONTENT INFORMATION').fill('512')
        fsstat.get_by_label('Root directory from METADATA INFORMATION').fill('5')
        fsstat.get_by_role('button', name='Check').click()
        check('sector size' in result(fsstat), '512 is rejected as the cluster size')
        fsstat.get_by_label('Cluster size from CONTENT INFORMATION').fill('4096')
        fsstat.get_by_label('Root directory from METADATA INFORMATION').fill('5')
        fsstat.get_by_role('button', name='Check').click()
        check(fsstat.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'cluster size comes from CONTENT and root directory from METADATA')

        inode = lab(page, 'lab-foren-inode')
        check('Answer first' in result(inode), 'inode lab keeps the check closed until the reader answers')
        check('keep.txt' in inode.locator('[data-capture]').inner_text(), 'inode mapping is the book image fls capture')
        steps = inode.locator('.foren-step').all_inner_texts()
        check(len(steps) == 3, 'the name, the inode and the bytes are three steps')
        inode.get_by_role('button', name='Step').click()
        inode.get_by_label('Inode of the chosen name').fill('39')
        inode.get_by_label('Are $BadClus and $BadClus:$Bad one file or two?').fill('one file')
        inode.get_by_role('button', name='Check').click()
        check(inode.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'two names with the same inode are one file')

        icat = lab(page, 'lab-foren-icat')
        check('note.txt' in icat.locator('[data-capture]').inner_text(), 'icat lab listing is the book image capture')
        icat.get_by_label('Inode for icat').fill('note.txt')
        icat.get_by_role('button', name='Run icat').click()
        check('inode' in result(icat).lower() and 'name' in result(icat).lower(), 'icat needs the inode, not the name')
        icat.get_by_label('Inode for icat').fill('41')
        icat.get_by_role('button', name='Run icat').click()
        check('edited text' in result(icat), 'the deleted file whose entry was not reused returns its text')
        icat.get_by_label('Inode for icat').fill('40')
        icat.get_by_role('button', name='Run icat').click()
        check(icat.locator('.foren-result').evaluate('el => el.classList.contains("bad")'),
              'the reused inode does not return the old deleted file')

        timeline = lab(page, 'lab-foren-mactime')
        timeline.get_by_label('Earlier event name').fill('note.txt modify')
        timeline.get_by_label('Later event name').fill('reuse.txt')
        timeline.get_by_role('button', name='Check').click()
        check('unset' in result(timeline).lower(), 'ordering events without setting the case zone fails')
        timeline.get_by_label('Zone').select_option('America/New_York')
        ny = timeline.locator('[data-capture]').inner_text()
        check('00:49:07' in ny, 'the New York timeline is the captured listing for that zone')
        timeline.get_by_label('Zone').select_option('UTC')
        utc = timeline.locator('[data-capture]').inner_text()
        check('05:49:07' in utc, 'the UTC timeline is the captured listing for that zone')
        timeline.get_by_role('button', name='Step').click()
        stepped = timeline.locator('.foren-step').inner_text()
        check('05:49:' in stepped, 'Step shows a captured timeline row')
        check('modify of the deleted note' not in stepped and 'later new file' not in stepped,
              'Step does not name the ordered events before the reader checks')
        timeline.get_by_role('button', name='Check').click()
        check(timeline.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'the timeline uses the captured mactime rows in the case zone')

        memory_lab = lab(page, 'lab-foren-memory')
        check(not capture_hidden(memory_lab), 'captured process rows are visible as evidence before the answer')
        shown = memory_lab.locator('[data-capture]').inner_text()
        check('busybox' in shown and 'init' in shown, 'the visible listing is the captured Linux process text')
        check(not memory_lab.locator('.foren-dl').evaluate('el => el.hidden'),
              'process-file downloads are visible before the answer')
        check('Answer first' in result(memory_lab), 'the parent result stays closed until the reader answers')
        memory_lab.get_by_label('Parent PID of PID 82, or none').fill('77')
        memory_lab.get_by_label('Parent PID of PID 1, or none').fill('none')
        memory_lab.get_by_role('button', name='Check').click()
        check('previous row' in result(memory_lab).lower(), 'the previous row is not accepted as the parent')
        check(not capture_hidden(memory_lab), 'the captured process rows remain visible after the check')
        shown = memory_lab.locator('[data-capture]').inner_text()
        check('busybox' in shown and 'init' in shown, 'the listing after the check is the captured Linux process text')
        memory_lab.get_by_label('Parent PID of PID 82, or none').fill('1')
        memory_lab.get_by_label('Parent PID of PID 1, or none').fill('2')
        memory_lab.get_by_role('button', name='Check').click()
        check(memory_lab.locator('.foren-result').evaluate('el => el.classList.contains("bad")'),
              'a missing parent is not given a listed PID')
        memory_lab.get_by_label('Parent PID of PID 82, or none').fill('1')
        memory_lab.get_by_label('Parent PID of PID 1, or none').fill('none')
        memory_lab.get_by_role('button', name='Check').click()
        check(memory_lab.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'the parent is the PPID in the captured Linux text, and PID 1 has no listed parent')
        check('NOT RUN' in memory_lab.inner_text(), 'the memory lab marks Windows plugins NOT RUN')

        reuse = lab(page, 'lab-foren-reuse')
        reuse.get_by_label('Can icat still return the old bytes? yes or no').fill('yes')
        reuse.get_by_role('button', name='Check').click()
        check('recoverable' in result(reuse), 'every cluster still free means the old bytes are recoverable')
        reuse.get_by_role('button', name='Cluster 0 deleted').click()
        reuse.get_by_label('Can icat still return the old bytes? yes or no').fill('no')
        reuse.get_by_role('button', name='Check').click()
        check('not intact' in result(reuse), 'any reused cluster means the old bytes are not intact')
        check('deleted name' in result(reuse).lower() or 'deleted name still shows' in result(reuse),
              'the deleted name can show when clusters were reused')

        case = lab(page, 'lab-foren-case')
        case.get_by_label('Last modify before the deletion').fill('note.txt')
        case.get_by_label('Deletion time and its source').fill('journal 05:49:09')
        case.get_by_role('button', name='Check').click()
        check('unset' in result(case).lower(), 'an unset zone is refused in the case lab')
        case.get_by_label('Case zone').select_option('UTC')
        shown = case.locator('[data-capture]').inner_text()
        check('FILE_DELETE' in shown and '05:49:07' in shown, 'the case lab uses the captured timeline and journal')
        case.get_by_label('Last modify before the deletion').fill('reuse.txt')
        case.get_by_role('button', name='Check').click()
        check('later new file' in result(case), 'the later new file is not the last modify before the deletion')
        case.get_by_label('Last modify before the deletion').fill('note.txt')
        case.get_by_label('Deletion time and its source').fill('change journal 05:49:09 UTC')
        case.get_by_role('button', name='Check').click()
        check(case.locator('.foren-result').evaluate('el => el.classList.contains("ok")'),
              'the last modify before the deletion is accepted with the journal time')
        check('05:49:09' in result(case), 'the deletion time is the journal record')

        for name in ('case-note.txt', 'MEMORY.txt', 'mmls.txt', 'book.raw', 'SHA256SUMS',
                     'linux.pslist.txt', 'linux.pstree.txt', 'windows-plugins.txt'):
            with page.expect_download() as pending:
                case.get_by_role('button', name='Download ' + name).click()
            download = pending.value
            path = download.path()
            digest = sha256(path)
            want = sums.get(name) or sha256(os.path.join(DATA, name))
            check(digest == want, 'download of %s matches the recorded SHA-256' % name)
        case.get_by_role('button', name='Copy case-note.txt as base64').click()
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
        served = page.request.get(ORIGIN + 'forensics/linux.pslist.txt')
        check(served.ok and hashlib.sha256(served.body()).hexdigest() == sums['linux.pslist.txt'],
              'the served Linux process list matches the recorded hash')
        check(page.request.get(ORIGIN + 'forensics/serial.txt').status == 404, 'serial.txt is not served')
        check(page.request.get(ORIGIN + 'forensics/linux.pslist.err').status == 404, 'Volatility progress files are not served')
        browser.close()
    if bad:
        print('%d failure(s)' % len(bad))
        sys.exit(1)
    print('all ok')


if __name__ == '__main__':
    main()
